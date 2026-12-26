"""Phát lại một giao dịch: cùng chuỗi, chuỗi khác, và vai trò của số thứ tự."""
from minichain.giao_dich import GiaoDich, TrangThai
from minichain.khoa import Khoa

an, binh, chi = (Khoa.tu_ten(t) for t in ("An", "Bình", "Chi"))
TEN = {an.dia_chi: "An", binh.dia_chi: "Bình", chi.dia_chi: "Chi"}


def so_moi(chuoi):
    return TrangThai(chuoi, {an.dia_chi: 100, binh.dia_chi: 20})


def thu(tt, g, nhan):
    ly_do = tt.loi(g)
    if not ly_do:
        tt.ap_dung(g, chi.dia_chi)
    so = {TEN[d]: v for d, (v, _) in tt.tk.items()}
    print(f"{nhan}: {'từ chối, ' + ly_do if ly_do else 'nhận'}; {so}")


g = GiaoDich(1, an.cong_khai, 0, binh.dia_chi, 30, 1).ky(an)
print("dài", len(g.ra_byte()), "byte, mã", g.ma().hex()[:16])
assert GiaoDich.tu_byte(g.ra_byte()) == g

A = so_moi(1)
thu(A, g, "chuỗi 1, lần 1")
thu(A, g, "chuỗi 1, phát lại")
thu(so_moi(2), g, "chuỗi 2, phát lại")

# Kẻ tấn công sửa mã chuỗi: chữ ký không còn khớp phần thân
from dataclasses import replace
thu(so_moi(2), replace(g, chuoi=2), "chuỗi 2, sửa mã chuỗi")
thu(A, replace(g, so=1), "chuỗi 1, sửa số thứ tự")
