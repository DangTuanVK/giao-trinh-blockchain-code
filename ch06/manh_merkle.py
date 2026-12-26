"""Kiểm từng mảnh bằng đường Merkle và chữ ký trên gốc (64 mảnh một nhóm)."""
from hashlib import sha256

from ch06.ma_xoa import ma_tran, tich
from minichain.khoa import Khoa, kiem


def bam20(*x: bytes) -> bytes:
    return sha256(b"".join(x)).digest()[:20]


def cay(la: list) -> list:
    """Các tầng của cây, từ lá tới gốc; số lá là lũy thừa của 2."""
    tang = [[bam20(b"\0", d) for d in la]]
    while len(tang[-1]) > 1:
        t = tang[-1]
        tang.append([bam20(b"\1", t[i], t[i + 1])
                     for i in range(0, len(t), 2)])
    return tang


def goc_tu_manh(i: int, d: bytes, duong: list) -> bytes:
    h = bam20(b"\0", d)
    for x in duong:
        h = bam20(b"\1", x, h) if i & 1 else bam20(b"\1", h, x)
        i >>= 1
    return h


def nhan_manh(khoa: bytes, i: int, d: bytes, duong: list, ck) -> bool:
    """Nút trung gian: tính lại gốc từ một mảnh, kiểm chữ ký trên gốc."""
    return kiem(khoa, goc_tu_manh(i, d, duong), ck)


if __name__ == "__main__":
    ld = Khoa.tu_ten("người tạo khối")
    dl = [bytes([i] * 48) for i in range(32)]
    manh = tich(ma_tran(64, 32), dl)
    t = cay(manh)
    ck = ld.ky(t[-1][0])
    duong = [[t[c][(i >> c) ^ 1] for c in range(6)] for i in range(64)]
    print("gốc", t[-1][0].hex()[:16], "| đường Merkle:",
          sum(map(len, duong[0])), "byte")
    dung = sum(nhan_manh(ld.cong_khai, i, manh[i], duong[i], ck)
               for i in (0, 31, 32, 63))
    print("mảnh 0, 31, 32, 63 đúng:", dung, "trên 4")
    sua = bytes([manh[5][0] ^ 1]) + manh[5][1:]
    print("sửa một bit của mảnh 5:",
          nhan_manh(ld.cong_khai, 5, sua, duong[5], ck))
    print("dùng mảnh 5 ở vị trí 7:",
          nhan_manh(ld.cong_khai, 7, manh[5], duong[7], ck))
