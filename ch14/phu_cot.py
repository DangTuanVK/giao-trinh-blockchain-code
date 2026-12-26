"""Số nút lấy mẫu cần có để mạng giữ đủ cột cho việc khôi phục."""
import random
from math import comb

N, CAN = 128, 64


def phan_bo(nut: int, s: int) -> list:
    """Phân bố số cột khác nhau mà `nut` nút, mỗi nút s cột, cùng giữ."""
    p = [1.0] + [0.0] * N
    for _ in range(nut):
        moi = [0.0] * (N + 1)
        for co, x in enumerate(p):
            if x:
                for them in range(max(0, s - co), min(s, N - co) + 1):
                    moi[co + them] += (x * comb(N - co, them)
                                       * comb(co, s - them) / comb(N, s))
        p = moi
    return p


def mo_phong(nut: int, s: int, lan: int, ng) -> float:
    return sum(len(set().union(*(ng.sample(range(N), s)
                                 for _ in range(nut)))) >= CAN
               for _ in range(lan)) / lan


if __name__ == "__main__":
    ng = random.Random(14)
    print("mỗi nút giữ 8 trong 128 cột")
    print("số nút  cột trung bình  P(đủ 64 cột)  mô phỏng")
    for nut in (8, 10, 11, 12, 14, 16, 20):
        p = phan_bo(nut, 8)
        tb = sum(i * x for i, x in enumerate(p))
        print(f"{nut:5} {tb:13.1f} {sum(p[CAN:]):15.4f}"
              f" {mo_phong(nut, 8, 20_000, ng):11.4f}")
