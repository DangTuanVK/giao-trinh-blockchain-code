"""Giữ khối để sắp lại chuỗi: điều kiện theo điểm cộng cho người đề xuất."""
import random
from functools import lru_cache
from math import floor

SLOT_NGAY = 7200


def can_bao_nhieu(b: int, p: int) -> int:
    """k nhỏ nhất với k * b > p hoặc (k + 2) * b > 100 (phần trăm một slot)."""
    return max(1, min(floor(p / b) + 1, floor(100 / b) - 1))


def chon(cay: dict, phieu: dict, cong=None) -> str:
    """GHOST trên cây; phieu[khối] là trọng số phiếu trực tiếp."""
    def w(x):
        return (phieu.get(x, 0) + (cong[1] if cong and cong[0] == x else 0)
                + sum(w(y) for y, c in cay.items() if c == x))
    x = "goc"
    while True:
        con = [y for y, c in cay.items() if c == x]
        if not con:
            return x
        x = max(con, key=lambda y: (w(y), y == "Y"))    # hòa thì Y thắng


@lru_cache(None)
def giu_khoi(b: int, k: int, p: int, sau: bool = False) -> bool:
    """Kẻ gian giữ k khối nối tiếp X1..Xk; Y là khối trung thực kế tiếp.

    sau = True: kẻ gian đề xuất cả ở slot ngay sau Y, bằng khối Z nối Xk."""
    cay, phieu = {}, {"goc": k * (100 - b)}     # phiếu trung thực cho gốc
    for i in range(1, k + 1):
        cay[f"X{i}"] = f"X{i - 1}" if i > 1 else "goc"
        phieu[f"X{i}"] = b                      # phiếu của kẻ gian, giữ kín
    cay["Y"] = "goc"
    if chon(cay, phieu, ("Y", p)) != "Y":
        return True
    phieu["Y"] = 100 - b                        # slot của Y: phiếu trung thực
    phieu[f"X{k}"] += b                         # và phiếu của kẻ gian
    if not sau:
        return chon(cay, phieu) != "Y"          # điểm cộng đã hết hiệu lực
    cay["Z"] = f"X{k}"
    return chon(cay, phieu, ("Z", p)) != "Y"


def mo_phong(b: int, p: int, ngay: int, rng) -> float:
    """Số khối trung thực bị loại mỗi ngày."""
    mat = lien = 0
    for _ in range(ngay * SLOT_NGAY):
        if rng.random() < b / 100:
            lien += 1
        else:
            mat += lien > 0 and giu_khoi(b, min(lien, 60), p)
            lien = 0
    return mat / ngay


def mo_phong_ghep(b: int, p: int, ngay: int, rng) -> float:
    """Như mo_phong, dùng thêm slot ngay sau Y khi giữ trước chưa đủ."""
    mat = lien = 0
    gian = rng.random() < b / 100
    for _ in range(ngay * SLOT_NGAY):
        ke = rng.random() < b / 100             # slot kế tiếp thuộc kẻ gian?
        if gian:
            lien += 1
        elif lien and giu_khoi(b, min(lien, 60), p):
            mat, lien = mat + 1, 0
        elif lien and ke and giu_khoi(b, min(lien, 60), p, True):
            mat, lien = mat + 1, -1             # slot kế tiếp dùng cho Z
        else:
            lien = 0
        gian = ke
    return mat / ngay


if __name__ == "__main__":
    print("một slot giữ khối, b = 10%: ",
          "p = 0 ->", giu_khoi(10, 1, 0), "| p = 40 ->", giu_khoi(10, 1, 40))
    print("b = 15%, p = 40:", " ".join(
        f"k = {k}: {giu_khoi(15, k, 40)}" for k in (1, 2, 3)))
    rng = random.Random(9)
    print("khối trung thực bị loại mỗi ngày (công thức / mô phỏng 200 ngày):")
    for b in (5, 10, 15, 25, 30, 35):
        dong = []
        for p in (0, 40):
            k = can_bao_nhieu(b, p)
            ct = SLOT_NGAY * (b / 100) ** k * (1 - b / 100)
            dong.append(f"p = {p}: k = {k}, {ct:.4g} / "
                        f"{mo_phong(b, p, 200, rng):.4g}")
        print(f"  b = {b}%:", " | ".join(dong))
    print("đẩy khối đã công bố ra: cần q(1 - b) < p, với p = 40")
    for q in (100, 80, 60):
        print(f"  tỉ lệ bỏ phiếu đúng hạn {q}%: b > {100 - 4000 / q:.1f}%")
    print("kẻ gian có cả slot ngay sau Y, b = 25%, p = 40, k = 1:",
          giu_khoi(25, 1, 40), "->", giu_khoi(25, 1, 40, True))
    print("ghép hai cách, p = 40, khối bị loại mỗi ngày (mô phỏng 200 ngày):")
    for b in (15, 20, 25, 30):
        print(f"  b = {b}%: chỉ giữ trước {mo_phong(b, 40, 200, rng):.4g}, "
              f"ghép {mo_phong_ghep(b, 40, 200, rng):.4g}")
    # điều kiện của mệnh đề so với quy tắc GHOST trên cây
    sai = sum(giu_khoi(b, k, p, z) != (k*b > p or (k + 2)*b + p*z > 100)
              for b in range(1, 50) for k in range(1, 30)
              for p in range(0, 101, 5) for z in (False, True))
    print("số trường hợp mệnh đề khác quy tắc trên cây:", sai)
