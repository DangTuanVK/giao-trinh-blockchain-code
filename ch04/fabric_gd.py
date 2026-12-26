"""Vòng đời giao dịch kiểu Fabric: mã giao dịch, chạy thử, chứng thực, đóng gói."""
import json

from minichain.bam import sha256
from minichain.khoa import Khoa, kiem


def chuyen(doc, gui, nhan, tien):
    """Chaincode: đọc trạng thái qua doc(), trả về các khóa cần ghi."""
    a, b = doc(gui), doc(nhan)
    if a < tien:
        raise ValueError("không đủ số dư")
    return {gui: a - tien, nhan: b + tien}


def chay_thu(trang_thai, ham, *doi_so):
    """Chạy thử không sửa trạng thái, ghi lại tập đọc kèm phiên bản và tập ghi."""
    tap_doc = {}

    def doc(khoa):
        gia_tri, phien_ban = trang_thai[khoa]
        tap_doc[khoa] = phien_ban
        return gia_tri
    tap_ghi = ham(doc, *doi_so)
    return {"doc": tap_doc, "ghi": tap_ghi}


def ma_hoa(x) -> bytes:
    return json.dumps(x, sort_keys=True, ensure_ascii=False).encode()


def chung_thuc(khoa_peer, ma_gd, ket_qua):
    return khoa_peer.cong_khai, khoa_peer.ky(ma_gd.encode() + ma_hoa(ket_qua))


def du_chinh_sach(gd, to_chuc, can):
    """Đếm số tổ chức khác nhau có chữ ký đúng trên cùng một kết quả."""
    m = gd["ma"].encode() + ma_hoa(gd["ket_qua"])
    dung = {to_chuc[pk] for pk, ck in gd["chung_thuc"]
            if pk in to_chuc and kiem(pk, m, ck)}
    return len(dung) >= can


peer = {t: Khoa.tu_ten("peer." + t) for t in ("Org1", "Org2", "Org3")}
to_chuc = {k.cong_khai: t for t, k in peer.items()}
tt = {"An": (100, (1, 0)), "Bình": (20, (1, 1)), "Chi": (0, (1, 2))}

creator = b"Org1MSP|" + Khoa.tu_ten("An").cong_khai       # thay cho chứng thư X.509
nonce = bytes(range(24))
ma = sha256(nonce + creator).hex()
print("mã giao dịch = SHA-256(nonce || creator) =", ma[:16] + "...")

kq = chay_thu(tt, chuyen, "An", "Bình", 30)
print("tập đọc (khóa: phiên bản):", kq["doc"])
print("tập ghi:", kq["ghi"], "| trạng thái sau chạy thử:", {k: v[0] for k, v in tt.items()})

gd = {"ma": ma, "ket_qua": kq, "chung_thuc": [chung_thuc(peer["Org1"], ma, kq)]}
print("một tổ chức ký, chính sách 2 trên 3:", du_chinh_sach(gd, to_chuc, 2))
gd["chung_thuc"].append(chung_thuc(peer["Org1"], ma, kq))
print("Org1 ký hai lần:", du_chinh_sach(gd, to_chuc, 2))
gd["chung_thuc"].append(chung_thuc(peer["Org3"], ma, kq))
print("thêm Org3:", du_chinh_sach(gd, to_chuc, 2))
gd["ket_qua"] = {"doc": kq["doc"], "ghi": {"An": 100, "Bình": 50}}
print("khách sửa tập ghi:", du_chinh_sach(gd, to_chuc, 2))
