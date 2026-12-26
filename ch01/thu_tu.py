"""Cùng hai lệnh, hai thứ tự, hai kết quả."""
from minichain.so_cai import SoCai

BAN_DAU = {"An": 100, "Bình": 20, "Chi": 0}
T1 = {"gui": "An", "nhan": "Bình", "tien": 70}
T2 = {"gui": "Bình", "nhan": "Chi", "tien": 50}
T3 = {"gui": "An", "nhan": "Chi", "tien": 80}      # tiêu lần hai số tiền của An

for ten, day in [("T1, T2", [T1, T2]), ("T2, T1", [T2, T1]),
                 ("T1, T3", [T1, T3]), ("T3, T1", [T3, T1])]:
    so = SoCai(BAN_DAU)
    kq = ["nhận" if so.ap_dung(t) else "từ chối" for t in day]
    print(f"{ten}: {kq} -> {so.so_du} (tổng {sum(so.so_du.values())})")
