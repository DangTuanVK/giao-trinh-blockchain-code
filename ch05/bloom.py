"""Bộ lọc Bloom 2048 bit của tiêu đề Ethereum: thêm, tra, và tỉ lệ báo nhầm."""
import math

from minichain.bam import keccak256

M, K = 2048, 3


def vi_tri(x: bytes) -> list:
    """Ba vị trí bit, lấy từ 11 bit thấp của ba cặp byte đầu."""
    h = keccak256(x)
    return [int.from_bytes(h[i:i+2], "big") % M for i in (0, 2, 4)]


def them(loc: int, x: bytes) -> int:
    for i in vi_tri(x):
        loc |= 1 << i
    return loc


def co_the_co(loc: int, x: bytes) -> bool:
    return all(loc >> i & 1 for i in vi_tri(x))


if __name__ == "__main__":
    print("chủ đề 'Transfer':", vi_tri(keccak256(b"Transfer(address,address,uint256)")))
    print("số mục  bit bật  báo nhầm đo được  công thức")
    for n in (10, 100, 500, 1000):
        loc = 0
        for i in range(n):
            loc = them(loc, b"co%d" % i)
        assert all(co_the_co(loc, b"co%d" % i) for i in range(n))
        nham = sum(co_the_co(loc, b"khong%d" % i) for i in range(3000)) / 3000
        print(f"{n:>6} {bin(loc).count('1'):>8} {nham:>17.4f} "
              f"{(1 - math.exp(-K * n / M)) ** K:>10.4f}")
