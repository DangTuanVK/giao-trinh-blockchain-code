"""Băm cộng dồn trên tập (ý tưởng LtHash), bản thu nhỏ 4 tọa độ 16 bit."""
import struct
from minichain.bam import sha256


def h(tk: str, so_du: int) -> tuple:
    return struct.unpack("<4H", sha256(f"{tk}:{so_du}".encode())[:8])


def cong(u, v, dau=1):
    return tuple((x + dau * y) % 65536 for x, y in zip(u, v))


tap = {"An": 100, "Bình": 20, "Chi": 0}
L = (0, 0, 0, 0)
for k, v in tap.items():
    print(k, v, h(k, v)); L = cong(L, h(k, v))
print("tổng:", L)
moi = L
for k, cu, m in (("An", 100, 30), ("Bình", 20, 90)):       # An trả Bình 70
    moi = cong(cong(moi, h(k, cu), -1), h(k, m))
lai = (0, 0, 0, 0)
for k, v in {"Chi": 0, "Bình": 90, "An": 30}.items():      # tính lại, thứ tự khác
    lai = cong(lai, h(k, v))
print("cập nhật:", moi, " tính lại từ đầu:", lai, moi == lai)
