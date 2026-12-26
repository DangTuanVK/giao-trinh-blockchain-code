"""Khối, tiêu đề và chuỗi có nhánh của minichain (Chương 5)."""
from dataclasses import dataclass

from minichain import merkle
from minichain.bam import sha256
from minichain.giao_dich import GiaoDich, TrangThai


@dataclass(frozen=True)
class TieuDe:
    chieu_cao: int      # 8 byte
    truoc: bytes        # mã khối cha, 32 byte
    goc_gd: bytes       # gốc Merkle của các giao dịch
    goc_tt: bytes       # gốc của trạng thái sau khối
    thoi_gian: int      # giây, 8 byte
    nguoi_tao: str      # địa chỉ, 20 byte

    def ra_byte(self) -> bytes:
        return (b"\x01" + self.chieu_cao.to_bytes(8, "big") + self.truoc
                + self.goc_gd + self.goc_tt
                + self.thoi_gian.to_bytes(8, "big")
                + bytes.fromhex(self.nguoi_tao))

    def ma(self) -> bytes:
        return sha256(self.ra_byte())


@dataclass(frozen=True)
class Khoi:
    tieu_de: TieuDe
    giao_dich: tuple

    def ma(self) -> bytes:
        return self.tieu_de.ma()


def goc_giao_dich(gds) -> bytes:
    return merkle.goc([g.ra_byte() for g in gds])


def goc_trang_thai(tt: TrangThai) -> bytes:
    """Gốc Merkle của các bản ghi (địa chỉ, số dư, số thứ tự) đã sắp."""
    return merkle.goc([bytes.fromhex(d) + v.to_bytes(8, "big")
                       + so.to_bytes(8, "big")
                       for d, (v, so) in sorted(tt.tk.items())])


class Chuoi:
    """Mọi khối đã nhận, đỉnh của chuỗi chính và trạng thái tại đỉnh."""

    def __init__(self, chuoi: int, so_du: dict):
        self.tt = TrangThai(chuoi, so_du)
        g = TieuDe(0, bytes(32), goc_giao_dich([]), goc_trang_thai(self.tt),
                   0, "00" * 20)
        self.goc = self.dinh = g.ma()
        self.khoi = {self.goc: Khoi(g, ())}
        self.hoan_tac = {}                  # mã khối -> bản ghi cũ

    def cao(self, ma=None) -> int:
        return self.khoi[ma or self.dinh].tieu_de.chieu_cao

    # --- áp dụng và hoàn tác trên trạng thái tại đỉnh ---
    def _thuc_thi(self, gds, nguoi_tao: str) -> dict:
        """Áp dụng các giao dịch; trả về bản ghi cũ để hoàn tác."""
        cu = {}
        for g in gds:
            ly_do = self.tt.loi(g)
            if ly_do:
                self._tra_lai(cu)
                raise ValueError(f"giao dịch {g.ma().hex()[:8]}: {ly_do}")
            for d in (g.gui, g.den, nguoi_tao):
                if d not in cu:
                    x = self.tt.tk.get(d)
                    cu[d] = None if x is None else list(x)
            self.tt.ap_dung(g, nguoi_tao)
        return cu

    def _tra_lai(self, cu: dict) -> None:
        for d, x in cu.items():
            if x is None:
                self.tt.tk.pop(d, None)
            else:
                self.tt.tk[d] = x

    def _noi(self, ma: bytes) -> None:
        """Đưa một khối con của đỉnh vào chuỗi chính."""
        k = self.khoi[ma]
        cu = self._thuc_thi(k.giao_dich, k.tieu_de.nguoi_tao)
        if goc_trang_thai(self.tt) != k.tieu_de.goc_tt:
            self._tra_lai(cu)
            raise ValueError("sai gốc trạng thái")
        self.hoan_tac[ma], self.dinh = cu, ma

    def _go(self) -> None:
        """Gỡ khối ở đỉnh bằng bản ghi hoàn tác."""
        self._tra_lai(self.hoan_tac.pop(self.dinh))
        self.dinh = self.khoi[self.dinh].tieu_de.truoc

    # --- tạo và nhận khối ---
    def tao(self, gds, thoi_gian: int, nguoi_tao: str) -> Khoi:
        """Tạo khối kế tiếp của đỉnh; trạng thái được trả lại như cũ."""
        cu = self._thuc_thi(gds, nguoi_tao)
        goc_tt = goc_trang_thai(self.tt)
        self._tra_lai(cu)
        return Khoi(TieuDe(self.cao() + 1, self.dinh, goc_giao_dich(gds),
                           goc_tt, thoi_gian, nguoi_tao), tuple(gds))

    def nhan(self, k: Khoi) -> str:
        """Kiểm phần không cần trạng thái, sau đó chọn chuỗi dài hơn."""
        t, ma = k.tieu_de, k.ma()
        if ma in self.khoi:
            return "đã có"
        if t.truoc not in self.khoi:
            return "chưa có khối cha"
        cha = self.khoi[t.truoc].tieu_de
        if t.chieu_cao != cha.chieu_cao + 1 or t.thoi_gian <= cha.thoi_gian:
            return "sai chiều cao hoặc thời gian"
        if t.goc_gd != goc_giao_dich(k.giao_dich):
            return "sai gốc giao dịch"
        ly_do = self.loi_dong_thuan(t, ma)
        if ly_do:
            return ly_do
        self.khoi[ma] = k
        if not self.tot_hon(ma):
            return "nhánh phụ"
        return self._chuyen(ma)

    # --- hai quy tắc mà Chương 8 và 9 định nghĩa lại ---
    def loi_dong_thuan(self, t: TieuDe, ma: bytes) -> str:
        return ""

    def tot_hon(self, ma: bytes) -> bool:
        return self.cao(ma) > self.cao()

    def _chuyen(self, dich: bytes) -> str:
        """Chuyển đỉnh sang khối đích qua tổ tiên chung."""
        cu, moi, a, b = self.dinh, [], self.dinh, dich
        while a != b:                       # lùi nhánh cao hơn trước
            if self.cao(b) > self.cao(a):
                moi.append(b)
                b = self.khoi[b].tieu_de.truoc
            else:
                a = self.khoi[a].tieu_de.truoc
        bo = self.cao(cu) - self.cao(a)
        cac_cu = []
        while self.dinh != a:
            cac_cu.append(self.dinh)
            self._go()
        try:
            for m in reversed(moi):
                self._noi(m)
        except ValueError as e:     # nhánh mới sai: quay về nhánh cũ
            while self.dinh != a:
                self._go()
            for x in reversed(cac_cu):
                self._noi(x)
            self._xoa(m)
            return f"từ chối, {e}"
        return f"tổ chức lại, gỡ {bo} khối" if bo else "nối vào đỉnh"

    def _xoa(self, ma: bytes) -> None:
        """Xóa một khối không hợp lệ cùng mọi khối con cháu."""
        sai = {ma}
        for m, k in self.khoi.items():      # khối cha đứng trước
            if k.tieu_de.truoc in sai:
                sai.add(m)
        for m in sai:
            del self.khoi[m]
