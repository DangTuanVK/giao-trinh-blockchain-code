"""Giao thức Schnorr trên nhóm 31 phần tử: đầy đủ, trích xuất, mô phỏng."""
from collections import Counter

from minichain.duong_cong import NHO as E

G, n = E.G, E.n
x = 7
X = E.nhan(x)


def kiem(R, c, s) -> bool:
    return E.nhan(s) == E.cong(R, E.nhan(c, X))


print("G =", G, "| n =", n, "| bí mật x =", x, "| X = xG =", X)
k, c = 11, 5
R, s = E.nhan(k), (k + c * x) % n
print("k = 11: R =", R, "| c = 5: s =", s, "| kiểm:", kiem(R, c, s))

c2 = 20
s2 = (k + c2 * x) % n
print("cùng R, c' = 20: s' =", s2, "| trích xuất x =",
      (s - s2) * pow(c - c2, -1, n) % n)

c, s = 9, 3                                     # mô phỏng: chọn c, s trước
R = E.cong(E.nhan(s), E.doi(E.nhan(c, X)))
print("mô phỏng c = 9, s = 3: R =", R, "| kiểm:", kiem(R, c, s))

that = Counter((E.nhan(k), c, (k + c * x) % n)
               for k in range(n) for c in range(n))
gia = Counter((E.cong(E.nhan(s), E.doi(E.nhan(c, X))), c, s)
              for s in range(n) for c in range(n))
print("bản ghi thật và mô phỏng cùng phân bố:", that == gia,
      "|", len(that), "bản ghi")

# Kẻ không biết x đoán trước c: chọn s, đặt R = sG - cX, gặp thách thức khác
R = E.cong(E.nhan(3), E.doi(E.nhan(9, X)))
qua = sum(any(kiem(R, c, s) for s in [3]) for c in range(n))
print("kẻ gian đoán c = 9, giữ s = 3: qua", qua, "trên", n, "thách thức")
