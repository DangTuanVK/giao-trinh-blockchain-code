"""Lối thoát của rollup: người dùng tự rút trên L1 bằng bằng chứng số dư khi
bên xếp thứ tự ngừng hoạt động (Chương 14)."""
from minichain.merkle import bang_chung
from minichain.rollup import chay_lo, goc_tt, goc_tu, la


class CauL1:
    """Hợp đồng trên L1: giữ tiền gửi, gốc đã chốt, hàng đợi bắt buộc."""
    HAN_XU_LY = 24                      # giờ, hạn để bên xếp thứ tự đưa vào lô

    def __init__(self, tien: int, goc0: bytes):
        self.tien, self.goc, self.doi = tien, goc0, []
        self.thoat, self.da_rut = False, set()

    def bat_buoc(self, gio: int, gd: tuple) -> None:
        self.doi.append((gio, gd))

    def cap_nhat(self, goc_moi: bytes, so_da_xu_ly: int) -> None:
        if self.thoat:
            raise ValueError("đang ở chế độ thoát")
        self.goc, self.doi = goc_moi, self.doi[so_da_xu_ly:]

    def mo_loi_thoat(self, gio: int) -> bool:
        """Ai cũng gọi được khi một giao dịch bắt buộc bị bỏ quá hạn."""
        self.thoat = self.thoat or any(gio - g > self.HAN_XU_LY for g, _ in self.doi)
        return self.thoat

    def rut(self, i: int, so: int, chung: list) -> str:
        if not self.thoat:
            return "từ chối: chưa mở lối thoát"
        if i in self.da_rut:
            return "từ chối: đã rút"
        if goc_tu(la(i, so), chung) != self.goc:
            return "từ chối: bằng chứng sai"
        self.da_rut.add(i)
        self.tien -= so
        return "trả %d" % so


if __name__ == "__main__":
    TEN = ["An", "Bình", "Chi", "Dung"]
    tt = [100, 20, 0, 5]
    cau = CauL1(sum(tt), goc_tt(tt))
    tt = chay_lo(tt, [(0, 1, 30), (1, 2, 10)])[-1]      # lô cuối đã chốt
    cau.cap_nhat(goc_tt(tt), 0)
    print("trạng thái đã chốt:", dict(zip(TEN, tt)))

    def chung(i, trang_thai):
        return bang_chung([la(j, s) for j, s in enumerate(trang_thai)], i)

    cau.bat_buoc(0, (0, 0, 70))         # An yêu cầu rút, bị bỏ qua
    print("giờ 10: mở lối thoát:", cau.mo_loi_thoat(10), "|", cau.rut(0, 70, chung(0, tt)))
    print("giờ 25: mở lối thoát:", cau.mo_loi_thoat(25))
    print("An rút 70   :", cau.rut(0, 70, chung(0, tt)))
    print("An rút lại  :", cau.rut(0, 70, chung(0, tt)))
    print("Chi rút 90  :", cau.rut(2, 90, chung(2, tt)))
    cu = [100, 20, 0, 5]                # Bình chỉ còn dữ liệu của lô trước
    print("Bình thiếu dữ liệu lô cuối:", cau.rut(1, 20, chung(1, cu)))
    print("Bình đủ dữ liệu           :", cau.rut(1, 40, chung(1, tt)))
    print("còn trong hợp đồng:", cau.tien)
