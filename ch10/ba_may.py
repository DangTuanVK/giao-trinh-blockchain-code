"""Cùng một hàm trên ba kiểu máy: EVM, Wasm và SBPF (tập con)."""
from minichain.may_ao import MayAo, Khung, hop_ngu

M64 = (1 << 64) - 1

# ra = b * 997 * v // (a * 1000 + 997 * v), tham số lần lượt là a, b, v
EVM = hop_ngu("""
    PUSH 64 CALLDATALOAD PUSH 997 MUL
    DUP1 PUSH 0 CALLDATALOAD PUSH 1000 MUL ADD
    SWAP1 PUSH 32 CALLDATALOAD MUL
    DIV PUSH 0 MSTORE PUSH 32 PUSH 0 RETURN""")


def leb(x: int) -> bytes:
    """LEB128 có dấu, dạng hằng số nguyên của Wasm (x >= 0)."""
    ra = b""
    while True:
        x, b = x >> 7, x & 127
        if x == 0 and b < 64:
            return ra + bytes([b])
        ra += bytes([b | 128])


# Wasm: local.get = 20, local.tee = 22, i64.const = 42,
#       i64.mul = 7e, i64.add = 7c, i64.div_u = 80, end = 0b
WASM = (b"\x20\x02\x42" + leb(997) + b"\x7e\x22\x02\x20\x01\x7e"
        + b"\x20\x00\x42" + leb(1000) + b"\x7e\x20\x02\x7c\x80\x0b")


def lenh(op, dich, nguon=0, hang=0) -> bytes:
    """Một lệnh SBPF: mã, hai thanh ghi 4 bit, độ lệch, hằng 32 bit."""
    return (bytes([op, nguon << 4 | dich, 0, 0])
            + hang.to_bytes(4, "little"))


# SBPF V0: r0 giữ kết quả, r1..r5 là tham số
SBPF = b"".join([
    lenh(0x27, 3, hang=997),            # mul64 r3, 997
    lenh(0x27, 1, hang=1000),           # mul64 r1, 1000
    lenh(0x0f, 1, 3),                   # add64 r1, r3
    lenh(0xbf, 0, 2),                   # mov64 r0, r2
    lenh(0x2f, 0, 3),                   # mul64 r0, r3
    lenh(0x3f, 0, 1),                   # div64 r0, r1
    lenh(0x95, 0)])                     # exit


def chay_evm(*x):
    may, dem = MayAo(), []
    may.theo_vet = lambda k, pc, ten: dem.append(ten)
    k = Khung("11" * 20, "22" * 20, EVM, b"".join(
        v.to_bytes(32, "big") for v in x), gas=10**6)
    ra = may.chay(k)
    return int.from_bytes(ra, "big"), len(dem), 10**6 - k.gas


def chay_wasm(*x):
    bien, s, pc, dem = list(x), [], 0, 0
    while True:
        op, dem = WASM[pc], dem + 1
        pc += 1
        if op == 0x0b:
            return s.pop(), dem
        if op == 0x42:                          # đọc hằng LEB128
            v = d = 0
            while True:
                v |= (WASM[pc] & 127) << d
                d, pc = d + 7, pc + 1
                if WASM[pc - 1] < 128:
                    break
            s.append(v)
        elif op in (0x20, 0x22):
            if op == 0x20:
                s.append(bien[WASM[pc]])
            bien[WASM[pc]] = s[-1]
            pc += 1
        else:
            b, a = s.pop(), s.pop()
            s.append({0x7e: a * b, 0x7c: a + b}[op] & M64
                     if op != 0x80 else a // b)


def chay_sbpf(*x):
    r, pc, dem = [0, *x] + [0] * 7, 0, 0
    while True:
        op, tg, _, _, *h = SBPF[8*pc:8*pc+8]
        d, n, h = tg & 15, tg >> 4, int.from_bytes(bytes(h), "little")
        pc, dem = pc + 1, dem + 1
        if op == 0x95:
            return r[0], dem
        r[d] = {0x27: r[d] * h, 0x0f: r[d] + r[n], 0xbf: r[n],
                0x2f: r[d] * r[n],
                0x3f: r[d] // (r[n] or 1)}[op] & M64


if __name__ == "__main__":
    print("EVM ", EVM.hex())
    print("Wasm", WASM.hex())
    print("SBPF", SBPF.hex())
    for x in ((10_000, 40_000, 1_000), (10**12, 4 * 10**12, 10**11)):
        e, w, s = chay_evm(*x), chay_wasm(*x), chay_sbpf(*x)
        print("\na, b, v =", x)
        print(f"  EVM : {e[0]:14}  {e[1]:3} lệnh {len(EVM):3} byte "
              f"{e[2]} gas")
        print(f"  Wasm: {w[0]:14}  {w[1]:3} lệnh {len(WASM):3} byte")
        print(f"  SBPF: {s[0]:14}  {s[1]:3} lệnh {len(SBPF):3} byte")
    print("\n4*10^12 * 997 * 10^11 =", 4 * 10**12 * 997 * 10**11,
          "> 2^64 =", 1 << 64)
