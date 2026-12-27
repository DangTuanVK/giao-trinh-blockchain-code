"""Xác suất một ủy ban cầu nối bị phá khi khóa độc lập và khi khóa chung chủ."""
from math import comb


def doc_lap(k, n, p):
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def chung_chu(k, n, chung, p):
    """`chung` khóa do một đơn vị giữ, lộ cùng lúc; các khóa khác độc lập."""
    rieng = n - chung
    return p * doc_lap(max(k - chung, 0), rieng, p) + (1 - p) * doc_lap(k, rieng, p)


p = 0.01                            # giả định minh họa, mỗi năm
a = doc_lap(5, 9, p)
b = chung_chu(5, 9, 4, p)
print(f"5 trên 9, khóa độc lập:           {a:.2e}")
print(f"5 trên 9, bốn khóa cùng một chủ:  {b:.2e}  (gấp {b / a:,.0f} lần)")
print(f"13 trên 19, khóa độc lập:         {doc_lap(13, 19, p):.2e}")
print(f"2 trên 3, khóa độc lập:           {doc_lap(2, 3, p):.2e}")
