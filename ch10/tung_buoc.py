"""Chạy từng lệnh: tổng 1 + 2 + ... + n, ghi kết quả vào ô 0."""
from minichain.may_ao import MayAo, hop_ngu

# ngăn xếp khi vào vòng lặp: tổng, i (đỉnh ở bên phải)
MA_TONG = hop_ngu("""
    PUSH 0 PUSH 0 CALLDATALOAD
    vong: JUMPDEST
    DUP1 ISZERO PUSH @xong JUMPI
    DUP1 SWAP2 ADD SWAP1
    PUSH 1 SWAP1 SUB
    PUSH @vong JUMP
    xong: JUMPDEST
    POP PUSH 0 SSTORE STOP
""")
A, H = "a1" * 20, "b2" * 20


def in_buoc(k, pc, ten):
    """Theo vết: in trạng thái trước khi thực hiện lệnh."""
    dem.append(ten)
    if len(dem) <= 17 or ten in ("SSTORE", "STOP"):
        print(f"{len(dem):4} {pc:4} {ten:13} {k.gas:6} "
              f"{' '.join(map(str, k.ngan_xep))}")
    elif len(dem) == 18:
        print("   ...")


if __name__ == "__main__":
    print(len(MA_TONG), "byte mã:", MA_TONG.hex())
    m, dem = MayAo(), []
    m.lay(H).ma = MA_TONG
    m.theo_vet = in_buoc
    print("bước   pc lệnh          gas ngăn xếp")
    b = m.giao_dich(A, H, (3).to_bytes(32, "big"), gas=100_000)
    print("ô 0 =", m.lay(H).kho[0], "| gas:", b.gas)
    m.theo_vet = None
    print("\n   n  gas lần gọi, ô 0 đã khác 0")
    for n in (4, 10, 100, 1000):
        print(f"{n:4} {m.giao_dich(A, H, n.to_bytes(32, 'big')).gas:8}")
    b = m.giao_dich(A, H, (10**6).to_bytes(32, "big"), gas=200_000)
    print("n = 10^6, giới hạn 200000:", b.ok, b.gas, "| ô 0 vẫn là",
          m.lay(H).kho[0])
