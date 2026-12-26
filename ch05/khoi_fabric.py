"""Mã băm khối của Fabric: SHA-256 trên cấu trúc DER ba trường."""
from minichain.bam import sha256


def der(the: int, b: bytes) -> bytes:
    assert len(b) < 128
    return bytes([the, len(b)]) + b


def ma_khoi(so: int, truoc: bytes, bam_dl: bytes) -> bytes:
    n = so.to_bytes(so.bit_length() // 8 + 1, "big")
    return sha256(der(0x30, der(2, n) + der(4, truoc) + der(4, bam_dl)))


def bam_du_lieu(gds) -> bytes:
    return sha256(b"".join(gds))            # nối phẳng, không phải cây


d0 = bam_du_lieu([b"tx0", b"tx1"])
h0 = ma_khoi(0, b"", d0)
h1 = ma_khoi(1, h0, bam_du_lieu([b"tx2"]))
print("DataHash_0 =", d0.hex()[:16], "\nH_0        =", h0.hex()[:16],
      "\nH_1        =", h1.hex()[:16])
print("nối phẳng [ab, c] và [a, bc] trùng nhau:",
      bam_du_lieu([b"ab", b"c"]) == bam_du_lieu([b"a", b"bc"]))
