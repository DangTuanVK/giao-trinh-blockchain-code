"""Tổn thất tạm thời và phí của người cung cấp thanh khoản."""
import random
from math import exp, sqrt

from minichain.tai_chinh import ton_that

print("giá đổi  giữ nguyên  trong nhóm  tổn thất")
for r in (0.25, 0.5, 0.8, 1, 1.25, 2, 4, 10):
    giu, nhom = 10_000 * 4 * r + 40_000, 2 * sqrt(4e8 * 4 * r)
    print(f"{r:7} {giu:11.0f} {nhom:11.0f} {ton_that(r):9.2%}")


def mo_phong(bien_dong: float, kl: float, n=365, hat=5) -> tuple:
    """Trung bình 400 đường giá: tổn thất và phí sau n ngày."""
    r, tt, ph = random.Random(hat), 0, 0
    for _ in range(400):
        g, phi = 1.0, 0.0
        for _ in range(n):
            g *= exp(r.gauss(-bien_dong**2 / 2, bien_dong))
            phi += 0.003 * kl           # phí theo khối lượng / dự trữ
        tt += ton_that(g)
        ph += phi
    return tt / 400, ph / 400


print("\nbiến động ngày  khối lượng/dự trữ ngày  tổn thất năm  phí năm")
for bd, kl in ((0.01, 0.02), (0.03, 0.02), (0.05, 0.02), (0.05, 0.2)):
    a, b = mo_phong(bd, kl)
    print(f"{bd:14.0%} {kl:23.0%} {a:13.1%} {b:8.1%}")
