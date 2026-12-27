"""Bốn nút minichain bằng chứng cổ phần: chốt, chia đôi mạng, phiếu bị phạt."""
from minichain.giao_dich import GiaoDich
from minichain.khoa import Khoa
from minichain.mang import Mang, NutKhoi
from minichain.pos import (ChuoiPoS, Phieu, kiem_chung_chi, nguoi_de_xuat,
                           vi_pham)

an, binh = Khoa.tu_ten("An"), Khoa.tu_ten("Bình")
SO = {an.dia_chi: 100, binh.dia_chi: 20}
KHOA = {t: Khoa.tu_ten("trình xác thực " + t) for t in "ABCD"}
CP = {k.dia_chi: 25 for k in KHOA.values()}
TEN = {k.dia_chi: t for t, k in KHOA.items()}
SLOT = 1000                                 # một slot dài 1000 ms


class NutPoS(NutKhoi):
    def slot_moi(self, slot: int) -> None:
        """Đầu slot: người đề xuất tạo khối; giữa slot: mọi nút bỏ phiếu."""
        c, k = self.chuoi, KHOA[self.ten]
        if nguoi_de_xuat(c.goc, slot, CP) == k.dia_chi:
            gds = [g for g in self.be if not c.tt.loi(g)]
            self._xu_ly(None, c.tao_ky(gds[:1], slot, k))
        self.mang.hen(SLOT // 2, self.bo_phieu)

    def bo_phieu(self) -> None:
        if self.chuoi.dinh != self.chuoi.goc:
            p = self.chuoi.bo_phieu(KHOA[self.ten])
            if p.dich[0] > self.da_ky:      # không ký hai phiếu cùng đích
                self.da_ky = p.dich[0]
                for b in self.ke:
                    self.mang.gui(self.ten, b, "phieu", p)
                self.nhan(self.ten, "phieu", p)

    def nhan(self, tu, loai, dl) -> None:
        if loai != "phieu":
            super().nhan(tu, loai, dl)
        elif self.chuoi.nhan_phieu(dl) == "liên kết sai":
            self.phieu_cho.append(dl)       # chưa có khối đích
        else:
            self.kho.append(dl)

    def _xu_ly(self, tu, k) -> None:
        super()._xu_ly(tu, k)
        cho, self.phieu_cho = self.phieu_cho, []
        for p in cho:
            self.nhan(tu, "phieu", p)


m = Mang()
for t in "ABCD":
    x = NutPoS(m, t, ChuoiPoS(1, SO, CP), [u for u in "ABCD" if u != t])
    x.da_ky, x.phieu_cho, x.kho = 0, [], []
    x.be = [GiaoDich(1, an.cong_khai, i, binh.dia_chi, 10, 1).ky(an)
            for i in range(5)]


def chay(tu: int, den: int) -> None:
    goc = m.nut["A"].chuoi.goc
    for slot in range(tu, den + 1):
        for x in m.nut.values():
            x.slot_moi(slot)
        m.chay(slot * SLOT)
        print(f"  slot {slot:>2}, đề xuất "
              f"{TEN[nguoi_de_xuat(goc, slot, CP)]}:",
              "  ".join(f"{t} {x.chuoi.cao()}/{x.chuoi.dinh.hex()[:3]}"
                        f" chốt {x.chuoi.cao(x.chuoi.chot)}"
                        for t, x in m.nut.items()))


print("mạng bình thường:")
chay(1, 5)
m.cat = lambda a, b: (a in "AB") != (b in "AB")
print("chia đôi {A, B} và {C, D}:")
chay(6, 10)
m.cat = lambda a, b: False
for x in m.nut.values():                    # nối lại: trao đổi đỉnh và phiếu
    x.thong_bao(x.chuoi.dinh)
    for b in x.ke:
        m.gui(x.ten, b, "phieu", x.chuoi.moi_nhat[KHOA[x.ten].dia_chi])
print("nối lại:")
chay(11, 15)

c = m.nut["A"].chuoi
(s, t), ph = max(((l, p) for l, p in c.lien_ket.items()
                  if l[1] in c.bien_minh), key=lambda x: c.cao(x[0][1]))
ds = list(ph.values())
print(f"chứng chỉ cho khối {c.cao(t)}: {len(ds)} phiếu, đủ:",
      kiem_chung_chi(ds, CP), "| bớt còn 2 phiếu:",
      kiem_chung_chi(ds[:2], CP), "| lặp phiếu:",
      kiem_chung_chi(ds[:2] * 2, CP))
goc = (0, c.goc)
a = Phieu(KHOA["D"].cong_khai, goc, (3, b"\1" * 32)).ky(KHOA["D"])
for ten, b in (("cùng đích 3", Phieu(a.khoa, goc, (3, b"\2" * 32))),
               ("1 -> 2 nằm trong 0 -> 3",
                Phieu(a.khoa, (1, b"\3" * 32), (2, b"\4" * 32))),
               ("3 -> 4", Phieu(a.khoa, (3, b"\1" * 32), (4, b"\5" * 32)))):
    print(f"phiếu 0 -> 3 và phiếu {ten}:", vi_pham(a, b.ky(KHOA["D"]))
          or "không vi phạm")
