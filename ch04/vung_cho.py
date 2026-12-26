"""Vùng chờ của minichain: lỗ hổng số thứ tự, thay thế phí, chọn giao dịch."""
from minichain.giao_dich import GiaoDich, TrangThai, VungCho
from minichain.khoa import Khoa

an, binh, chi = (Khoa.tu_ten(t) for t in ("An", "Bình", "Chi"))
TEN = {k.dia_chi: t for k, t in ((an, "An"), (binh, "Bình"), (chi, "Chi"))}
tt = TrangThai(1, {an.dia_chi: 100, binh.dia_chi: 20})


def tao(k, so, den, tien, phi):
    return GiaoDich(1, k.cong_khai, so, den.dia_chi, tien, phi).ky(k)


def viet(g):
    return f"{TEN[g.gui]}#{g.so} phí {g.phi}"


vc = VungCho()
for g in (tao(an, 0, binh, 30, 1), tao(an, 1, chi, 10, 5),
          tao(an, 3, chi, 10, 9), tao(binh, 0, chi, 5, 3)):
    print(viet(g), "->", vc.them(g))
print("chọn:", [viet(g) for g in vc.chon(tt, 10)])

print("thay An#0 bằng phí 1:", vc.them(tao(an, 0, chi, 30, 1)))
print("thay An#0 bằng phí 4:", vc.them(tao(an, 0, chi, 30, 4)))
print("chọn:", [viet(g) for g in vc.chon(tt, 10)])
print("chọn tối đa 2:", [viet(g) for g in vc.chon(tt, 2)])
for g in vc.chon(tt, 10):
    assert tt.loi(g) == ""
    tt.ap_dung(g, chi.dia_chi)
print("số dư:", {TEN[d]: v for d, (v, _) in tt.tk.items()},
      "| tổng", sum(v for v, _ in tt.tk.values()))
