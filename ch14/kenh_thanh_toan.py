"""Kênh An - Bình: trả nhiều lần, đóng, công bố trạng thái cũ và bị phạt."""
from minichain.kenh import Ben, ChuoiGoc, Kenh


def mo():
    goc = ChuoiGoc({"An": 100, "Bình": 20})
    k = Kenh(goc, Ben("An"), Ben("Bình"), (60, 20), tre=144)
    for i, so in ((0, 25), (1, 5), (0, 30)):
        k.tra(i, so)
    return goc, k


goc, k = mo()
print("trạng thái (An, Bình):", [c[0] for c in k.cam_ket])
k.dong_hop_tac()
print("đóng hợp tác        :", goc.so_du, "| giao dịch trên chuỗi:", goc.so_gd)

goc, k = mo()
k.phat(0)                                   # An công bố bản mới nhất
print("đóng đơn phương     :", goc.so_du, "| phạt được:", k.trung_phat())
print("  An rút ngay       :", k.rut())
goc.cao += 144
print("  sau 144 khối      :", k.rut(), goc.so_du, "|", goc.so_gd, "giao dịch")

goc, k = mo()
k.phat(0, 0)                                # An gian lận: bản n = 0
print("An công bố bản cũ   :", goc.so_du)
print("  Bình phạt         :", k.trung_phat(), goc.so_du)

goc, k = mo()
k.phat(0, 0)
goc.cao += 144                              # Bình ngoại tuyến 144 khối
print("Bình không theo dõi :", k.rut(), goc.so_du)
goc, k = mo()
for _ in range(1000):
    k.tra(0, 1) if k.cam_ket[-1][0][0] else k.tra(1, 80)
k.dong_hop_tac()
print("1003 lần trả        :", goc.so_gd, "giao dịch trên chuỗi")
