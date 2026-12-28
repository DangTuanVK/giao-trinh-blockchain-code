"""Hội tụ của luật điều chỉnh độ khó và thợ đào ra vào theo độ khó."""
import random
from math import sqrt

NGAY, NHIP = 86400, 600.0


class Moi2016:
    """Luật của Bitcoin: đo 2015 khoảng, chia cho 2016 nhịp, kẹp 4 lần."""

    def __init__(self, D):
        self.D, self.i = D, 0

    def them(self, t):
        if self.i == 0:
            self.dau = t
        self.i += 1
        if self.i == 2016:
            dt = min(max(t - self.dau, 504 * NHIP), 8064 * NHIP)
            self.D, self.i = self.D * 2016 * NHIP / dt, 0


class TheoLich:
    """ASERT: độ khó chỉ phụ thuộc giờ và chiều cao của khối mới nhất."""

    def __init__(self, D, nua=2 * NGAY):
        self.D, self.D0, self.nua, self.h = D, D, nua, 0

    def them(self, t):
        self.h += 1
        self.D = self.D0 * 2 ** ((self.h * NHIP - t) / self.nua)


def chay(luat, m: float, so: int, rng) -> tuple:
    """Sức băm ổn định 1 và nhóm cơ hội m chỉ đào khi độ khó < 1 + m/2."""
    t = gio = 0.0                           # gio: thời gian nhóm cơ hội đào
    on = co_hoi = 0.0                       # số khối mỗi bên nhận được
    for _ in range(so):
        vao = m > 0 and luat.D < (1 + m / 2) * NHIP
        suc = 1 + m if vao else 1.0
        dt = rng.expovariate(suc / luat.D) if rng else luat.D / suc
        t += dt
        on += 1 / suc
        if vao:
            gio, co_hoi = gio + dt, co_hoi + m / suc
        luat.them(t)
    return t / so, on / t, co_hoi / (m * gio) if gio else 0.0


if __name__ == "__main__":
    rng = random.Random(8)
    # Mỗi chu kỳ dài Gamma(2016) khoảng; độ khó kế tiếp theo 2015 khoảng
    D, ds, tong, SO = 5.0, [], 0.0, 40000
    for _ in range(SO):
        do = rng.gauss(2015, sqrt(2015)) * D
        D = 2016 / do * D
        tong += D                           # nhịp trung bình của chu kỳ sau
        ds.append(D)
    tb = sum(ds) / SO
    lech = sqrt(sum((x - tb) ** 2 for x in ds) / SO) / tb
    kq = sum((ds[i] - tb) * (ds[i + 1] - tb) for i in range(SO - 1))
    kq /= sum((x - tb) ** 2 for x in ds)
    print(f"sức băm cố định, độ khó đầu sai 5 lần, {SO} chu kỳ:")
    print(f"  ba độ khó đầu: 5.0000 {ds[0]:.4f} {ds[1]:.4f}")
    print(f"  độ khó trung bình {tb:.6f}, lý thuyết {2016 / 2014:.6f}")
    print(f"  nhịp trung bình {600 * tong / SO:.2f} s, lý thuyết "
          f"{600 * 2016 / 2014:.2f} s, độ lệch {lech:.4f},")
    print(f"  tương quan hai chu kỳ liền nhau {kq:+.3f}")
    print("nhóm cơ hội m   luật      nhịp (s)  thu nhập/giờ máy: "
          "ổn định  cơ hội  tỉ số")
    for m in (0.5, 1.0, 3.0):
        for ten, luat, r in (("mỗi 2016", Moi2016, None),
                             ("theo lịch", TheoLich, None),
                             ("lịch, ngẫu nhiên", TheoLich, rng)):
            nhip, on, ch = chay(luat(NHIP), m, 2016 * 100, r)
            print(f"{m:>8}   {ten:<17}{nhip:8.1f}{on * NHIP:25.3f}"
                  f"{ch * NHIP:9.3f}{ch / on:7.2f}")
