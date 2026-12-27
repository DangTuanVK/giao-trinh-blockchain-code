"""Thêm một quy tắc đồng thuận vào minichain: các nút được phép luân phiên."""
from dataclasses import dataclass, replace

from minichain.giao_dich import GiaoDich
from minichain.khoa import Khoa, dia_chi, kiem
from minichain.khoi import Chuoi, Khoi, TieuDe


@dataclass(frozen=True)
class TieuDeLP(TieuDe):
    khoa: bytes = b""       # khóa công khai của người tạo, 32 byte
    chu_ky: bytes = b""     # 64 byte

    def than(self) -> bytes:
        return b"minichain/luan-phien:" + super().ra_byte()

    def ra_byte(self) -> bytes:
        return self.than() + self.khoa + self.chu_ky


class ChuoiLP(Chuoi):
    """Khối ở chiều cao h do người thứ h mod n trong danh sách tạo."""

    def __init__(self, chuoi, so_du, ds: list):
        super().__init__(chuoi, so_du)
        self.ds = ds                        # địa chỉ, thứ tự cố định

    def loi_dong_thuan(self, t, ma: bytes) -> str:
        toi_luot = self.ds[t.chieu_cao % len(self.ds)]
        if t.nguoi_tao != toi_luot or dia_chi(t.khoa) != toi_luot:
            return "sai lượt"
        return "" if kiem(t.khoa, t.than(), t.chu_ky) else "sai chữ ký"

    def tao_ky(self, gds, thoi_gian: int, k: Khoa) -> Khoi:
        x = self.tao(gds, thoi_gian, k.dia_chi)
        t = TieuDeLP(**vars(x.tieu_de), khoa=k.cong_khai)
        return Khoi(replace(t, chu_ky=k.ky(t.than())), x.giao_dich)


an, binh = Khoa.tu_ten("An"), Khoa.tu_ten("Bình")
v = [Khoa.tu_ten(f"nút {i}") for i in range(3)]
c = ChuoiLP(1, {an.dia_chi: 100, binh.dia_chi: 20}, [k.dia_chi for k in v])
g = GiaoDich(1, an.cong_khai, 0, binh.dia_chi, 30, 1).ky(an)

print("nút 1 tạo khối 1:", c.nhan(c.tao_ky([g], 10, v[1])))
print("nút 1 tạo khối 2:", c.nhan(c.tao_ky([], 20, v[1])))
k = c.tao_ky([], 20, v[2])
print("nút 2 tạo khối 2, đổi thời gian sau khi ký:",
      c.nhan(Khoi(replace(k.tieu_de, thoi_gian=21), k.giao_dich)))
print("nút 2 tạo khối 2:", c.nhan(k))
print("số dư An, Bình, nút 1:",
      [c.tt.tk[x.dia_chi][0] for x in (an, binh, v[1])],
      "| tiêu đề", len(k.tieu_de.ra_byte()), "byte")
