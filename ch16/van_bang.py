"""Kiểm văn bằng khi khóa của bên cấp đổi hoặc bị lộ, nhờ gốc đã neo."""
from math import ceil, log2

from ch16.chi_phi import GIA, PHI
from minichain import merkle
from minichain.khoa import Khoa, kiem


class SoNeo:
    """Phần nằm trên chuỗi công khai: gốc theo ngày và sổ khóa bên cấp."""
    def __init__(self):
        self.goc, self.khoa = {}, {}

    def neo(self, ngay: int, ds: list):
        self.goc[ngay] = merkle.goc(ds)

    def mo_khoa(self, ma: str, pk: bytes, tu: int):
        self.khoa[ma] = {"pk": pk, "tu": tu, "den": None, "lo": None}

    def bao_lo(self, ma: str, ngay_lo: int):
        """Khóa có thể đã nằm trong tay kẻ khác từ `ngay_lo`."""
        self.khoa[ma]["lo"] = ngay_lo


def kiem_bang(so: SoNeo, ma: str, bang: bytes, ky: bytes, ngay: int,
              chung: list) -> str:
    """`ngay` là ngày neo do người trình khai, `chung` là đường Merkle."""
    k = so.khoa.get(ma)
    if k is None or not kiem(k["pk"], bang, ky):
        return "từ chối: chữ ký sai"
    if ngay not in so.goc or not merkle.kiem(bang + ky, chung, so.goc[ngay]):
        return "từ chối: không có trong gốc đã neo"
    if ngay < k["tu"] or k["den"] is not None and ngay > k["den"]:
        return "từ chối: ngoài thời hạn của khóa"
    if k["lo"] is not None and ngay >= k["lo"]:
        return "từ chối: neo sau khi khóa lộ"
    return "chấp nhận"


if __name__ == "__main__":
    so, cu, moi = SoNeo(), Khoa.tu_ten("truong/1"), Khoa.tu_ten("truong/2")
    so.mo_khoa("k1", cu.cong_khai, tu=1)
    lo100 = [b"bang so %d" % i for i in range(50)]
    lo100 = [b + cu.ky(b) for b in lo100]
    so.neo(100, lo100)
    b, ky = lo100[7][:-64], lo100[7][-64:]
    bc = merkle.bang_chung(lo100, 7)
    print("bằng thật, khóa còn tốt       :", kiem_bang(so, "k1", b, ky, 100, bc))
    # khóa lộ từ ngày 200; kẻ gian ký một bằng ghi ngày 100
    gia = b"bang gia, ghi ngay 100"
    kg = cu.ky(gia)
    print("bằng giả, khai neo ngày 100   :",
          kiem_bang(so, "k1", gia, kg, 100, bc))
    so.neo(210, [gia + kg])
    print("bằng giả, tự neo ngày 210     :",
          kiem_bang(so, "k1", gia, kg, 210, []))
    so.bao_lo("k1", 200)
    so.mo_khoa("k2", moi.cong_khai, tu=205)
    print("sau báo lộ, bằng giả ngày 210 :",
          kiem_bang(so, "k1", gia, kg, 210, []))
    print("sau báo lộ, bằng thật ngày 100:", kiem_bang(so, "k1", b, ky, 100, bc))
    n, ngay = 500_000, 365
    lo = ceil(n / ngay)
    print(f"\n{n:,} bằng mỗi năm, neo mỗi ngày: {lo} bằng một lô, đường dài"
          f" tối đa {ceil(log2(lo))} mã băm")
    for t in PHI:
        print(f"  {t:9} neo {ngay * PHI[t] * GIA[t]:10.4f} USD/năm,"
              f" ghi từng bằng {n * PHI[t] * GIA[t]:12,.2f} USD/năm")
    print("danh sách trạng thái 30 năm:", f"{30 * n // 8:,} byte")
