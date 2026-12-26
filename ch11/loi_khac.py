"""Tràn số, tx.origin, từ chối nhận tiền, chữ ký phát lại."""
from minichain.abi import HopDong, ma_hoa
from minichain.bam import keccak256
from minichain.duong_cong import SECP256K1, ecdsa_ky, so_k
from minichain.may_ao import MayAo, dia_chi_evm

A, B, C = "a1" * 20, "b2" * 20, "c3" * 20


def may(**x):
    m = MayAo(**x)
    for t in (A, B, C):
        m.lay(t).so_du = 10_000
    return m


print("1. tràn số trong khối unchecked")
t = HopDong(may(), "TranSoLoi", A)
b = t.goi(A, "guiNhieu", [B, C], 2**255)
print("  gửi 2^255 cho hai người:", b.ok, "| A còn",
      t.xem("balanceOf", A), "| B có 2^255:",
      t.xem("balanceOf", B) == 2**255)

print("2. tx.origin")
m = may()
v = HopDong(m, "ViOriginLoi", A)
m.giao_dich(A, v.dia_chi, tien=500)
w = HopDong(m, "TrangLuaDao", C)
print("  C gọi:", w.goi(C, "nhanQua", v.dia_chi).ok,
      "| A gọi trang lừa đảo:", w.goi(A, "nhanQua", v.dia_chi).ok,
      "| ví còn", m.lay(v.dia_chi).so_du)

print("3. từ chối nhận tiền")
for ten in ("DauGiaLoi", "DauGia"):
    m = may()
    d = HopDong(m, ten, A)
    x = HopDong(m, "TuChoiNhan", C)
    x.goi(C, "dat", d.dia_chi, tien=10)
    b = d.goi(B, "datGia", tien=20)
    print(f"  {ten:9} B trả 20 sau khi C trả 10: {b.ok}",
          "" if b.ok else d.giai_loi(b.ra))

print("4. chữ ký phát lại")
khoa = 12345
V = dia_chi_evm(SECP256K1.nhan(khoa)).hex()


def ky(e: bytes) -> tuple:
    z = int.from_bytes(e, "big")
    r, s, v = ecdsa_ky(SECP256K1, khoa, z, so_k(SECP256K1.n, khoa, e))
    return 27 + v, r.to_bytes(32, "big"), s.to_bytes(32, "big")


m = may()
g = HopDong(m, "GiayPhepLoi", A)
g.goi(A, "nap", V, tien=100)
ck = ky(keccak256(ma_hoa(["address", "uint256"], [B, 30])))
print("  bản lỗi, nộp ba lần:",
      [g.goi(B, "chuyen", V, B, 30, *ck).ok for _ in range(3)],
      "| B có", g.xem("soDu", B))
KIEU = keccak256(b"Chuyen(address den,uint256 v,uint256 so,uint256 han)")


def thong_diep(g, den, v, so, han) -> bytes:
    """Mã băm theo EIP-712: 0x1901, miền, nội dung có cấu trúc."""
    than = keccak256(KIEU + ma_hoa(
        ["address", "uint256", "uint256", "uint256"], [den, v, so, han]))
    return keccak256(b"\x19\x01" + g.xem("mien") + than)


g = HopDong(m, "GiayPhep", A)
g.goi(A, "nap", V, tien=100)
han = m.gio + 600
ck = ky(thong_diep(g, B, 30, 0, han))
for ten, tri in (("đúng", (V, B, 30, han, *ck)),
                 ("nộp lại", (V, B, 30, han, *ck)),
                 ("sửa số tiền", (V, B, 31, han, *ck))):
    b = g.goi(B, "chuyen", *tri)
    print(f"  bản đúng, {ten}:", b.ok or g.giai_loi(b.ra), b.gas, "gas")
g2 = HopDong(m, "GiayPhep", A)
g2.goi(A, "nap", V, tien=100)
b = g2.goi(B, "chuyen", V, B, 30, han, *ck)
print("  bản đúng, hợp đồng khác:", b.ok or g2.giai_loi(b.ra))
m.gio = han + 1
ck = ky(thong_diep(g, B, 30, 1, han))
b = g.goi(B, "chuyen", V, B, 30, han, *ck)
print("  bản đúng, quá hạn:", b.ok or g.giai_loi(b.ra))
