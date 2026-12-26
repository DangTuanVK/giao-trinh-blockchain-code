"""Vay chớp nhoáng để đẩy giá tức thời, và ba nguồn giá."""
import sys
from statistics import median

sys.path.insert(0, "ch12")
from san import dung

from minichain.abi import HopDong

A, K = "a1" * 20, "e5" * 20
LON = 2**256 - 1


def tan_cong(nguon_loi: bool, von: int, tc=1000):
    m, X, Y, s = dung([A, K])                   # sàn: 10000 x, 40000 y
    ng = (HopDong(m, "GiaTucThoiLoi", A, s.dia_chi) if nguon_loi
          else HopDong(m, "GiaCapNhat", A))
    if not nguon_loi:
        ng.goi(A, "dat", 4 * 10**6)
    cv = HopDong(m, "ChoVay", A, X.dia_chi, Y.dia_chi, ng.dia_chi)
    vn = HopDong(m, "VayNhanh", A, Y.dia_chi)
    Y.goi(A, "transfer", cv.dia_chi, 100_000)
    Y.goi(A, "transfer", vn.dia_chi, 10**6)
    k = HopDong(m, "TanCongGia", K, X.dia_chi, Y.dia_chi, s.dia_chi,
                cv.dia_chi, vn.dia_chi)
    X.goi(K, "transfer", k.dia_chi, tc)
    y0 = Y.xem("balanceOf", K)
    b = k.goi(K, "batDau", von, tc)
    if not b.ok:
        return None, b.gas, vn.giai_loi(b.ra), 0
    no = cv.xem("no", k.dia_chi)
    return Y.xem("balanceOf", K) - y0 - 4 * tc, b.gas, no, \
        Y.xem("balanceOf", cv.dia_chi)


print("thế chấp 1000 x (giá trị 4000 y), kho cho vay có 100000 y")
print("nguồn giá    vốn vay   nợ tạo ra   lãi kẻ tấn công   kho còn")
for loi, von in ((True, 40_000), (True, 160_000), (True, 200_000),
                 (False, 160_000)):
    lai, gas, no, con = tan_cong(loi, von)
    ten = "tức thời" if loi else "cập nhật"
    if lai is None:
        print(f"{ten:10} {von:9}   thất bại: {no}")
    else:
        print(f"{ten:10} {von:9} {no:11} {lai:17} {con:9}   {gas} gas")

print("\ngiá bị đẩy m lần trong một khối 12 giây, cửa sổ trung bình W")
print("   m     W = 60 s   W = 600 s   W = 1800 s  (trung bình cộng)")
for x in (2, 10, 25, 100):
    print(f"{x:4}", *(f"{1 + (x - 1) * 12 / w:11.3f}"
                      for w in (60, 600, 1800)))
print("trung bình nhân, W = 1800 s:", *(
    f"m={x}: {x ** (12 / 1800):.3f}" for x in (2, 10, 25, 100)))

gia = [3.99, 4.00, 4.01, 4.00, 3.98, 4.02, 4.00]
sai = gia[:4] + [100.0, 100.0, 100.0]
print("\ntrung vị của 7 nguồn:", median(gia), "| 3 nguồn báo 100:",
      median(sai), "| trung bình cộng khi đó:",
      round(sum(sai) / 7, 2))
