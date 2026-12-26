"""Sửa một trang cũ: ai phát hiện được, và khi nào không phát hiện được."""
import copy
from minichain.so_cai import NhatKy, ma_bam

nk = NhatKy()
nk.ghi([{"gui": "An", "nhan": "Bình", "tien": 70}])
nk.ghi([{"gui": "Bình", "nhan": "Chi", "tien": 50}])
nk.ghi([{"gui": "Chi", "nhan": "An", "tien": 10}])
nk.ghi([{"gui": "An", "nhan": "Chi", "tien": 5}])
goc = ma_bam(nk.trang[-1])
for t in nk.trang:
    print(f"trang {t['so']}: trước = {t['truoc'][:12]}  mã băm = {ma_bam(t)[:12]}")
print("kiểm nhật ký gốc:", nk.kiem())

gia = copy.deepcopy(nk)
gia.trang[1]["lenh"][0]["tien"] = 5
print("\nsửa trang 1: mã băm mới =", ma_bam(gia.trang[1])[:12])
print("trang có liên kết sai:", gia.kiem())

for i in range(2, len(gia.trang)):              # tính lại mọi liên kết phía sau
    gia.trang[i]["truoc"] = ma_bam(gia.trang[i-1])
print("\nsau khi tính lại các liên kết, kiểm nội bộ:", gia.kiem())
print("mã băm trang cuối, bản gốc:", goc[:12])
print("mã băm trang cuối, bản giả:", ma_bam(gia.trang[-1])[:12])
