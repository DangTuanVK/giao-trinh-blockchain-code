"""Sổ cái số dư và nhật ký nối bằng mã băm (Chương 1)."""
import hashlib
import json


class SoCai:
    """Trạng thái: tên tài khoản -> số dư."""

    def __init__(self, ban_dau: dict):
        self.so_du = dict(ban_dau)

    def ap_dung(self, lenh: dict) -> bool:
        gui, nhan, tien = lenh["gui"], lenh["nhan"], lenh["tien"]
        if tien <= 0 or self.so_du.get(gui, 0) < tien:
            return False                      # lệnh bị từ chối, sổ giữ nguyên
        self.so_du[gui] -= tien
        self.so_du[nhan] = self.so_du.get(nhan, 0) + tien
        return True


def ma_bam(ban_ghi: dict) -> str:
    chuoi = json.dumps(ban_ghi, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(chuoi.encode("utf-8")).hexdigest()


class NhatKy:
    """Nhật ký chỉ ghi thêm: mỗi trang chứa mã băm của trang trước."""

    def __init__(self):
        self.trang = []

    def ghi(self, cac_lenh: list) -> None:
        truoc = ma_bam(self.trang[-1]) if self.trang else "0" * 64
        self.trang.append({"so": len(self.trang), "truoc": truoc,
                           "lenh": cac_lenh})

    def kiem(self) -> int:
        """Trả về số của trang đầu tiên có liên kết sai, hoặc -1 nếu đúng cả."""
        for i in range(1, len(self.trang)):
            if self.trang[i]["truoc"] != ma_bam(self.trang[i-1]):
                return i
        return -1
