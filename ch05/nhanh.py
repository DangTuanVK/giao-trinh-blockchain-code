"""Hai nút tạo khối cùng lúc: nhánh, tổ chức lại chuỗi, khối gian lận."""
from dataclasses import replace

from minichain.giao_dich import GiaoDich
from minichain.khoa import Khoa
from minichain.khoi import Chuoi, Khoi

an, binh, chi = (Khoa.tu_ten(t) for t in ("An", "Bình", "Chi"))
TEN = {k.dia_chi: t for k, t in ((an, "An"), (binh, "Bình"), (chi, "Chi"))}
SO = {an.dia_chi: 100, binh.dia_chi: 20}
m1, m2 = Khoa.tu_ten("nút 1").dia_chi, Khoa.tu_ten("nút 2").dia_chi


def gd(k, so, den, tien, phi=1):
    return GiaoDich(1, k.cong_khai, so, den.dia_chi, tien, phi).ky(k)


def xem(c):
    so = {TEN[d]: v for d, (v, _) in c.tt.tk.items() if d in TEN}
    return f"cao {c.cao()}, đỉnh {c.dinh.hex()[:8]}, {so}"


x, y = Chuoi(1, SO), Chuoi(1, SO)           # hai nút, cùng khối gốc
print("khối gốc", x.goc.hex()[:8], "| tiêu đề",
      len(x.khoi[x.goc].tieu_de.ra_byte()), "byte")
k1 = x.tao([gd(an, 0, binh, 30)], 10, m1)
for c in (x, y):
    c.nhan(k1)
print("sau khối 1:", xem(x))

a2 = x.tao([gd(an, 1, binh, 50)], 20, m1)   # hai khối cùng chiều cao 2
b2 = y.tao([gd(an, 1, chi, 60)], 21, m2)
print("nút 1 tạo A2:", x.nhan(a2), "| nút 2 tạo B2:", y.nhan(b2))
print("nút 1 nhận B2:", x.nhan(b2), "| nút 2 nhận A2:", y.nhan(a2))
print("  nút 1:", xem(x)); print("  nút 2:", xem(y))
b3 = y.tao([gd(binh, 0, chi, 5)], 31, m2)
print("nút 2 nhận B3:", y.nhan(b3), "| nút 1 nhận B3:", x.nhan(b3))
print("  nút 1:", xem(x))
assert x.dinh == y.dinh and x.tt.tk == y.tt.tk

print("khối gian lận:")
g = gd(chi, 0, an, 1)
k4 = x.tao([g], 40, m1)
print("  bớt giao dịch :", x.nhan(Khoi(k4.tieu_de, ())))
print("  sửa trạng thái:",
      x.nhan(Khoi(replace(k4.tieu_de, goc_tt=bytes(32)), k4.giao_dich)))
xau = gd(chi, 0, an, 1000)
from minichain.khoi import goc_giao_dich
print("  chi quá số dư :", x.nhan(Khoi(
    replace(k4.tieu_de, goc_gd=goc_giao_dich([xau])), (xau,))))
print("  khối đúng     :", x.nhan(k4), "|", xem(x))
