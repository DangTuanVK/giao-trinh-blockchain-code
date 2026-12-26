"""Tỉ lệ khối bị loại theo độ trễ lan truyền, tính và mô phỏng."""
import random
from math import exp


def mo_phong(D: float, tau: float, so: int, rng, n=50) -> float:
    """n thợ đào bằng nhau; khối của người khác tới sau D giây."""
    t, khoi = 0.0, [(-1e9, 0, -1)]          # (lúc tạo, chiều cao, thợ đào)
    for _ in range(so):
        t += rng.expovariate(1 / tau)
        ai, cao = rng.randrange(n), 0
        for luc, h, cua in reversed(khoi):  # khối cao nhất đã nhận được
            if cua == ai or luc + D <= t:
                cao = max(cao, h)
            if luc + 5 * D < t and cao:
                break
        khoi.append((t, cao + 1, ai))
    return 1 - max(h for _, h, _ in khoi) / so


if __name__ == "__main__":
    rng = random.Random(8)
    print("nhịp (s)  trễ (s)  D/nhịp  1-exp(-D/nhịp)  mô phỏng")
    for tau, D in ((600, 2), (600, 12), (60, 2), (12, 2), (4, 2), (2, 2),
                   (1, 2)):
        print(f"{tau:>7} {D:>8} {D / tau:>8.4f} {1 - exp(-D / tau):>14.4f} "
              f"{mo_phong(D, tau, 40000, rng):>10.4f}")
