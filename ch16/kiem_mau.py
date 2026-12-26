"""Kiểm tra ngẫu nhiên các lô: xác suất phát hiện và mức kiểm để răn đe."""
from math import comb


def phat_hien(n: int, gian: int, mau: int) -> float:
    """Xác suất mẫu `mau` lô trong n lô có ít nhất một lô gian."""
    return 1 - comb(n - gian, mau) / comb(n, mau)


def mau_can(n: int, gian: int, muc: float) -> int:
    s = 0
    while phat_hien(n, gian, s) < muc:
        s += 1
    return s


def ti_le_ran_de(loi: float, phat: float) -> float:
    """Tỉ lệ kiểm nhỏ nhất để khai sai một lô có lợi kỳ vọng không dương."""
    return loi / (loi + phat)


if __name__ == "__main__":
    print("1000 lô: số lô phải kiểm để phát hiện với xác suất 95%")
    for g in (100, 50, 10, 1):
        print(f"  {g:3} lô gian: {mau_can(1000, g, .95):4}")
    print("tỉ lệ kiểm để răn đe khi khai sai lợi 10 mỗi lô")
    for ph in (10, 90, 490):
        print(f"  phạt {ph:3}: {ti_le_ran_de(10, ph):.0%}")
