"""Tái nhập: quỹ lỗi, quỹ sửa thứ tự, và khóa đặt thiếu chỗ."""
from minichain.abi import HopDong
from minichain.may_ao import MayAo

A, C, D = "a1" * 20, "c3" * 20, "d4" * 20


def dung(ten: str):
    """Quỹ có 1000 của người khác; mỗi tài khoản còn 10000."""
    m = MayAo()
    for x in (A, C, D):
        m.lay(x).so_du = 10_000
    q = HopDong(m, ten, A)
    q.goi(A, "gui", tien=1000)
    return m, q


for ten in ("QuyLoi", "QuyDung", "QuyKhoaLoi"):
    m, q = dung(ten)
    k = HopDong(m, "TanCong", C, q.dia_chi)
    b = k.goi(C, "batDau", 10, tien=100)
    print(f"{ten:11} gọi lại 10 lần: thành công={b.ok}, quỹ còn "
          f"{m.lay(q.dia_chi).so_du}, bên tấn công có "
          f"{m.lay(k.dia_chi).so_du}")

m, q = dung("QuyKhoaLoi")
k = HopDong(m, "TanCongCheo", C, q.dia_chi, D)
b = k.goi(C, "batDau", tien=100)
r = q.goi(D, "rut")
print(f"QuyKhoaLoi  qua hàm chuyen: thành công={b.ok and r.ok}, quỹ còn "
      f"{m.lay(q.dia_chi).so_du}, đồng phạm nhận "
      f"{m.lay(D).so_du - 10_000}")

print("\nvết gọi của lần tấn công QuyLoi, gọi lại 2 lần")
m, q = dung("QuyLoi")
k = HopDong(m, "TanCong", C, q.dia_chi)
ten = {q.dia_chi: "quỹ", k.dia_chi: "bên tấn công"}


def vet(kh, pc, lenh):
    if lenh == "CALL" and kh.ngan_xep[-3]:
        print("  " * kh.sau + f"{ten[kh.dia_chi]} gửi "
              f"{kh.ngan_xep[-3]}")
    if lenh == "SSTORE" and kh.dia_chi == q.dia_chi:
        print("  " * kh.sau + f"quỹ ghi soDu = {kh.ngan_xep[-2]}")


m.theo_vet = vet
k.goi(C, "batDau", 2, tien=100)
