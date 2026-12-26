"""Đồng ổn định: thế chấp vượt mức và cơ chế thuật toán."""


def the_chap(ti_le: float, giam: float) -> float:
    """Tài sản / nợ sau khi giá thế chấp giảm `giam`."""
    return ti_le * (1 - giam)


print("tài sản trên nợ sau khi giá thế chấp giảm")
print("tỉ lệ thế chấp    giảm 10%  giảm 30%  giảm 50%")
for t in (1.1, 1.5, 2.0):
    print(f"{t:14.0%}", *(f"{the_chap(t, g):9.0%}"
                          for g in (0.1, 0.3, 0.5)))


def thuat_toan(luu_hanh, rut, x=100.0, y=500.0, cung=1000.0, buoc=20):
    """Đổi 1 đồng ổn định lấy lượng token T trị giá 1, bán T trên sàn.

    Sàn tích không đổi giữ x token T và y đơn vị tiền; giá = y / x."""
    thu = 0
    for _ in range(buoc):
        phan = rut / buoc
        t = phan / (y / x)              # phát hành T theo giá hiện tại
        cung += t
        r = y * t / (x + t)             # bán T lấy tiền
        x, y = x + t, y - r
        luu_hanh -= phan
        thu += r
    return thu / rut, y / x, cung, cung * y / x / luu_hanh


print("\nlưu hành 2000, vốn hóa T ban đầu 5000, sàn có 500 tiền")
print("rút   thu được mỗi đồng   giá T   cung T   vốn hóa T / lưu hành")
for rut in (50, 100, 200, 300, 400):
    a, g, c, v = thuat_toan(2000, rut)
    print(f"{rut:4} {a:18.3f} {g:7.3f} {c:8.0f} {v:12.2f}")
