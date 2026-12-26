"""Chi phí mỗi năm của ba cách chia sẻ dữ liệu giữa n tổ chức (đơn vị giả định)."""
from math import ceil, sqrt

DOI_SOAT = 30                   # một cặp tổ chức tự đối soát
CSDL = (400, 20)                # (cố định, mỗi tổ chức) khi có bên trung gian
CHUOI = (900, 80)               # chuỗi cấp phép: mỗi tổ chức tự chạy nút


def tung_cap(n: int) -> float:
    return DOI_SOAT * n * (n - 1) / 2


def chung(he: tuple, n: int) -> float:
    return he[0] + he[1] * n


def hoa_von(he: tuple) -> int:
    """Số tổ chức nhỏ nhất để hệ chung rẻ hơn đối soát từng cặp."""
    b = 1 + 2 * he[1] / DOI_SOAT
    n = (b + sqrt(b * b + 8 * he[0] / DOI_SOAT)) / 2
    return ceil(n + 1e-9)


if __name__ == "__main__":
    print(" n   từng cặp   CSDL chung   chuỗi cấp phép")
    for n in (3, 5, 7, 10, 12, 15, 20):
        print(f"{n:2} {tung_cap(n):10.0f} {chung(CSDL, n):12.0f}"
              f" {chung(CHUOI, n):16.0f}")
    print("hòa vốn với từng cặp: CSDL từ", hoa_von(CSDL), "tổ chức, chuỗi từ",
          hoa_von(CHUOI))
