"""Ví phân cấp tất định: BIP-39 và BIP-32 (Chương 3)."""
import hashlib
import hmac
import pathlib
import unicodedata

from minichain.duong_cong import SECP256K1 as E, nen

TU = (pathlib.Path(__file__).parent.parent / "ch03/tu_bip39.txt").read_text().split()
CUNG = 1 << 31


def cum_tu(entropy: bytes) -> str:
    """Nối E/32 bit kiểm tra vào entropy, cắt thành nhóm 11 bit, mỗi nhóm một từ."""
    n = len(entropy) * 8
    bit = "".join(f"{b:08b}" for b in entropy)
    bit += f"{hashlib.sha256(entropy).digest()[0]:08b}"[:n // 32]
    return " ".join(TU[int(bit[i:i+11], 2)] for i in range(0, len(bit), 11))


def cum_tu_dung(cum: str) -> bool:
    bit = "".join(f"{TU.index(t):011b}" for t in cum.split())
    n = len(bit) * 32 // 33
    entropy = int(bit[:n], 2).to_bytes(n // 8, "big")
    return cum_tu(entropy) == cum


def hat_giong(cum: str, mat_khau: str = "") -> bytes:
    chuan = lambda t: unicodedata.normalize("NFKD", t).encode()     # BIP-39 yêu cầu NFKD
    return hashlib.pbkdf2_hmac("sha512", chuan(cum), chuan("mnemonic" + mat_khau), 2048)


def _hmac(c: bytes, m: bytes):
    I = hmac.new(c, m, hashlib.sha512).digest()
    return int.from_bytes(I[:32], "big"), I[32:]


def khoa_goc(S: bytes):
    return _hmac(b"Bitcoin seed", S)


def con_bi_mat(d: int, c: bytes, i: int):
    """Khóa con thứ i từ khóa bí mật mở rộng (d, c)."""
    if i >= CUNG:
        dl = b"\0" + d.to_bytes(32, "big")
    else:
        dl = nen(E.nhan(d))
    trai, phai = _hmac(c, dl + i.to_bytes(4, "big"))
    return (trai + d) % E.n, phai


def con_cong_khai(P, c: bytes, i: int):
    """Khóa công khai con thứ i từ (P, c); chỉ cho nhánh thường."""
    if i >= CUNG:
        raise ValueError("nhánh cứng cần khóa bí mật")
    trai, phai = _hmac(c, nen(P) + i.to_bytes(4, "big"))
    return E.cong(E.nhan(trai), P), phai


def theo_duong(S: bytes, duong: str):
    """Ví dụ đường dẫn: m/44'/60'/0'/0/0."""
    d, c = khoa_goc(S)
    for phan in duong.split("/")[1:]:
        i = int(phan.rstrip("'")) + (CUNG if phan.endswith("'") else 0)
        d, c = con_bi_mat(d, c, i)
    return d, c
