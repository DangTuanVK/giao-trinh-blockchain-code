"""Chọn người đề xuất theo cổ phần; lợi thế của người góp ngẫu nhiên cuối."""
import random
from hashlib import sha256
from math import comb, log2, sqrt

from minichain.pos import nguoi_de_xuat

CO_PHAN = {"A": 30, "B": 25, "C": 20, "D": 15, "E": 10}

SO = 100_000
dem = dict.fromkeys(CO_PHAN, 0)
for slot in range(SO):
    dem[nguoi_de_xuat(b"hat giong", slot, CO_PHAN)] += 1
print(f"{SO} slot:")
for t, c in CO_PHAN.items():
    sd = sqrt(SO * c * (100 - c)) / 100
    print(f"  {t}: cổ phần {c}%, đề xuất {dem[t]}, "
          f"lệch {(dem[t] - SO * c / 100) / sd:+.2f} độ lệch chuẩn")


def loi_the(a: float, n: int, lan: int, rng) -> float:
    """Kẻ gian giữ phần a, đề xuất ở k slot cuối thì có 2^k hạt giống chọn."""
    r, tong = rng.getrandbits(256).to_bytes(32, "big"), 0
    k = 0                                  # số slot cuối liên tiếp của kẻ gian
    for _ in range(lan):
        tot, chon = -1, 0
        for x in range(2 ** min(k, 6)):     # x: tập lượt mở được giữ lại
            h = sha256(r + x.to_bytes(4, "big")).digest()
            g = random.Random(h)
            slot = [g.random() < a for _ in range(n)]
            duoi = next((i for i, v in enumerate(reversed(slot)) if not v), n)
            diem = sum(slot) - bin(x).count("1")
            if diem > tot:
                tot, chon, duoi_chon = diem, h, duoi
        tong, r, k = tong + tot, chon, duoi_chon
    return tong / lan / n


rng = random.Random(9)
print("phần slot của kẻ gian khi chọn hạt giống có lợi (32 slot mỗi epoch):")
for a in (0.1, 0.2, 0.3, 0.4):
    print(f"  cổ phần {a:.0%}: {loi_the(a, 32, 6000, rng):.4f}")


def uy_ban(n: int, a: float) -> float:
    """Xác suất kẻ gian giữ phần a chiếm ít nhất 2/3 của ủy ban n người."""
    return sum(comb(n, k) * a ** k * (1 - a) ** (n - k)
               for k in range(-(-2 * n // 3), n + 1))


print("xác suất ủy ban bị chiếm hai phần ba:")
for a in (0.2, 0.3, 1 / 3):
    print(f"  kẻ gian {a:.0%}:", "  ".join(
        f"n = {n}: 2^{log2(uy_ban(n, a)):.0f}" for n in (32, 128, 351)))
