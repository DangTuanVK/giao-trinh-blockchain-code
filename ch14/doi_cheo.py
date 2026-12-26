"""Đổi chéo nguyên tử giữa hai chuỗi bằng HTLC, và giá trị quyền chọn."""
import random
from math import erf, exp, log, sqrt

from minichain.bam import sha256


class Chuoi:
    """Một chuỗi có số dư và các HTLC; giờ là số nguyên dùng chung."""
    def __init__(self, so_du: dict):
        self.so_du, self.khoa, self.lo = dict(so_du), {}, set()

    def lap(self, ma, tra, nhan, so, bam, han):
        assert self.so_du.get(tra, 0) >= so
        self.so_du[tra] -= so
        self.khoa[ma] = (tra, nhan, so, bam, han)

    def rut(self, ma, R: bytes, gio: int) -> bool:
        if ma not in self.khoa:
            return False
        tra, nhan, so, bam, han = self.khoa[ma]
        if gio >= han or sha256(R) != bam:
            return False
        del self.khoa[ma]
        self.lo.add(R)                      # R lộ công khai trên chuỗi này
        self.so_du[nhan] = self.so_du.get(nhan, 0) + so
        return True

    def hoan(self, ma, gio: int) -> bool:
        if ma not in self.khoa or gio < self.khoa[ma][4]:
            return False
        tra, _, so, _, _ = self.khoa.pop(ma)
        self.so_du[tra] += so
        return True


def chay(han_a: int, han_b: int, an_rut, binh_rut, binh_lap=True) -> str:
    """An có 1 BTC ở chuỗi A, Bình có 30 ETH ở chuỗi B; An giữ bí mật R."""
    A, B = Chuoi({"An": 1}), Chuoi({"Bình": 30})
    R = sha256(b"bi mat cua An")
    A.lap("a", "An", "Bình", 1, sha256(R), han_a)
    if binh_lap:
        B.lap("b", "Bình", "An", 30, sha256(R), han_b)
    for gio in range(200):
        if binh_lap and gio == an_rut:
            B.rut("b", R, gio)
        if B.lo and gio == binh_rut:
            A.rut("a", next(iter(B.lo)), gio)
        A.hoan("a", gio)
        B.hoan("b", gio)
    return f"A {A.so_du}  B {B.so_du}"


def quyen_chon(sig: float, gio: float) -> float:
    """Giá quyền mua giá hiện tại, vốn 1, lãi suất 0 (Black-Scholes)."""
    d = sig * sqrt(gio / 8760) / 2
    return erf(d / sqrt(2))


def quyen_chon_mp(sig: float, gio: float, lan=400_000) -> float:
    ng, s = random.Random(14), sig * sqrt(gio / 8760)
    return sum(max(0.0, exp(ng.gauss(-s * s / 2, s)) - 1)
               for _ in range(lan)) / lan


if __name__ == "__main__":
    print("đủ hai bước          :", chay(48, 24, 10, 12))
    print("An không rút         :", chay(48, 24, None, None))
    print("Bình không khóa      :", chay(48, 24, None, None, binh_lap=False))
    print("An rút sát hạn, 48/24:", chay(48, 24, 23, 30))
    print("An rút sát hạn, 24/24:", chay(24, 24, 23, 30))
    print("\nquyền chọn của An, độ biến động 60% mỗi năm")
    for gio in (1, 24, 48):
        print(f"  {gio:2} giờ: {quyen_chon(.6, gio):.3%}"
              f"  mô phỏng {quyen_chon_mp(.6, gio):.3%}")
