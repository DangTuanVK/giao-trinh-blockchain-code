"""Kênh thanh toán hai bên trên một chuỗi gốc rút gọn (Chương 14).

Mỗi trạng thái có một giao dịch cam kết cho mỗi bên; bí mật thu hồi của
trạng thái cũ được trao cho đối phương khi sang trạng thái mới.
"""
from minichain.bam import sha256
from minichain.khoa import Khoa, kiem


class ChuoiGoc:
    """Chuỗi gốc: chiều cao và số dư; đủ cho việc mở và đóng kênh."""
    def __init__(self, so_du: dict):
        self.cao, self.so_du, self.so_gd = 0, dict(so_du), 0

    def chuyen(self, ten: str, so: int):
        self.so_du[ten] = self.so_du.get(ten, 0) + so


class Ben:
    def __init__(self, ten: str):
        self.ten, self.khoa = ten, Khoa.tu_ten(ten)
        self.nhan = {}                  # n -> bí mật thu hồi của đối phương

    def bi_mat(self, n: int) -> bytes:
        return sha256(b"thu hoi" + self.ten.encode() + n.to_bytes(8, "big"))


class Kenh:
    def __init__(self, goc: ChuoiGoc, a: Ben, b: Ben, gop: tuple, tre: int):
        self.goc, self.ben, self.tre = goc, (a, b), tre
        for x, so in zip(self.ben, gop):
            goc.chuyen(x.ten, -so)
        goc.so_gd += 1                  # giao dịch mở kênh, đầu ra 2 trên 2
        self.cam_ket, self.dong = [], None
        self._ky_moi(gop)

    def _thong_diep(self, i: int, n: int, so: tuple) -> bytes:
        """Giao dịch cam kết của bên i: phần của i khóa `tre` khối hoặc
        đối phương lấy ngay nếu biết bí mật thu hồi."""
        h = sha256(self.ben[i].bi_mat(n)).hex()
        return ("%d|%d|%d|%d|%s" % (i, n, *so, h)).encode()

    def _ky_moi(self, so: tuple):
        n = len(self.cam_ket)           # đối phương ký bản của mỗi bên
        ck = [self.ben[1 - i].khoa.ky(self._thong_diep(i, n, so))
              for i in (0, 1)]
        self.cam_ket.append((tuple(so), ck))

    def tra(self, i: int, so: int):
        """Bên i trả `so` cho bên kia, không đụng tới chuỗi gốc."""
        cu = list(self.cam_ket[-1][0])
        if not 0 < so <= cu[i]:
            raise ValueError("vượt số dư trong kênh")
        cu[i], cu[1 - i] = cu[i] - so, cu[1 - i] + so
        n = len(self.cam_ket) - 1
        self._ky_moi(cu)                # ký trạng thái mới trước
        for j in (0, 1):                # sau đó trao bí mật của bản cũ
            self.ben[1 - j].nhan[n] = self.ben[j].bi_mat(n)

    def phat(self, i: int, n: int = None):
        """Bên i công bố bản cam kết thứ n của mình (mặc định mới nhất)."""
        n = len(self.cam_ket) - 1 if n is None else n
        so, ck = self.cam_ket[n]
        doi = self.ben[1 - i]
        assert kiem(doi.khoa.cong_khai, self._thong_diep(i, n, so), ck[i])
        self.goc.so_gd += 1
        self.goc.chuyen(doi.ten, so[1 - i])     # phần của đối phương: ngay
        self.dong = {"i": i, "n": n, "so": so[i], "cao": self.goc.cao}

    def trung_phat(self) -> bool:
        """Đối phương lấy phần bị khóa nếu giữ bí mật của trạng thái n."""
        d, doi = self.dong, self.ben[1 - self.dong["i"]]
        s, h = doi.nhan.get(d["n"]), self.ben[d["i"]].bi_mat(d["n"])
        if s is None or sha256(s) != sha256(h) or not d["so"]:
            return False
        self.goc.chuyen(doi.ten, d["so"])
        self.goc.so_gd += 1
        d["so"] = 0
        return True

    def rut(self) -> bool:
        """Bên công bố lấy phần của mình sau `tre` khối."""
        d = self.dong
        if self.goc.cao < d["cao"] + self.tre or not d["so"]:
            return False
        self.goc.chuyen(self.ben[d["i"]].ten, d["so"])
        self.goc.so_gd += 1
        d["so"] = 0
        return True

    def dong_hop_tac(self):
        """Hai bên cùng ký một giao dịch chia số dư, không khóa thời gian."""
        for x, so in zip(self.ben, self.cam_ket[-1][0]):
            self.goc.chuyen(x.ten, so)
        self.goc.so_gd += 1
