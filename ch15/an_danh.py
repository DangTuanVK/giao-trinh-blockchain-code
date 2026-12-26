"""Tập ẩn danh hiệu dụng của quỹ che giấu khi người rút không chờ lâu."""
import random
from math import e, exp, log


def hieu_dung(p: list) -> float:
    """Cỡ hiệu dụng e^H của một phân bố xác suất."""
    t = sum(p)
    return exp(-sum(x / t * log(x / t) for x in p if x / t > 0))


def mo_phong(nhip: float, cho: float, menh_gia: int, n=1500, hat=15) -> tuple:
    """`nhip` khoản nạp mỗi ngày, thời gian chờ mũ trung bình `cho` ngày,
    số tiền chọn trong `menh_gia` mức. Trả về (cỡ quỹ, cỡ hiệu dụng)."""
    ng, t, nap = random.Random(hat), 0.0, []
    for _ in range(n):
        t += ng.expovariate(nhip)
        nap.append((t, ng.randrange(menh_gia)))
    quy = hd = lan = 0
    for i in range(n // 2, n):
        rut = nap[i][0] + ng.expovariate(1 / cho)
        if rut > t:
            continue
        truoc = [a for a, m in nap if a <= rut and m == nap[i][1]]
        quy += len(truoc)
        hd += hieu_dung([exp(-(rut - a) / cho) for a in truoc])
        lan += 1
    return quy / lan, hd / lan


if __name__ == "__main__":
    print("20 khoản nạp mỗi ngày")
    print("mệnh giá  chờ (ngày)   trong quỹ  hiệu dụng   e*nhịp*chờ")
    for m, cho in ((1, 10), (1, 1), (1, 1 / 24), (10, 1), (100, 1)):
        q, h = mo_phong(20, cho, m)
        print(f"{m:8} {cho:11.3f} {q:11.0f} {h:10.1f} {e * 20 / m * cho:12.1f}")
