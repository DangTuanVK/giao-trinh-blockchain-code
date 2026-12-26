"""Khối rút gọn kiểu BIP-152: mã ngắn 6 byte SipHash-2-4 và dựng lại khối."""
from minichain.bam import sha256

M64 = 2 ** 64 - 1


def _vong(a, b, c, d):
    """Một SipRound trên bốn từ 64 bit."""
    quay = lambda x, n: (x << n | x >> (64 - n)) & M64
    a = (a + b) & M64; b = quay(b, 13) ^ a; a = quay(a, 32)
    c = (c + d) & M64; d = quay(d, 16) ^ c
    a = (a + d) & M64; d = quay(d, 21) ^ a
    c = (c + b) & M64; b = quay(b, 17) ^ c; c = quay(c, 32)
    return a, b, c, d


def siphash(k0: int, k1: int, tin: bytes) -> int:
    v = (k0 ^ 0x736f6d6570736575, k1 ^ 0x646f72616e646f6d,
         k0 ^ 0x6c7967656e657261, k1 ^ 0x7465646279746573)
    tin += bytes(-(len(tin) + 1) % 8) + bytes([len(tin) % 256])
    for i in range(0, len(tin), 8):
        m = int.from_bytes(tin[i:i+8], "little")
        a, b, c, d = _vong(*_vong(v[0], v[1], v[2], v[3] ^ m))
        v = (a ^ m, b, c, d)
    v = (v[0], v[1], v[2] ^ 0xff, v[3])
    for _ in range(4):
        v = _vong(*v)
    return v[0] ^ v[1] ^ v[2] ^ v[3]


def khoa_ngan(tieu_de: bytes, so: bytes) -> tuple:
    h = sha256(tieu_de + so)
    return tuple(int.from_bytes(h[i:i + 8], "little") for i in (0, 8))


def ma_ngan(khoa: tuple, ma_gd: bytes) -> bytes:
    return (siphash(*khoa, ma_gd) % 2 ** 48).to_bytes(6, "little")


def rut_gon(tieu_de: bytes, gds: list, so: bytes) -> tuple:
    """Bên gửi: tiêu đề, số ngẫu nhiên, giao dịch đầu, các mã ngắn."""
    k = khoa_ngan(tieu_de, so)
    return tieu_de, so, gds[0], [ma_ngan(k, sha256(g)) for g in gds[1:]]


def dung_lai(goi: tuple, vung_cho: list) -> tuple:
    """Bên nhận: các giao dịch (None nếu thiếu) và vị trí cần xin."""
    tieu_de, so, dau, ngan = goi
    k = khoa_ngan(tieu_de, so)
    tra = {ma_ngan(k, sha256(g)): g for g in vung_cho}
    gds = [dau] + [tra.get(x) for x in ngan]
    return gds, [i for i, g in enumerate(gds) if g is None]


if __name__ == "__main__":
    k = [int.from_bytes(bytes(range(i, i + 8)), "little") for i in (0, 8)]
    assert siphash(*k, bytes(range(15))) == 0xa129ca6149be45e5
    gds = [bytes([i % 256, i // 256]) * 200 for i in range(2500)]
    vung = gds[1:2490] + [b"giao dich khac %d" % i for i in range(2000)]
    goi = rut_gon(bytes(80), gds, bytes(8))
    kq, thieu = dung_lai(goi, vung)
    dai = sum(map(len, gds))
    ngan = 80 + 8 + len(goi[2]) + 6 * len(goi[3])
    for i in thieu:                         # xin thêm phần còn thiếu
        kq[i] = gds[i]
    print("khối đầy đủ", dai + 80, "byte |", "khối rút gọn", ngan, "byte")
    print("thiếu", len(thieu), "giao dịch, xin thêm",
          sum(len(gds[i]) for i in thieu), "byte | dựng lại đúng:", kq == gds)
    print(f"cận xác suất trùng mã ngắn, 50000 x 2500 cặp: "
          f"{50000 * 2500 / 2 ** 48:.1e}")
