"""Độ khó của logarit rời rạc trên đường cong elliptic (Chương 3).

Bước nhỏ -- bước lớn, rho của Pollard, Pohlig--Hellman với điểm sai đường cong,
và mức an toàn của ba đường cong đang dùng.
"""
import random
from math import isqrt, log2, pi, sqrt

from minichain.duong_cong import DuongCong, NHO, P256, SECP256K1


def buoc_nho_lon(E, Q, G, n):
    """Tìm d với Q = dG, dùng khoảng 2 sqrt(n) phép cộng và sqrt(n) ô nhớ."""
    w = isqrt(n - 1) + 1
    bang, P = {}, None
    for j in range(w):                      # bước nhỏ: jG
        bang[P] = j
        P = E.cong(P, G)
    lui = E.doi(P)                          # -wG
    for i in range(w):                      # bước lớn: Q - i wG
        if Q in bang:
            return (i * w + bang[Q]) % n
        Q = E.cong(Q, lui)


def rho_nho(E, Q, a, b):
    """Rho với ba nhánh theo x mod 3; trả về dãy (điểm, a, b) và chỗ gặp lại."""
    n = E.n
    S = E.cong(E.nhan(a), E.nhan(b, Q))
    thay, day = {}, []
    while S not in thay:
        thay[S] = len(day)
        day.append((S, a, b))
        nhanh = S[0] % 3 if S else 0
        if nhanh == 0:
            S, a = E.cong(S, E.G), (a + 1) % n
        elif nhanh == 1:
            S, a, b = E.cong(S, S), 2 * a % n, 2 * b % n
        else:
            S, b = E.cong(S, Q), (b + 1) % n
    return day, thay[S], (S, a, b)


def rho_dem(E, Q, rng):
    """Rho với 20 bước cộng chọn sẵn; trả về (d, số phép cộng tới lần gặp lại)."""
    n = E.n
    he_so = [(rng.randrange(1, n), rng.randrange(1, n)) for _ in range(20)]
    cong = [E.cong(E.nhan(u), E.nhan(v, Q)) for u, v in he_so]
    a, b = rng.randrange(1, n), 0
    S, thay = E.nhan(a), {}
    while S not in thay:
        thay[S] = (a, b)
        k = S[0] % 20 if S else 0
        S, a, b = E.cong(S, cong[k]), (a + he_so[k][0]) % n, (b + he_so[k][1]) % n
    a1, b1 = thay[S]
    if b == b1:
        return None, len(thay)
    return (a1 - a) * pow(b - b1, -1, n) % n, len(thay)


# (số bit, p, b, G, n): y^2 = x^3 + b trên F_p, bậc n nguyên tố
THU = [(16, 65419, 3, (1, 65417), 64921), (20, 1048423, 6, (1, 997607), 1046701),
       (24, 16776967, 3, (1, 2), 16783579), (28, 268435147, 3, (1, 268435145), 268402669),
       (32, 4294966591, 3, (1, 2), 4295002441)]


def bac(E, P):
    k, R = 1, P
    while R is not None:
        R, k = E.cong(R, P), k + 1
    return k


if __name__ == "__main__":
    E, Q = NHO, (25, 18)
    print("bước nhỏ -- bước lớn:", Q, "-> d =", buoc_nho_lon(E, Q, E.G, E.n))

    day, i, (S, a, b) = rho_nho(E, Q, 1, 1)
    print(f"rho: đuôi {i} điểm, vòng {len(day) - i} điểm")
    for k, (P, u, v) in enumerate(day + [(S, a, b)]):
        print(f"  S{k:<2} = {str(P):8} = {u:>2}G + {v:>2}Q")
    _, a1, b1 = day[i]
    print(f"  d = ({a1} - {a}) / ({b} - {b1}) mod 31 =",
          (a1 - a) * pow(b - b1, -1, E.n) % E.n)

    print("số phép cộng tới lần gặp lại, trung bình")
    rng = random.Random(3)
    for (bit, p, he_b, G, n), lan in zip(THU, (200, 200, 200, 100, 40)):
        C = DuongCong(p, 0, he_b, G, n)
        assert C.thuoc(G) and C.nhan(n) is None
        tong = 0
        for _ in range(lan):
            d = rng.randrange(1, n)
            kq, dem = rho_dem(C, C.nhan(d), rng)
            assert kq in (d, None)
            tong += dem
        print(f"  {bit} bit: {tong / lan:9.0f}   sqrt(pi n/2) = {sqrt(pi * n / 2):9.0f}"
              f"   tỉ số {tong / lan / sqrt(pi * n / 2):.2f}")

    print("điểm sai đường cong: P' = (2, 10) thuộc y^2 = x^3 + 6")
    d, P1 = 7, (2, 10)
    T = E.nhan(d, P1)                       # máy của nạn nhân không kiểm P'
    print("  P' thuộc đường cong của sách:", E.thuoc(P1), "| bậc của P':", bac(E, P1))
    print("  nạn nhân trả về dP' =", T)
    du = {}
    for q in (3, 13):
        P2, T2 = E.nhan(39 // q, P1), E.nhan(39 // q, T)
        du[q] = next(k for k in range(q) if E.nhan(k, P2) == T2)
        print(f"  {39 // q}P' = {P2}, {39 // q}T = {T2}: d mod {q} = {du[q]}")
    print("  ghép lại: d =", next(x for x in range(39) if all(x % q == r for q, r in du.items())))

    print("mức an toàn của ba đường cong")
    L = 2**252 + 27742317777372353535851937790883648493
    for ten, p, n, doi_xung in (("secp256k1", SECP256K1.p, SECP256K1.n, 6),
                                ("P-256", P256.p, P256.n, 2),
                                ("edwards25519", 2**255 - 19, L, 2)):
        x = 1
        for k in range(1, 100001):          # bậc nhúng: k nhỏ nhất với p^k = 1 mod n
            x = x * p % n
            if x == 1:
                break
        lg = log2(n) / 2 + log2(sqrt(pi / (2 * doi_xung)))
        print(f"  {ten:12} n dài {n.bit_length()} bit, n != p: {n != p}, "
              f"bậc nhúng > 100000: {x != 1}, 2^{lg:.1f} phép cộng, "
              f"{2**lg / 1e21 / 31557600 / 1e9:.1f} tỉ năm ở 10^21 phép/giây")
