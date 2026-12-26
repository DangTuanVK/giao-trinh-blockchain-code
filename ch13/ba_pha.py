"""Ba pha thực thi - sắp thứ tự - kiểm tra trên mô hình ba tổ chức."""
import random

from minichain.cap_phep import (NgoaiLe, Peer, lap_giao_dich, sap_thu_tu)
from minichain.khoa import Khoa

TEN = ["Org1", "Org2", "Org3"]
KHOA = {t: Khoa.tu_ten(t).cong_khai for t in TEN}
PEER = [Peer(t, (2, TEN), KHOA) for t in TEN]          # 2 trên 3
P1, P2, P3 = PEER


def nap(mp, ten, so):
    mp.dat(ten, so)


def chuyen(mp, tu, den, so):
    a, b = mp.lay(tu), mp.lay(den)
    if a < so:
        raise NgoaiLe("không đủ số dư")
    mp.dat(tu, a - so)
    mp.dat(den, b + so)


def ngau_nhien(mp, khoa):
    mp.dat(khoa, random.Random(mp.nut).random())       # mỗi peer một số


def ghi_khoi(hang, toi_da=10):
    for khoi in sap_thu_tu(hang, toi_da):
        ma = [p.xac_nhan(khoi) for p in PEER]
        assert ma[0] == ma[1] == ma[2] and P1.tt == P2.tt == P3.tt
        print("khối", P1.cao, ma[0])


def so_du():
    print("   ", {k: v for k, v in sorted(P1.tt.items())})


print("1. nạp số dư ban đầu")
ghi_khoi([lap_giao_dich([P1, P2], nap, t, s)
          for t, s in (("An", 100), ("Bình", 20), ("Chi", 0))])
so_du()
print("2. An -> Bình 30 và An -> Chi 80, chứng thực trên cùng trạng thái")
t1 = lap_giao_dich([P1, P2], chuyen, "An", "Bình", 30)
t2 = lap_giao_dich([P2, P3], chuyen, "An", "Chi", 80)
print("    tập đọc của giao dịch 2:", t2["doc"])
ghi_khoi([t1, t2])
so_du()
print("3. chứng thực lại giao dịch 2")
try:
    lap_giao_dich([P2, P3], chuyen, "An", "Chi", 80)
except NgoaiLe as e:
    print("    bị từ chối ở pha thực thi:", e)
print("4. chỉ Org1 chứng thực")
ghi_khoi([lap_giao_dich([P1], chuyen, "An", "Chi", 10)])
print("5. Org1 sửa tập ghi sau khi Org2 đã ký")
t = lap_giao_dich([P1, P2], chuyen, "An", "Chi", 10)
t["ghi"]["Chi"] = 1000
ghi_khoi([t])
print("6. chaincode không tất định")
try:
    lap_giao_dich([P1, P2], ngau_nhien, "x")
except NgoaiLe as e:
    print("    ứng dụng dừng:", e)
so_du()
