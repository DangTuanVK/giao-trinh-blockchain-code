"""Cầu nối khóa - đúc: ủy ban chữ ký và nút nhẹ kiểm bằng chứng Merkle."""
from minichain import merkle
from minichain.bam import sha256
from minichain.khoa import Khoa, kiem


class CauUyBan:
    """Đúc token khi đủ k chữ ký của ủy ban trên thông điệp."""
    def __init__(self, uy_ban: list, k: int):
        self.ds, self.k = uy_ban, k
        self.so_du, self.da_dung = {}, set()

    def duc(self, tin: bytes, ky: dict) -> str:
        dung = sum(i in range(len(self.ds)) and kiem(self.ds[i], tin, s)
                   for i, s in ky.items())
        if dung < self.k:
            return "từ chối: %d chữ ký" % dung
        return self._ghi(tin)

    def _ghi(self, tin: bytes) -> str:
        if sha256(tin) in self.da_dung:
            return "từ chối: đã dùng"
        self.da_dung.add(sha256(tin))
        ma, dich, ten, so = tin.decode().split("|")
        if dich != "chuỗi B":
            return "từ chối: sai chuỗi đích"
        self.so_du[ten] = self.so_du.get(ten, 0) + int(so)
        return "đúc %s cho %s" % (so, ten)


class CauNutNhe(CauUyBan):
    """Đúc khi sự kiện nằm trong khối đã được người kiểm chứng của A ký."""
    def __init__(self, nguoi_kc: list, sau: int):
        super().__init__(nguoi_kc, 2 * len(nguoi_kc) // 3 + 1)
        self.goc, self.sau = {}, sau

    def nap_tieu_de(self, cao: int, goc: bytes, ky: dict) -> bool:
        m = b"%d" % cao + goc
        if sum(kiem(self.ds[i], m, s) for i, s in ky.items()) >= self.k:
            self.goc[cao] = goc
        return cao in self.goc

    def duc_chung(self, tin: bytes, cao: int, chung: list) -> str:
        if cao not in self.goc or max(self.goc) < cao + self.sau:
            return "từ chối: khối chưa đủ sâu"
        if not merkle.kiem(tin, chung, self.goc[cao]):
            return "từ chối: bằng chứng sai"
        return self._ghi(tin)


K = [Khoa.tu_ten("uy ban %d" % i) for i in range(9)]
KC = [k.cong_khai for k in K]
THAT, GIA = "17|chuỗi B|An|100".encode(), "18|chuỗi B|Kẻ trộm|100000".encode()

c = CauUyBan(KC, 5)
print("1. cầu ủy ban 5 trên 9")
ky = {i: K[i].ky(THAT) for i in range(5)}
print("   5 chữ ký        :", c.duc(THAT, ky))
print("   nộp lại         :", c.duc(THAT, ky))
print("   4 khóa bị lộ    :", c.duc(GIA, {i: K[i].ky(GIA) for i in range(4)}))
print("   5 khóa bị lộ    :", c.duc(GIA, {i: K[i].ky(GIA) for i in range(5)}))

su_kien = [b"tx0", THAT, b"tx2", b"tx3"]            # khối 50 của chuỗi A
r = merkle.goc(su_kien)
n = CauNutNhe(KC, 2)


def tieu_de(cao, goc, ai):
    m = b"%d" % cao + goc
    return n.nap_tieu_de(cao, goc, {i: K[i].ky(m) for i in ai})


print("2. cầu nút nhẹ, cần", n.k, "trên 9 người kiểm chứng của chuỗi A")
print("   tiêu đề giả, 5 khóa:", tieu_de(49, sha256(GIA), range(5)))
tieu_de(50, r, range(7))
bc = merkle.bang_chung(su_kien, 1)
print("   khối 50, sớm    :", n.duc_chung(THAT, 50, bc))
tieu_de(52, sha256(b"52"), range(7))
print("   sau 2 khối      :", n.duc_chung(THAT, 50, bc))
print("   nộp lại         :", n.duc_chung(THAT, 50, bc))
print("   sự kiện bịa     :", n.duc_chung(GIA, 50, bc))
