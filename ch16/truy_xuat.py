"""Truy xuất nguồn gốc: nhật ký có chữ ký, neo gốc Merkle, và giới hạn."""
import json

from minichain import merkle
from minichain.bam import sha256
from minichain.khoa import Khoa, kiem

BEN = {t: Khoa.tu_ten(t) for t in ("nông trại", "xưởng rang", "vận chuyển", "cửa hàng")}


def ma_hoa(sk: dict) -> bytes:
    return json.dumps(sk, sort_keys=True, ensure_ascii=False).encode()


def ghi(nhat_ky: list, ben: str, lo: str, viec: str, kg: int) -> None:
    """Thêm một sự kiện: trỏ tới sự kiện trước và có chữ ký của bên ghi."""
    truoc = sha256(ma_hoa(nhat_ky[-1])).hex() if nhat_ky else ""
    sk = {"ben": ben, "lo": lo, "viec": viec, "kg": kg, "truoc": truoc}
    sk["ky"] = BEN[ben].ky(ma_hoa(sk)).hex()
    nhat_ky.append(sk)


def loi(nhat_ky: list) -> list:
    """Kiểm liên kết, chữ ký và cân bằng khối lượng."""
    kq, truoc, kg = [], "", None
    for i, sk in enumerate(nhat_ky):
        than = {k: v for k, v in sk.items() if k != "ky"}
        if sk["truoc"] != truoc:
            kq.append("%d: đứt liên kết" % i)
        if not kiem(BEN[sk["ben"]].cong_khai, ma_hoa(than), bytes.fromhex(sk["ky"])):
            kq.append("%d: chữ ký sai" % i)
        if kg is not None and sk["kg"] > kg:
            kq.append("%d: khối lượng tăng từ %d lên %d kg" % (i, kg, sk["kg"]))
        truoc, kg = sha256(ma_hoa(sk)).hex(), sk["kg"]
    return kq


def lap(kg_rang=80, kg_dau=100) -> list:
    nk = []
    ghi(nk, "nông trại", "L7", "thu hoạch", kg_dau)
    ghi(nk, "xưởng rang", "L7", "rang", kg_rang)
    ghi(nk, "vận chuyển", "L7", "giao", kg_rang)
    ghi(nk, "cửa hàng", "L7", "nhận", kg_rang)
    return nk


def goc(nk: list) -> bytes:
    return merkle.goc([ma_hoa(s) for s in nk])


that = lap()
neo = goc(that)                                 # ghi lên chuỗi công khai
print("gốc đã neo:", neo.hex()[:16], "| lỗi:", loi(that))

i = 1                                           # người mua kiểm một sự kiện
chung = merkle.bang_chung([ma_hoa(s) for s in that], i)
print("sự kiện 1 thuộc lô đã neo:", merkle.kiem(ma_hoa(that[i]), chung, neo),
      "| bằng chứng", len(chung), "mã băm")

sua = [dict(s) for s in that]                   # một bên sửa bản ghi của mình
sua[1]["kg"] = 95
print("sửa sự kiện 1       :", loi(sua), "| khớp gốc:", goc(sua) == neo)

thong_dong = lap(kg_rang=95)                    # mọi bên cùng ký lại
print("mọi bên cùng ký lại :", loi(thong_dong), "| khớp gốc:", goc(thong_dong) == neo)

tron = lap(kg_rang=120)                         # trộn thêm hàng ngoài
print("trộn hàng, khai thật:", loi(tron))

gia = lap(kg_rang=120, kg_dau=150)              # khai sai từ nguồn
print("khai sai từ nguồn   :", loi(gia), "| gốc hợp lệ như mọi gốc khác")
