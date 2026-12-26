"""Cắt khối theo số giao dịch B hoặc thời hạn T: cỡ khối và thời gian chờ."""
import math
import random


def cong_thuc(tai: float, B: int, T: float) -> tuple:
    """Giao dịch tới đều, cách nhau 1/tai giây; trả về (cỡ khối, chờ)."""
    m = min(B, math.floor(tai * T + 1e-9) + 1)
    tre = (m - 1) / (2 * tai)               # khối cắt khi đủ B giao dịch
    return m, tre if m == B else T - tre    # hoặc khi hết thời hạn


def mo_phong(tai: float, B: int, T: float, n: int = 200_000, hat=13) -> tuple:
    """Giao dịch tới theo quá trình Poisson."""
    ng, t, khoi, cho, so = random.Random(hat), 0.0, [], 0.0, 0
    for _ in range(n):
        t += ng.expovariate(tai)
        if khoi and t > khoi[0] + T:        # đồng hồ chạy từ giao dịch đầu
            cho += sum(khoi[0] + T - x for x in khoi)
            so, khoi = so + 1, []
        khoi.append(t)
        if len(khoi) == B:
            cho += sum(t - x for x in khoi)
            so, khoi = so + 1, []
    n -= len(khoi)
    return n / so, cho / n


if __name__ == "__main__":
    print("B = 10, T = 2 s")
    print("tải (gd/s)  cỡ khối: đều  Poisson   chờ (s): đều  Poisson  khối/s")
    for tai in (0.1, 0.5, 1, 2, 4, 5, 10, 20, 50, 100):
        m, c = cong_thuc(tai, 10, 2)
        mp, cp = mo_phong(tai, 10, 2)
        print(f"{tai:10} {m:13} {mp:8.2f} {c:14.3f} {cp:8.3f} {tai / mp:7.2f}")
    print("\ntải 100 gd/s, T = 2 s")
    print("B    chờ (s)  khối/s")
    for B in (10, 50, 100, 200, 500):
        mp, cp = mo_phong(100, B, 2)
        print(f"{B:3} {cp:9.3f} {100 / mp:7.2f}")
