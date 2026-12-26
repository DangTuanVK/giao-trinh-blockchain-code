"""Hệ thỏa thuận Byzantine liên bang: quorum, giao quorum, tập chặn."""
from itertools import combinations


def thoa(lat, U: set) -> bool:
    """lat = (ngưỡng, phần tử); phần tử là nút hoặc một ngưỡng lồng."""
    t, ds = lat
    return sum(thoa(x, U) if isinstance(x, tuple) else x in U
               for x in ds) >= t


def quorum_lon_nhat(cau_hinh: dict, U: set) -> set:
    """Loại dần các nút không có lát nằm trong U tới khi ổn định."""
    while True:
        con = {v for v in U if thoa(cau_hinh[v], U)}
        if con == U:
            return U
        U = con


def moi_quorum(cau_hinh: dict) -> list:
    V = sorted(cau_hinh)
    return [set(U) for k in range(1, len(V) + 1) for U in combinations(V, k)
            if quorum_lon_nhat(cau_hinh, set(U)) == set(U)]


def chan(lat, B: set) -> bool:
    """B giao mọi lát, tức các nút ngoài B không đủ lập một lát."""
    def con(x):
        t, ds = x
        return sum(con(y) if isinstance(y, tuple) else y not in B
                   for y in ds) >= t
    return not con(lat)


def giao(cau_hinh: dict) -> tuple:
    """Cặp quorum rời nhau, hoặc None."""
    ds = moi_quorum(cau_hinh)
    return next(((a, b) for a, b in combinations(ds, 2)
                 if not a & b), None)


def bo(cau_hinh: dict, hong: set) -> dict:
    """Xóa các nút hỏng: nút hỏng coi như luôn đồng ý."""
    def xoa(x):
        t, ds = x
        bot = sum(1 for y in ds if not isinstance(y, tuple) and y in hong)
        return (t - bot, tuple(xoa(y) if isinstance(y, tuple) else y
                               for y in ds if isinstance(y, tuple)
                               or y not in hong))
    return {v: xoa(l) for v, l in cau_hinh.items() if v not in hong}


def ten_cap(x) -> str:
    return " và ".join("".join(sorted(s)) for s in x) if x else "không"


if __name__ == "__main__":
    ABCD = tuple("ABCD")
    ch1 = {v: (3, ABCD) for v in ABCD}
    ch2 = {v: (2, ABCD) for v in ABCD}
    ch3 = {**{v: (3, ABCD) for v in ABCD},
           "E": (2, ("E", (2, ("A", "B", "C"))))}
    T = [tuple(t + str(i) for i in (1, 2, 3)) for t in "XYZ"]
    ch4 = {v: (2, tuple((2, t) for t in T)) for t in T for v in t}
    for ten, c in (("3 trong 4", ch1), ("2 trong 4", ch2),
                   ("thêm E", ch3), ("ba tổ chức", ch4)):
        ds = moi_quorum(c)
        nho = min(map(len, ds))
        print(f"{ten:<11} {len(ds):>3} quorum, nhỏ nhất {nho} nút, "
              f"cặp rời nhau: {ten_cap(giao(c))}")
    print("3 trong 4, xóa D hỏng:", ten_cap(giao(bo(ch1, {"D"}))),
          "| xóa C, D hỏng:", ten_cap(giao(bo(ch1, set("CD")))))
    print("tập chặn của A:", [B for k in (1, 2) for B in combinations(ABCD, k)
                              if chan(ch1["A"], set(B))])
    print("tập chặn của E:", [B for k in (1, 2, 3)
                              for B in combinations("ABCDE", k)
                              if chan(ch3["E"], set(B))
                              and not any(chan(ch3["E"], set(c))
                                          for c in combinations(B, k - 1))])
    X1 = [B for B in combinations(sorted(ch4), 4) if chan(ch4["X1"], set(B))]
    print("ba tổ chức, tập chặn 4 nút của X1:", X1[0], "và", len(X1) - 1,
          "tập khác; mất cả tổ chức Z:",
          len(quorum_lon_nhat(ch4, set(ch4) - set(T[2]))), "nút vẫn lập quorum")
