"""ECDSA trên đường cong thu nhỏ: ký, kiểm, chữ ký thứ hai và hậu quả của việc dùng lại k."""
from minichain.duong_cong import NHO as E, ecdsa_khoi_phuc, ecdsa_kiem, ecdsa_ky

d = 7                                   # khóa bí mật của An
Q = E.nhan(d)
z, k = 17, 10
r, s, v = ecdsa_ky(E, d, z, k, s_thap=False)
print(f"d={d} Q={Q}  z={z} k={k}  R={E.nhan(k)}  chữ ký r={r} s={s} v={v}")

w = pow(s, -1, E.n)
u1, u2 = z*w % E.n, r*w % E.n
print(f"kiểm: w={w} u1={u1} u2={u2}  u1G={E.nhan(u1)} u2Q={E.nhan(u2, Q)}",
      f"tổng={E.cong(E.nhan(u1), E.nhan(u2, Q))} ->", ecdsa_kiem(E, Q, z, r, s))
print("kiểm với z=18:", ecdsa_kiem(E, Q, 18, r, s))
print(f"chữ ký thứ hai (r, n-s) = ({r}, {E.n - s}):", ecdsa_kiem(E, Q, z, r, E.n - s))


def tim_d(z1, s1, z2, s2, r, n):
    """k = (z1 - z2)/(s1 - s2) và d = (s1*k - z1)/r, theo mô-đun n."""
    k = (z1 - z2) * pow(s1 - s2, -1, n) % n
    return k, (s1*k - z1) * pow(r, -1, n) % n


z2 = 5
_, s2, _ = ecdsa_ky(E, d, z2, k, s_thap=False)
print(f"dùng lại k: chữ ký trên z={z2} là ({r}, {s2});",
      "suy ra (k, d) =", tim_d(z, s, z2, s2, r, E.n))
# Trên secp256k1 r gần như luôn bằng hoành độ R; ở đường cong nhỏ phải thử cả r + n.
Q2 = [ecdsa_khoi_phuc(E, z, x, s, v) for x in (r, r + E.n) if x < E.p]
print("các khóa khôi phục được từ (z, r, s, v):", Q2, "-> có Q:", Q in Q2)
