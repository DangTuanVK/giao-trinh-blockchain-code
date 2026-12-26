"""Tìm tuyến Lightning từ người nhận về người gửi, theo phí và xác suất."""
import heapq
from math import log

# (từ, tới): dung lượng (sat), phí gốc (msat), phí tỉ lệ (phần triệu), hạn
KENH = {
    ("An", "Bình"): (2_000_000, 0, 0, 40),
    ("An", "Giang"): (5_000_000, 0, 0, 40),
    ("Bình", "Dung"): (900_000, 0, 50, 40),
    ("Dung", "Chi"): (900_000, 0, 50, 40),
    ("Bình", "Em"): (4_000_000, 1000, 300, 80),
    ("Giang", "Em"): (8_000_000, 1000, 100, 40),
    ("Em", "Chi"): (6_000_000, 1000, 500, 80),
}


def qua(dl: int, v: int) -> float:
    """Xác suất kênh dung lượng dl (sat) chuyển được v (msat)."""
    s = -(-v // 1000)
    return (dl + 1 - s) / (dl + 1) if s <= dl else 0.0


def tim_tuyen(kenh: dict, gui: str, nhan: str, v: int, phat: float):
    """Trả về (phí msat, xác suất, tuyến); phat: msat cho mỗi đơn vị -ln P."""
    vao = {}
    for (a, b), k in kenh.items():
        vao.setdefault(b, []).append((a, k))
    hang, xong = [(0.0, nhan, v, 1.0, (nhan,))], set()
    while hang:
        gia, x, can, p, tuyen = heapq.heappop(hang)
        if x == gui:
            return can - v, p, tuyen
        if x in xong:
            continue
        xong.add(x)
        for a, (dl, co_so, ti_le, _) in vao.get(x, []):
            q = qua(dl, can)
            if a in xong or q == 0:
                continue
            # a chuyển `can` cho x; phí của a cộng vào số tiền a phải nhận
            phi = 0 if a == gui else co_so + can * ti_le // 10**6
            heapq.heappush(hang, (gia + phi - phat * log(q), a, can + phi,
                                  p * q, (a,) + tuyen))
    return None


if __name__ == "__main__":
    for v in (50_000, 500_000):
        print(f"chuyển {v} sat")
        for phat in (0, 100_000, 1_000_000):
            phi, p, t = tim_tuyen(KENH, "An", "Chi", v * 1000, phat)
            print(f"  phạt {phat:9,} msat: phí {phi / 1000:6.1f} sat, "
                  f"P = {p:.3f}, {' > '.join(t)}")
