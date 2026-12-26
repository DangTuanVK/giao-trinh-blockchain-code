"""Khoản vay có thế chấp: hệ số sức khỏe, thanh lý, nợ xấu."""
from minichain.tai_chinh import KhoanVay, lai_suat

print("thế chấp 10 x, vay 28 y; ngưỡng 80%, thưởng 5%, trả tối đa 50%")
v, lai, da_tra = KhoanVay(10, 28), 0, 0
for gia in (4, 3.75, 3.5, 3.4, 3.2, 3.0):
    print(f"giá {gia:5}: sức khỏe {v.suc_khoe(gia):.3f}", end="")
    n = 0
    while v.suc_khoe(gia) < 1 and n < 5:
        tra, nhan = v.thanh_ly(gia)
        lai += nhan * gia - tra
        n += 1
    print(f" -> {n} lần thanh lý, còn {v.c:.3f} x, nợ {v.d:.3f}, "
          f"sức khỏe {v.suc_khoe(gia):.3f}" if n else "")
print(f"tổng thưởng cho người thanh lý: {lai:.3f} y")

print("\ngiá giảm đột ngột từ 4 xuống g, thanh lý tới khi an toàn")
print("     g  thế chấp/nợ trước  thế chấp còn  nợ còn  nợ xấu")
for gia in (3.4, 3.1, 2.95, 2.9, 2.7, 2.5):
    v = KhoanVay(10, 28)
    ti = v.c * gia / v.d
    for _ in range(60):
        if v.suc_khoe(gia) >= 1 or v.c < 1e-9 or v.d < 1e-9:
            break
        v.thanh_ly(gia)
    xau = max(0, v.d - v.c * gia)
    print(f"{gia:6} {ti:18.3f} {v.c:13.3f} {v.d:7.3f} {xau:7.3f}")

print("\nmức sử dụng   lãi vay   lãi gửi")
for u in (0.2, 0.5, 0.8, 0.9, 1.0):
    print(f"{u:11.0%} {lai_suat(u):9.2%} {lai_suat(u) * u:9.2%}")
