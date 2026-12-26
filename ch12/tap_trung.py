"""Thanh khoản tập trung: vốn cần, hiệu quả vốn và đổi qua mép."""
from math import sqrt

from minichain.tai_chinh import NhomTapTrung

n = NhomTapTrung(4.0)
print("vị thế        L      nộp x      nộp y  vốn theo y")
for L, a, b in ((2000, 2.25, 6.25), (5000, 3.61, 4.41)):
    x, y = n.them(L, a, b)
    print(f"[{a}, {b}] {L:5} {x:10.2f} {y:10.2f} {4*x + y:10.2f}")
x, day_y, doan = n.mua_x(1200)
print("\nđưa vào 1200 y, phí 0,3%:")
for L, g0, g1, dy in doan:
    print(f"  L = {L}: giá {g0:.4f} -> {g1:.4f}, dùng {dy:.2f} y")
print(f"  nhận {x:.3f} x, giá trung bình {1200 / x:.4f}")

k = NhomTapTrung(4.0)
k.them(2000, 1e-9, 1e9)
x2, _, d = k.mua_x(1200)
print(f"cùng lệnh, chỉ có L = 2000 trên mọi giá: nhận {x2:.3f} x, "
      f"giá cuối {d[-1][2]:.4f}")

print("\nkhoảng quanh giá hiện tại   hiệu quả vốn")
for p in (0.5, 0.2, 0.1, 0.05, 0.01):
    print(f"[P/{1+p:.2f}, P*{1+p:.2f}] {1 / (1 - 1 / sqrt(1 + p)):16.1f} lần")
