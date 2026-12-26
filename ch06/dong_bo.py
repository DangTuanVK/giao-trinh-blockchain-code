"""Bốn nút minichain: lan khối, mạng chia đôi, nối lại, nút mới đồng bộ."""
from minichain.giao_dich import GiaoDich
from minichain.khoa import Khoa
from minichain.khoi import Chuoi
from minichain.mang import Mang, NutKhoi

an, binh, chi = (Khoa.tu_ten(t) for t in ("An", "Bình", "Chi"))
SO = {an.dia_chi: 100, binh.dia_chi: 20}
tho = Khoa.tu_ten("nút 1").dia_chi
KE = {"N1": "N2 N3", "N2": "N1 N4", "N3": "N1 N4", "N4": "N2 N3"}


def gd(k, so, den, tien):
    return GiaoDich(1, k.cong_khai, so, den.dia_chi, tien, 1).ky(k)


def dinh_vi(cao: int) -> list:
    """Chiều cao trong bản định vị: các khối cuối, sau đó bước gấp đôi."""
    ra, buoc = [cao], 1
    while cao > 0:
        cao = max(cao - buoc, 0)
        if len(ra) > 10:
            buoc *= 2
        ra.append(cao)
    return ra


def tinh_trang(mang):
    return "  ".join(f"{t}: {n.chuoi.cao()}/{n.chuoi.dinh.hex()[:4]}"
                     for t, n in sorted(mang.nut.items()))


m = Mang(tre=lambda a, b, rng: 40 if {a, b} != {"N3", "N4"} else 90)
for t, ke in KE.items():
    NutKhoi(m, t, Chuoi(1, SO), ke.split())
n = m.nut

m.chay(1000)
n["N1"].tao([gd(an, 0, binh, 30)], tho)
m.chay(2000)
print("khối 1 tới:", {t: x.nhat_ky[0][0] for t, x in n.items()}, "|", m.dem)

m.cat = lambda a, b: (a in ("N1", "N3")) != (b in ("N1", "N3"))
n["N1"].tao([gd(an, 1, binh, 50)], tho)     # phía N1, N3
n["N2"].tao([gd(an, 1, chi, 60)], tho)      # phía N2, N4
m.chay(3000)
n["N4"].tao([], tho)
m.chay(4000)
print("chia đôi  ", tinh_trang(m))

m.cat = lambda a, b: False
n["N4"].thong_bao(n["N4"].chuoi.dinh)       # nối lại, N4 báo đỉnh
m.chay(5000)
print("nối lại   ", tinh_trang(m), "| N3:", n["N3"].nhat_ky[-1][2])

for _ in range(6):
    m.chay(m.t + 1000)
    n["N1"].tao([], tho)
m.chay(m.t + 1000)
m.dem.clear()
moi = NutKhoi(m, "N5", Chuoi(1, SO), ["N1"])
bat_dau = m.t
n["N1"].ke.append("N5")
n["N1"].thong_bao(n["N1"].chuoi.dinh)
m.chay(m.t + 5000)
xong = moi.nhat_ky[-1][0]
print("nút mới   ", tinh_trang(m))
print(f"N5 tải {len(moi.nhat_ky)} khối từ đỉnh lùi về gốc trong "
      f"{xong - bat_dau} ms, {m.dem}")
print("bản định vị của chuỗi cao 1000:", dinh_vi(1000))
