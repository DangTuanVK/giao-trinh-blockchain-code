"""Mạng mô phỏng theo sự kiện và nút trao đổi khối (Chương 6)."""
import heapq
import random


class Mang:
    """Hàng đợi sự kiện; thời gian tính bằng mili giây."""

    def __init__(self, tre=lambda a, b, rng: 50, hat=1):
        self.t, self.hang, self.stt = 0, [], 0
        self.nut, self.tre, self.rng = {}, tre, random.Random(hat)
        self.cat = lambda a, b: False   # True: cạnh a -> b bị cắt
        self.dem = {}                   # loại thông điệp -> số lần gửi

    def hen(self, sau: float, viec) -> None:
        self.stt += 1                   # giữ thứ tự khi trùng thời điểm
        heapq.heappush(self.hang, (self.t + sau, self.stt, viec))

    def gui(self, a, b, loai: str, dl) -> None:
        self.dem[loai] = self.dem.get(loai, 0) + 1
        if self.cat(a, b):
            return
        self.hen(self.tre(a, b, self.rng),
                 lambda: self.nut[b].nhan(a, loai, dl))

    def chay(self, den: float = float("inf")) -> None:
        while self.hang and self.hang[0][0] <= den:
            self.t, _, viec = heapq.heappop(self.hang)
            viec()
        if den < float("inf"):
            self.t = den


class NutKhoi:
    """Nút giữ một chuỗi; lan khối bằng thông báo, xin, gửi."""

    def __init__(self, mang: Mang, ten, chuoi, ke=()):
        self.mang, self.ten, self.chuoi = mang, ten, chuoi
        self.ke, self.cho, self.da_xin = list(ke), {}, set()
        self.nhat_ky = []
        mang.nut[ten] = self

    def tao(self, gds, nguoi_tao: str):
        k = self.chuoi.tao(gds, int(self.mang.t), nguoi_tao)
        self._xu_ly(None, k)
        return k

    def thong_bao(self, ma: bytes, tru=None) -> None:
        for b in self.ke:
            if b != tru:
                self.mang.gui(self.ten, b, "co", ma)

    def _xin(self, tu, ma: bytes) -> None:
        if ma not in self.chuoi.khoi and ma not in self.da_xin:
            self.da_xin.add(ma)
            self.mang.gui(self.ten, tu, "xin", ma)

    def nhan(self, tu, loai: str, dl) -> None:
        if loai == "co":
            self._xin(tu, dl)
        elif loai == "xin" and dl in self.chuoi.khoi:
            self.mang.gui(self.ten, tu, "khoi", self.chuoi.khoi[dl])
        elif loai == "khoi":
            self._xu_ly(tu, dl)

    def _xu_ly(self, tu, k) -> None:
        kq, ma = self.chuoi.nhan(k), k.ma()
        self.da_xin.discard(ma)
        if kq == "chưa có khối cha":        # khối mồ côi: xin khối cha
            self.cho.setdefault(k.tieu_de.truoc, []).append((tu, k))
            self._xin(tu, k.tieu_de.truoc)
        elif ma in self.chuoi.khoi and kq != "đã có":
            self.nhat_ky.append((self.mang.t, ma, kq))
            self.thong_bao(ma, tru=tu)
            for con in self.cho.pop(ma, []):    # các con đang chờ khối này
                self._xu_ly(*con)
