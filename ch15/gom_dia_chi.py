"""Gom địa chỉ theo đầu vào chung trên giao dịch sinh ngẫu nhiên."""
import random
from collections import Counter

ng = random.Random(15)
NGUOI, MOI = 200, 10                # 200 người, mỗi người 10 địa chỉ
chu = {(u, i): u for u in range(NGUOI) for i in range(MOI)}


class HopTim:
    def __init__(self, ds):
        self.cha = {x: x for x in ds}

    def tim(self, x):
        while self.cha[x] != x:
            self.cha[x] = self.cha[self.cha[x]]
            x = self.cha[x]
        return x

    def hop(self, x, y):
        self.cha[self.tim(x)] = self.tim(y)


def chay(so_gd: int, ti_le_tron: float) -> tuple:
    """Mỗi giao dịch gộp 2-3 đầu vào của một người; một phần là giao dịch
    trộn, gộp đầu vào của 5 người khác nhau."""
    h = HopTim(chu)
    for _ in range(so_gd):
        if ng.random() < ti_le_tron:
            vao = [(u, ng.randrange(MOI)) for u in ng.sample(range(NGUOI), 5)]
        else:
            u = ng.randrange(NGUOI)
            vao = [(u, i) for i in ng.sample(range(MOI), ng.randint(2, 3))]
        for x in vao[1:]:
            h.hop(vao[0], x)
    cum = Counter(h.tim(x) for x in chu)
    sai = {}
    for x in chu:
        sai.setdefault(h.tim(x), set()).add(chu[x])
    return len(cum), max(cum.values()), sum(len(s) > 1 for s in sai.values())


print("2000 địa chỉ của 200 người")
print("giao dịch  trộn   số cụm  cụm lớn nhất  cụm gộp nhầm người")
for gd, t in ((0, 0), (200, 0), (1000, 0), (3000, 0), (3000, .01), (3000, .05)):
    print("%9d  %3.0f%%  %7d  %12d  %18d" % (gd, 100 * t, *chay(gd, t)))
