"""Chữ ký BLS trên đường cong có phép ghép cặp thu nhỏ: y^2 = x^3 + x trên F_43, r = 11.

F_{43^2} viết là a + bi với i^2 = -1. Phép ghép cặp e(P, Q) là cặp Tate của P và ảnh
(-x, iy) của Q, nâng lên lũy thừa (43^2 - 1)/11.
"""
import hashlib

from minichain.duong_cong import DuongCong

p, r = 43, 11
diem = [(x, y) for x in range(p) for y in range(p) if (y*y - x**3 - x) % p == 0]
E = DuongCong(p, 1, 0, None, r)
P1 = next(T for T in (E.nhan(4, Q) for Q in diem) if T is not None)   # 44 = 4 * 11


def nhan2(u, v):
    return (u[0]*v[0] - u[1]*v[1]) % p, (u[0]*v[1] + u[1]*v[0]) % p


def mu2(u, k):
    kq = (1, 0)
    while k:
        if k & 1:
            kq = nhan2(kq, u)
        u, k = nhan2(u, u), k >> 1
    return kq


def duong(T, S, Q):
    """Giá trị tại (-x_Q, i y_Q) của đường thẳng qua T và S (đường đứng bị khử)."""
    if T is None or S is None or (T[0] == S[0] and (T[1] + S[1]) % p == 0):
        return 1, 0
    if T == S:
        k = (3*T[0]**2 + 1) * pow(2*T[1], -1, p) % p
    else:
        k = (S[1] - T[1]) * pow(S[0] - T[0], -1, p) % p
    return (-T[1] - k*(-Q[0] - T[0])) % p, Q[1]


def ghep_cap(P, Q):
    """Vòng lặp Miller và lũy thừa cuối."""
    f, T = (1, 0), P
    for bit in bin(r)[3:]:
        f = nhan2(nhan2(f, f), duong(T, T, Q))
        T = E.cong(T, T)
        if bit == "1":
            f = nhan2(f, duong(T, P, Q))
            T = E.cong(T, P)
    return mu2(f, (p*p - 1) // r)


g = ghep_cap(P1, P1)
print(f"điểm sinh P1={P1}, bậc {r}; e(P1,P1)={g}, lũy thừa 11 -> {mu2(g, 11)}")
print("song tuyến tính: e(3P1,5P1) =", ghep_cap(E.nhan(3, P1), E.nhan(5, P1)),
      " e(P1,P1)^15 =", mu2(g, 15))


def bam_diem(m: str):
    """Băm vào nhóm: thử bộ đếm tới khi hoành độ hợp lệ, sau đó nhân 4 để vào nhóm bậc 11."""
    for i in range(256):
        x = hashlib.sha256(bytes([i]) + m.encode()).digest()[-1] % p
        y = [y for y in range(p) if (y*y - x**3 - x) % p == 0]
        if y and (T := E.nhan(4, (x, y[0]))) is not None:
            return T


def kiem(pk, m, ck) -> bool:
    return ghep_cap(pk, bam_diem(m)) == ghep_cap(P1, ck)


m = "khối 5"
H = bam_diem(m)
sk = [3, 5, 9]
pk = [E.nhan(d, P1) for d in sk]
ck = [E.nhan(d, H) for d in sk]
print(f"H(m)={H} khóa công khai {pk}\nchữ ký {ck} ->", [kiem(a, m, b) for a, b in zip(pk, ck)])
cong = lambda ds: E.cong(E.cong(ds[0], ds[1]), ds[2])
print(f"gộp: khóa {cong(pk)} chữ ký {cong(ck)} ->", kiem(cong(pk), m, cong(ck)))
print("chữ ký gộp thiếu một người ->", kiem(cong(pk), m, E.cong(ck[0], ck[1])))
