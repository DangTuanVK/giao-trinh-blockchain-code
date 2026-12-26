"""Chuỗi khối có cấp phép: chính sách, ba pha thực thi - sắp thứ tự - kiểm
tra, dữ liệu riêng tư (Chương 13). Mô hình rút gọn của Hyperledger Fabric.
"""
import itertools
import json

from minichain.bam import sha256
from minichain.khoa import Khoa, kiem


# --- Chính sách: tên tổ chức, hoặc (n, [chính sách con]) -------------------
def thoa(cs, ky: frozenset) -> bool:
    """Tập tổ chức `ky` đã ký có thỏa chính sách không?"""
    if isinstance(cs, str):
        return cs in ky
    n, con = cs
    return sum(thoa(c, ky) for c in con) >= n


def va(*con):
    return len(con), list(con)


def hoac(*con):
    return 1, list(con)


def gop(quy_tac: str, con: list):
    """Chính sách gộp (ImplicitMeta): ANY, ALL hoặc MAJORITY."""
    n = {"ANY": min(1, len(con)), "ALL": len(con),
         "MAJORITY": len(con) // 2 + 1}[quy_tac]
    return n, list(con)


def to_chuc(cs) -> set:
    if isinstance(cs, str):
        return {cs}
    return set().union(*(to_chuc(c) for c in cs[1]))


def tap_toi_thieu(cs) -> list:
    """Các tập tổ chức nhỏ nhất theo quan hệ bao hàm thỏa chính sách."""
    ten, ra = sorted(to_chuc(cs)), []
    for k in range(1, len(ten) + 1):
        for t in itertools.combinations(ten, k):
            t = frozenset(t)
            if thoa(cs, t) and not any(r <= t for r in ra):
                ra.append(t)
    return ra


def nguong(cs) -> tuple:
    """(số tổ chức ít nhất để tự chứng thực, số ít nhất để chặn)."""
    ten = to_chuc(cs)
    chan = next(k for k in range(1, len(ten) + 1)
                if any(not thoa(cs, frozenset(ten - set(t)))
                       for t in itertools.combinations(sorted(ten), k)))
    return min(map(len, tap_toi_thieu(cs))), chan


# --- Pha 1: thực thi và chứng thực -----------------------------------------
class NgoaiLe(Exception):
    pass


class MoPhong:
    """Môi trường chạy chaincode: đọc trạng thái, gom tập đọc và tập ghi."""
    def __init__(self, trang_thai: dict, nut: str):
        self._tt, self.nut = trang_thai, nut
        self.doc, self.ghi = {}, {}

    def lay(self, khoa):
        gt, pb = self._tt.get(khoa, (None, None))
        self.doc[khoa] = pb             # chỉ ghi lại phiên bản
        return gt                       # không thấy giá trị vừa ghi

    def dat(self, khoa, gia_tri):
        self.ghi[khoa] = gia_tri


def dong_goi(doc: dict, ghi: dict) -> bytes:
    return json.dumps([sorted(doc.items()), sorted(ghi.items())]).encode()


class Peer:
    def __init__(self, to_chuc: str, chinh_sach, ds_khoa: dict):
        self.ten, self.cs, self.ds = to_chuc, chinh_sach, ds_khoa
        self.khoa = Khoa.tu_ten(to_chuc)
        self.tt, self.cao = {}, 0       # khóa -> (giá trị, (khối, vị trí))

    def chung_thuc(self, ham, *doi) -> tuple:
        mp = MoPhong(self.tt, self.ten)
        ham(mp, *doi)                   # trạng thái của peer không đổi
        return mp.doc, mp.ghi, self.khoa.ky(dong_goi(mp.doc, mp.ghi))

    # --- Pha 3: kiểm tra và ghi ---
    def xac_nhan(self, khoi: list) -> list:
        self.cao += 1
        ma = []
        for i, gd in enumerate(khoi):
            m = dong_goi(gd["doc"], gd["ghi"])
            ky = frozenset(t for t, s in gd["ky"].items()
                           if t in self.ds and kiem(self.ds[t], m, s))
            if not thoa(self.cs, ky):
                ma.append("ENDORSEMENT_POLICY_FAILURE")
            elif any(self.tt.get(k, (None, None))[1] != pb
                     for k, pb in gd["doc"].items()):
                ma.append("MVCC_READ_CONFLICT")
            else:
                for k, gt in gd["ghi"].items():
                    self.tt[k] = (gt, (self.cao, i))
                ma.append("VALID")
        return ma                       # giao dịch lỗi vẫn nằm trong khối


def lap_giao_dich(cac_peer: list, ham, *doi) -> dict:
    """Ứng dụng xin chứng thực và ghép chữ ký nếu mọi kết quả trùng nhau."""
    tl = {p.ten: p.chung_thuc(ham, *doi) for p in cac_peer}
    goi = {dong_goi(d, g) for d, g, _ in tl.values()}
    if len(goi) != 1:
        raise NgoaiLe("các peer trả về tập đọc ghi khác nhau")
    doc, ghi, _ = next(iter(tl.values()))
    return {"doc": doc, "ghi": ghi, "ky": {t: s for t, (_, _, s) in tl.items()}}


# --- Pha 2: sắp thứ tự (chỉ xếp, không đọc nội dung) ------------------------
def sap_thu_tu(hang: list, toi_da: int) -> list:
    return [hang[i:i + toi_da] for i in range(0, len(hang), toi_da)]


# --- Dữ liệu riêng tư -------------------------------------------------------
def bam_rieng(khoa: str, gia_tri: bytes) -> tuple:
    """Phần được ghi lên khối: mã băm của khóa và của giá trị."""
    return sha256(khoa.encode()), sha256(gia_tri)
