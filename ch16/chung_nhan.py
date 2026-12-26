"""Chứng nhận kiểm chứng được: tiết lộ chọn lọc bằng mã băm có muối, danh sách
trạng thái để thu hồi. Mã minh họa, định dạng rút gọn so với chuẩn W3C."""
import json

from minichain.bam import sha256
from minichain.khoa import Khoa, kiem

truong, an, ke_gian = (Khoa.tu_ten(t) for t in ("Trường A", "An", "Dung"))


def js(x) -> bytes:
    return json.dumps(x, sort_keys=True, ensure_ascii=False).encode()


def bam_muc(muoi: str, ten: str, gia_tri) -> str:
    return sha256(js([muoi, ten, gia_tri])).hex()


def cap(ben_cap: Khoa, chu: bytes, muc: dict, chi_so: int) -> tuple:
    """Bên cấp ký danh sách mã băm; muối chỉ trao cho chủ thể."""
    mo = {t: (sha256(b"muoi" + t.encode()).hex()[:32], g) for t, g in muc.items()}
    than = {"chu": chu.hex(), "chi_so": chi_so,
            "bam": sorted(bam_muc(m, t, g) for t, (m, g) in mo.items())}
    return {"than": than, "ky": ben_cap.ky(js(than)).hex()}, mo


def trinh(chu: Khoa, cn: dict, mo: dict, ten: list, thach_thuc: str) -> dict:
    """Chủ thể mở một số mục và ký thách thức của bên kiểm tra."""
    mo_ra = {t: mo[t] for t in ten}
    return {"cn": cn, "mo": mo_ra, "khoa": chu.cong_khai.hex(),
            "ky": chu.ky(js([cn["ky"], mo_ra, thach_thuc])).hex()}


def kiem_tra(tr: dict, khoa_cap: bytes, thach_thuc: str, trang_thai: bytes) -> str:
    than, i = tr["cn"]["than"], tr["cn"]["than"]["chi_so"]
    if not kiem(khoa_cap, js(than), bytes.fromhex(tr["cn"]["ky"])):
        return "từ chối: chữ ký bên cấp sai"
    if tr["khoa"] != than["chu"]:
        return "từ chối: người trình không phải chủ thể"
    if not kiem(bytes.fromhex(than["chu"]),
                js([tr["cn"]["ky"], tr["mo"], thach_thuc]), bytes.fromhex(tr["ky"])):
        return "từ chối: chữ ký trên thách thức sai"
    if any(bam_muc(m, t, g) not in than["bam"] for t, (m, g) in tr["mo"].items()):
        return "từ chối: mục không có trong chứng nhận"
    if trang_thai[i // 8] >> (i % 8) & 1:
        return "từ chối: đã thu hồi"
    return "chấp nhận " + str({t: g for t, (_, g) in tr["mo"].items()})


muc = {"họ tên": "An", "ngày sinh": "2004-05-17", "bằng": "Kỹ sư", "điểm": 3.4}
trang_thai = bytearray(16384)                   # 131072 bit, một bit mỗi chứng nhận
cn, mo = cap(truong, an.cong_khai, muc, chi_so=1234)
print("chứng nhận:", len(js(cn)), "byte |", len(cn["than"]["bam"]), "mã băm")

K = truong.cong_khai
t = trinh(an, cn, mo, ["bằng"], "n1")
print("An mở mục 'bằng'         :", kiem_tra(t, K, "n1", trang_thai))
print("dùng lại cho thách thức 2:", kiem_tra(t, K, "n2", trang_thai))
print("Dung trình của An        :", kiem_tra(trinh(ke_gian, cn, mo, ["bằng"], "n1"), K, "n1", trang_thai))
mo2 = dict(mo, điểm=(mo["điểm"][0], 3.9))
print("An sửa điểm              :", kiem_tra(trinh(an, cn, mo2, ["điểm"], "n1"), K, "n1", trang_thai))
trang_thai[1234 // 8] |= 1 << (1234 % 8)
print("sau khi trường thu hồi   :", kiem_tra(t, K, "n1", trang_thai))

# Không có muối: mã băm của ngày sinh dò được
dich, thu = sha256(js(["", "ngày sinh", "2004-05-17"])).hex(), 0
for nam in range(1950, 2011):
    for th in range(1, 13):
        for ng in range(1, 32):
            thu += 1
            if bam_muc("", "ngày sinh", "%d-%02d-%02d" % (nam, th, ng)) == dich:
                print("không muối: dò ra ngày sinh sau", thu, "lần thử")
