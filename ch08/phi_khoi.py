"""Khi phí thay trợ cấp: khoảng nghỉ đào và lợi ích giành lại một khối."""
import random
from math import exp


def khoang_nghi(s: float, e: float) -> float:
    """Phần thời gian máy tắt; s là tỉ lệ trợ cấp, e là tiền điện, cả hai
    tính theo thu nhập trung bình của một khối."""
    return max(0.0, (e - s) / (e + 1 - s))


def nguong(q: float, g: float) -> float:
    """Khối có thưởng gấp hơn chừng này lần trung bình thì đáng giành lại."""
    return 1 / (q + (1 - q) * g)


def tan_suat(q: float, g: float, s: float) -> float:
    """Phần khối vượt ngưỡng khi phí tích lũy đều theo thời gian."""
    return exp(-(nguong(q, g) - s) / (1 - s)) if s < 1 else 0.0


def mo_phong(q, g, F, so, rng) -> tuple:
    """Lợi nhuận mỗi bước (một khối của toàn mạng): giành lại và đào tiếp."""
    lai = buoc = 0.0
    for _ in range(so):
        buoc += 1
        if rng.random() >= q:               # mạng tìm trước: bỏ cuộc
            continue
        buoc += 1                           # hai khối cùng chiều cao
        if rng.random() < q:
            lai += F + 1
        elif rng.random() < g:
            lai += F
    return lai / buoc, q


if __name__ == "__main__":
    rng = random.Random(8)
    print("q    gamma  ngưỡng | F=0.9 ngưỡng  F=ngưỡng  F=1.1 ngưỡng "
          "(lợi mỗi bước, chia cho q)")
    for q, g in ((0.1, 0), (0.3, 0), (0.3, 0.5), (0.1, 1)):
        n = nguong(q, g)
        r = [mo_phong(q, g, k * n, 2_000_000, rng)[0] / q
             for k in (0.9, 1.0, 1.1)]
        print(f"{q:<5}{g:<6}{n:>7.3f} |{r[0]:>10.3f}{r[1]:>12.3f}{r[2]:>12.3f}")
    print("tỉ lệ trợ cấp  nghỉ đào (điện 80%)  khối đáng giành: "
          "q=0.3 g=0   q=0.3 g=0.5   q=0.1 g=0.5")
    for s in (1.0, 0.9, 0.5, 0.2, 0.0):
        print(f"{s:>8}{khoang_nghi(s, 0.8):>20.1%}"
              f"{tan_suat(0.3, 0, s):>28.2%}{tan_suat(0.3, 0.5, s):>13.2%}"
              f"{tan_suat(0.1, 0.5, s):>14.2%}")
    phi, tong = 39.22912997, 6339.22912997  # khối 980001 tới 982016
    print(f"2016 khối gần nhất: phí {phi / 2016:.4f} BTC mỗi khối, "
          f"{phi / tong:.2%} thu nhập, {phi / 2016 * 1e8 / 1e6:.2f} sat/vB")
