"""Cây Merkle Patricia theo quy tắc của Ethereum (Chương 5)."""
from minichain.bam import keccak256
from minichain.tuan_tu import rlp, rlp_doc

# Nút: None | ("la", đường, giá trị) | ("mr", đường, con)
#      | ("nh", [16 con], giá trị). Đường là bộ các nửa byte.


def nua_byte(k: bytes) -> tuple:
    return tuple(x for b in k for x in (b >> 4, b & 15))


def nen_duong(duong: tuple, la: bool) -> bytes:
    """Ghép nửa byte thành byte; nửa byte đầu ghi loại nút và tính lẻ."""
    le = len(duong) % 2
    x = (2*la + le,) + (() if le else (0,)) + tuple(duong)
    return bytes(16*a + b for a, b in zip(x[::2], x[1::2]))


def mo_duong(b: bytes):
    x = nua_byte(b)
    return x[1:] if x[0] & 1 else x[2:], x[0] >= 2


def _chung(a, b) -> int:
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n


def _mr(duong, con):
    return ("mr", duong, con) if duong else con


def chen(nut, k: tuple, v: bytes):
    """Trả về nút mới sau khi gán giá trị v cho phần khóa còn lại k."""
    if nut is None:
        return ("la", k, v)
    if nut[0] == "nh":
        con, gt = list(nut[1]), nut[2]
        if not k:
            return ("nh", con, v)
        con[k[0]] = chen(con[k[0]], k[1:], v)
        return ("nh", con, gt)
    duong = nut[1]
    n = _chung(duong, k)
    if n == len(duong):
        if nut[0] == "mr":
            return ("mr", duong, chen(nut[2], k[n:], v))
        if n == len(k):
            return ("la", duong, v)         # trùng khóa: thay giá trị
    con, gt = [None] * 16, b""              # tách tại vị trí khác nhau
    if n < len(duong):
        x, con_lai = duong[n], duong[n+1:]
        con[x] = (_mr(con_lai, nut[2]) if nut[0] == "mr"
                  else ("la", con_lai, nut[2]))
    else:
        gt = nut[2]                         # khóa cũ kết thúc ở nhánh
    nhanh = chen(("nh", con, gt), k[n:], v)
    return _mr(duong[:n], nhanh)


def cau_truc(nut):
    """Danh sách để mã hóa RLP; con dài thì thay bằng mã băm."""
    if nut[0] == "la":
        return [nen_duong(nut[1], True), nut[2]]
    if nut[0] == "mr":
        return [nen_duong(nut[1], False), tham_chieu(nut[2])]
    return [tham_chieu(c) for c in nut[1]] + [nut[2]]


_NHO = {}                                   # nút không đổi -> tham chiếu


def tham_chieu(nut):
    if nut is None:
        return b""
    if id(nut) not in _NHO:
        x = cau_truc(nut)
        b = rlp(x)
        _NHO[id(nut)] = (nut, x if len(b) < 32 else keccak256(b))
    return _NHO[id(nut)][1]


def goc(nut) -> bytes:
    return keccak256(rlp(b"") if nut is None else rlp(cau_truc(nut)))


def bang_chung(nut, k: tuple) -> list:
    """Mã hóa của các nút được tham chiếu bằng mã băm trên đường tới k."""
    ra, dau = [], True
    while nut is not None:
        b = rlp(cau_truc(nut))
        if dau or len(b) >= 32:
            ra.append(b)
        dau = False
        if nut[0] == "nh":
            if not k:
                break
            nut, k = nut[1][k[0]], k[1:]
        elif nut[0] == "mr" and k[:len(nut[1])] == nut[1]:
            nut, k = nut[2], k[len(nut[1]):]
        else:
            break
    return ra


def kiem(r: bytes, k: tuple, chung: list):
    """Trả về giá trị của k, hoặc None khi bằng chứng cho thấy k vắng mặt."""
    chung, tham = list(chung), r
    while True:
        if tham == b"":
            return None
        if isinstance(tham, bytes):
            b = chung.pop(0) if chung else b""
            if keccak256(b) != tham:
                raise ValueError("nút không khớp mã băm")
            nut = rlp_doc(b)
        else:
            nut = tham                      # nút ngắn nằm ngay trong cha
        if len(nut) == 17:
            if not k:
                return nut[16] or None
            tham, k = nut[k[0]], k[1:]
            continue
        duong, la = mo_duong(nut[0])
        if la:
            return nut[1] if duong == k else None
        if k[:len(duong)] != duong:
            return None
        tham, k = nut[1], k[len(duong):]
