"""Số byte mỗi giao dịch của một lô rollup dưới năm cách đăng dữ liệu."""
import random
import zlib

from minichain.tuan_tu import rlp

N, NGUOI = 4000, 3000
ng = random.Random(14)


def byte(n: int) -> bytes:
    return bytes(ng.randrange(256) for _ in range(n))


DIA_CHI = [byte(20) for _ in range(NGUOI)]
TOKEN = [byte(20) for _ in range(40)]
CHUYEN = bytes.fromhex("a9059cbb")          # bộ chọn hàm transfer
nonce = [ng.randrange(200) for _ in range(NGUOI)]


def bac(n: int) -> int:
    """Chỉ số theo phân bố lệch: chỉ số nhỏ được chọn nhiều hơn."""
    return int(n ** ng.random()) - 1


gd = []
for _ in range(N):
    a, b, t = bac(NGUOI), bac(NGUOI), bac(len(TOKEN))
    so = ng.randrange(1, 10_000) * 10**ng.choice((4, 6, 16, 18))
    nonce[a] += 1
    gd.append((a, b, t, so, nonce[a]))


def day_du(g: tuple, ky=True) -> bytes:
    """Giao dịch EIP-1559 gọi transfer(người nhận, số tiền)."""
    a, b, t, so, n = g
    goi = CHUYEN + bytes(12) + DIA_CHI[b] + so.to_bytes(32, "big")
    x = [10, n, 10**6, 10**8, 60_000, TOKEN[t], 0, goi, []]
    # bỏ chữ ký thì phải ghi địa chỉ gửi, vì không còn khôi phục được
    x += [ng.randrange(2), byte(32), byte(32)] if ky else [DIA_CHI[a]]
    return b"\x02" + rlp(x)


def chenh_lech() -> bytes:
    """Chỉ số dư cuối của các ô đã đổi: (token, người) -> 9 byte số dư."""
    o = {}
    for a, b, t, so, _ in gd:
        for i in (a, b):
            o[t, i] = so % 2**72
    return b"".join(bytes([t]) + i.to_bytes(4, "big") + s.to_bytes(9, "big")
                    for (t, i), s in sorted(o.items()))


co_ky = [day_du(g) for g in gd]
bo_ky = [day_du(g, ky=False) for g in gd]
cl = chenh_lech()
print("lô", N, "lệnh chuyển token; byte mỗi giao dịch")
for ten, dai in (
        ("nguyên dạng", sum(map(len, co_ky))),
        ("nén từng giao dịch", sum(len(zlib.compress(x, 9)) for x in co_ky)),
        ("nén cả lô", len(zlib.compress(b"".join(co_ky), 9))),
        ("bỏ chữ ký, nén cả lô", len(zlib.compress(b"".join(bo_ky), 9))),
        ("chênh lệch trạng thái, nén", len(zlib.compress(cl, 9)))):
    print(f"  {ten:28} {dai / N:7.1f}")
print("số ô trạng thái bị đổi:", len(cl) // 14, "cho", 2 * N, "lần ghi")
