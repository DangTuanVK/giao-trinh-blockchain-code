"""Các hàm băm dùng chung (Chương 2)."""
import hashlib


def sha256(m: bytes) -> bytes:
    return hashlib.sha256(m).digest()


def sha256d(m: bytes) -> bytes:
    """SHA-256 hai lần, như Bitcoin."""
    return sha256(sha256(m))


# --- Keccak-256 của Ethereum: khác SHA3-256 của hashlib ở byte đệm ---
_VONG = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A,
         0x8000000080008000, 0x000000000000808B, 0x0000000080000001,
         0x8000000080008081, 0x8000000000008009, 0x000000000000008A,
         0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
         0x000000008000808B, 0x800000000000008B, 0x8000000000008089,
         0x8000000000008003, 0x8000000000008002, 0x8000000000000080,
         0x000000000000800A, 0x800000008000000A, 0x8000000080008081,
         0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
_M = (1 << 64) - 1


def _quay(x: int, k: int) -> int:
    k %= 64
    return ((x << k) | (x >> (64 - k))) & _M


def _hoan_vi(a: list) -> list:
    for hang_so in _VONG:
        c = [a[x] ^ a[x+5] ^ a[x+10] ^ a[x+15] ^ a[x+20] for x in range(5)]
        d = [c[(x-1) % 5] ^ _quay(c[(x+1) % 5], 1) for x in range(5)]
        a = [a[i] ^ d[i % 5] for i in range(25)]
        x, y, t = 1, 0, a[1]
        for s in range(1, 25):
            x, y = y, (2*x + 3*y) % 5
            a[x + 5*y], t = _quay(t, s*(s+1)//2), a[x + 5*y]
        a = [a[i] ^ (~a[i - i % 5 + (i+1) % 5] & a[i - i % 5 + (i+2) % 5] & _M)
             for i in range(25)]
        a[0] ^= hang_so
    return a


def bot_bien(m: bytes, phan_biet: int) -> bytes:
    """phan_biet = 0x01: Keccak-256; 0x06: SHA3-256."""
    r = 136
    p = bytearray(m + bytes([phan_biet]))
    p += bytes(-len(p) % r)
    p[-1] ^= 0x80
    a = [0] * 25
    for dau in range(0, len(p), r):
        for i in range(r // 8):
            a[i] ^= int.from_bytes(p[dau+8*i:dau+8*i+8], "little")
        a = _hoan_vi(a)
    return b"".join(v.to_bytes(8, "little") for v in a[:4])


def keccak256(m: bytes) -> bytes:
    return bot_bien(m, 0x01)
