"""ElGamal xoắn: số dư mã hóa cộng được, giải mã bằng bước nhỏ - bước lớn."""
import random

from minichain.duong_cong import SECP256K1 as E
from minichain.zk import H, cam_ket, tru

ng = random.Random(15)


def khoa() -> tuple:
    s = ng.randrange(1, E.n)
    return s, E.nhan(pow(s, -1, E.n), H)            # P = s^{-1} H


def ma_hoa(P, v: int) -> tuple:
    """(C, D) với C = vG + rH là cam kết Pedersen và D = rP."""
    r = ng.randrange(1, E.n)
    return cam_ket(v, r), E.nhan(r, P)


def cong(a: tuple, b: tuple) -> tuple:
    return E.cong(a[0], b[0]), E.cong(a[1], b[1])


def log_nho(M, bit: int) -> int:
    """Tìm v < 2^bit với vG = M, cần khoảng 2^(bit/2) phép cộng điểm."""
    m = 1 << (bit + 1) // 2
    bang, T = {}, None
    for i in range(m):
        bang[T] = i
        T = E.cong(T, E.G)
    lui = E.doi(T)                                  # T = mG
    for j in range(m):
        if M in bang:
            return j * m + bang[M]
        M = E.cong(M, lui)
    raise ValueError("ngoài khoảng")


def giai_ma(s: int, ct: tuple, bit=16) -> int:
    return log_nho(tru(ct[0], E.nhan(s, ct[1])), bit)   # C - sD = vG


if __name__ == "__main__":
    s, P = khoa()
    so_du = ma_hoa(P, 1000)
    for v in (250, 40, 7):
        so_du = cong(so_du, ma_hoa(P, v))
    print("cộng bản mã của 1000, 250, 40, 7; giải mã:", giai_ma(s, so_du))
    kia, _ = khoa()
    try:
        print("khóa khác giải mã:", giai_ma(kia, so_du))
    except ValueError as loi:
        print("khóa khác giải mã:", loi)
    for bit in (16, 32, 48, 64):
        print(f"  số {bit} bit: bảng 2^{(bit + 1) // 2} điểm")
