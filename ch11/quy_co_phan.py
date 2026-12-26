"""Quỹ cổ phần: lỗi làm tròn khi quỹ rỗng và cách dùng phần ảo."""
from minichain.abi import HopDong
from minichain.may_ao import MayAo

A, C = "a1" * 20, "c3" * 20         # nạn nhân, kẻ tấn công


def chay(ao: int, tang: int, gui: int):
    m = MayAo()
    t = HopDong(m, "Token", C, 10**9)
    q = HopDong(m, "QuyCoPhan", C, t.dia_chi, ao)
    t.goi(C, "transfer", A, gui)
    for x in (A, C):
        t.goi(x, "approve", q.dia_chi, 2**256 - 1)
    q.goi(C, "gui", 1)                      # 1. mua một cổ phần
    t.goi(C, "transfer", q.dia_chi, tang)   # 2. tặng thẳng cho quỹ
    q.goi(A, "gui", gui)                    # 3. nạn nhân gửi tiền
    cp = q.xem("coPhan", A)
    truoc = t.xem("balanceOf", C)
    q.goi(C, "rut", q.xem("coPhan", C))     # 4. rút
    lai = t.xem("balanceOf", C) - truoc - tang - 1
    q.goi(A, "rut", cp)
    return cp, lai, t.xem("balanceOf", A) - gui


print("phần ảo  tặng  nạn nhân gửi  cổ phần  lãi kẻ tấn công  nạn nhân")
for ao, tang, gui in ((0, 1000, 1000), (0, 1000, 1999), (0, 1000, 5000),
                      (1000, 1000, 1000), (1000, 1000, 1999)):
    cp, lai, a = chay(ao, tang, gui)
    print(f"{ao:7} {tang:5} {gui:13} {cp:8} {lai:16} {a:9}")
