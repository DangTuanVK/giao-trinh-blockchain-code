"""Mô phỏng phép đo của thuật toán Shor cho logarit rời rạc, nhóm cấp 31."""
import cmath
import random

N, D = 31, 7                            # Q = 7G; chỉ hàm f dùng tới D


def f(a: int, b: int) -> int:
    """Đại diện cho aG + bQ: hai cặp cho cùng điểm khi và chỉ khi f bằng."""
    return (a + b * D) % N


def phan_bo(c: int) -> dict:
    """Phân bố của (j, k) sau biến đổi Fourier, khi đo được giá trị c của f."""
    lop = [(a, b) for a in range(N) for b in range(N) if f(a, b) == c]
    w = [cmath.exp(2j * cmath.pi * t / N) for t in range(N)]
    ra = {}
    for j in range(N):
        for k in range(N):
            bien = sum(w[(j * a + k * b) % N] for a, b in lop)
            p = abs(bien) ** 2 / (len(lop) * N * N)
            if p > 1e-9:
                ra[j, k] = p
    return ra


if __name__ == "__main__":
    p = phan_bo(c=12)
    print("số cặp (j, k) có xác suất khác 0:", len(p), "trên", N * N)
    print("mọi cặp thỏa k = dj:", all(k == D * j % N for j, k in p),
          "| xác suất mỗi cặp:", round(min(p.values()), 5))
    ng = random.Random(15)
    for j, k in ng.choices(list(p), k=4):
        kq = "đo lại" if j == 0 else f"d = {k * pow(j, -1, N) % N}"
        print(f"  đo được (j, k) = ({j:2}, {k:2}) -> {kq}")
