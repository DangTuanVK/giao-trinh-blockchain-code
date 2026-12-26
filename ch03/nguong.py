"""Chữ ký ngưỡng 2-trên-3: chia khóa bằng đa thức bậc 1 và ký mà không ghép lại khóa."""
from itertools import combinations

from schnorr import E, kiem, n, thach_thuc

d, c1 = 7, 20                                   # f(x) = 7 + 20x; khóa chung là f(0)
phan = {i: (d + c1*i) % n for i in (1, 2, 3)}
Q = E.nhan(d)
print(f"phần khóa: {phan}; khóa chung Q={Q}")


def lagrange(i, nhom) -> int:
    """Hệ số của phần i khi nội suy f(0) từ các phần trong nhóm."""
    tu = mau = 1
    for j in nhom:
        if j != i:
            tu, mau = tu * j % n, mau * (j - i) % n
    return tu * pow(mau, -1, n) % n


m, nonce = 17, {1: 5, 2: 9, 3: 15}
for nhom in combinations((1, 2, 3), 2):
    R = None
    for i in nhom:
        R = E.cong(R, E.nhan(nonce[i]))
    e = thach_thuc(R, Q, m)
    ls = {i: lagrange(i, nhom) for i in nhom}
    s = sum(nonce[i] + e*ls[i]*phan[i] for i in nhom) % n
    print(f"nhóm {nhom}: lambda={ls} R={R} e={e} s={s} ->", kiem(Q, m, R, s))
print("một phần khóa: mọi khóa d đều khớp với phần 1 =", phan[1],
      "->", len({(phan[1] - c) % n for c in range(n)}), "khả năng")
