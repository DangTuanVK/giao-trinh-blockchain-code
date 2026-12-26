"""Rollup rút gọn: gốc trạng thái, bước chuyển kiểm bằng chứng Merkle và
trò chơi chia đôi (Chương 14)."""
from minichain.merkle import bam_la, bam_nut, bang_chung, goc


def la(i: int, so: int) -> bytes:
    return b"%d:%d" % (i, so)


def goc_tt(tt: list) -> bytes:
    return goc([la(i, s) for i, s in enumerate(tt)])


def goc_tu(la_moi: bytes, chung: list) -> bytes:
    v = bam_la(la_moi)
    for phia, x in chung:
        v = bam_nut(x, v) if phia == "trái" else bam_nut(v, x)
    return v


def ap_dung(tt: list, gd: tuple) -> list:
    """Một giao dịch (từ, tới, số tiền); số dư không đủ thì bỏ qua."""
    a, b, so = gd
    moi = list(tt)
    if a != b and 0 < so <= tt[a]:
        moi[a] -= so
        moi[b] += so
    return moi


def chay_lo(tt: list, lo: list) -> list:
    """Trả về M + 1 trạng thái: trước lô và sau từng giao dịch."""
    vet = [tt]
    for gd in lo:
        vet.append(ap_dung(vet[-1], gd))
    return vet


def nhan_chung(tt: list, gd: tuple) -> tuple:
    """Dữ liệu để hợp đồng trên L1 tự kiểm một bước."""
    a, b, _ = gd
    d = [la(i, s) for i, s in enumerate(tt)]
    ca = bang_chung(d, a)
    giua = list(tt)
    giua[a] = ap_dung(tt, gd)[a]
    cb = bang_chung([la(i, s) for i, s in enumerate(giua)], b)
    return tt[a], ca, tt[b], cb


def mot_buoc(r: bytes, gd: tuple, nc: tuple) -> bytes:
    """Hợp đồng trên L1: gốc trước + giao dịch + bằng chứng -> gốc sau."""
    (a, b, so), (sa, ca, sb, cb) = gd, nc
    if goc_tu(la(a, sa), ca) != r:
        raise ValueError("sai số dư bên gửi")
    if a == b or not 0 < so <= sa:
        return r                                # giao dịch bị bỏ qua
    r1 = goc_tu(la(a, sa - so), ca)
    if goc_tu(la(b, sb), cb) != r1:
        raise ValueError("sai số dư bên nhận")
    return goc_tu(la(b, sb + so), cb)


def chia_doi(vet_a: list, vet_b: list) -> tuple:
    """Hai bên trùng gốc ở 0, lệch ở cuối. Trả về (bước lệch đầu, số vòng)."""
    lo, hi, vong = 0, len(vet_a) - 1, 0
    while hi - lo > 1:
        giua = (lo + hi) // 2
        vong += 1                               # mỗi vòng một giao dịch L1
        if vet_a[giua] == vet_b[giua]:
            lo = giua
        else:
            hi = giua
    return hi, vong
