"""Giới hạn lượng rút của cầu nối theo thời gian (thùng thẻ có hồi đầy)."""


class GioiHan:
    """Rút tối đa `suc` một lúc, hồi đầy sau `ky` giờ; khoản lớn phải chờ."""
    def __init__(self, suc: float, ky: float, nguong: float, cho: float):
        self.suc, self.ky, self.nguong, self.cho = suc, ky, nguong, cho
        self.con, self.luc, self.hang = suc, 0.0, []

    def rut(self, so: float, gio: float) -> str:
        """Trả về "ngay", "chờ" (khoản lớn) hoặc "hết hạn mức"."""
        self.con = min(self.suc,
                       self.con + self.suc * (gio - self.luc) / self.ky)
        self.luc = gio
        if so > self.nguong:
            self.hang.append((gio + self.cho, so))
            return "chờ"
        if so > self.con:
            return "hết hạn mức"
        self.con -= so
        return "ngay"


def mat(gh: GioiHan, khoan: float, phat_hien: float) -> float:
    """Kẻ có đủ khóa rút liên tục các khoản bằng nhau tới lúc bị phát hiện."""
    tong, gio = 0.0, 0.0
    while gio < phat_hien:
        while gh.rut(khoan, gio) == "ngay":
            tong += khoan
        gio += 0.25
    return tong


if __name__ == "__main__":
    V = 624.0                               # triệu USD, vụ Ronin
    print("tài sản trong cầu:", V, "triệu USD")
    print("hạn mức/ngày  phát hiện sau 1 giờ  24 giờ  144 giờ")
    for ti_le in (0.01, 0.05, 0.10):
        suc = V * ti_le
        kq = [min(V, mat(GioiHan(suc, 24, suc / 10, 24), suc / 100, h))
              for h in (1, 24, 144)]
        print(f"{ti_le:10.0%} " + " ".join(f"{x:12.1f}" for x in kq))
    gh = GioiHan(31.2, 24, 3.12, 24)
    print("\nhạn mức 5%, khoản 2; 5; 2 triệu:",
          [gh.rut(x, 0) for x in (2, 5, 2)])
