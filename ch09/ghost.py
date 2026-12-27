"""Chuỗi dài nhất và LMD-GHOST trên cùng một cây khối; giữ lại khối."""
CHA = {"K1": "G", "L1": "K1", "L2": "L1", "L3": "L2",
       "M1": "K1", "N1": "M1", "N2": "M1"}
CO_PHAN = {"A": 30, "B": 25, "C": 20, "D": 15, "E": 10}


def duong(x: str) -> list:
    return [x] + (duong(CHA[x]) if x in CHA else [])


def trong_so(cha, phieu, cong=None) -> dict:
    """Phiếu cho một khối được tính cho mọi tổ tiên của khối đó."""
    w = {}
    for v, x in phieu.items():
        while x is not None:
            w[x] = w.get(x, 0) + CO_PHAN[v]
            x = cha.get(x)
    if cong:                                # khối đúng hạn được cộng thêm
        x, them = cong
        while x is not None:
            w[x], x = w.get(x, 0) + them, cha.get(x)
    return w


def ghost(cha, phieu, goc="G", cong=None) -> list:
    w, x, ra = trong_so(cha, phieu, cong), goc, [goc]
    while True:
        con = [m for m, c in cha.items() if c == x]
        if not con:
            return ra
        x = max(con, key=lambda m: (w.get(m, 0), m))
        ra.append(x)


phieu = {"A": "N1", "B": "N2", "C": "L3", "D": "N1", "E": "L1"}
print("phiếu:", phieu)
print("trọng số:", dict(sorted(trong_so(CHA, phieu).items())))
print("chuỗi dài nhất:", max(CHA, key=lambda x: len(duong(x))),
      "| GHOST:", " -> ".join(ghost(CHA, phieu)))
phieu["A"] = "L3"                           # A bỏ phiếu lại
print("A chuyển sang L3:", " -> ".join(ghost(CHA, phieu)))

# E giữ khối X của slot 2, công bố khi khối trung thực Y của slot 3 ra đời
cha = {"N": "G", "X": "N", "Y": "N"}
phieu = {"A": "N", "B": "N", "C": "N", "D": "N", "E": "X"}
print("giữ lại khối, không cộng điểm:", " -> ".join(ghost(cha, phieu)))
print("cộng 40% cho khối đúng hạn Y  :",
      " -> ".join(ghost(cha, phieu, cong=("Y", 40))))
