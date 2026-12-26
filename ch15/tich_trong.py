"""Chứng minh tích trong của Bulletproofs: gập đôi véc-tơ sau mỗi vòng."""
from minichain.bam import sha256
from minichain.duong_cong import SECP256K1 as E
from minichain.duong_cong import nang_x, nen


def diem(nhan: str):
    """Điểm sinh không ai biết quan hệ logarit, dựng từ nhãn."""
    x = int.from_bytes(sha256(nhan.encode()), "big") % E.p
    while not nang_x(E, x, 0):
        x += 1
    return nang_x(E, x, 0)


def tong(*cap):
    """Tổng các tích vô hướng - điểm."""
    T = None
    for a, P in cap:
        T = E.cong(T, E.nhan(a % E.n, P))
    return T


def tich(a: list, b: list) -> int:
    return sum(x * y for x, y in zip(a, b)) % E.n


def cam(a, b, G, H, U):
    return tong(*zip(a, G), *zip(b, H), (tich(a, b), U))


def thach(P, L, R) -> int:
    return int.from_bytes(sha256(nen(P) + nen(L) + nen(R)), "big") % E.n


def gap_diem(G, H, u):
    v, m = pow(u, -1, E.n), len(G) // 2
    return ([tong((v, G[i]), (u, G[m + i])) for i in range(m)],
            [tong((u, H[i]), (v, H[m + i])) for i in range(m)])


def chung_minh(a, b, G, H, U) -> tuple:
    P, vet = cam(a, b, G, H, U), []
    while len(a) > 1:
        m = len(a) // 2
        L = cam(a[:m], b[m:], G[m:], H[:m], U)
        R = cam(a[m:], b[:m], G[:m], H[m:], U)
        u = thach(P, L, R)
        v = pow(u, -1, E.n)
        vet.append((L, R))
        a = [(u * a[i] + v * a[m + i]) % E.n for i in range(m)]
        b = [(v * b[i] + u * b[m + i]) % E.n for i in range(m)]
        P = tong((u * u, L), (1, P), (v * v, R))
        G, H = gap_diem(G, H, u)
    return vet, a[0], b[0]


def kiem(P, cm: tuple, G, H, U) -> bool:
    vet, a, b = cm
    if len(G) != 1 << len(vet):
        return False
    for L, R in vet:
        u = thach(P, L, R)
        P = tong((u * u, L), (1, P), (pow(u, -2, E.n), R))
        G, H = gap_diem(G, H, u)
    return P == cam([a], [b], G, H, U)


if __name__ == "__main__":
    # ví dụ tính tay theo mô-đun 31, thách thức 2 và 3
    a, b, q = [3, 1, 4, 1], [2, 7, 1, 8], 31
    c = sum(x * y for x, y in zip(a, b)) % q
    print("a =", a, "b =", b, "c =", c)
    for u in (2, 3):
        m, v = len(a) // 2, pow(u, -1, q)
        cl = sum(x * y for x, y in zip(a[:m], b[m:])) % q
        cr = sum(x * y for x, y in zip(a[m:], b[:m])) % q
        a = [(u * a[i] + v * a[m + i]) % q for i in range(m)]
        b = [(v * b[i] + u * b[m + i]) % q for i in range(m)]
        c = (u * u * cl + c + v * v * cr) % q
        print(f"u = {u}: cL = {cl}, cR = {cr} -> a = {a}, b = {b}, c = {c},"
              f" đúng: {sum(x * y for x, y in zip(a, b)) % q == c}")
    n = 16
    G, H = [diem(f"G{i}") for i in range(n)], [diem(f"H{i}") for i in range(n)]
    U = diem("U")
    a, b = list(range(1, n + 1)), [i * i for i in range(n)]
    P, cm = cam(a, b, G, H, U), chung_minh(a, b, G, H, U)
    print("\nn = 16 trên secp256k1:", kiem(P, cm, G, H, U),
          "| sửa a cuối:", kiem(P, (cm[0], cm[1] + 1, cm[2]), G, H, U))
    print("n     gửi thẳng   chứng minh (byte)")
    for k in (4, 6, 10, 16):
        print(f"2^{k:<3} {64 << k:10} {66 * k + 64:10}")
