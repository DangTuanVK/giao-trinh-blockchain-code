"""Đường cong yếu và đường cong có phép ghép cặp (Chương 3).

Tấn công Smart trên đường cong bất thường, tính chỉ số trong F_p^*, tấn công MOV,
bậc nhúng chính xác của ba đường cong ký giao dịch, và tham số của BLS12-381.
Các đường cong bị phá ở đây được dựng riêng để minh họa, không nền tảng nào dùng.
"""
import contextlib
import io
import random
import time
from math import log2, pi, prod, sqrt

from minichain.duong_cong import DuongCong, P256, SECP256K1

with contextlib.redirect_stdout(io.StringIO()):      # tệp này in kết quả khi được nạp
    from ch03 import bls_nho as B


# --- Tấn công Smart ---------------------------------------------------------
def nang(E, P, A):
    """Nâng P lên y^2 = x^3 + Ax + b theo mô-đun p^2, giữ nguyên hoành độ."""
    p, (x, y) = E.p, P
    du = (x**3 + A*x + E.b - y*y) // p               # P thuộc E nên chia hết
    return x, (y + p * du * pow(2*y, -1, p)) % p**2


def psi(E, P, A):
    """Chữ số thứ nhất theo p của tham số z = -x/y tại điểm pP'."""
    p = E.p
    E2 = DuongCong(p*p, A, E.b, None, None)          # cùng công thức, mô-đun p^2
    x, y = nang(E, P, A)
    x1, y1 = E2.nhan(p - 1, (x, y))                  # đồng dư với -P theo mô-đun p
    return (x1 - x) % p**2 // p * pow(y1 - y, -1, p) % p


def smart(E, P, Q, A):
    """d với Q = dP, khi đường cong có đúng p điểm."""
    u, v = psi(E, P, A), psi(E, Q, A)
    return v * pow(u, -1, E.p) % E.p if u else None  # u = 0: đổi A


# --- Tính chỉ số trong F_p^* ------------------------------------------------
def tach(m, co_so):
    """Số mũ của m theo các số nguyên tố trong cơ sở, hoặc None."""
    mu = []
    for q in co_so:
        k = 0
        while m % q == 0:
            m, k = m // q, k + 1
        mu.append(k)
    return mu if m == 1 else None


# --- Số học dùng chung ------------------------------------------------------
def nguyen_to(m):
    """Miller--Rabin với 20 cơ số."""
    if m < 2 or any(m % q == 0 and m != q for q in (2, 3, 5, 7, 11, 13)):
        return False
    s, t = 0, m - 1
    while t % 2 == 0 and t:
        s, t = s + 1, t // 2
    for a in range(2, 22):
        x = pow(a, t, m)
        if a % m and x not in (1, m - 1) and all((x := x*x % m) != m - 1 for _ in range(s - 1)):
            return False
    return True


def bac_nhung(p, n, thua_so):
    """Bậc của p theo mô-đun n, khi biết mọi thừa số nguyên tố của n - 1."""
    k = n - 1
    for q in thua_so:
        while k % q == 0 and pow(p, k // q, n) == 1:
            k //= q
    return k


def diem_bat_ky(p, a, b, rng):
    """Một điểm của đường cong, với p chia 4 dư 3."""
    while True:
        x = rng.randrange(p)
        c = (x**3 + a*x + b) % p
        y = pow(c, (p + 1) // 4, p)
        if y and y*y % p == c:
            return x, y


def duong_cong_bat_thuong(bit, rng):
    """y^2 = x^3 + b có đúng p điểm, từ 4p = 1 + 3v^2."""
    while True:
        v = rng.getrandbits(bit // 2 + 1) | 1
        p = (1 + 3*v*v) // 4
        if p.bit_length() == bit and p % 4 == 3 and nguyen_to(p):
            break
    for b in range(1, 100):
        P = diem_bat_ky(p, 0, b, rng)
        E = DuongCong(p, 0, b, P, p)
        if E.nhan(p) is None:
            return E


if __name__ == "__main__":
    rng = random.Random(3)
    print("1. đường cong bất thường thu nhỏ: y^2 = x^3 + x + b mod 43 có 43 điểm")
    for a, b in ((a, b) for a in range(1, 43) for b in range(1, 43)):
        so = 1 + sum((y*y - x**3 - a*x - b) % 43 == 0 for x in range(43) for y in range(43))
        if so == 43 and (4*a**3 + 27*b*b) % 43:
            break
    P = next((x, y) for x in range(43) for y in range(1, 43) if (y*y - x**3 - a*x - b) % 43 == 0)
    E = DuongCong(43, a, b, P, 43)
    Q = E.nhan(7)
    print(f"  a = {a}, b = {b}, P = {P}, Q = {Q}")
    for ten, T in (("P", P), ("Q", Q)):
        T1 = nang(E, T, a)
        T2 = DuongCong(1849, a, b, None, None).nhan(42, T1)
        print(f"  {ten}' = {T1}, 42{ten}' = {T2}, psi({ten}) = {psi(E, T, a)}")
    print("  d =", smart(E, P, Q, a))
    print("  kiểm mọi khóa 1..42:", all(smart(E, P, E.nhan(d), a) == d for d in range(1, 43)))

    E = duong_cong_bat_thuong(256, rng)
    d = rng.randrange(1, E.n)
    Q = E.nhan(d)
    t = time.perf_counter()
    kq = smart(E, E.G, Q, E.p)
    ms = (time.perf_counter() - t) * 1000
    print(f"  đường cong {E.p.bit_length()} bit, y^2 = x^3 + {E.b}: tìm đúng khóa: {kq == d},"
          f" dưới 1 giây: {ms < 1000}")
    print("  nâng với A = 0:", smart(E, E.G, Q, 0))

    print("2. tính chỉ số trong F_1019^*, g = 2, cơ sở {2, 3, 5, 7}")
    p, co_so = 1019, (2, 3, 5, 7)
    print("  1018 = 2 * 509; bậc của 2:", next(k for k in range(1, 1019) if pow(2, k, p) == 1))
    for k in (10, 123, 183):                         # ba hệ thức đủ cho ba ẩn
        print(f"  2^{k} = {pow(2, k, p)} = {tach(pow(2, k, p), co_so)}")
    lg = {pow(2, k, p): k for k in range(1018)}
    print("  log 3, 5, 7 =", lg[3], lg[5], lg[7])
    h = pow(2, 777, p)
    s = next(s for s in range(100) if tach(h * pow(2, s, p) % p, co_so))
    print(f"  h = {h}: h * 2^{s} = {h * pow(2, s, p) % p} = {tach(h * pow(2, s, p) % p, co_so)}")
    print("  số phần tử tách được:", sum(tach(m, co_so) is not None for m in range(1, p)), "trên 1018")

    print("3. MOV trên y^2 = x^3 + x mod 43, nhóm bậc 11, bậc nhúng 2")
    P, Q = B.P1, B.E.nhan(7, B.P1)
    g, h = B.ghep_cap(P, P), B.ghep_cap(Q, P)
    print(f"  P = {P}, Q = {Q}; g = e(P,P) = {g}, h = e(Q,P) = {h}")
    print("  lũy thừa của g:", [B.mu2(g, k) for k in range(1, 11)])
    print("  d =", next(k for k in range(11) if B.mu2(g, k) == h))

    print("4. bậc nhúng chính xác")
    L = 2**252 + 27742317777372353535851937790883648493
    for ten, p, n, ts in (
        ("secp256k1", SECP256K1.p, SECP256K1.n,
         (2, 3, 149, 631, 107361793816595537, 174723607534414371449,
          341948486974166000522343609283189)),
        ("P-256", P256.p, P256.n,
         (2, 3, 71, 131, 373, 3407, 17449, 38189, 187019741, 622491383, 1002328039319,
          2624747550333869278416773953)),
        ("edwards25519", 2**255 - 19, L,
         (2, 3, 11, 198211423230930754013084525763697, 276602624281642239937218680557139826668747))):
        m = n - 1
        for q in ts:
            assert nguyen_to(q)
            while m % q == 0:
                m //= q
        assert m == 1
        k = bac_nhung(p, n, ts)
        print(f"  {ten:12} k = (n - 1)/{(n - 1) // k}, dài {k.bit_length()} bit")
    print(f"  số vết t cho bậc nhúng <= 100: nhiều nhất {100*101//2},"
          f" trên khoảng 2^130 giá trị: 2^{log2(5050) - 130:.0f}")

    print("  đường cong thu nhỏ của sách:", bac_nhung(43, 31, (2, 3, 5)))

    print("5. BLS12-381")
    x = -0xd201000000010000
    r = x**4 - x**2 + 1
    p = (x - 1)**2 * r // 3 + x
    h1 = (x - 1)**2 // 3
    print(f"  |x| = {abs(x)}, số bit 1 của |x|: {bin(x).count('1')}")
    print(f"  p dài {p.bit_length()} bit, r dài {r.bit_length()} bit, nguyên tố: {nguyen_to(p)}, {nguyen_to(r)}")
    print("  số điểm p + 1 - (x + 1) = h1 * r:", p - x == h1 * r)
    print("  bậc nhúng:", next(k for k in range(1, 100) if pow(p, k, r) == 1))
    ts = (3, 11, 10177, 859267, 52437899)
    print("  |x - 1| là tích của", ts, prod(ts) == abs(x - 1), all(map(nguyen_to, ts)))
    C = DuongCong(p, 0, 4, None, r)
    print("  (0, 2) thuộc y^2 = x^3 + 4:", C.thuoc((0, 2)), "| 2T =", C.nhan(2, (0, 2)) == (0, p - 2),
          "| 3T là điểm vô cực:", C.nhan(3, (0, 2)) is None)
    print(f"  rho trên nhóm: 2^{log2(r)/2 + log2(sqrt(pi/12)):.1f}; trường dài {(p**12).bit_length()} bit")

    p1 = 21888242871839275222246405745257275088696311157297823662689037894645226208583
    r1 = 21888242871839275222246405745257275088548364400416034343698204186575808495617
    C = DuongCong(p1, 0, 3, (1, 2), r1)
    print(f"  BN254: p dài {p1.bit_length()} bit, r dài {r1.bit_length()} bit, rG là vô cực: {C.nhan(r1) is None},"
          f" bậc nhúng {next(k for k in range(1, 100) if pow(p1, k, r1) == 1)},"
          f" trường dài {(p1**12).bit_length()} bit, rho 2^{log2(r1)/2 + log2(sqrt(pi/12)):.1f}")

    print("6. bỏ kiểm nhóm con: trên đường cong thu nhỏ")
    T, ck, m = (0, 0), B.E.nhan(3, B.bam_diem("khối 5")), "khối 5"
    ck2 = B.E.cong(ck, T)
    print(f"  chữ ký {ck} -> {B.kiem(B.pk[0], m, ck)}; cộng T = {T} được {ck2} -> {B.kiem(B.pk[0], m, ck2)}")
    print("  11 * chữ ký là vô cực:", B.E.nhan(11, ck) is None, B.E.nhan(11, ck2) is None)
