"""Chọn ngưỡng m trên n cho khóa vận hành: xác suất mất khóa và lộ khóa."""
from math import comb


def it_nhat(k: int, n: int, p: float) -> float:
    """P(có ít nhất k trong n sự kiện độc lập xác suất p)."""
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def rui_ro(m: int, n: int, mat: float, lo: float) -> tuple:
    """Mất quyền khi hơn n - m khóa mất; bị chiếm khi có m khóa lộ."""
    return it_nhat(n - m + 1, n, mat), it_nhat(m, n, lo)


if __name__ == "__main__":
    MAT, LO = 0.03, 0.01                # mỗi khóa, mỗi năm; giá trị minh họa
    print("ngưỡng   mất quyền    bị chiếm     tổng")
    for m, n in ((1, 1), (1, 2), (2, 2), (2, 3), (3, 5), (4, 7), (5, 9)):
        a, b = rui_ro(m, n, MAT, LO)
        print("%d trên %d  %.2e    %.2e    %.2e" % (m, n, a, b, a + b))
    # một sự cố chung làm lộ cùng lúc c khóa để chung một nơi
    for c in (1, 2, 3):
        b = 0.99 * it_nhat(3, 5, LO) + 0.01 * it_nhat(max(0, 3 - c), 5 - c, LO)
        print("3 trên 5, %d khóa để chung một nơi: bị chiếm %.2e" % (c, b))
