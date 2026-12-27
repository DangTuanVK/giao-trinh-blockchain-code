"""Cận xác suất của các lập luận an toàn ở Chương 2."""
from math import log2

print("ràng buộc: xác suất tìm va chạm sau q phép băm, đầu ra 256 bit")
for lg in (64, 80, 100, 128):
    print(f"  q = 2^{lg:<3}  cận q^2/2^257 = 2^{2 * lg - 257}")
print("che giấu: xác suất đoán trúng chuỗi ngẫu nhiên s dài 256 bit")
for lg in (64, 80, 100):
    print(f"  q = 2^{lg:<3}  cận q/2^256 = 2^{lg - 256}")
print("nhiều đích: số phép băm để trúng một trong N mã băm")
for n, ten in ((160, "địa chỉ 20 byte"), (256, "mã băm 32 byte")):
    for lgN in (0, 30, 40):
        print(f"  {ten}, N = 2^{lgN:<2}: 2^{n - lgN}")
# cộng 2^16 lần cùng một véc-tơ theo mô-đun 2^16 cho véc-tơ 0
v = [0x1234, 0xbeef, 7]
print("LtHash: 2^16 bản sao của một mục cộng lại bằng",
      [(x * 2 ** 16) % 2 ** 16 for x in v])
assert log2(2 ** 16) == 16
