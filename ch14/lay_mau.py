"""Lấy mẫu tính khả dụng dữ liệu: 128 cột, 64 cột đủ khôi phục."""
import random
from math import comb, log10

N, DU = 128, 64
ng = random.Random(14)


def lot(giu: int, s: int) -> float:
    """Xác suất cả s cột được hỏi nằm trong `giu` cột kẻ giấu công bố."""
    return comb(giu, s) / comb(N, s)


def mo_phong(giu: int, s: int, lan: int) -> float:
    return sum(max(ng.sample(range(N), s)) < giu for _ in range(lan)) / lan


print("kẻ giấu công bố 63 cột (thiếu 1 để khôi phục)")
print(" s   một nút bị lừa   mô phỏng   1000 nút cùng bị lừa")
for s in (1, 2, 4, 8, 16):
    p = lot(DU - 1, s)
    print("%2d   %14.6f   %8.4f   10^%.0f" % (
        s, p, mo_phong(DU - 1, s, 100_000), 1000 * log10(p)))
print("không mã hóa, giấu 1 cột trong 128: 8 mẫu không thấy với xác suất",
      round(lot(127, 8), 4))
