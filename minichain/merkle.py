"""Cây Merkle có phân tách miền giữa lá và nút trong (Chương 2)."""
from minichain.bam import sha256


def bam_la(d: bytes) -> bytes:
    return sha256(b"\x00" + d)


def bam_nut(trai: bytes, phai: bytes) -> bytes:
    return sha256(b"\x01" + trai + phai)


def cac_tang(du_lieu: list) -> list:
    """Trả về các tầng từ lá tới gốc; nút lẻ cuối tầng được đẩy lên tầng trên."""
    tang = [[bam_la(d) for d in du_lieu]]
    while len(tang[-1]) > 1:
        u = tang[-1]
        tren = [bam_nut(u[i], u[i+1]) for i in range(0, len(u) - 1, 2)]
        if len(u) % 2 == 1:
            tren.append(u[-1])
        tang.append(tren)
    return tang


def goc(du_lieu: list) -> bytes:
    return cac_tang(du_lieu)[-1][0] if du_lieu else sha256(b"")


def bang_chung(du_lieu: list, i: int) -> list:
    """Danh sách (phía, giá trị băm anh em) trên đường từ lá i tới gốc."""
    ket_qua = []
    for u in cac_tang(du_lieu)[:-1]:
        j = i ^ 1
        if j < len(u):
            ket_qua.append(("trái" if j < i else "phải", u[j]))
        i //= 2
    return ket_qua


def kiem(d: bytes, chung: list, r: bytes) -> bool:
    v = bam_la(d)
    for phia, anh_em in chung:
        v = bam_nut(anh_em, v) if phia == "trái" else bam_nut(v, anh_em)
    return v == r
