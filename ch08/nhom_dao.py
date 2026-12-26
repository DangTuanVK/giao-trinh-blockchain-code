"""Thu nhập đào một mình và đào theo nhóm; ước lượng sức băm từ share."""
import random
from math import exp, sqrt

NAM = 365.25 * 86400
ETA = 853e18                                # sức băm mạng, băm/giây
may = 200e12                                # một máy đào, băm/giây
phan = may / ETA
print(f"một máy {may:.0e} băm/s: phần {phan:.3g}, "
      f"một khối sau {600 / phan / NAM:.1f} năm, "
      f"không có khối nào trong 5 năm: {exp(-5 * NAM * phan / 600):.4f}")
for ten, p in (("một máy", phan), ("trại 1000 máy", 1000 * phan),
               ("nhóm 10%", 0.1)):
    k = p * NAM / 600                       # số khối trung bình mỗi năm
    print(f"  {ten:<14} {k:>10.4f} khối/năm, độ lệch chuẩn tương đối "
          f"{1 / sqrt(k):.4f}")

rng = random.Random(8)                      # share dễ hơn khối 1000 lần
suc = {"P": 50, "Q": 30, "R": 20}           # phần sức băm trong nhóm
dem, khoi = dict.fromkeys(suc, 0), 0
for _ in range(20000):                      # 20000 share đầu tiên
    dem[rng.choices("PQR", weights=suc.values())[0]] += 1
    khoi += rng.random() < 1 / 1000
print(f"20000 share: {dem}, trong đó {khoi} share là khối hợp lệ")
tra = {t: round(khoi * 3.125 * v / 20000, 3) for t, v in dem.items()}
print("chia thưởng theo share (BTC):", tra)
