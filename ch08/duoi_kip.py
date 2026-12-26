"""Xác suất nhánh bí mật đuổi kịp sau z xác nhận: hai công thức và mô phỏng."""
import random
from math import exp


def nakamoto(q: float, z: int) -> float:
    """Công thức trong bài báo Bitcoin: số khối bí mật theo Poisson."""
    p, lam = 1 - q, z * q / (1 - q)
    tong, po = 0.0, exp(-lam)
    for i in range(z + 1):
        tong += po * (1 - (q / p) ** (z - i))
        po *= lam / (i + 1)
    return 1 - tong


def chinh_xac(q: float, z: int) -> float:
    """Số khối bí mật theo phân phối nhị thức âm."""
    p = 1 - q
    tong, a, b = 0.0, p ** z, q ** z      # a: xác suất có i khối bí mật
    for i in range(z + 1):
        tong += a - b                       # b = a (q/p)^(z - i)
        a *= q * (z + i) / (i + 1)
        b *= p * (z + i) / (i + 1)
    return 1 - tong


def mo_phong(q: float, z: int, lan: int, rng) -> float:
    dat = 0
    for _ in range(lan):
        that = bi_mat = 0
        while that < z:                     # người bán chờ z xác nhận
            if rng.random() < q:
                bi_mat += 1
            else:
                that += 1
        thieu = z - bi_mat
        while 0 < thieu < 40:               # thiếu 40 khối coi như thua
            thieu += -1 if rng.random() < q else 1
        dat += thieu <= 0
    return dat / lan


if __name__ == "__main__":
    rng = random.Random(8)
    print("  q   z   Nakamoto   chính xác  mô phỏng")
    for q in (0.1, 0.3):
        for z in (1, 2, 4, 6, 10):
            print(f"{q:>4} {z:>3} {nakamoto(q, z):>10.6f} "
                  f"{chinh_xac(q, z):>10.6f} "
                  f"{mo_phong(q, z, 40000, rng):>9.4f}")
    print("số xác nhận để xác suất dưới 0,1%:")
    for q in (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45):
        z = [next(z for z in range(1, 3000) if f(q, z) < 0.001)
             for f in (nakamoto, chinh_xac)]
        print(f"  q = {q:<4}: {z[0]:>3} (Nakamoto), {z[1]:>3} (chính xác)")
    print("khoản tiền hòa vốn (BTC), thưởng mỗi khối 3,13 BTC:")
    for q in (0.1, 0.2, 0.3):
        v = [z * q / (1 - q) * 3.13 / chinh_xac(q, z) for z in (1, 3, 6, 12)]
        print(f"  q = {q}: " + " ".join(f"{x:>12.1f}" for x in v))
