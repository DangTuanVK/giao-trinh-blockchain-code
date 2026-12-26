"""Vì sao chu kỳ làm lộ khóa: tìm quan hệ aG + bQ = O bằng cách duyệt hết."""
from math import gcd

from minichain.duong_cong import NHO as E

d = 7
Q = E.nhan(d)
bang = {}
for a in range(E.n):
    for b in range(E.n):
        P = E.cong(E.nhan(a), E.nhan(b, Q))
        bang.setdefault(P, []).append((a, b))
print("hàm f(a, b) = aG + bQ trên", E.n**2, "cặp, nhận", len(bang), "giá trị")
print("mỗi giá trị ứng với", len(bang[None]), "cặp; vài cặp cho điểm vô cực:",
      bang[None][1:5])
a, b = bang[None][1]
print("từ (a, b) = (%d, %d): d = -a/b mod n = %d"
      % (a, b, -a * pow(b, -1, E.n) % E.n))
print("\nphân tích 15 qua chu kỳ của 7^k mod 15:",
      [pow(7, k, 15) for k in range(8)])
print("chu kỳ r = 4: gcd(7^2 - 1, 15) =", gcd(48, 15), ", gcd(7^2 + 1, 15) =",
      gcd(50, 15))
