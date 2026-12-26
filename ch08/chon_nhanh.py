"""minichain có bằng chứng công việc: nhánh dài nhưng ít công, nút nhẹ."""
from dataclasses import replace

from minichain.giao_dich import GiaoDich
from minichain.khoa import Khoa
from minichain.khoi import Khoi
from minichain.pow import ChuoiPoW, cong, giai_nen, kiem_tieu_de

an, binh, chi = (Khoa.tu_ten(t) for t in ("An", "Bình", "Chi"))
SO = {an.dia_chi: 100, binh.dia_chi: 20}
tho, xau = Khoa.tu_ten("thợ đào").dia_chi, Khoa.tu_ten("kẻ xấu").dia_chi


def gd(k, so, den, tien):
    return GiaoDich(1, k.cong_khai, so, den.dia_chi, tien, 1).ky(k)


def noi(c, gds, luc, ai):
    k = c.tao(gds, luc, ai)
    return k, c.nhan(k)


def bang(ten, ds):
    print(ten)
    for k in ds:
        t = k.tieu_de
        print(f"  khối {t.chieu_cao:>2}  giây {t.thoi_gian:>4}  mục tiêu "
              f"{t.muc_tieu:08x}  công {cong(giai_nen(t.muc_tieu)):>6}  "
              f"nonce {t.nonce:>6}  mã {k.ma().hex()[:10]}")


that = ChuoiPoW(1, SO)                      # khối cách 5 giây, nhịp đích 10
chinh, luc = [], 0
for i in range(8):
    luc += 5
    gds = [gd(an, 0, binh, 30)] if i == 0 else []
    chinh.append(noi(that, gds, luc, tho)[0])
bang("chuỗi chính:", chinh)

gia = ChuoiPoW(1, SO)                       # ghi giờ cách xa để giữ độ khó thấp
nhanh, luc = [], 0
for i in range(9):
    luc += 50
    gds = [gd(an, 0, chi, 90)] if i == 0 else []
    nhanh.append(noi(gia, gds, luc, xau)[0])
bang("nhánh ghi giờ giả:", nhanh)

print("nút đầy đủ nhận nhánh giả:", {that.nhan(k) for k in nhanh})
print(f"  chuỗi chính cao {that.cao()}, tổng công "
      f"{that.tong_cong[that.dinh]}; nhánh cao {gia.cao()}, tổng công "
      f"{gia.tong_cong[gia.dinh]}")
print("nút nhẹ:", kiem_tieu_de([k.tieu_de for k in chinh], that),
      kiem_tieu_de([k.tieu_de for k in nhanh], that))

k = that.tao([], 70, tho)
de = replace(k.tieu_de, muc_tieu=0x207FFFFF, nonce=0)
print("tự hạ mục tiêu:", that.nhan(Khoi(de, ())),
      "| sửa nonce:", that.nhan(Khoi(replace(k.tieu_de, nonce=0), ())),
      "| đúng:", that.nhan(k))
