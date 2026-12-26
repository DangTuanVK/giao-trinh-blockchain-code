"""Hợp đồng San: nạp, đổi, phí, rút, trượt giá."""
from minichain.abi import HopDong
from minichain.may_ao import MayAo
from minichain.tai_chinh import ra_san

LON = 2**256 - 1


def dung(nguoi: list, x0=10_000, y0=40_000):
    """Sàn có dự trữ (x0, y0) do người đầu tiên nạp."""
    m, A = MayAo(), nguoi[0]
    X, Y = (HopDong(m, "Token", A, 10**12) for _ in range(2))
    s = HopDong(m, "San", A, X.dia_chi, Y.dia_chi)
    for t in (X, Y):
        for p in nguoi:
            t.goi(p, "approve", s.dia_chi, LON)
            if p != A:
                t.goi(A, "transfer", p, 10**6)
    s.goi(A, "nap", x0, y0)
    return m, X, Y, s


if __name__ == "__main__":
    A, B, C = "a1" * 20, "b2" * 20, "c3" * 20
    m, X, Y, s = dung([A, B, C])

    def tt(ten, b=None):
        x, y = s.xem("rx"), s.xem("ry")
        print(f"{ten:22} x={x:6} y={y:6} k={x*y:10} giá={y/x:.4f}"
              + (f" gas={b.gas}" if b else ""))

    tt("A nạp (10000, 40000)")
    print("   cổ phần của A:", s.xem("coPhan", A), "= căn bậc hai của k")
    y0 = Y.xem("balanceOf", B)
    b = s.goi(B, "doi", True, 1000, 0)
    nhan = Y.xem("balanceOf", B) - y0
    assert nhan == ra_san(10_000, 40_000, 1000)
    tt("B bán 1000 x", b)
    print(f"   B nhận {nhan} y, giá trung bình {nhan/1000:.3f}; "
          f"không phí: {ra_san(10_000, 40_000, 1000, 0)}")
    b = s.goi(B, "doi", True, 1000, 3626)
    print("B đòi ít nhất 3626 lần nữa:", s.giai_loi(b.ra))
    b = s.goi(B, "doi", False, nhan, 0)
    tt(f"B bán lại {nhan} y", b)
    print("   B còn lỗ", 10**6 - X.xem("balanceOf", B), "x vì phí")
    b = s.goi(C, "nap", 1000, 4100)
    tt("C nạp (1000, 4100)", b)
    print("   cổ phần của C:", s.xem("coPhan", C), "trên",
          s.xem("tongCoPhan"))
    b = s.goi(A, "rut", s.xem("coPhan", A))
    tt("A rút hết", b)

    print("\nđưa vào (phần dự trữ)   giá trung bình / giá đầu")
    for p in (0.001, 0.01, 0.05, 0.1, 0.5, 1):
        v = int(10**9 * p)
        r = ra_san(10**9, 4 * 10**9, v) / v / 4
        print(f"{p:10.1%} {r:22.4f}")
