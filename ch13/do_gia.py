"""Dò giá riêng tư từ mã băm trên khối; giá trị đích lấy từ lab Fabric."""
import json

from minichain.bam import sha256
from minichain.cap_phep import bam_rieng

DICH = "7b7087813f037a12"       # 8 byte đầu, ch13/ket-qua/lab_khoi.txt


def do(dich: bytes, toi_da: int):
    """Thử lần lượt mọi giá, dừng khi trùng mã băm."""
    for g in range(1, toi_da + 1):
        if sha256(b'{"gia":%d}' % g).startswith(dich):
            return g
    return None


bk, bg = bam_rieng("LO01", b'{"gia":100}')
print("băm khóa LO01 :", bk.hex()[:16])
print("băm giá trị   :", bg.hex()[:16], "trùng với lab:", bg.hex()[:16] == DICH)
print("dò được giá   :", do(bytes.fromhex(DICH), 10**6), "sau 100 lần thử")
_, b2 = bam_rieng("LO01", b'{"gia":734500}')
print("giá 734500    :", do(b2[:8], 10**6), "sau 734500 lần thử")

muoi = sha256(b"muoi cho vi du")[:16].hex()     # thật: ngẫu nhiên 16 byte
co_muoi = json.dumps({"gia": 100, "muoi": muoi}, separators=(",", ":"))
_, b3 = bam_rieng("LO01", co_muoi.encode())
print("có muối       :", b3.hex()[:16], "->", do(b3[:8], 10**6))
