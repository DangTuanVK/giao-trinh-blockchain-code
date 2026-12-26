"""Giao dịch che số tiền: bảo toàn trên cam kết và chứng minh khoảng."""
import secrets
from math import log2

from minichain.duong_cong import SECP256K1 as E
from minichain.zk import (H, cam_ket, cm_khoang, cm_log, kiem_khoang,
                          kiem_log, tru)

M = 16                              # số tiền trong [0, 2^16)


def tong(ds):
    T = None
    for C in ds:
        T = E.cong(T, C)
    return T


def tao(vao: list, ra: list, phi: int) -> dict:
    """vao, ra: danh sách (v, r). Phần dư của r được chứng minh là biết."""
    Cv, Cr = [cam_ket(*x) for x in vao], [cam_ket(*x) for x in ra]
    du = (sum(r for _, r in vao) - sum(r for _, r in ra)) % E.n
    X = tru(tru(tong(Cv), tong(Cr)), E.nhan(phi))   # phải bằng du * H
    khoang = [cm_khoang(v, r, M) if 0 <= v < 1 << M else None for v, r in ra]
    return {"vao": Cv, "ra": Cr, "phi": phi, "khoang": khoang,
            "du": cm_log(du, H, X)}


def kiem(gd: dict) -> str:
    X = tru(tru(tong(gd["vao"]), tong(gd["ra"])), E.nhan(gd["phi"]))
    if not kiem_log(H, X, gd["du"]):
        return "từ chối: tổng vào khác tổng ra"
    if len(gd["khoang"]) != len(gd["ra"]):
        return "từ chối: thiếu chứng minh khoảng"
    for C, k in zip(gd["ra"], gd["khoang"]):
        if k is None or not kiem_khoang(C, k, M):
            return "từ chối: thiếu chứng minh khoảng"
    return "chấp nhận"


def r():
    return secrets.randbelow(E.n)


an = (100, r())
print("100 = 30 + 69 + phí 1  :", kiem(tao([an], [(30, r()), (69, r())], 1)))
print("100 = 30 + 80 + phí 1  :", kiem(tao([an], [(30, r()), (80, r())], 1)))
xau = [(1100, r()), (-1001, r())]
gd = tao([an], xau, 1)
X = tru(tru(tong(gd["vao"]), tong(gd["ra"])), E.nhan(1))
print("100 = 1100 - 1001 + 1  : phép cộng khớp:", kiem_log(H, X, gd["du"]),
      "|", kiem(gd))
dai = cm_khoang(-1001 % E.n, xau[1][1], 256)
print("  kèm chứng minh 256 bit :", kiem(dict(gd, khoang=[gd["khoang"][0], dai])))
print("  bỏ hẳn chứng minh thứ 2:", kiem(dict(gd, khoang=gd["khoang"][:1])))
a, b = cam_ket(30, 5), cam_ket(30, 6)
print("hai cam kết của 30 khác nhau:", a != b)
print("cộng cam kết: C(30,5) + C(12,8) = C(42,13):",
      E.cong(a, cam_ket(12, 8)) == cam_ket(42, 13))
bit = 33 + 2 * 33 + 2 * 32 + 2 * 32     # C, R0, R1, c0, c1, s0, s1
print("kích thước chứng minh khoảng %d bit: %d byte; 64 bit: %d byte"
      % (M, M * bit, 64 * bit))
print("Bulletproofs 64 bit: %d byte" % (2 * int(log2(64)) * 33 + 4 * 33 + 5*32))
