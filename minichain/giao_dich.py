"""Giao dịch, trạng thái tài khoản và vùng chờ của minichain (Chương 4)."""
from dataclasses import dataclass, replace

from minichain.bam import sha256
from minichain.khoa import Khoa, dia_chi, kiem

MIEN = b"minichain/giao-dich:"              # tách miền cho chữ ký


@dataclass(frozen=True)
class GiaoDich:
    chuoi: int              # mã chuỗi, 4 byte
    khoa: bytes             # khóa công khai, 32 byte
    so: int                 # số thứ tự, 8 byte
    den: str                # địa chỉ nhận, 20 byte dạng hex
    tien: int               # 8 byte
    phi: int                # 8 byte
    ghi_chu: bytes = b""    # tối đa 65535 byte
    chu_ky: bytes = b""     # 64 byte, không thuộc phần thân

    @property
    def gui(self) -> str:
        return dia_chi(self.khoa)

    def than(self) -> bytes:
        """Phần được ký: thứ tự và độ dài các trường cố định."""
        return (b"\x01" + self.chuoi.to_bytes(4, "big") + self.khoa
                + self.so.to_bytes(8, "big") + bytes.fromhex(self.den)
                + self.tien.to_bytes(8, "big")
                + self.phi.to_bytes(8, "big")
                + len(self.ghi_chu).to_bytes(2, "big") + self.ghi_chu)

    def ma(self) -> bytes:
        """Mã giao dịch không phụ thuộc chữ ký."""
        return sha256(self.than())

    def ky(self, k: Khoa) -> "GiaoDich":
        return replace(self, chu_ky=k.ky(MIEN + self.than()))

    def ra_byte(self) -> bytes:
        return self.than() + self.chu_ky

    @classmethod
    def tu_byte(cls, b: bytes) -> "GiaoDich":
        dai = int.from_bytes(b[81:83], "big")
        if len(b) != 83 + dai + 64 or b[0] != 1:
            raise ValueError("sai định dạng")
        so = [int.from_bytes(b[i:i+8], "big") for i in (37, 65, 73)]
        return cls(int.from_bytes(b[1:5], "big"), b[5:37], so[0],
                   b[45:65].hex(), so[1], so[2], b[83:83+dai], b[83+dai:])


class TrangThai:
    """Địa chỉ -> [số dư, số thứ tự kế tiếp]."""

    def __init__(self, chuoi: int, so_du: dict):
        self.chuoi = chuoi
        self.tk = {d: [v, 0] for d, v in so_du.items()}

    def loi(self, g: GiaoDich) -> str:
        """Trả về lý do từ chối, hoặc chuỗi rỗng khi giao dịch hợp lệ."""
        so_du, so = self.tk.get(g.gui, [0, 0])
        if g.chuoi != self.chuoi:
            return "sai mã chuỗi"
        if g.tien < 0 or g.phi < 0:
            return "số tiền âm"
        if g.so != so:
            return f"số thứ tự {g.so}, cần {so}"
        if so_du < g.tien + g.phi:
            return f"số dư {so_du} không đủ {g.tien + g.phi}"
        if not kiem(g.khoa, MIEN + g.than(), g.chu_ky):
            return "sai chữ ký"
        return ""

    def ap_dung(self, g: GiaoDich, nguoi_tao: str) -> None:
        """Áp dụng một giao dịch hợp lệ; phí trả cho người tạo khối."""
        self.tk[g.gui][0] -= g.tien + g.phi
        self.tk[g.gui][1] += 1
        for d, v in ((g.den, g.tien), (nguoi_tao, g.phi)):
            self.tk.setdefault(d, [0, 0])[0] += v


class VungCho:
    """Giao dịch chờ: mỗi (người gửi, số thứ tự) giữ một giao dịch."""

    TANG_TOI_THIEU = 10                     # phần trăm phí khi thay thế

    def __init__(self):
        self.gd = {}

    def them(self, g: GiaoDich) -> str:
        cu = self.gd.get((g.gui, g.so))
        if cu and g.phi * 100 < cu.phi * (100 + self.TANG_TOI_THIEU):
            return "phí thay thế quá thấp"
        self.gd[g.gui, g.so] = g
        return "thay thế" if cu else "nhận"

    def chon(self, tt: TrangThai, toi_da: int) -> list:
        """Chọn theo phí giảm dần, giữ thứ tự số của từng người gửi."""
        ke_tiep = {d: so for d, (_, so) in tt.tk.items()}
        ra = []
        while len(ra) < toi_da:
            dau = [g for (d, so), g in self.gd.items()
                   if so == ke_tiep.get(d, 0)]
            if not dau:
                break
            g = max(dau, key=lambda x: (x.phi, x.ma()))
            ra.append(g)
            ke_tiep[g.gui] = g.so + 1
        return ra
