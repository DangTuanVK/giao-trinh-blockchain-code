"""Chi phí ròng khi kẻ tấn công thuê sức băm vượt cả mạng."""
import random

from ch08.duoi_kip import chinh_xac


def so_khoi(rho: float, z: int) -> float:
    """Số khối trung bình của mạng tới khi nhánh thuê vượt sau z xác nhận."""
    q = rho / (1 + rho)
    xs, thieu = (1 - q) ** z, 0.0           # xác suất có k khối bí mật
    for k in range(z + 1):
        thieu += xs * (z + 1 - k)
        xs *= (z + k) / (k + 1) * q
    return z + thieu / (rho - 1)


def mo_phong(rho, z, so, rng) -> tuple:
    q, tn, tm = rho / (1 + rho), 0, 0
    for _ in range(so):
        n = m = 0
        while n < z or m <= n:
            if rng.random() < q:
                m += 1
            else:
                n += 1
        tn, tm = tn + n, tm + m
    return tn / so, tm / so


def v_min(rho, z, phu_troi, giam) -> float:
    """Khoản lừa tối thiểu để hòa vốn, tính bằng số phần thưởng khối."""
    return rho * so_khoi(rho, z) * (phu_troi + giam)


if __name__ == "__main__":
    rng = random.Random(8)
    print("rho    z   E[N] công thức  mô phỏng   E[M] = rho E[N]  mô phỏng"
          " | hòa vốn: phụ trội 10%  thêm giá giảm 30%")
    for rho in (1.2, 1.5, 2.0):
        for z in (6, 30, 100):
            n = so_khoi(rho, z)
            a, b = mo_phong(rho, z, 20000, rng)
            print(f"{rho:<5}{z:>4}{n:>12.2f}{a:>13.2f}{rho * n:>14.2f}"
                  f"{b:>13.2f} |{v_min(rho, z, 0.1, 0):>14.2f}"
                  f"{v_min(rho, z, 0.1, 0.3):>18.2f}")
    print(f"rho = 2, z = 2: E[N] = {so_khoi(2, 2):.4f}, "
          f"hòa vốn {v_min(2, 2, 0.1, 0):.4f} phần thưởng khối")
    print("z    thiểu số q = 0.3   thuê rho = 1.5, phụ trội 10%, giảm giá 30%")
    for z in (1, 2, 4, 6, 9, 12, 16, 20, 25, 30):
        p = chinh_xac(0.3, z)
        print(f"{z:<5}{(1 - p) / p * z * 0.3 / 0.7:>14.4g}"
              f"{v_min(1.5, z, 0.1, 0.3):>16.2f}")
