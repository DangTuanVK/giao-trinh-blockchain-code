"""Khe hở giữa hai chu kỳ điều chỉnh của Bitcoin và ràng buộc vá lỗi.

Mô hình số học trên dãy mốc thời gian, không tạo khối thật."""
N, NHIP, DICH = 2016, 600, 2016 * 600
NGAY = 86400
D0 = 65535 * 2 ** 48 / 136969               # độ khó của khối 981649


def mo_phong(chu_ky: int, bien=None, suc=1.0) -> list:
    """Mọi khối ghi giờ nhỏ nhất được phép, khối cuối chu kỳ ghi giờ thật.

    bien: khối đầu chu kỳ không được sớm hơn khối ngay trước quá bien giây;
    None là luật hiện hành. Trả về (ngày, độ khó, nhịp) của từng chu kỳ."""
    thuc = 0.0                              # đồng hồ thật
    moc = [-NHIP * i for i in range(11, 0, -1)]
    D, ra = 1.0, []
    for _ in range(chu_ky):
        bd = thuc
        for i in range(N):
            thuc += max(NHIP * D / suc, 1 / 6)   # không quá 6 khối mỗi giây
            t = sorted(moc[-11:])[5] + 1         # trung vị 11 khối, cộng 1
            if i == 0 and bien is not None:
                t = max(t, moc[-1] - bien)
            if i == N - 1:
                t = max(t, int(thuc))
            dau = t if i == 0 else dau
            moc.append(t)
        ra.append((thuc / NGAY, D, (thuc - bd) / N, (t - dau) / NGAY))
        do = min(max(t - dau, DICH / 4), DICH * 4)
        D = max(D * DICH / do, 1 / D0)
    return ra


if __name__ == "__main__":
    print("luật hiện hành, toàn bộ sức băm cũ:")
    print("chu kỳ  kết thúc (ngày)  độ khó/ban đầu  nhịp (s)  đo được (ngày)")
    x = mo_phong(45)
    for i, (n, D, nh, do) in enumerate(x[:8], 1):
        print(f"{i:>4}{n:>14.2f}{D:>18.4f}{nh:>12.1f}{do:>13.2f}")
    i = next(i for i, r in enumerate(x) if r[1] <= 1 / D0)
    print(f"độ khó bằng 1 từ chu kỳ {i + 1}, ngày {x[i - 1][0]:.1f}")
    y = mo_phong(60, suc=0.6)
    i = next(i for i, r in enumerate(y) if r[1] <= 1 / D0)
    print(f"với 60% sức băm cũ: từ chu kỳ {i + 1}, ngày {y[i - 1][0]:.1f}")
    for b in (600, 7200):
        z = mo_phong(20, bien=b)
        print(f"có ràng buộc {b} giây: sau 20 chu kỳ nhịp {z[-1][2]:.2f} s, "
              f"lý thuyết {(DICH - b) / N:.2f} s, độ khó {z[-1][1]:.4f}")
