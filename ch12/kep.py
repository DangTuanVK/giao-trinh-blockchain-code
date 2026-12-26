"""Giao dịch kẹp trên hợp đồng San."""
import sys

sys.path.insert(0, "ch12")
from san import dung

from minichain.tai_chinh import ra_san

A, B, K = "a1" * 20, "b2" * 20, "e5" * 20       # nạp, nạn nhân, kẻ kẹp
X0, Y0 = 1_000_000, 4_000_000


def toi_da(v: int, it_nhat: int) -> int:
    """Lượng y lớn nhất kẻ kẹp mua trước mà nạn nhân vẫn khớp."""
    lo, hi = 0, 10**6
    while lo < hi:
        t = (lo + hi + 1) // 2
        x = ra_san(Y0, X0, t)
        ok = ra_san(Y0 + t, X0 - x, v) >= it_nhat
        lo, hi = (t, hi) if ok else (lo, t - 1)
    return lo


def kep(v: int, dung_sai: float) -> tuple:
    """Nạn nhân đưa v đơn vị y mua x, chấp nhận trượt `dung_sai`."""
    m, X, Y, s = dung([A, B, K], X0, Y0)
    du_kien = ra_san(Y0, X0, v)
    it_nhat = int(du_kien * (1 - dung_sai))
    t = toi_da(v, it_nhat)
    x0, y0 = X.xem("balanceOf", K), Y.xem("balanceOf", K)
    s.goi(K, "doi", False, t, 0)                # 1. mua trước
    b0 = X.xem("balanceOf", B)
    b = s.goi(B, "doi", False, v, it_nhat)      # 2. lệnh của nạn nhân
    nhan = X.xem("balanceOf", B) - b0
    s.goi(K, "doi", True, X.xem("balanceOf", K) - x0, 0)    # 3. bán sau
    return t, b.ok, du_kien, nhan, Y.xem("balanceOf", K) - y0


print("nạn nhân đưa 80000 y vào sàn (1 triệu x, 4 triệu y)")
print("dung sai  mua trước  dự kiến  nhận được  thiệt hại  lãi kẻ kẹp")
for d in (0.001, 0.005, 0.01, 0.03, 0.05):
    t, ok, dk, n, lai = kep(80_000, d)
    print(f"{d:8.1%} {t:10} {dk:8} {n:10} {(dk - n) * 4:8} y {lai:9} y")
