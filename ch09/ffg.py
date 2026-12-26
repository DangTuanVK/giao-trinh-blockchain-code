"""Vét cạn: hai nhánh cùng chốt thì có ít nhất một phần ba cổ phần vi phạm."""
from itertools import combinations


def sinh(H: int) -> list:
    """Mọi tập liên kết đa số trên một nhánh có điểm chốt (khác gốc)."""
    ds = list(combinations(range(H + 1), 2))    # (nguồn, đích)
    ra = []
    for x in range(1, 2 ** len(ds)):
        L = [ds[i] for i in range(len(ds)) if x >> i & 1]
        bm = {0}
        for s, t in sorted(L, key=lambda l: l[1]):
            if s in bm:
                bm.add(t)
        if any(s and s in bm and t == s + 1 for s, t in L):
            ra.append(L)
    return ra


def vi_pham(a: tuple, b: tuple) -> bool:
    """Cùng đích, hoặc một liên kết bao liên kết kia."""
    return (a[1] == b[1] or a[0] < b[0] and b[1] < a[1]
            or b[0] < a[0] and a[1] < b[1])


for H in (2, 3, 4):
    ds = sinh(H)
    # hai nhánh tách từ gốc; liên kết ở hai nhánh có đích khác nhau
    sai = sum(not any(vi_pham(a, b) for a in x for b in y)
              for x in ds for y in ds)
    print(f"H = {H}: {len(ds)} tập có điểm chốt mỗi nhánh, "
          f"{len(ds) ** 2} cặp, {sai} cặp không có vi phạm")
