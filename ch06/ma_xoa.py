"""Mã xóa Reed-Solomon trên GF(2^8) và xác suất mất một nhóm mảnh."""
from math import comb


def nhan(a: int, b: int) -> int:
    """Nhân hai phần tử của GF(2^8), đa thức rút gọn 0x11d."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        a = a << 1 ^ (0x11d if a & 0x80 else 0)
        b >>= 1
    return r


def luy_thua(a: int, n: int) -> int:
    r = 1
    for _ in range(n):
        r = nhan(r, a)
    return r


def nghich_dao(M: list) -> list:
    """Khử Gauss-Jordan; phép cộng trong trường là XOR."""
    n = len(M)
    A = [h[:] + [int(i == j) for j in range(n)] for i, h in enumerate(M)]
    for c in range(n):
        p = next(i for i in range(c, n) if A[i][c])
        A[c], A[p] = A[p], A[c]
        ngh = luy_thua(A[c][c], 254)        # a^254 = a^-1
        A[c] = [nhan(ngh, x) for x in A[c]]
        for i in range(n):
            if i != c and A[i][c]:
                A[i] = [x ^ nhan(A[i][c], y) for x, y in zip(A[i], A[c])]
    return [h[n:] for h in A]


def tich(M: list, cot: list) -> list:
    """Nhân ma trận với danh sách mảnh, từng byte một."""
    ra = []
    for h in M:
        manh = bytearray(len(cot[0]))
        for he_so, x in zip(h, cot):
            for j, b in enumerate(x):
                manh[j] ^= nhan(he_so, b)
        ra.append(bytes(manh))
    return ra


def ma_tran(tong: int, can: int) -> list:
    V = [[luy_thua(i, e) for e in range(can)] for i in range(tong)]
    D = nghich_dao(V[:can])                 # đưa về dạng hệ thống
    cot = list(zip(*D))
    ra = []
    for h in V:
        dong = []
        for c in cot:
            s = 0
            for x, y in zip(h, c):
                s ^= nhan(x, y)
            dong.append(s)
        ra.append(dong)
    return ra


def khoi_phuc(M: list, co: dict) -> list:
    """co: vị trí -> mảnh, cần ít nhất số cột của M."""
    vt = sorted(co)[:len(M[0])]
    return tich(nghich_dao([M[i] for i in vt]), [co[i] for i in vt])


def mat_nhom(p: float, tong: int, can: int) -> float:
    """Xác suất nhận ít hơn `can` mảnh khi mỗi mảnh mất với xác suất p."""
    return sum(comb(tong, k) * (1 - p) ** k * p ** (tong - k)
               for k in range(can))


if __name__ == "__main__":
    M = ma_tran(4, 2)
    d = [bytes.fromhex("010280ff"), bytes.fromhex("050653ca")]
    manh = tich(M, d)
    print("ma trận", M)
    print("bốn mảnh", [m.hex() for m in manh])
    print("chỉ còn hai mảnh mã:",
          [m.hex() for m in khoi_phuc(M, {2: manh[2], 3: manh[3]})])
    print(" p    không mã, 32 mảnh   (64, 32)     (4, 2)")
    for p in (0.05, 0.1, 0.2, 0.3, 0.4):
        print(f"{p:.2f} {1 - (1 - p) ** 32:>15.4f} {mat_nhom(p, 64, 32):>14.1e}"
              f" {mat_nhom(p, 4, 2):>10.4f}")
