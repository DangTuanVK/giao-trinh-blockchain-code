"""Nhóm đào gửi máy sang nhóm khác nhưng giữ lại khối tìm được (Eyal)."""


def doanh_thu(m1, m2, x1, x2) -> tuple:
    """Thu nhập của hai nhóm; x1 là phần nhóm 1 cài vào nhóm 2, x2 ngược lại.

    Mỗi nhóm chia đều thu nhập cho máy trung thành và máy được cài vào."""
    con = 1 - x1 - x2                       # sức băm còn tạo ra khối
    a, b = (m1 - x1) / con, (m2 - x2) / con
    # r1 (m1 + x2) = a + x1 r2 ;  r2 (m2 + x1) = b + x2 r1
    det = (m1 + x2) * (m2 + x1) - x1 * x2
    r1 = (a * (m2 + x1) + x1 * b) / det
    r2 = (b * (m1 + x2) + x2 * a) / det
    return m1 * r1, m2 * r2


def tot_nhat(m1, m2, x2) -> float:
    """Phần cài vào có lợi nhất cho nhóm 1 khi biết x2 (hàm lõm)."""
    lo, hi = 0.0, m1 * (1 - 1e-9)
    for _ in range(100):
        u, v = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if doanh_thu(m1, m2, u, x2)[0] < doanh_thu(m1, m2, v, x2)[0]:
            lo = u
        else:
            hi = v
    return (lo + hi) / 2


def can_bang(m1, m2) -> tuple:
    x1 = x2 = 0.0
    for _ in range(500):
        x1 = tot_nhat(m1, m2, x2)
        x2 = tot_nhat(m2, m1, x1)
    return x1, x2


if __name__ == "__main__":
    a, b = doanh_thu(0.2, 0.3, 0.05, 0)
    print(f"m1 = 0.2, m2 = 0.3, x1 = 0.05: nhóm 1 {a:.4f}, nhóm 2 {b:.4f}, "
          f"ngoài hai nhóm {0.5 / 0.95:.4f}")
    print("m1    m2    một phía: x1   nhóm 1  nhóm 2 | cân bằng: x1     x2"
          "     nhóm 1  nhóm 2")
    for m1, m2 in ((0.1, 0.1), (0.2, 0.2), (0.2, 0.3), (0.3, 0.3),
                   (0.6, 0.2)):
        x = tot_nhat(m1, m2, 0)
        r = doanh_thu(m1, m2, x, 0)
        c = can_bang(m1, m2)
        s = doanh_thu(m1, m2, *c)
        print(f"{m1:<6}{m2:<6}{x:>13.4f}{r[0]:>9.4f}{r[1]:>8.4f} |"
              f"{c[0]:>14.4f}{c[1]:>8.4f}{s[0]:>9.4f}{s[1]:>8.4f}")
    m = 0.3
    x = tot_nhat(m, m, 0)
    c = can_bang(m, m)
    r = doanh_thu(m, m, x, 0)
    print(f"hai nhóm {m}: không ai {m}, một phía {r[0]:.4f}/{r[1]:.4f}, "
          f"cả hai {doanh_thu(m, m, *c)[0]:.4f}")
