"""Chứng minh một khóa vắng mặt bằng cây Merkle trên danh sách đã sắp thứ tự."""
from minichain.merkle import bam_la, bam_nut, bang_chung, goc


def kiem_vi_tri(d: bytes, i: int, n: int, chung: list, r: bytes) -> bool:
    """Tự suy phía trái/phải và số tầng từ chỉ số i và số lá n."""
    v, con = bam_la(d), [x for _, x in chung]
    while n > 1:
        if i ^ 1 < n:                           # nút này có anh em
            if not con:
                return False
            x = con.pop(0)
            v = bam_nut(x, v) if i % 2 else bam_nut(v, x)
        i, n = i // 2, (n + 1) // 2
    return not con and v == r


def kiem_vang(x: int, trai: tuple, phai: tuple, n: int, r: bytes) -> bool:
    """trai, phai = (khóa, chỉ số, bằng chứng) của hai lá kề nhau bao quanh x."""
    (a, i, ca), (b, j, cb) = trai, phai
    return (a < x < b and j == i + 1
            and kiem_vi_tri(b"%d" % a, i, n, ca, r)
            and kiem_vi_tri(b"%d" % b, j, n, cb, r))


if __name__ == "__main__":
    khoa = [12, 25, 31, 47, 60]                 # số sê-ri đã thu hồi, tăng dần
    ds = [b"%d" % k for k in khoa]
    r, n = goc(ds), len(ds)

    def la(i):
        return khoa[i], i, bang_chung(ds, i)

    print("40 vắng mặt, chứng minh bằng 31 và 47:", kiem_vang(40, la(2), la(3), n, r))
    print("31 vắng mặt, thử với 25 và 47:        ", kiem_vang(31, la(1), la(3), n, r))
    print("khai gian chỉ số của 47 là 2:         ",
          kiem_vang(31, la(1), (47, 2, la(3)[2]), n, r))
    print("mọi vị trí hợp lệ:", all(kiem_vi_tri(ds[i], i, n, bang_chung(ds, i), r)
                                   for i in range(n)))
