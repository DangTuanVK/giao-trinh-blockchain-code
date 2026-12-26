"""Cam kết Pedersen và các chứng minh không tiết lộ tri thức trên secp256k1
(Chương 15). Mã minh họa, không chạy trong thời gian hằng."""
import secrets

from minichain.duong_cong import SECP256K1 as E
from minichain.duong_cong import bam_nhan, nang_x, nen


def diem_h():
    """Điểm H không ai biết log theo G: tăng x cho tới khi rơi lên đường cong."""
    x = int.from_bytes(bam_nhan("giaotrinh/H", nen(E.G)), "big") % E.p
    while True:
        P = nang_x(E, x, 0)
        if P:
            return P
        x += 1


H = diem_h()


def tru(P, Q):
    return E.cong(P, E.doi(Q))


def cam_ket(v: int, r: int):
    """C = vG + rH."""
    return E.cong(E.nhan(v % E.n), E.nhan(r % E.n, H))


def thach_thuc(nhan: str, *diem) -> int:
    """Biến đổi Fiat-Shamir: thách thức là mã băm của mọi giá trị công khai."""
    m = b"".join(nen(P) if P else bytes(33) for P in diem)
    return int.from_bytes(bam_nhan(nhan, m), "big") % E.n


# --- Schnorr: biết x với X = xB --------------------------------------------
def cm_log(x: int, B, X, *boi_canh) -> tuple:
    k = secrets.randbelow(E.n - 1) + 1
    R = E.nhan(k, B)
    c = thach_thuc("log", B, X, R, *boi_canh)
    return R, (k + c * x) % E.n


def kiem_log(B, X, cm: tuple, *boi_canh) -> bool:
    R, s = cm
    c = thach_thuc("log", B, X, R, *boi_canh)
    return E.nhan(s, B) == E.cong(R, E.nhan(c, X))


# --- Chứng minh HOẶC: C cam kết 0 hoặc 1 -----------------------------------
def cm_bit(b: int, r: int) -> tuple:
    """Nhánh đúng chứng minh thật, nhánh còn lại mô phỏng."""
    C = cam_ket(b, r)
    X = [C, tru(C, E.G)]                    # nhánh i: X[i] = rH khi b = i
    R, c, s = [None] * 2, [0] * 2, [0] * 2
    g = 1 - b
    c[g], s[g] = secrets.randbelow(E.n), secrets.randbelow(E.n)
    R[g] = tru(E.nhan(s[g], H), E.nhan(c[g], X[g]))
    k = secrets.randbelow(E.n - 1) + 1
    R[b] = E.nhan(k, H)
    c[b] = (thach_thuc("bit", C, *R) - c[g]) % E.n
    s[b] = (k + c[b] * r) % E.n
    return C, R, c, s


def kiem_bit(cm: tuple) -> bool:
    C, R, c, s = cm
    X = [C, tru(C, E.G)]
    if sum(c) % E.n != thach_thuc("bit", C, *R):
        return False
    return all(E.nhan(s[i], H) == E.cong(R[i], E.nhan(c[i], X[i]))
               for i in (0, 1))


# --- Chứng minh khoảng: 0 <= v < 2^m ----------------------------------------
def cm_khoang(v: int, r: int, m: int) -> list:
    """Tách v thành bit; tổng có trọng số của các cam kết bit bằng C."""
    if not 0 <= v < 1 << m:
        raise ValueError("ngoài khoảng")
    rs = [secrets.randbelow(E.n) for _ in range(m - 1)]
    tong = sum(x << (i + 1) for i, x in enumerate(rs))
    rs.insert(0, (r - tong) % E.n)
    return [cm_bit(v >> i & 1, rs[i]) for i in range(m)]


def kiem_khoang(C, cm: list, m: int) -> bool:
    T = None
    for i, b in enumerate(cm):
        T = E.cong(T, E.nhan(1 << i, b[0]))
    return len(cm) == m and T == C and all(kiem_bit(b) for b in cm)
