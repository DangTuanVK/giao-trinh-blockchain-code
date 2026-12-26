"""Xác suất một thanh toán đi qua được khi chỉ biết dung lượng các kênh."""
import random
from fractions import Fraction as F
from math import comb


def qua(c: int, a: int) -> F:
    """Số dư một chiều phân bố đều trên 0..c: xác suất còn ít nhất a."""
    return F(max(0, c + 1 - a), c + 1)


def tuyen(cac_kenh: list, a: int) -> F:
    p = F(1)
    for c in cac_kenh:
        p *= qua(c, a)
    return p


def mo_phong(cac_kenh: list, a: int, lan: int, ng) -> float:
    ok = sum(all(ng.randint(0, c) >= a for c in cac_kenh) for _ in range(lan))
    return ok / lan


ng = random.Random(14)
K = [1_000_000] * 3
print("ba kênh, mỗi kênh 1 triệu sat")
print("số tiền   công thức  mô phỏng")
for a in (10_000, 100_000, 300_000, 500_000, 800_000):
    print("%7d   %8.3f  %8.3f" % (a, tuyen(K, a), mo_phong(K, a, 50_000, ng)))

print("\n600 000 sat, chia đều cho m tuyến rời nhau")
print("m   mọi phần đi qua   có thêm 2 tuyến dự phòng")
for m in (1, 2, 3, 4, 6, 8):
    p = float(tuyen(K, 600_000 // m))
    n = m + 2
    q = sum(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(m, n + 1))
    print("%d   %15.3f   %24.3f" % (m, p**m, q))
