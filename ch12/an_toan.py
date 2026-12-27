"""Kiểm số các điều kiện an toàn ở Chương 12 (và mục tài nguyên ở Chương 10)."""
from math import sqrt

beta = 0.05
print("biên giảm giá omega để không có nợ xấu")
for theta in (0.80, 0.65):
    for eps in (0.0, 0.05):
        w = 1 - theta * (1 + beta) * (1 + eps)
        print(f"  theta = {theta:.2f}, oracle cao hơn {eps:.0%}: {100 * w:.2f}%")

theta, W, tau = 0.80, 1800, 12
print("hệ số đẩy giá nhỏ nhất để vay có lãi khi dùng TWAP 1800 giây")
for j in (1, 2, 10, 50):
    m = 1 + (1 / theta - 1) * W / (j * tau)
    print(f"  giữ {j:>2} khối: m = {m:.2f}, vốn đưa vào = {sqrt(m) - 1:.2f} R_y")

print(f"ghép 5 thành phần, mỗi thành phần hỏng 2%: {100 * (1 - 0.98 ** 5):.1f}%")

print("số lần đọc trạng thái trong một giao dịch 2^24 gas, 0,1 ms mỗi lần")
for gia in (2100, 50):
    n = 2 ** 24 // gia
    print(f"  giá {gia}: {n} lần, {n * 1e-4:.1f} giây")
