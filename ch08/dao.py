"""Mục tiêu, kiểm bằng chứng công việc trên khối thật, phân phối số lần thử."""
import hashlib
import random

from minichain.bam import sha256d
from minichain.pow import cong, giai_nen, nen


def tieu_de(pb, truoc, goc, luc, nbits, nonce) -> bytes:
    return (pb.to_bytes(4, "little") + bytes.fromhex(truoc)[::-1]
            + bytes.fromhex(goc)[::-1] + luc.to_bytes(4, "little")
            + nbits.to_bytes(4, "little") + nonce.to_bytes(4, "little"))


KHOI = {
    "khối gốc": (1, "00" * 32, "4a5e1e4baab89f3a32518a88c31bc87f618f7667"
                 "3e2cc77ab2127b7afdeda33b", 1231006505, 0x1D00FFFF,
                 2083236893),
    "981649": (537034752, "0000000000000000000204cf0202529cd68aa7ce17fa9b"
               "7af97d27faaa9f4d83", "96eeb46ac297d3d3ba1dd2713f946e5c90b85"
               "10d79aec79353b53afeef8a3226", 1798263196, 0x17021709,
               1805056317)}
T1 = giai_nen(0x1D00FFFF)
for ten, x in KHOI.items():
    y = int.from_bytes(sha256d(tieu_de(*x)), "little")
    T = giai_nen(x[4])
    assert nen(T) == x[4]
    print(f"{ten}: mã {y:064x}")
    print(f"  T = {T:064x}  hợp lệ: {y <= T}")
    print(f"  độ khó {T1 / T:.4g}, công {cong(T):.4g}, "
          f"sức băm ở nhịp 600 s: {cong(T) / 600 / 1e18:.4g} EH/s")

# đào nhiều tiêu đề khác nhau với mục tiêu dễ: mỗi lần thử đạt 1/256
rng, so = random.Random(8), []
for _ in range(16000):
    dau, n = rng.getrandbits(256).to_bytes(32, "big"), 1
    while hashlib.sha256(dau + n.to_bytes(8, "big")).digest()[0]:
        n += 1
    so.append(n)
print(f"16000 lần đào, xác suất 1/256: trung bình {sum(so) / 16000:.1f} lần thử")
for k in (1, 2, 3):
    print(f"  quá {k} lần trung bình: "
          f"{sum(n > 256 * k for n in so) / 16000:.4f}"
          f" (lý thuyết {(255 / 256) ** (256 * k):.4f})")
tre = [n - 256 for n in so if n > 256]
print(f"  đã thử 256 lần chưa được: còn trung bình {sum(tre)/len(tre):.1f}")
