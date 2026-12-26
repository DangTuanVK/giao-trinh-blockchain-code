"""Proof of History thu nhỏ: sinh tuần tự, kiểm theo đoạn độc lập."""
import hashlib
import time


def bam(h: bytes, n: int) -> bytes:
    for _ in range(n):
        h = hashlib.sha256(h).digest()
    return h


def sinh(h: bytes, su_kien: dict, tong: int, buoc: int) -> list:
    """Mục (số lần băm, mã, sự kiện); mục rỗng cách nhau `buoc` lần băm."""
    ra, truoc = [], 0
    for i in sorted(set(su_kien) | set(range(buoc, tong + 1, buoc))):
        h = bam(h, i - truoc - 1)
        m = su_kien.get(i, b"")
        h = hashlib.sha256(h + m).digest()  # lần băm cuối trộn sự kiện
        ra.append((i - truoc, h, m))
        truoc = i
    return ra


def kiem(h: bytes, muc: list) -> bool:
    """Mỗi mục chỉ cần mã của mục trước, nên các mục kiểm song song được."""
    dau = [h] + [x[1] for x in muc[:-1]]
    return all(hashlib.sha256(bam(d, n - 1) + m).digest() == ma
               for d, (n, ma, m) in zip(dau, muc))


if __name__ == "__main__":
    goc = bytes(32)
    sk = {130: hashlib.sha256(b"tx0").digest(),
          300: hashlib.sha256(b"tx1").digest()}
    muc = sinh(goc, sk, 400, 100)
    vt = 0
    for n, ma, m in muc:
        vt += n
        print(f"  lần băm {vt:>3} (+{n:<3}) mã {ma.hex()[:12]} "
              f"{'sự kiện ' + m.hex()[:8] if m else 'nhịp'}")
    print("kiểm:", kiem(goc, muc))
    doi = [muc[0], muc[2], muc[1]] + muc[3:]
    print("đổi thứ tự hai mục:", kiem(goc, doi))
