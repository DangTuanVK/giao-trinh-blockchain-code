"""Quyết toán gộp tức thời và gỡ tắc nghẽn bằng bù trừ đa phương."""
import random


def tung_lenh(du: dict, hang: list) -> list:
    """Thực hiện lần lượt lệnh nào đủ tiền; trả về các lệnh còn chờ."""
    doi = True
    while doi:
        doi, con = False, []
        for a, b, so in hang:
            if du[a] >= so:
                du[a] -= so
                du[b] += so
                doi = True
            else:
                con.append((a, b, so))
        hang = con
    return hang


def bu_tru(du: dict, hang: list) -> tuple:
    """Tập lệnh quyết toán cùng lúc được mà không số dư nào âm."""
    chon = list(hang)
    while chon:
        sau = dict(du)
        for a, b, so in chon:
            sau[a] -= so
            sau[b] += so
        am = [x for x in sau if sau[x] < 0]
        if not am:
            return sau, chon
        # bên thiếu nhiều nhất hoãn lệnh trả tới sau cùng của mình
        x = min(am, key=lambda t: sau[t])
        chon.pop(max(i for i, l in enumerate(chon) if l[0] == x))
    return dict(du), []


def mo_phong(von: int, gop: bool, hat: int) -> float:
    """Tỉ lệ giá trị quyết toán được: 12 ngân hàng, 300 lệnh, 10 đợt."""
    ng = random.Random(hat)
    du, hang, tong = {i: von for i in range(12)}, [], 0
    for _ in range(10):
        for _ in range(30):
            a, b = ng.sample(range(12), 2)
            hang.append((a, b, ng.randint(1, 100)))
            tong += hang[-1][2]
        hang = tung_lenh(du, hang)
        if gop:
            du, chon = bu_tru(du, hang)
            for l in chon:
                hang.remove(l)
    return 1 - sum(l[2] for l in hang) / tong


if __name__ == "__main__":
    du = {x: 10 for x in "ABCD"}
    lenh = [("A", "B", 50), ("B", "C", 60), ("C", "D", 55), ("D", "A", 52)]
    print("từng lệnh:", len(lenh) - len(tung_lenh(dict(du), lenh)), "trên 4 lệnh")
    sau, chon = bu_tru(du, lenh)
    print("bù trừ   :", len(chon), "trên 4 lệnh, số dư sau", sau)
    lenh2 = lenh[:1] + [("B", "C", 75)] + lenh[2:]
    print("B trả 75 :", bu_tru(du, lenh2))
    print("\nvốn mỗi ngân hàng   từng lệnh   có bù trừ (trung bình 40 lần)")
    for von in (25, 50, 100, 200, 400):
        r = [sum(mo_phong(von, g, h) for h in range(40)) / 40 for g in (0, 1)]
        print(f"{von:10} {r[0]:18.1%} {r[1]:11.1%}")
