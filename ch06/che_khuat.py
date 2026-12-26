"""Tấn công che khuất: xác suất chiếm hết kết nối ra, và tác dụng của nhóm mạng."""
import random


def thu(f: float, ket_noi: int, lan: int, rng, theo_nhom: bool) -> float:
    """Kẻ tấn công giữ tỉ lệ f của sổ địa chỉ, nằm trong 4 nhóm mạng."""
    SO, NHOM_TOT, NHOM_XAU = 2000, 1500, 4
    xau = round(SO * f)
    so = ([("x", rng.randrange(NHOM_XAU)) for _ in range(xau)]
          + [("t", rng.randrange(NHOM_TOT)) for _ in range(SO - xau)])
    dem = 0
    for _ in range(lan):
        chon, nhom = [], set()
        while len(chon) < ket_noi:
            x = so[rng.randrange(SO)]
            if theo_nhom and x in nhom:
                continue
            nhom.add(x)
            chon.append(x[0])
        dem += all(c == "x" for c in chon)
    return dem / lan


if __name__ == "__main__":
    rng = random.Random(3)
    print("   f    f^8     đo được   mỗi nhóm mạng một kết nối")
    for f in (0.5, 0.7, 0.9, 0.95):
        print(f"{f:>5} {f ** 8:>7.4f} {thu(f, 8, 20000, rng, False):>9.4f}"
              f" {thu(f, 8, 5000, rng, True):>12.4f}")
    print("cần f =", round(0.5 ** (1 / 8), 3), "để che khuất một nửa số lần;",
          "với 2 kết nối neo tốt, không che khuất được")
