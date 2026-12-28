"""Số liệu của ba trang thí nghiệm: tấn công 51%, máy ảo, tái nhập (Phụ lục D)."""
from ch08.duoi_kip import chinh_xac, nakamoto
from minichain.abi import HopDong
from minichain.may_ao import MayAo, hop_ngu

A, C, D, H = "a1" * 20, "c3" * 20, "d4" * 20, "b2" * 20
MA = {
    "dem": "PUSH 0 SLOAD PUSH 1 ADD PUSH 0 SSTORE STOP",
    "nhan": """PUSH 6 PUSH 0 MSTORE PUSH 7 PUSH 32 MSTORE PUSH 0 MLOAD
               PUSH 32 MLOAD MUL PUSH 0 MSTORE PUSH 32 PUSH 0 RETURN""",
    "ghi": "PUSH 7 PUSH 5 SSTORE STOP",
    "hoan tac": "PUSH 7 PUSH 5 SSTORE PUSH 0 PUSH 0 REVERT",
    "dung may": "PUSH 7 PUSH 5 SSTORE INVALID"}


def dung(ten: str):
    """Quỹ giữ 1000 của A; mỗi tài khoản còn 10000."""
    m = MayAo()
    for x in (A, C, D):
        m.lay(x).so_du = 10_000
    q = HopDong(m, ten, A)
    q.goi(A, "gui", tien=1000)
    return m, q


if __name__ == "__main__":
    print("xác suất đuổi kịp: q, z, công thức chính xác, Nakamoto")
    for q, z in ((0.1, 1), (0.1, 6), (0.3, 6), (0.3, 12), (0.4, 24)):
        print(f"  {q} {z:2} {chinh_xac(q, z):.6f} {nakamoto(q, z):.6f}")
    print("chương trình nhỏ, giới hạn 100000 gas: thành công, gas, lưu trữ")
    for ten, ma in MA.items():
        m = MayAo()
        m.lay(H).ma = hop_ngu(ma)
        for _ in range(2 if ten == "dem" else 1):
            b = m.giao_dich(A, H, gas=100_000)
            print(f"  {ten:8} {b.ok!s:5} {b.gas:6} {m.lay(H).kho}")
    print("tái nhập, gửi 100: số lần gọi lại, thành công, quỹ còn, "
          "bên tấn công có, gas")
    for ten in ("QuyLoi", "QuyDung", "QuyKhoaLoi"):
        for lan in (0, 1, 9, 10, 11):
            m, q = dung(ten)
            k = HopDong(m, "TanCong", C, q.dia_chi)
            b = k.goi(C, "batDau", lan, tien=100)
            print(f"  {ten:10} {lan:2} {b.ok!s:5} {m.lay(q.dia_chi).so_du:4}"
                  f" {m.lay(k.dia_chi).so_du:4} {b.gas}")
    print("tái nhập chéo hàm: quỹ còn sau khi đồng phạm rút, "
          "đồng phạm nhận, gas hai giao dịch")
    for ten in ("QuyKhoaLoi",):
        m, q = dung(ten)
        k = HopDong(m, "TanCongCheo", C, q.dia_chi, D)
        b, r = k.goi(C, "batDau", tien=100), q.goi(D, "rut")
        print(f"  {ten:10} {b.ok and r.ok!s:5} {m.lay(q.dia_chi).so_du:4} "
              f"{m.lay(D).so_du - 10_000:4} {b.gas} {r.gas}")
