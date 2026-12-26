"""Tìm va chạm và tiền ảnh trên SHA-256 bị cắt ngắn còn n bit."""
import math
from concurrent.futures import ProcessPoolExecutor
from minichain.bam import sha256


def h(x: bytes, n: int) -> int:
    return int.from_bytes(sha256(x), "big") >> (256 - n)


def va_cham(n: int, hat: int) -> tuple:
    da_gap, i = {}, 0
    while True:
        m = b"%d/%d" % (hat, i)
        v = h(m, n)
        i += 1
        if v in da_gap:
            return i, da_gap[v], m
        da_gap[v] = m


def tien_anh(n: int, hat: int) -> int:
    dich, i = h(b"dich %d" % hat, n), 0
    while h(b"%d:%d" % (hat, i), n) != dich:
        i += 1
    return i + 1


def trung_binh(viec: tuple) -> float:
    """Trung bình số lần băm trên một dải hạt giống; viec = (hàm, n, đầu, cuối)."""
    ham, n, dau, cuoi = viec
    if ham == "va chạm":
        return sum(va_cham(n, s)[0] for s in range(dau, cuoi)) / 200
    return sum(tien_anh(n, s) for s in range(dau, cuoi)) / 200


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as nhom:
        def tb(ham, n):                         # 200 hạt giống chia cho 8 phần việc
            return sum(nhom.map(trung_binh,
                                [(ham, n, s, s + 25) for s in range(0, 200, 25)]))
        print(" n   va chạm (tb 200 lần)  lý thuyết"
              "   tiền ảnh (tb 200 lần)  lý thuyết")
        for n in (8, 12, 16):
            print(f"{n:2d} {tb('va chạm', n):18.1f} {math.sqrt(math.pi/2 * 2**n):12.1f}"
                  f" {tb('tiền ảnh', n):20.1f} {2**n:12d}")
    for n in (24, 32, 40):
        k, x, y = va_cham(n, 1)
        print(f"n={n}: va chạm sau {k} lần băm: {x.decode()} và {y.decode()}"
              f" -> {h(x, n):0{n//4}x}; lý thuyết {math.sqrt(math.pi/2 * 2**n):.0f}")
