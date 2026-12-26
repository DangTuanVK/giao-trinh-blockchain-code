"""Hợp đồng ủy nhiệm: nâng cấp, trùng ô và khởi tạo."""
from minichain.abi import HopDong
from minichain.bam import keccak256
from minichain.may_ao import MayAo

A, B, C = "a1" * 20, "b2" * 20, "c3" * 20
O_LOGIC = int.from_bytes(keccak256(b"eip1967.proxy.implementation"),
                         "big") - 1
m = MayAo()
v1, v2, v2loi = (HopDong(m, x, A) for x in ("DemV1", "DemV2", "DemV2Loi"))

print("ô ERC-1967:", f"{O_LOGIC:064x}")
u = HopDong(m, "UyNhiem", A, v1.dia_chi)
q = HopDong(m, "DemV1", A, dia_chi=u.dia_chi)     # gọi qua ủy nhiệm
q.goi(B, "khoiTao")
q.goi(B, "tang")
b = q.goi(B, "tang")
print("qua ủy nhiệm: dem =", q.xem("dem"), "| logic V1: dem =",
      v1.xem("dem"), "| gas", b.gas)
print("B tự nâng cấp:", u.goi(B, "nangCap", v2.dia_chi).ok)
u.goi(A, "nangCap", v2.dia_chi)
q = HopDong(m, "DemV2", A, dia_chi=u.dia_chi)
q.goi(B, "datBuoc", 5)
q.goi(B, "tang")
print("sau V2: dem =", q.xem("dem"), "| buoc =", q.xem("buoc"))
u.goi(A, "nangCap", v2loi.dia_chi)
q = HopDong(m, "DemV2Loi", A, dia_chi=u.dia_chi)
print("sau V2 đổi thứ tự biến: chu =", q.xem("chu")[-6:],
      "| dem =", q.xem("dem"))

print("\nủy nhiệm đặt địa chỉ logic ở ô 0")
u = HopDong(m, "UyNhiemLoi", A, v1.dia_chi)
q = HopDong(m, "DemV1", A, dia_chi=u.dia_chi)
truoc = u.xem("logic")
b = q.goi(B, "tang")
print("tang():", b.ok, "| logic", truoc[-6:], "->", u.xem("logic")[-6:])
b = q.goi(B, "tang")
print("gọi lại:", b.ok, "| dữ liệu trả về", len(b.ra), "byte")

print("\nkhởi tạo thiếu bảo vệ")
u = HopDong(m, "UyNhiem", A, v1.dia_chi)
q = HopDong(m, "DemV1", A, dia_chi=u.dia_chi)
q.goi(C, "khoiTao")                 # C gửi trước người triển khai
b = q.goi(A, "khoiTao")
print("A khởi tạo:", b.ok, q.giai_loi(b.ra), "| chu =", q.xem("chu")[:4])
