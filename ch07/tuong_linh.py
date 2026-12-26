"""Bài toán các tướng Byzantine: vét cạn mọi cách gian dối với một kẻ phản bội."""
from itertools import product


def da_so(ds: list) -> int:
    """Lệnh chiếm đa số; hòa thì lấy 0 (rút lui)."""
    return int(sum(ds) * 2 > len(ds))


def mot_lan(n: int, xau: int, noi_doi: tuple, lenh: int) -> dict:
    """Nút 0 ra lệnh, các nút khác chuyển lời một vòng, lấy đa số."""
    doi = iter(noi_doi)
    nhan = {i: next(doi) if xau == 0 else lenh for i in range(1, n)}
    ket = {}
    loi = {(i, j): next(doi) if i == xau else nhan[i]
           for i in range(1, n) for j in range(1, n) if i != j}
    for i in range(1, n):
        if i != xau:
            ket[i] = da_so([nhan[i]] + [loi[j, i] for j in range(1, n)
                                        if j != i])
    return ket


def vet_can(n: int) -> tuple:
    tong = hong = 0
    vi_du = None
    for xau, lenh in product(range(n), (0, 1)):
        so = n - 1 if xau == 0 else n - 2   # số lời kẻ xấu gửi đi
        for doi in product((0, 1), repeat=so):
            ket = mot_lan(n, xau, doi, lenh)
            tong += 1
            dung = len(set(ket.values())) == 1 and (
                xau == 0 or set(ket.values()) == {lenh})
            if not dung:
                hong += 1
                vi_du = vi_du or (xau, lenh, doi, ket)
    return tong, hong, vi_du


for n in (3, 4, 5):
    tong, hong, vd = vet_can(n)
    print(f"n = {n}: {tong} trường hợp, {hong} trường hợp sai", end="")
    print(f"; ví dụ: kẻ xấu {vd[0]}, lệnh {vd[1]}, nói {vd[2]}, "
          f"quyết định {vd[3]}" if vd else "")
