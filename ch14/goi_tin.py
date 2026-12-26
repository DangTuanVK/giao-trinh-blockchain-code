"""Vòng đời một gói tin giữa hai chuỗi có nút nhẹ của nhau, theo mẫu IBC."""
from minichain import merkle


class Chuoi:
    """Sổ có số dư, kho sự kiện, và gốc kho theo độ cao."""
    def __init__(self, ten: str, so_du: dict):
        self.ten, self.so_du = ten, dict(so_du)
        self.kho, self.goc, self.cao = {}, {}, 0
        self.kia, self.so_goi = None, 0

    def khoi(self, n: int = 1):
        self.cao += n
        self.anh = [b"%s=%s" % kv for kv in sorted(self.kho.items())]
        self.goc[self.cao] = merkle.goc(self.anh)

    def chung(self, khoa: bytes):
        """Bằng chứng có (giá trị), hoặc không có (None) ở khối mới nhất."""
        for i, x in enumerate(self.anh):
            if x.startswith(khoa + b"="):
                return x, merkle.bang_chung(self.anh, i)
        return None

    # nút nhẹ của chuỗi kia: ở đây tiêu đề được coi là đã kiểm chữ ký
    def co(self, khoa: bytes, chung) -> bool:
        goc = self.kia.goc[self.kia.cao]
        return bool(chung) and chung[0].startswith(khoa + b"=") \
            and merkle.kiem(*chung, goc)

    def gui(self, tu: str, toi: str, so: int, han: int) -> tuple:
        assert self.so_du[tu] >= so
        self.so_du[tu] -= so
        self.so_du["ký quỹ"] = self.so_du.get("ký quỹ", 0) + so
        self.so_goi += 1
        goi = (self.so_goi, tu, toi, so, han)
        self.kho[b"gui/%d" % goi[0]] = repr(goi).encode()
        return goi

    def nhan(self, goi: tuple, chung) -> str:
        """Chạy ở chuỗi đích: đúc token đại diện."""
        so_hieu, _, toi, so, han = goi
        k = b"gui/%d" % so_hieu
        if not self.co(k, chung) or chung[0] != k + b"=" + repr(goi).encode():
            return "từ chối: không có bằng chứng gửi"
        if self.cao >= han:
            return "từ chối: quá hạn"
        if b"nhan/%d" % so_hieu in self.kho:
            return "từ chối: đã nhận"
        self.kho[b"nhan/%d" % so_hieu] = b"ok"
        self.so_du[toi] = self.so_du.get(toi, 0) + so
        return "đã nhận"

    def het_han(self, goi: tuple) -> str:
        """Chạy ở chuỗi nguồn: hoàn tiền khi chuỗi đích đã qua hạn mà chưa
        nhận. Bằng chứng không có được thay bằng phép tra kho của khối."""
        so_hieu, tu, _, so, han = goi
        if b"gui/%d" % so_hieu not in self.kho:
            return "từ chối: gói đã xong"
        if self.kia.cao < han:
            return "từ chối: chưa quá hạn ở chuỗi đích"
        if self.kia.chung(b"nhan/%d" % so_hieu):
            return "từ chối: chuỗi đích đã nhận"
        del self.kho[b"gui/%d" % so_hieu]
        self.so_du["ký quỹ"] -= so
        self.so_du[tu] += so
        return "đã hoàn tiền"


if __name__ == "__main__":
    A, B = Chuoi("A", {"An": 100}), Chuoi("B", {})
    A.kia, B.kia = B, A
    g1 = A.gui("An", "Bình", 30, han=10)
    g2 = A.gui("An", "Bình", 20, han=10)
    A.khoi(), B.khoi()
    c1, c2 = A.chung(b"gui/1"), A.chung(b"gui/2")
    print("gói 1, B ở khối 1 :", B.nhan(g1, c1))
    print("gói 1 nộp lại     :", B.nhan(g1, c1))
    print("gói 1 sửa số tiền :", B.nhan(g1[:3] + (99, 10), c1))
    print("gói 2 hết hạn sớm :", A.het_han(g2))
    B.khoi(9)
    print("gói 2, B ở khối 10:", B.nhan(g2, c2))
    print("gói 1 đòi hoàn    :", A.het_han(g1))
    print("gói 2 đòi hoàn    :", A.het_han(g2))
    print("gói 2 đòi lần nữa :", A.het_han(g2))
    print("chuỗi A:", A.so_du, " chuỗi B:", B.so_du)
