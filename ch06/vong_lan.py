"""Gossip theo vòng: phần nút nhận được và số vòng, tính và mô phỏng."""
import random
from math import exp


def phan_toi(F: float) -> float:
    """Nghiệm dương của s = 1 - exp(-F s)."""
    s = 1.0
    for _ in range(200):
        s = 1 - exp(-F * s)
    return s


def mo_phong(n: int, F: int, rng) -> list:
    """Nút nhận lần đầu gửi cho F nút ngẫu nhiên; số nút có tin sau mỗi vòng."""
    co, moi, ra = {0}, [0], [1]
    while moi:
        ke = {rng.randrange(n) for _ in moi for _ in range(F)} - co
        co |= ke
        moi = list(ke)
        ra.append(len(co))
    return ra


if __name__ == "__main__":
    rng, n = random.Random(6), 10000
    print("F   phần nhận được: tính, mô phỏng   vòng tới 99% của mức đó")
    for F in (2, 3, 4, 6, 8, 12):
        ds = [mo_phong(n, F, rng) for _ in range(20)]
        ds = [d for d in ds if d[-1] > n // 10]     # bỏ lần tắt sớm
        tb = sum(d[-1] for d in ds) / len(ds) / n
        v = sum(next(i for i, x in enumerate(d) if x >= 0.99 * d[-1])
                for d in ds) / len(ds)
        print(f"{F:<3} {phan_toi(F):>15.5f} {tb:>10.5f} {v:>20.1f}")
    print("một lần chạy F = 8:", mo_phong(n, 8, rng))
