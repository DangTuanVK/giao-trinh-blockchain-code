"""Lãi theo tổng cổ phần, rò rỉ khi mất tính cuối cùng, phạt tương quan."""
from math import exp, isqrt

NAM = 365.25 * 225                          # epoch mỗi năm

print("tổng cọc (triệu ETH)  thưởng cơ sở (gwei)  phát hành/năm  lãi/năm")
for T in (1, 10, 20, 30, 40, 44.37, 60):
    b = 64 * 10 ** 9 // isqrt(int(T * 1e15))    # gwei cho mỗi ETH mỗi epoch
    lai = b * NAM / 1e9
    print(f"{T:>10} {b:>22} {lai * T * 1e6:>18,.0f} {lai:>9.2%}")


def ro_ri(vang: float, ngay: int = 60) -> tuple:
    """Số ngày để phần hoạt động đạt 2/3, và số dư còn lại của người vắng."""
    x = 1.0
    for t in range(1, ngay * 225):
        x -= x * 4 * t / (4 * 2 ** 24)
        if (1 - vang) / (1 - vang + vang * x) >= 2 / 3:
            return t / 225, x
    return None, x


print("rò rỉ: phần vắng mặt, ngày đạt lại 2/3, số dư còn")
for v in (0.34, 0.4, 0.5, 0.6):
    ng, x = ro_ri(v)
    print(f"  {v:.0%}: {ng:5.1f} ngày, còn {x:.1%}")
print("số dư người vắng sau 1, 7, 21 ngày:",
      [f"{exp(-(225 * d) ** 2 / 2 ** 25):.4f}" for d in (1, 7, 21)])

print("phạt tương quan: phần cổ phần cùng vi phạm, phần cọc bị mất")
for p in (0.0001, 0.01, 0.1, 0.2, 1 / 3):
    print(f"  {p:>7.2%}: {min(1, 1 / 4096 + min(3 * p, 1)):.2%}")
