"""Tiêu đề khối gốc của Bitcoin: 80 byte, sáu trường, và mã băm."""
import time

from minichain.bam import sha256d

TRUONG = [("nVersion", 4), ("hashPrevBlock", 32), ("hashMerkleRoot", 32),
          ("nTime", 4), ("nBits", 4), ("nNonce", 4)]


def tieu_de(ver, truoc, merkle, t, bits, nonce) -> bytes:
    le = lambda n: n.to_bytes(4, "little")
    return (le(ver) + bytes.fromhex(truoc)[::-1] + bytes.fromhex(merkle)[::-1]
            + le(t) + le(bits) + le(nonce))


def ma(h: bytes) -> str:
    return sha256d(h)[::-1].hex()


k0 = tieu_de(1, "00" * 32,
             "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
             1231006505, 0x1D00FFFF, 2083236893)

i = 0
for ten, dai in TRUONG:
    h = k0[i:i+dai].hex()
    print(f"{i:>3} {dai:>3}  {ten:<15} {h if dai == 4 else h[:16] + '...' + h[-8:]}")
    i += dai
print("dài", len(k0), "byte; giờ UTC",
      time.strftime("%d/%m/%Y %H:%M:%S", time.gmtime(1231006505)))
print("mã băm khối 0:", ma(k0))
sua = bytearray(k0); sua[36] ^= 1
print("đổi một bit của gốc Merkle:", ma(bytes(sua))[:32] + "...")
nam = 365.25 * 24 * 6
print(f"một năm: {nam:.0f} khối, {nam * 80 / 1e6:.1f} MB tiêu đề")
