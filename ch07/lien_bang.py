"""Bỏ phiếu liên bang: bỏ phiếu, chấp nhận, xác nhận trên một mệnh đề."""
from ch07.fba import chan, quorum_lon_nhat


def tien(cau_hinh: dict, bo: dict, nhan: dict, xac: dict, a: str) -> bool:
    """Một bước đồng thời; trả về True nếu có nút đổi bậc."""
    ung_ho = {v for v in cau_hinh if bo.get(v) == a or nhan.get(v) == a}
    da_nhan = {v for v in cau_hinh if nhan.get(v) == a}
    q_ung_ho = quorum_lon_nhat(cau_hinh, ung_ho)
    q_nhan = quorum_lon_nhat(cau_hinh, da_nhan)
    doi = False
    for v in cau_hinh:
        if v not in nhan and (v in q_ung_ho or chan(cau_hinh[v], da_nhan)):
            nhan[v], doi = a, True          # quorum, hoặc tập chặn
        if v not in xac and v in q_nhan:
            xac[v], doi = a, True
    return doi


def chay(cau_hinh: dict, bo: dict, a: str) -> None:
    nhan, xac, buoc = {}, {}, 0
    print(f"  bỏ phiếu: {bo}")
    while tien(cau_hinh, bo, nhan, xac, a):
        buoc += 1
        print(f"  bước {buoc}: chấp nhận {a}: {''.join(sorted(nhan)):<5} "
              f"xác nhận {a}: {''.join(sorted(xac))}")
    if buoc == 0:
        print("  không nút nào chấp nhận được")


if __name__ == "__main__":
    ABCD = tuple("ABCD")
    c = {v: (3, ABCD) for v in ABCD}
    print("bốn nút, 3 trong 4, D bỏ phiếu ngược:")
    chay(c, {"A": "x", "B": "x", "C": "x", "D": "y"}, "x")
    print("phiếu chia đôi:")
    chay(c, {"A": "x", "B": "x", "C": "y", "D": "y"}, "x")
    print("thêm E tin 2 trong {A, B, C}, E bỏ phiếu ngược:")
    chay({**c, "E": (2, ("E", (2, ("A", "B", "C"))))},
         {"A": "x", "B": "x", "C": "x", "D": "x", "E": "y"}, "x")
