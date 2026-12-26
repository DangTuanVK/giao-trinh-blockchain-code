"""Đào ích kỷ (Eyal và Sirer): mô phỏng máy trạng thái và công thức."""
import random


def cong_thuc(a: float, g: float) -> float:
    """Phần khối của nhóm ích kỷ trên chuỗi chính."""
    tu = a * (1 - a) ** 2 * (4 * a + g * (1 - 2 * a)) - a ** 3
    return tu / (1 - a * (1 + (2 - a) * a))


def mo_phong(a: float, g: float, so: int, rng) -> tuple:
    """Trả về (phần khối trên chuỗi chính, tỉ lệ khối bị loại)."""
    ik = tt = 0                             # khối trên chuỗi chính
    giau, hoa = 0, False                    # số khối giữ kín; đang hòa 1-1
    for _ in range(so):
        cua_ik = rng.random() < a
        if hoa:                             # hai nhánh dài bằng nhau
            if cua_ik:
                ik += 2
            elif rng.random() < g:
                ik, tt = ik + 1, tt + 1
            else:
                tt += 2
            hoa = False
        elif cua_ik:
            giau += 1
        elif giau == 0:
            tt += 1
        elif giau == 1:                     # công bố khối đang giữ
            giau, hoa = 0, True
        elif giau == 2:                     # công bố cả hai, thắng
            ik, giau = ik + 2, 0
        else:                               # công bố một, vẫn dẫn trước
            ik, giau = ik + 1, giau - 1
    return ik / (ik + tt), 1 - (ik + tt) / so


if __name__ == "__main__":
    rng = random.Random(8)
    print("sức băm  gamma   công thức  mô phỏng  khối bị loại")
    for a in (0.2, 0.25, 0.3, 1 / 3, 0.4, 0.45):
        for g in (0, 0.5, 1):
            r, loai = mo_phong(a, g, 300000, rng)
            print(f"{a:>6.3f} {g:>6} {cong_thuc(a, g):>10.4f} {r:>10.4f} "
                  f"{loai:>9.4f}" + ("   có lợi" if cong_thuc(a, g)
                                     > a + 1e-9 else ""))
    for g in (0, 0.5, 1):
        print(f"gamma = {g}: ngưỡng có lợi {(1 - g) / (3 - 2 * g):.4f}")
