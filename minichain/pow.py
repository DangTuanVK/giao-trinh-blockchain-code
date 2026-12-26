"""Bằng chứng công việc cho minichain: mục tiêu, đào, tổng công (Chương 8)."""
import hashlib
from dataclasses import dataclass, replace

from minichain.khoi import Chuoi, Khoi, TieuDe


def giai_nen(b: int) -> int:
    """Mục tiêu 256 bit từ dạng thu gọn 4 byte của Bitcoin."""
    mu, dinh_tri = b >> 24, b & 0x7FFFFF
    dich = 8 * (mu - 3)
    return dinh_tri << dich if dich > 0 else dinh_tri >> -dich


def nen(T: int) -> int:
    """Dạng thu gọn, làm tròn xuống; bit cao của định trị phải là 0."""
    mu = (T.bit_length() + 7) // 8
    dinh_tri = T >> 8 * (mu - 3) if mu > 3 else T << 8 * (3 - mu)
    if dinh_tri & 0x800000:
        dinh_tri, mu = dinh_tri >> 8, mu + 1
    return mu << 24 | dinh_tri


def cong(T: int) -> int:
    """Số lần băm trung bình để đạt mục tiêu T."""
    return 2 ** 256 // (T + 1)


def dieu_chinh(T: int, thuc: int, mong: int, tran: int) -> int:
    """Mục tiêu của chu kỳ mới, kẹp trong khoảng 1/4 tới 4 lần."""
    thuc = min(max(thuc, mong // 4), mong * 4)
    return min(T * thuc // mong, tran)


@dataclass(frozen=True)
class TieuDePoW(TieuDe):
    muc_tieu: int = 0       # dạng thu gọn, 4 byte
    nonce: int = 0          # 8 byte

    def ra_byte(self) -> bytes:
        return (super().ra_byte() + self.muc_tieu.to_bytes(4, "big")
                + self.nonce.to_bytes(8, "big"))


def dao(t: TieuDePoW) -> TieuDePoW:
    """Thử nonce 0, 1, 2, ... tới khi mã băm không vượt mục tiêu."""
    T, dau = giai_nen(t.muc_tieu), t.ra_byte()[:-8]
    nonce = 0
    while int.from_bytes(hashlib.sha256(
            dau + nonce.to_bytes(8, "big")).digest(), "big") > T:
        nonce += 1
    return replace(t, nonce=nonce)


class ChuoiPoW(Chuoi):
    """Chuỗi chọn nhánh theo tổng công; mục tiêu đổi sau mỗi chu kỳ."""

    def __init__(self, chuoi, so_du, tran=2 ** 246 - 1, chu_ky=4, nhip=10):
        super().__init__(chuoi, so_du)
        self.tran, self.chu_ky, self.nhip = tran, chu_ky, nhip
        self.tong_cong = {self.goc: 0}

    def muc_tieu_ke(self, cha: bytes) -> int:
        """Mục tiêu (thu gọn) mà khối con của `cha` phải dùng."""
        t = self.khoi[cha].tieu_de
        if t.chieu_cao == 0:
            return nen(self.tran)
        if t.chieu_cao % self.chu_ky:
            return t.muc_tieu
        x = t                               # lùi tới khối đầu chu kỳ
        for _ in range(self.chu_ky - 1):
            x = self.khoi[x.truoc].tieu_de
        return nen(dieu_chinh(giai_nen(t.muc_tieu),
                              t.thoi_gian - x.thoi_gian,
                              (self.chu_ky - 1) * self.nhip, self.tran))

    def loi_dong_thuan(self, t, ma: bytes) -> str:
        if t.muc_tieu != self.muc_tieu_ke(t.truoc):
            return "sai mục tiêu"
        if int.from_bytes(ma, "big") > giai_nen(t.muc_tieu):
            return "thiếu công"
        return ""

    def tot_hon(self, ma: bytes) -> bool:
        t = self.khoi[ma].tieu_de
        self.tong_cong[ma] = (self.tong_cong[t.truoc]
                              + cong(giai_nen(t.muc_tieu)))
        return self.tong_cong[ma] > self.tong_cong[self.dinh]

    def tao(self, gds, thoi_gian: int, nguoi_tao: str) -> Khoi:
        k = super().tao(gds, thoi_gian, nguoi_tao)
        t = TieuDePoW(**vars(k.tieu_de),
                      muc_tieu=self.muc_tieu_ke(self.dinh))
        return Khoi(dao(t), k.giao_dich)


def kiem_tieu_de(ds, cung_mang: ChuoiPoW) -> int:
    """Kiểm dãy tiêu đề từ khối 1, trả về tổng công (0 nếu sai)."""
    x = ChuoiPoW.__new__(ChuoiPoW)      # chỉ giữ tiêu đề
    x.__dict__.update(tran=cung_mang.tran, chu_ky=cung_mang.chu_ky,
                      nhip=cung_mang.nhip,
                      khoi={cung_mang.goc: cung_mang.khoi[cung_mang.goc]})
    tong, truoc = 0, cung_mang.goc
    for t in ds:
        cha = x.khoi[truoc].tieu_de
        if (t.truoc != truoc or t.chieu_cao != cha.chieu_cao + 1
                or t.thoi_gian <= cha.thoi_gian
                or x.loi_dong_thuan(t, t.ma())):
            return 0
        truoc = t.ma()
        x.khoi[truoc] = Khoi(t, ())
        tong += cong(giai_nen(t.muc_tieu))
    return tong
