"""Giao thức có lãnh đạo gom phiếu: hai vòng, ba vòng và khóa bị giấu."""


class NutHS:
    def __init__(self, ten, gia_tri):
        self.ten, self.gia_tri = ten, gia_tri
        self.cc = (-1, None)                # chứng chỉ chuẩn bị cao nhất
        self.khoa = (-1, None)              # chứng chỉ đang khóa
        self.chot = None

    def dong_y(self, x, cc) -> bool:
        """Theo khóa của mình, hoặc theo chứng chỉ mới hơn khóa."""
        return (self.khoa[0] < 0 or x == self.khoa[1]
                or cc[0] > self.khoa[0])


def luot(ds, v, ld, nghe, nhan, ba_vong, bo_phieu):
    """Chạy lượt v. nghe: các nút lãnh đạo chờ tin đổi lượt; nhan: các nút
    nhận được chứng chỉ chuẩn bị; bo_phieu: các nút có gửi phiếu."""
    Q = 2 * ((len(ds) - 1) // 3) + 1
    cc = max((ds[i].cc for i in nghe), key=lambda c: c[0])
    x = cc[1] if cc[0] >= 0 else ds[ld].gia_tri
    phieu = [i for i in bo_phieu if ds[i].dong_y(x, cc)]
    kq = f"đề xuất {x}, chứng chỉ kèm {cc}, phiếu {phieu}"
    if len(phieu) < Q:
        return kq + ": không đủ"
    for i in nhan:
        ds[i].cc = (v, x)
        if not ba_vong:
            ds[i].khoa = (v, x)
    da = [i for i in nhan if i in bo_phieu]
    if ba_vong and len(da) >= Q:             # chứng chỉ thứ hai mới tạo khóa
        for i in nhan:
            ds[i].khoa = (v, x)
    if len(da) >= Q:
        for i in nhan:
            ds[i].chot = x
        return kq + ": quyết định " + x
    return kq + f": chỉ nút {nhan[0]} có"


def cum():
    return [NutHS(i, "abcd"[i]) for i in range(4)]


if __name__ == "__main__":
    print("nút 3 gian dối; chứng chỉ của lượt 0 chỉ lãnh đạo 0 có")
    for ba, nghe, ten in (
            (False, (1, 2, 3), "hai vòng phiếu, lãnh đạo không chờ"),
            (False, (0, 1, 2), "hai vòng phiếu, lãnh đạo chờ đủ"),
            (True, (1, 2, 3), "ba vòng phiếu, lãnh đạo không chờ")):
        ds = cum()
        luot(ds, 0, 0, (0, 1, 2), (0,), ba, (0, 1, 2))
        print(f"{ten}: khóa của nút 0 là {ds[0].khoa}")
        print("  lượt 1:", luot(ds, 1, 1, nghe, (0, 1, 2), ba, (0, 1, 2)))
    print("hai vòng phiếu, nút 3 bỏ phiếu muộn, lặp lại:")
    ds = cum()
    luot(ds, 0, 0, (0, 1, 2), (0,), False, (0, 1, 2))
    for v in (1, 2, 4, 5, 6):               # lượt 3 do nút 3 giữ, bỏ trống
        ld = v % 4
        nghe = {0: (0, 1, 3), 1: (1, 2, 3), 2: (0, 2, 3)}[ld]
        print(f"  lượt {v}:", luot(ds, v, ld, nghe, (ld,), False,
                                   (0, 1, 2, 3)))
    assert all(x.chot is None for x in ds)
    print("n    Q    thông điệp: ba pha mọi cặp, qua lãnh đạo"
          "    chữ ký khi đổi lượt: kèm bằng chứng, một chứng chỉ")
    for n in (4, 31, 100, 301):
        Q = 2 * ((n - 1) // 3) + 1
        print(f"{n:<4} {Q:<4} {(n - 1) * (2 * n + 1):>10} {8 * (n - 1):>8}"
              f" {Q * (Q + 1) * (n - 1):>14} {n - 1:>6}")
