"""Ví nhẹ của minichain: chỉ giữ tiêu đề, kiểm giao dịch bằng bằng chứng Merkle."""
import json
from minichain.merkle import bang_chung, goc, kiem
from minichain.so_cai import ma_bam


def byte(lenh: dict) -> bytes:
    return json.dumps(lenh, sort_keys=True, ensure_ascii=False).encode()


class NutDayDu:
    def __init__(self):
        self.tieu_de, self.than = [], []

    def them_khoi(self, cac_lenh: list) -> None:
        truoc = ma_bam(self.tieu_de[-1]) if self.tieu_de else "0" * 64
        du_lieu = [byte(x) for x in cac_lenh]
        self.tieu_de.append({"so": len(self.tieu_de), "truoc": truoc,
                             "goc": goc(du_lieu).hex()})
        self.than.append(du_lieu)

    def chung_minh(self, so: int, i: int) -> tuple:
        return self.than[so][i], bang_chung(self.than[so], i)


class ViNhe:
    def __init__(self):
        self.tieu_de = []

    def nhan(self, td: dict) -> bool:
        if self.tieu_de and td["truoc"] != ma_bam(self.tieu_de[-1]):
            return False
        self.tieu_de.append(td)
        return True

    def kiem_lenh(self, so: int, d: bytes, chung: list) -> bool:
        return kiem(d, chung, bytes.fromhex(self.tieu_de[so]["goc"]))


nut, vi = NutDayDu(), ViNhe()
for so in range(3):
    nut.them_khoi([{"gui": f"A{so}", "nhan": f"B{i}", "tien": 10 * i + so}
                   for i in range(1000)])
print("nhận tiêu đề:", [vi.nhan(td) for td in nut.tieu_de])
d, chung = nut.chung_minh(1, 742)
print("lệnh:", d.decode())
print("bằng chứng:", len(chung), "giá trị; kiểm:", vi.kiem_lenh(1, d, chung))
print("sửa tiền:", vi.kiem_lenh(1, d.replace(b"7421", b"9421"), chung))
print("sai khối:", vi.kiem_lenh(2, d, chung))
gia = {"so": 3, "truoc": "0" * 64, "goc": goc([b"gia"]).hex()}
print("tiêu đề không nối vào chuỗi:", vi.nhan(gia))
print("ví giữ", sum(len(byte(t)) for t in vi.tieu_de), "byte; nút giữ thêm",
      sum(len(x) for k in nut.than for x in k), "byte thân khối")
