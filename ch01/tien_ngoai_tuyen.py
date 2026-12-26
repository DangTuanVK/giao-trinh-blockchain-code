"""Tiền điện tử ngoại tuyến theo ý tưởng Chaum, Fiat, Naor: tiêu một lần thì
ẩn danh, tiêu hai lần thì lộ danh tính. Lược bỏ chữ ký mù của ngân hàng."""
import random

from minichain.bam import sha256

BIT = 16


def dong_tien(danh_tinh: int, k: int, ng) -> tuple:
    """k cặp (a, a xor I); mặt đồng tiền chỉ ghi mã băm của từng nửa."""
    cap = []
    for _ in range(k):
        a = ng.getrandbits(BIT)
        cap.append((a, a ^ danh_tinh))
    muoi = [(ng.randbytes(16), ng.randbytes(16)) for _ in cap]
    mat = [tuple(sha256(m + n.to_bytes(2, "big")) for m, n in zip(ms, c))
           for ms, c in zip(muoi, cap)]
    return cap, muoi, mat


def tieu(dong: tuple, thach_thuc: list) -> list:
    """Với mỗi cặp, mở nửa trái (bit 0) hoặc nửa phải (bit 1)."""
    cap, muoi, _ = dong
    return [(b, cap[i][b], muoi[i][b]) for i, b in enumerate(thach_thuc)]


def cua_hang_kiem(mat: list, mo: list) -> bool:
    return all(sha256(m + n.to_bytes(2, "big")) == mat[i][b]
               for i, (b, n, m) in enumerate(mo))


def ngan_hang_tim(mo1: list, mo2: list):
    """Hai lần tiêu cùng đồng tiền: tìm cặp đã bị mở cả hai nửa."""
    for (b1, n1, _), (b2, n2, _) in zip(mo1, mo2):
        if b1 != b2:
            return n1 ^ n2
    return None


if __name__ == "__main__":
    ng, I = random.Random(1988), 0b1011
    d = dong_tien(I, 8, ng)
    z1, z2 = ([ng.getrandbits(1) for _ in range(8)] for _ in range(2))
    m1, m2 = tieu(d, z1), tieu(d, z2)
    print("cửa hàng 1 hỏi", z1, "| hợp lệ:", cua_hang_kiem(d[2], m1))
    print("cửa hàng 2 hỏi", z2, "| hợp lệ:", cua_hang_kiem(d[2], m2))
    print("ngân hàng ghép hai lần: danh tính", ngan_hang_tim(m1, m2), "= I:",
          ngan_hang_tim(m1, m2) == I)
    print("\nsố cặp k   tỉ lệ không tìm ra (20000 lần)   2^-k")
    for k in (1, 2, 4, 8):
        lot = 0
        for _ in range(20000):
            lot += ng.getrandbits(k) == ng.getrandbits(k)
        print(f"{k:5} {lot / 20000:22.4f} {2 ** -k:20.4f}")
