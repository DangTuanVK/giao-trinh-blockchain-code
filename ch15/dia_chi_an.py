"""Địa chỉ ẩn trên secp256k1 với nhãn xem một byte, theo mẫu ERC-5564."""
import hashlib
import random

from minichain.duong_cong import SECP256K1 as E
from minichain.duong_cong import nen

ng = random.Random(15)                  # hạt cố định để lặp lại được


def so() -> int:
    return ng.randrange(1, E.n)


def bi_mat(P) -> tuple:
    """Từ điểm chung Diffie-Hellman: (vô hướng, nhãn xem)."""
    h = hashlib.sha256(b"dia chi an" + nen(P)).digest()
    return int.from_bytes(h, "big") % E.n, h[0]


def gui(S, V) -> tuple:
    """Người gửi: khóa một lần R và địa chỉ P = S + H(rV)G."""
    r = so()
    h, nhan = bi_mat(E.nhan(r, V))
    return E.nhan(r), nhan, E.cong(S, E.nhan(h))


def quet(v: int, S, ds: list) -> tuple:
    """Người nhận dùng khóa xem v; trả về (chỉ số, h) và số lần tính P."""
    ra, dem = [], 0
    for i, (R, nhan, P) in enumerate(ds):
        h, x = bi_mat(E.nhan(v, R))
        if x == nhan:
            dem += 1
            if E.cong(S, E.nhan(h)) == P:
                ra.append((i, h))
    return ra, dem


if __name__ == "__main__":
    s, v = so(), so()                   # khóa chi và khóa xem của Bình
    S, V = E.nhan(s), E.nhan(v)
    khac = [(E.nhan(so()), E.nhan(so())) for _ in range(5)]
    tb = [gui(*khac[i % 5]) for i in range(300)]
    for i in (50, 200):
        tb[i] = gui(S, V)
    thay, dem = quet(v, S, tb)
    print("300 thông báo, Bình tìm thấy ở vị trí", [i for i, _ in thay])
    print("số lần phải tính đủ địa chỉ:", dem)
    for i, h in thay:
        print(f"  khóa chi (s + h)G khớp địa chỉ {i}:",
              E.nhan((s + h) % E.n) == tb[i][2])
    print("hai địa chỉ của Bình khác nhau:", tb[50][2] != tb[200][2])
