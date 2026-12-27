"""Ngưỡng sức băm khi có độ trễ và giá trị giao dịch an toàn (Chương 8)."""
import random
from math import comb


def nguong(ty_le):
    """q lớn nhất thỏa q(1 + (1-q) D/tau) < 1 - q, tìm bằng chia đôi."""
    thap, cao = 0.0, 0.5
    for _ in range(60):
        q = (thap + cao) / 2
        if q * (1 + (1 - q) * ty_le) < 1 - q:
            thap = q
        else:
            cao = q
    return thap


def tang_truong(q, ty_le, so_khoi, rng):
    """Tốc độ tăng chiều cao của phần trung thực; tau = 1, D = ty_le."""
    t = cao = 0.0
    biet_tu = 0.0                   # từ lúc này mọi nút biết chiều cao hiện tại
    for _ in range(so_khoi):
        t += rng.expovariate(1 - q)
        if t >= biet_tu:            # khối nối vào đỉnh mới nhất
            cao += 1
            biet_tu = t + ty_le
    return cao / t


def dao_nguoc(q, z):
    p = 1 - q
    return 1 - sum(comb(z + k - 1, k) * (p**z * q**k - q**z * p**k)
                   for k in range(z + 1))


if __name__ == "__main__":
    print("ngưỡng sức băm theo D/tau")
    for d in (2 / 600, 12 / 600, 2 / 12, 2 / 4, 2 / 1):
        print(f"  D/tau = {d:.4f}: q < {100 * nguong(d):.2f}%")
    rng = random.Random(8)
    print("tăng trưởng của phần trung thực, q = 0,3 (mô phỏng 200 000 khối và cận dưới)")
    for d in (0.02, 0.5, 2.0):
        print(f"  D/tau = {d}: {tang_truong(0.3, d, 200000, rng):.4f}"
              f"  {0.7 / (1 + 0.7 * d):.4f}")
    R = 3.13                        # BTC mỗi khối, làm tròn từ khối 981 649
    print("giá trị an toàn V_max (BTC)")
    for q in (0.1, 0.2, 0.3):
        for z in (1, 6, 12):
            P = dao_nguoc(q, z)
            print(f"  q = {q}, z = {z:>2}: P = {P:.6f}, "
                  f"V_max = {(1 - P) / P * z * q / (1 - q) * R:.1f}")
