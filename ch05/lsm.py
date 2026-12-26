"""Cây hợp nhất theo cấu trúc nhật ký (LSM) và Bucket List của Stellar."""
import random


class LSM:
    """Bảng trong bộ nhớ và các tệp đã sắp, mỗi tầng lớn gấp B lần."""

    def __init__(self, nho=4, B=4):
        self.nho, self.B = nho, B
        self.bang, self.tang = {}, []       # tang[i]: dict đã sắp theo khóa
        self.ghi_dia = 0

    def gan(self, k, v):
        self.bang[k] = v                    # None là dấu xóa
        if len(self.bang) == self.nho:
            self._day(0, self.bang)
            self.bang = {}

    def _day(self, i, moi):
        """Hợp nhất dữ liệu mới vào tầng i; tràn thì đẩy xuống tầng dưới."""
        if i == len(self.tang):
            self.tang.append({})
        gop = {**self.tang[i], **moi}       # bản mới đè bản cũ
        if i == len(self.tang) - 1:         # tầng cuối: bỏ dấu xóa
            gop = {k: v for k, v in gop.items() if v is not None}
        self.ghi_dia += len(gop)
        if len(gop) > self.nho * self.B ** (i + 1):
            self.tang[i] = {}
            self._day(i + 1, gop)
        else:
            self.tang[i] = dict(sorted(gop.items()))

    def lay(self, k):
        """Tìm từ mới tới cũ; trả về (giá trị, số nơi đã tra)."""
        for j, noi in enumerate([self.bang] + self.tang):
            if k in noi:
                return noi[k], j + 1
        return None, len(self.tang) + 1


def nua(i):                                  # nửa kích thước của tầng i
    return 2 ** (2*i + 1)


def tang_doi(so: int) -> list:
    """Các tầng của Bucket List đẩy dữ liệu xuống ở sổ cái số `so`."""
    return [i for i in range(10) if so % nua(i) == 0]


if __name__ == "__main__":
    d = LSM()
    for i, (k, v) in enumerate([("An", 100), ("Bình", 20), ("Chi", 0), ("Dũng", 7),
                                ("An", 69), ("Bình", 50), ("Chi", 1), ("Dũng", None),
                                ("An", 60)]):
        d.gan(k, v)
    print("bộ nhớ", d.bang, "| tầng", d.tang)
    print("An:", d.lay("An"), "| Bình:", d.lay("Bình"), "| Dũng:", d.lay("Dũng"))

    rnd, d = random.Random(1), LSM(nho=100, B=10)
    N = 100_000
    for _ in range(N):
        d.gan(rnd.randrange(20_000), 1)
    print(f"{N} lần ghi vào 20000 khóa: các tầng {[len(t) for t in d.tang]},",
          f"mỗi bản ghi được viết xuống đĩa {d.ghi_dia / N:.1f} lần")

    print("Bucket List, tầng i đổi mỗi", [nua(i) for i in range(6)], "sổ cái")
    for so in (1, 2, 8, 32, 128):
        print(f"  sổ cái {so:>3}: đẩy từ tầng {tang_doi(so)}")
    T = 5
    print("  tầng 9 đổi sau", nua(9), "sổ cái, khoảng", round(nua(9) * T / 86400), "ngày")
