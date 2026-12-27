"""Kiểm số các lập luận an toàn ở Chương 9."""
from math import floor, sqrt

S = 44_370_000 * 10**9              # tổng cọc, gwei
beta = 64 * 10**9 // floor(sqrt(S))
r = beta * 32 * 54 / 64             # nguồn 14 + đích 26 + đỉnh 14
c = 32 * 10**9 / 4096
print(f"beta = {beta} gwei, thưởng một chứng thực r = {r:.0f} gwei")
print(f"phạt ban đầu c = {c:.0f} gwei, c/r = {c / r:.0f}")
print(f"xác suất phát hiện tối thiểu với w = 1/2: {100 * 0.5 * r / c:.3f}%")

print("Alpenglow: phần đối lập lớn nhất khi b được chốt nhanh, gian dối 19%")
for nguong in (75, 80):
    print(f"  ngưỡng {nguong}%: {100 - nguong + 19}% (mốc phiếu dự phòng 40%)")
print("Alpenglow: phần đối lập lớn nhất khi b được chốt chậm, gian dối 19%")
print(f"  {100 - (60 - 19)}% (ngưỡng công nhận 60%)")
