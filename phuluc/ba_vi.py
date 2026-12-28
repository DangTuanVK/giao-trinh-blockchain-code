"""Ba ví, sổ ban đầu, giao dịch qua lại và tra cứu chuỗi."""
from minichain.giao_dich import GiaoDich, VungCho
from minichain.khoa import Khoa
from minichain.pow import ChuoiPoW

TEN = ("An", "Bình", "Chi")
vi = [Khoa.tu_ten(t) for t in TEN]
SO = {k.dia_chi: v for k, v in zip(vi, (100, 20, 0))}
ten = {k.dia_chi: t for k, t in zip(vi, TEN)}
chuoi, cho, so = ChuoiPoW(1, SO, nhip=1000), VungCho(), [0, 0, 0]


def gui(i, j, tien, phi):
    g = GiaoDich(1, vi[i].cong_khai, so[i], vi[j].dia_chi, tien, phi).ky(vi[i])
    so[i] += 1
    cho.them(g)


def dao(i):
    """Chủ của nút i đào khối và nhận phí."""
    gds, t = cho.chon(chuoi.tt, 10), 1000 * (chuoi.cao() + 1)
    k = chuoi.tao(gds, t, vi[i].dia_chi)
    chuoi.nhan(k)
    t = k.tieu_de
    print(f"khối {t.chieu_cao} {k.ma().hex()[:12]} do {TEN[i]} đào, "
          f"{len(k.giao_dich)} giao dịch, số dư "
          f"{[chuoi.tt.tk[v.dia_chi][0] for v in vi]}")
    return k


print(f"khối gốc {chuoi.goc.hex()[:12]}")
gui(0, 1, 30, 1)
gui(0, 2, 10, 2)
khoi = [dao(0)]
gui(2, 1, 4, 1)
gui(1, 0, 25, 1)
gui(1, 2, 5, 2)
khoi.append(dao(1))
gui(0, 2, 7, 1)
khoi.append(dao(2))

print("lịch sử của Chi:")
c = vi[2].dia_chi
for k in khoi:
    for g in k.giao_dich:
        if c in (g.gui, g.den):
            v = g.tien if g.den == c else -g.tien - g.phi
            print(f"  khối {k.tieu_de.chieu_cao} {g.ma().hex()[:12]} "
                  f"{ten[g.gui]} -> {ten[g.den]}: {v:+}")
    phi = sum(g.phi for g in k.giao_dich)
    if k.tieu_de.nguoi_tao == c:
        print(f"  khối {k.tieu_de.chieu_cao} phí nhận được: {phi:+}")
