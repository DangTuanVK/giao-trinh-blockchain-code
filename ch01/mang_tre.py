"""Hai lệnh xung đột trong mạng có trễ: các nút có cùng nhận một lệnh không?"""
import math
import random

NUT, TRE, LAN = 10, 100.0, 20000        # số nút, độ trễ trung bình (ms), số lần thử


def mot_lan(rng: random.Random, cach: float) -> int:
    """T1 gửi lúc 0, T3 gửi lúc cach; trả về số nút nhận T3 trước T1."""
    dem = 0
    for _ in range(NUT):
        den_1 = rng.expovariate(1 / TRE)
        den_3 = cach + rng.expovariate(1 / TRE)
        dem += den_3 < den_1
    return dem


rng = random.Random(2026)
print("cách (ms)  nút nhận T3 trước  bất đồng (đo)  bất đồng (lý thuyết)")
for cach in (0, 50, 100, 200, 400, 800):
    kq = [mot_lan(rng, cach) for _ in range(LAN)]
    p = 0.5 * math.exp(-cach / TRE)
    lt = 1 - (1 - p) ** NUT - p ** NUT
    lech = sum(0 < k < NUT for k in kq) / LAN
    print(f"{cach:9d} {sum(kq) / LAN / NUT:17.4f} {lech:14.4f} {lt:18.4f}")
