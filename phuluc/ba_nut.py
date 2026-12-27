"""Toàn cảnh minichain: ba nút, một lần đứt mạng, tổ chức lại, nút nhẹ."""
from minichain import merkle
from minichain.giao_dich import GiaoDich, VungCho
from minichain.khoa import Khoa
from minichain.mang import Mang, NutKhoi
from minichain.pow import ChuoiPoW, cong, giai_nen, kiem_tieu_de

an, binh, chi, tho = (Khoa.tu_ten(t) for t in ("An", "Bình", "Chi", "thợ"))
SO = {an.dia_chi: 100, binh.dia_chi: 20, chi.dia_chi: 0}


def chuoi():
    return ChuoiPoW(1, SO, nhip=1000)       # nhịp đích 1000 ms


def gd(k, so, den, tien, phi):
    return GiaoDich(1, k.cong_khai, so, den.dia_chi, tien, phi).ky(k)


def so_du(c):
    return [c.tt.tk.get(k.dia_chi, [0])[0] for k in (an, binh, chi, tho)]


def in_nut(nhan):
    print(f"t = {m.t}: {nhan}")
    for n in nut:
        c = n.chuoi
        print(f"  {n.ten}: cao {c.cao()}, đỉnh {c.dinh.hex()[:6]}, "
              f"An, Bình, Chi, thợ = {so_du(c)}")


m = Mang()                                  # mỗi chặng trễ 50 ms
nut = [NutKhoi(m, t, chuoi(), ke) for t, ke in
       (("A", "B"), ("B", "AC"), ("C", "B"))]
A, B, C = nut
cho = {n.ten: VungCho() for n in nut}       # vùng chờ của từng nút


def tao(n, toi_da=10):
    gds = cho[n.ten].chon(n.chuoi.tt, toi_da)
    return n.tao(gds, tho.dia_chi)


g1, g2 = gd(an, 0, binh, 30, 1), gd(an, 1, chi, 5, 1)
g3 = gd(binh, 0, chi, 10, 2)
print("vùng chờ của A:", cho["A"].them(g1))
m.chay(1000)
k1 = tao(A)
m.chay(1900)
in_nut("khối 1 đã lan tới mọi nút")

m.cat = lambda a, b: "A" in (a, b)          # A mất liên lạc với B
print("vùng chờ của A:", cho["A"].them(g2), "| của B:", cho["B"].them(g3))
m.chay(2000)
tao(A)
m.chay(2100)
tao(B)
m.chay(3000)
tao(B)
m.chay(3500)
in_nut("đứt mạng, hai nhánh")

m.cat = lambda a, b: False                  # nối lại
m.chay(4000)
tao(B)
m.chay(4900)
in_nut("nối lại, B vừa tạo khối 4")
print("nhật ký của A:", [f"{t:.0f}: {kq}" for t, _, kq in A.nhat_ky])

m.chay(5000)
k5 = tao(A)
m.chay(5900)
in_nut("A đưa lại giao dịch bị gỡ vào khối 5")
print("số giao dịch trong khối 5:", len(k5.giao_dich),
      "| tổng tiền:", sum(so_du(A.chuoi)))
print("thông điệp:", m.dem)

ds, x = [], C.chuoi.dinh                    # nút nhẹ xin tiêu đề từ C
while x != C.chuoi.goc:
    ds.insert(0, C.chuoi.khoi[x].tieu_de)
    x = ds[0].truoc
la = [g.ra_byte() for g in k5.giao_dich]
chung = merkle.bang_chung(la, la.index(g2.ra_byte()))
print("nút nhẹ: tổng công", kiem_tieu_de(ds, chuoi()), "| công của khối 5",
      cong(giai_nen(ds[-1].muc_tieu)), "| g2 có trong khối 5:",
      merkle.kiem(g2.ra_byte(), chung, ds[-1].goc_gd))
