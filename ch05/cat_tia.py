"""Ba cách khởi động một nút: phát lại, bản chụp, và giới hạn của cắt tỉa."""
from minichain.giao_dich import GiaoDich, TrangThai
from minichain.khoa import Khoa
from minichain.khoi import Chuoi, goc_trang_thai

an, binh, chi = (Khoa.tu_ten(t) for t in ("An", "Bình", "Chi"))
SO = {an.dia_chi: 100, binh.dia_chi: 20}

nguon = Chuoi(1, SO)
for i in range(12):                         # 12 khối, mỗi khối một giao dịch
    k, den = ((an, binh), (binh, an))[i % 2]
    so = nguon.tt.tk[k.dia_chi][1]
    g = GiaoDich(1, k.cong_khai, so, den.dia_chi, 3 + i, 1).ky(k)
    nguon.nhan(nguon.tao([g], 10 * (i + 1), chi.dia_chi))

chuoi = []                                  # các khối từ gốc tới đỉnh
m = nguon.dinh
while m != nguon.goc:
    chuoi.append(nguon.khoi[m]); m = nguon.khoi[m].tieu_de.truoc
chuoi.reverse()
print("cao", nguon.cao(), "| byte thân khối",
      sum(len(g.ra_byte()) for k in chuoi for g in k.giao_dich),
      "| byte tiêu đề", sum(len(k.tieu_de.ra_byte()) for k in chuoi))

a = Chuoi(1, SO)                            # cách 1: phát lại từ khối gốc
for k in chuoi:
    a.nhan(k)
print("phát lại 12 khối, cùng trạng thái:", a.tt.tk == nguon.tt.tk)


def tu_ban_chup(tieu_de_tin, ban_chup, khoi_sau):
    """Cách 2: nhận bản chụp ở tiêu đề đã tin, phát lại phần còn lại."""
    tt = TrangThai(1, {})
    tt.tk = {d: list(x) for d, x in ban_chup.items()}
    if goc_trang_thai(tt) != tieu_de_tin.goc_tt:
        return "bản chụp không khớp gốc trạng thái"
    truoc = tieu_de_tin.ma()
    for k in khoi_sau:
        assert k.tieu_de.truoc == truoc
        for g in k.giao_dich:
            assert tt.loi(g) == ""
            tt.ap_dung(g, k.tieu_de.nguoi_tao)
        assert goc_trang_thai(tt) == k.tieu_de.goc_tt
        truoc = k.ma()
    return tt.tk


b = Chuoi(1, SO)
for k in chuoi[:8]:
    b.nhan(k)
chup = {d: list(x) for d, x in b.tt.tk.items()}
print("bản chụp ở khối 8 và 4 khối sau:",
      tu_ban_chup(chuoi[7].tieu_de, chup, chuoi[8:]) == nguon.tt.tk)
chup[an.dia_chi][0] += 1
print("sửa số dư trong bản chụp:", tu_ban_chup(chuoi[7].tieu_de, chup, chuoi[8:]))

GIU = 5                                     # chỉ giữ dữ liệu của 5 khối cuối
for k in chuoi[:-GIU]:
    nguon.hoan_tac.pop(k.ma())
print("sau cắt tỉa, tổ chức lại được tối đa", len(nguon.hoan_tac), "khối")
