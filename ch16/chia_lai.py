"""Trả lãi trái phiếu token cho nhiều người giữ với chi phí hằng số mỗi lần."""
import random

M = 10**12                              # hệ số tỉ lệ để giữ phần lẻ


class TraiPhieu:
    def __init__(self, so_du: dict):
        self.so_du, self.tong = dict(so_du), sum(so_du.values())
        self.tl = 0                     # tổng lãi trên mỗi token, nhân M
        self.moc = {x: 0 for x in so_du}
        self.cho, self.du, self.quy = {}, 0, 0

    def tra_lai(self, so: int) -> None:
        """Nhà phát hành nộp `so`; phần lẻ giữ lại cho kỳ sau."""
        self.quy += so
        them, self.du = divmod(so * M + self.du, self.tong)
        self.tl += them

    def chot(self, x: str) -> None:
        """Ghi nhận lãi của x theo số dư từ lần chốt trước."""
        n = self.so_du.get(x, 0) * (self.tl - self.moc.get(x, 0))
        self.cho[x] = self.cho.get(x, 0) + n
        self.moc[x] = self.tl

    def chuyen(self, a: str, b: str, so: int) -> None:
        assert self.so_du.get(a, 0) >= so
        self.chot(a), self.chot(b)      # phải chốt trước khi đổi số dư
        self.so_du[a] -= so
        self.so_du[b] = self.so_du.get(b, 0) + so

    def nhan(self, x: str) -> int:
        self.chot(x)
        n, self.cho[x] = divmod(self.cho[x], M)
        self.quy -= n
        return n


if __name__ == "__main__":
    t = TraiPhieu({"An": 100, "Bình": 20, "Chi": 0})
    t.tra_lai(600)
    t.chuyen("An", "Chi", 40)
    t.tra_lai(600)
    print("lãi:", {x: t.nhan(x) for x in ("An", "Bình", "Chi")}, "| quỹ", t.quy)
    # đối chiếu với cách duyệt mọi người giữ, dùng phân số đúng
    from fractions import Fraction as F
    ng, lech = random.Random(16), 0
    ten = [f"n{i}" for i in range(30)]
    d = {x: ng.randrange(1000) for x in ten}
    t, dung = TraiPhieu(d), {x: F(0) for x in ten}
    nhan = {x: 0 for x in ten}
    for _ in range(3000):
        if ng.random() < 0.2:
            so = ng.randrange(10**6)
            t.tra_lai(so)
            for x in ten:
                dung[x] += F(so * t.so_du[x], t.tong)
        elif ng.random() < 0.5:
            a, b = ng.sample(ten, 2)
            t.chuyen(a, b, ng.randint(0, t.so_du[a]))
        else:
            x = ng.choice(ten)
            nhan[x] += t.nhan(x)
    for x in ten:
        nhan[x] += t.nhan(x)
        lech = max(lech, abs(float(dung[x] - nhan[x])))
    print("3000 thao tác, 30 người: lệch lớn nhất %.3f đơn vị," % lech,
          "quỹ còn", t.quy)
