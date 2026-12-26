"""Đồng thuận Byzantine ba pha cho một quyết định, có đổi lượt (kiểu PBFT)."""
from minichain.mang import Mang


class NutBFT:
    def __init__(self, mang, i, n, gia_tri, cho=lambda luot: 1000):
        self.mang, self.i, self.n = mang, i, n
        self.f = (n - 1) // 3
        self.Q = -(-(n + self.f + 1) // 2)
        self.gia_tri, self.cho = gia_tri, cho
        self.luot, self.khoa, self.chot = 0, (-1, None), None
        self.phieu, self.da_gui = {}, set()
        mang.nut[i] = self

    def phat(self, loai, dl) -> None:
        """Gửi một lần cho mọi nút, kể cả chính mình."""
        if (loai, dl[0]) not in self.da_gui:
            self.da_gui.add((loai, dl[0]))
            for j in range(self.n):
                if j != self.i:
                    self.mang.gui(self.i, j, loai, dl)
            self.nhan(self.i, loai, dl)

    def bat_dau(self) -> None:
        if self.i == 0:
            self.phat("đề xuất", (0, self.gia_tri, ()))
        self._hen()

    def _hen(self) -> None:
        luot = self.luot
        self.mang.hen(self.cho(luot), lambda: self._het_gio(luot))

    def _het_gio(self, luot) -> None:
        if self.chot is None and self.luot == luot:
            self._doi(luot + 1)

    def _doi(self, luot) -> None:
        self.luot = luot
        self.phat("đổi lượt", (luot, self.khoa))
        self._hen()

    def nhan(self, tu, loai, dl) -> None:
        luot = dl[0]
        if loai == "đề xuất":
            if (tu == luot % self.n and luot == self.luot
                    and self._hop(dl)):
                self.phat("chuẩn bị", (luot, dl[1]))
            return
        o = self.phieu.setdefault((loai, luot), {})
        o.setdefault(tu, dl[1])             # mỗi nút tính một phiếu
        dong = [t for t, v in o.items() if v == dl[1]]
        du = len(dong) >= self.Q
        if loai == "chuẩn bị" and du and luot == self.luot:
            self.khoa = (luot, dl[1])
            self.phat("cam kết", (luot, dl[1]))
        elif loai == "cam kết" and du:
            if self.chot is None:
                self.chot = (self.mang.t, luot, dl[1])
        elif loai == "đổi lượt":
            if luot > self.luot and len(o) > self.f:
                self._doi(luot)         # f + 1 nút: có nút đúng yêu cầu
            if luot % self.n == self.i and len(o) >= self.Q:
                cc = tuple(sorted(o.items()))
                cao = max(cc, key=lambda x: x[1][0])[1]
                v = cao[1] if cao[0] >= 0 else self.gia_tri
                self.phat("đề xuất", (luot, v, cc))

    def _hop(self, dl) -> bool:
        """Đề xuất ở lượt sau phải theo giá trị khóa cao nhất đã nộp."""
        luot, v, cc = dl
        if luot == 0:
            return True
        cao = max((x for _, x in cc), key=lambda x: x[0],
                  default=(-1, None))
        return len(cc) >= self.Q and (cao[0] < 0 or cao[1] == v)


def cum(n, tre=lambda a, b, r: 50, cho=lambda luot: 1000):
    m = Mang(tre=tre)
    ds = [NutBFT(m, i, n, "abcdefghijklm"[i], cho) for i in range(n)]
    return m, ds


def ket_qua(ds) -> dict:
    return {x.i: x.chot for x in ds}


if __name__ == "__main__":
    for n in (4, 7, 10, 13):
        m, ds = cum(n)
        for x in ds:
            x.bat_dau()
        m.chay(900)
        assert len({x.chot for x in ds}) == 1
        print(f"n = {n}: chốt {ds[0].chot}, {sum(m.dem.values())} thông điệp")

    m, ds = cum(4)                          # nút 0 đề xuất hai giá trị
    for j, v in ((1, "a"), (2, "a"), (3, "b")):
        m.gui(0, j, "đề xuất", (0, v, ()))
    ds[0].nhan = lambda *x: None            # sau đó im lặng
    for x in ds[1:]:
        x._hen()
    m.chay(5000)
    print("lãnh đạo gửi hai giá trị:", ket_qua(ds[1:]))

    m, ds = cum(4)                          # a được khóa ở nút 1, sau đó mất tin
    m.cat = lambda a, b: m.t >= 100 and m.t < 1000 and b != 1
    for x in ds:
        x.bat_dau()
    m.chay(990)
    print("trước khi đổi lượt: khóa", [x.khoa for x in ds],
          "| chốt", [x.chot is not None for x in ds])
    m.chay(5000)
    print("sau khi đổi lượt:", ket_qua(ds))
