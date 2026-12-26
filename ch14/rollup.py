"""Optimistic rollup rút gọn: lô 1024 giao dịch, một bước gian lận."""
import random

from minichain.rollup import (ap_dung, chay_lo, chia_doi, goc_tt, mot_buoc,
                              nhan_chung)

ng = random.Random(14)
N, M, SAI = 256, 1024, 617
dau = [1000] * N
lo = [(ng.randrange(N), ng.randrange(N), ng.randint(1, 50)) for _ in range(M)]

that = chay_lo(dau, lo)                         # người giám sát chạy đúng
gia = that[:SAI]                                # bên xếp thứ tự gian lận
tt = ap_dung(that[SAI - 1], lo[SAI - 1])
tt[7] += 5000                                   # tự cộng tiền ở bước 617
gia.append(tt)
for gd in lo[SAI:]:
    gia.append(ap_dung(gia[-1], gd))

r_that, r_gia = [goc_tt(t) for t in that], [goc_tt(t) for t in gia]
print("tài khoản", N, "| giao dịch", M)
print("gốc cuối đúng:", r_that[-1].hex()[:16], "| công bố:", r_gia[-1].hex()[:16])
buoc, vong = chia_doi(r_that, r_gia)
print("chia đôi: lệch ở bước", buoc, "sau", vong, "vòng")

gd, nc = lo[buoc - 1], nhan_chung(that[buoc - 1], lo[buoc - 1])
kq = mot_buoc(r_that[buoc - 1], gd, nc)
print("L1 tính lại bước", buoc, ":", kq.hex()[:16])
print("  trùng bên giám sát:", kq == r_that[buoc], "| trùng bên công bố:",
      kq == r_gia[buoc])
bam = len(nc[1]) + len(nc[3])
print("dữ liệu của bước tranh chấp:", bam, "mã băm =", 32 * bam, "byte")
for i in range(1, M + 1):                       # kiểm hàm một bước
    g = lo[i - 1]
    assert mot_buoc(r_that[i - 1], g, nhan_chung(that[i - 1], g)) == r_that[i]
print("hàm một bước khớp với chạy lại ở cả", M, "bước")
