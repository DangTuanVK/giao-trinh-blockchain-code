"""Bằng chứng cổ phần cho minichain: người đề xuất, phiếu, chốt (Chương 9)."""
from dataclasses import dataclass, replace

from minichain.bam import sha256
from minichain.khoa import Khoa, dia_chi, kiem
from minichain.khoi import Chuoi, Khoi, TieuDe

MIEN_KHOI = b"minichain/khoi:"          # tách miền giữa khối và phiếu
MIEN_PHIEU = b"minichain/phieu:"


def nguoi_de_xuat(hat: bytes, slot: int, co_phan: dict) -> str:
    """Chọn một địa chỉ với xác suất tỉ lệ cổ phần."""
    so = int.from_bytes(sha256(hat + slot.to_bytes(8, "big")), "big")
    x = so % sum(co_phan.values())      # độ lệch không quá tổng / 2^256
    for d, c in sorted(co_phan.items()):
        if x < c:
            return d
        x -= c


@dataclass(frozen=True)
class TieuDePoS(TieuDe):
    slot: int = 0           # số thứ tự slot thời gian, 8 byte
    khoa: bytes = b""       # khóa công khai của người đề xuất
    chu_ky: bytes = b""

    def than(self) -> bytes:
        return MIEN_KHOI + super().ra_byte() + self.slot.to_bytes(8, "big")

    def ra_byte(self) -> bytes:
        return self.than() + self.khoa + self.chu_ky


@dataclass(frozen=True)
class Phieu:
    """Liên kết từ khối nguồn đã biện minh tới khối đích."""
    khoa: bytes
    nguon: tuple            # (chiều cao, mã khối)
    dich: tuple
    chu_ky: bytes = b""

    def than(self) -> bytes:
        return MIEN_PHIEU + b"".join(
            h.to_bytes(8, "big") + m for h, m in (self.nguon, self.dich))

    def ky(self, k: Khoa) -> "Phieu":
        return replace(self, chu_ky=k.ky(self.than()))

    def dung(self) -> bool:
        return kiem(self.khoa, self.than(), self.chu_ky)


def vi_pham(a: Phieu, b: Phieu) -> str:
    """Hai phiếu của cùng một khóa có đủ căn cứ để phạt hay không."""
    if (a.khoa != b.khoa or a.than() == b.than()
            or not (a.dung() and b.dung())):
        return ""
    if a.dich[0] == b.dich[0]:
        return "phiếu kép"
    for x, y in ((a, b), (b, a)):
        if x.nguon[0] < y.nguon[0] and y.dich[0] < x.dich[0]:
            return "phiếu bao"
    return ""


def kiem_chung_chi(ds, co_phan: dict) -> bool:
    """Các phiếu cùng liên kết, ký đúng, đủ hai phần ba cổ phần."""
    if len({p.than() for p in ds}) != 1 or not all(p.dung() for p in ds):
        return False
    nguoi = {dia_chi(p.khoa) for p in ds}       # mỗi địa chỉ một lần
    return 3 * sum(co_phan.get(d, 0) for d in nguoi) >= (
        2 * sum(co_phan.values()))


class ChuoiPoS(Chuoi):
    """Đỉnh chọn bằng LMD-GHOST từ khối biện minh cao nhất."""

    def __init__(self, chuoi, so_du, co_phan: dict):
        super().__init__(chuoi, so_du)
        self.co_phan = co_phan
        self.bien_minh, self.chot = {self.goc}, self.goc
        self.moi_nhat = {}      # địa chỉ -> phiếu có đích cao nhất
        self.lien_ket = {}      # (nguồn, đích) -> tập phiếu

    # --- tiêu đề ---
    def loi_dong_thuan(self, t, ma: bytes) -> str:
        if t.slot <= getattr(self.khoi[t.truoc].tieu_de, "slot", 0):
            return "sai slot"
        d = nguoi_de_xuat(self.goc, t.slot, self.co_phan)
        if dia_chi(t.khoa) != d or t.nguoi_tao != d:
            return "sai người đề xuất"
        return "" if kiem(t.khoa, t.than(), t.chu_ky) else "sai chữ ký"

    def tao_ky(self, gds, slot: int, k: Khoa) -> Khoi:
        x = self.tao(gds, slot, k.dia_chi)
        t = TieuDePoS(**vars(x.tieu_de), slot=slot, khoa=k.cong_khai)
        return Khoi(replace(t, chu_ky=k.ky(t.than())), x.giao_dich)

    # --- phiếu ---
    def to_tien(self, ma: bytes):
        """Đi từ khối về khối gốc."""
        while True:
            yield ma
            if ma == self.goc:
                return
            ma = self.khoi[ma].tieu_de.truoc

    def diem_cao(self, ma=None) -> bytes:
        """Tổ tiên đã biện minh gần nhất."""
        return next(m for m in self.to_tien(ma or self.dinh)
                    if m in self.bien_minh)

    def bo_phieu(self, k: Khoa) -> Phieu:
        s = self.diem_cao()
        return Phieu(k.cong_khai, (self.cao(s), s),
                     (self.cao(), self.dinh)).ky(k)

    def nhan_phieu(self, p: Phieu) -> str:
        """Kiểm phiếu, cập nhật biện minh, chốt và đỉnh."""
        d, (hs, s), (ht, t) = dia_chi(p.khoa), p.nguon, p.dich
        if d not in self.co_phan or not p.dung():
            return "sai chữ ký"
        if t not in self.khoi or s not in self.to_tien(t) or hs >= ht:
            return "liên kết sai"
        if (hs, ht) != (self.cao(s), self.cao(t)):
            return "sai chiều cao"
        cu = self.moi_nhat.get(d)
        if cu is None or cu.dich[0] < ht:
            self.moi_nhat[d] = p
        self.lien_ket.setdefault((s, t), {})[d] = p
        kq = self._bien_minh(s, t)
        dich = self.ghost()
        return kq or ("nhận" if dich == self.dinh else self._chuyen(dich))

    def _bien_minh(self, s: bytes, t: bytes) -> str:
        phieu = self.lien_ket[s, t]
        if (s not in self.bien_minh or t in self.bien_minh or 3 * sum(
                self.co_phan[d] for d in phieu)
                < 2 * sum(self.co_phan.values())):
            return ""
        self.bien_minh.add(t)
        kq = f"biện minh khối {self.cao(t)}"
        if self.cao(t) == self.cao(s) + 1 and self.cao(s) > self.cao(
                self.chot):
            self.chot = s
            kq = f"chốt khối {self.cao(s)}"
        for a, b in list(self.lien_ket):    # phiếu tới sớm
            if a == t:
                kq = self._bien_minh(a, b) or kq
        return kq

    # --- chọn nhánh ---
    def ghost(self) -> bytes:
        w, con = {}, {}
        for d, p in self.moi_nhat.items():  # phiếu tính cho mọi tổ tiên
            for m in self.to_tien(p.dich[1]):
                w[m] = w.get(m, 0) + self.co_phan[d]
        for m, k in self.khoi.items():
            con.setdefault(k.tieu_de.truoc, []).append(m)
        x = max(self.bien_minh, key=self.cao)
        while x in con:                         # xuống cây con nặng nhất
            x = max(con[x], key=lambda m: (w.get(m, 0), m))
        return x

    def tot_hon(self, ma: bytes) -> bool:
        return self.ghost() == ma
