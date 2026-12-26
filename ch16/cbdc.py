"""Tiền kỹ thuật số hai tầng: hạn mức nắm giữ và chuyển tự động với tài khoản
ngân hàng. Dùng để đo lượng tiền gửi rời ngân hàng khi có hoảng loạn."""


class HaiTang:
    def __init__(self, tien_gui: dict, han_muc: int):
        self.gui, self.vi, self.han = dict(tien_gui), {t: 0 for t in tien_gui}, han_muc

    def nap(self, ai: str, so: int) -> int:
        """Đổi tiền gửi lấy tiền kỹ thuật số, không vượt hạn mức."""
        so = min(so, self.gui[ai], self.han - self.vi[ai])
        self.gui[ai] -= so
        self.vi[ai] += so
        return so

    def tra(self, tu: str, toi: str, so: int) -> str:
        """Ví thiếu thì rút từ tiền gửi; ví nhận tràn thì phần dư vào tiền gửi."""
        if self.vi[tu] + self.gui[tu] < so:
            return "từ chối"
        tu_vi = min(so, self.vi[tu])
        self.vi[tu] -= tu_vi
        self.gui[tu] -= so - tu_vi
        vao_vi = min(so, self.han - self.vi[toi])
        self.vi[toi] += vao_vi
        self.gui[toi] += so - vao_vi
        return "%d từ ví, %d từ tiền gửi; bên nhận: %d vào ví, %d vào tiền gửi" % (
            tu_vi, so - tu_vi, vao_vi, so - vao_vi)

    def tong(self) -> int:
        return sum(self.gui.values()) + sum(self.vi.values())


if __name__ == "__main__":
    h = HaiTang({"An": 100, "Bình": 20, "Chi": 0}, han_muc=30)
    print("An nạp 50, được", h.nap("An", 50), "do hạn mức 30")
    print("An trả Bình 45:", h.tra("An", "Bình", 45))
    print("ví", h.vi, "| tiền gửi", h.gui, "| tổng", h.tong())

    # 1000 người, tiền gửi phân bố lệch: người thứ i có 200000 // i
    ds = {i: 200000 // i for i in range(1, 1001)}
    tong = sum(ds.values())
    print("\ntổng tiền gửi %d; mọi người rút tối đa:" % tong)
    for han in (100, 300, 1000, 3000, 10**9):
        h = HaiTang(ds, han)
        roi = sum(h.nap(i, ds[i]) for i in ds)
        print("  hạn mức %10d: %7d rời ngân hàng (%4.1f%%), ngân hàng còn %7d"
              % (han, roi, 100 * roi / tong, sum(h.gui.values())))
