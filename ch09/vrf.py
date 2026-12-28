"""Hàm ngẫu nhiên kiểm chứng được và rút thăm riêng tư theo cổ phần."""
from hashlib import sha256
from math import prod

from minichain.duong_cong import NHO as E

CO_PHAN = {"A": 30, "B": 25, "C": 20, "D": 15, "E": 10}


def so(*x) -> int:
    return int.from_bytes(sha256(repr(x).encode()).digest(), "big")


def bam_vao_duong(m):
    """Thử lần lượt các hoành độ cho tới khi gặp một điểm của đường cong."""
    i = 0
    while True:
        x = so("diem", m, i) % E.p
        for y in range(E.p):
            if E.thuoc((x, y)):
                return x, y
        i += 1


def chung_minh(d: int, m):
    H, Q = bam_vao_duong(m), E.nhan(d)
    T = E.nhan(d, H)
    k = so("nonce", d, H) % (E.n - 1) + 1
    c = so("thach thuc", Q, H, T, E.nhan(k), E.nhan(k, H)) % E.n
    return T, c, (k + c * d) % E.n


def kiem(Q, m, bang_chung) -> bool:
    (T, c, s), H = bang_chung, bam_vao_duong(m)
    if not (E.thuoc(Q) and E.thuoc(T)):
        return False
    U = E.cong(E.nhan(s), E.doi(E.nhan(c, Q)))
    V = E.cong(E.nhan(s, H), E.doi(E.nhan(c, T)))
    return c == so("thach thuc", Q, H, T, U, V) % E.n


def nguong(phan: float, f: float) -> float:
    """Xác suất trúng của người giữ phần cổ phần đã cho."""
    return 1 - (1 - f) ** phan


def trung(gia_tri: int, phan: float, f: float) -> bool:
    return gia_tri / 2 ** 256 < nguong(phan, f)


if __name__ == "__main__":
    d, m = 7, "slot 5"
    Q, H = E.nhan(d), bam_vao_duong(m)
    T, c, s = chung_minh(d, m)
    k = (s - c * d) % E.n
    print(f"M = {H}, Q = {Q}, Gamma = 7M = {T}")
    print(f"k = {k}, kG = {E.nhan(k)}, kM = {E.nhan(k, H)}, c = {c}, s = {s}")
    print("kiểm:", kiem(Q, m, (T, c, s)))
    khac = sum(kiem(Q, m, (E.nhan(j), a, b)) for j in range(1, E.n)
               if E.nhan(j) != T for a in range(E.n) for b in range(E.n))
    print(f"bằng chứng có Gamma sai được nhận: {khac}/{29 * 31 * 31}")

    f, SLOT = 0.5, 100_000
    print(f"rút thăm với f = {f}, {SLOT} slot:")
    dem, so_nguoi = dict.fromkeys(CO_PHAN, 0), [0] * 6
    for t in range(SLOT):
        ds = [v for v, w in CO_PHAN.items()
              if trung(so("vrf", v, t), w / 100, f)]
        so_nguoi[len(ds)] += 1
        for v in ds:
            dem[v] += 1
    for v, w in CO_PHAN.items():
        print(f"  {v}: ngưỡng {nguong(w / 100, f):.4f}, "
              f"trúng {dem[v] / SLOT:.4f}")
    p = [nguong(w / 100, f) for w in CO_PHAN.values()]
    khong = prod(1 - x for x in p)
    mot = khong * sum(x / (1 - x) for x in p)
    print(f"  không ai: {khong:.4f} | một người: {mot:.4f} | "
          f"nhiều người: {1 - khong - mot:.4f}")
    print("  đo được: " + " | ".join(
        f"{x / SLOT:.4f}" for x in (so_nguoi[0], so_nguoi[1],
                                    sum(so_nguoi[2:]))))
