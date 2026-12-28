"""Đổi tập trình xác thực, chu kỳ chủ quan yếu và lịch sử ký lại."""
from fractions import Fraction as F
from itertools import combinations

from minichain.bam import sha256
from minichain.khoa import Khoa
from minichain.pos import Phieu, kiem_chung_chi, vi_pham

TONG = 44_370_000                           # ETH, tháng 12/2026
DOI = max(128, TONG // 65536)               # giới hạn đổi cọc mỗi epoch, ETH
RA = min(256, DOI)                          # phần dành cho vào và ra
NGAY = 225                                  # epoch mỗi ngày


def giao_nho_nhat(n: int, m: int) -> int:
    """Hai nhánh, mỗi nhánh thay m trong n người; người mới đều gian dối."""
    dau, can = range(n), -(-2 * n // 3) - m
    return min(len(set(a) & set(b)) for a in combinations(dau, can)
               for b in combinations(dau, can))


def nhanh(khoa, nhan: bytes, dai: int) -> list:
    """Dãy chứng chỉ: mỗi khối được mọi khóa trong danh sách ký."""
    ra, truoc = [], (0, sha256(b"goc"))
    for h in range(1, dai + 1):
        x = (h, sha256(nhan + truoc[1]))
        ra.append([Phieu(k.cong_khai, truoc, x).ky(k) for k in khoa])
        truoc = x
    return ra


def nhan_nhanh(day, co_phan, moc=None) -> bool:
    """Kiểm mọi chứng chỉ; moc = (chiều cao, mã) là điểm kiểm tra tin cậy."""
    ma = {0: sha256(b"goc")}
    for ds in day:
        if (not kiem_chung_chi(ds, co_phan)
                or ma.get(ds[0].nguon[0]) != ds[0].nguon[1]):
            return False
        ma[ds[0].dich[0]] = ds[0].dich[1]
    return moc is None or ma.get(moc[0]) == moc[1]


if __name__ == "__main__":
    for m in (0, 1):
        print(f"9 người, thay {m}: phần giao nhỏ nhất {giao_nho_nhat(9, m)},"
              f" công thức {9 * (F(1, 3) - F(2 * m, 9))}")
    print(f"đổi tối đa {DOI} ETH mỗi epoch, vào hoặc ra {RA} ETH mỗi epoch")
    t = 10 * TONG // (2 * DOI * 100)
    print(f"chu kỳ chủ quan yếu: 256 + {t} = {256 + t} epoch"
          f" = {(256 + t) / NGAY:.1f} ngày")
    print("cổ phần còn bị phạt được nếu hai nhánh xung đột:")
    for ngay in (0, 7, 14, 30, 45, 60):
        x = 1 / 3 - 2 * ngay * NGAY * DOI / TONG
        print(f"  sau {ngay} ngày: {100 * max(x, 0):.1f}%")
    for ten, phan in (("1%", .01), ("1/3", 1 / 3), ("2/3", 2 / 3)):
        e = phan * TONG / RA
        print(f"rút {ten} tổng cọc: {e:.0f} epoch = {e / NGAY:.1f} ngày")

    ds = [Khoa.tu_ten(x) for x in "ABCDE"]
    cp = {k.dia_chi: c for k, c in zip(ds, (30, 25, 20, 15, 10))}
    that = nhanh(ds, b"that", 6)
    gia = nhanh(ds[:3], b"gia", 6)          # A, B, C đã rút cọc, ký lại
    moc = that[3][0].dich
    print("nút mới, chỉ có khối gốc: thật", nhan_nhanh(that, cp),
          "| ký lại", nhan_nhanh(gia, cp))
    print("nút có điểm kiểm tra 4  : thật", nhan_nhanh(that, cp, moc),
          "| ký lại", nhan_nhanh(gia, cp, moc))
    print("vi phạm của A:", vi_pham(that[0][0], gia[0][0]),
          "(không phạt được, A đã rút cọc)")
