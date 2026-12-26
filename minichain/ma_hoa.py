"""Các cách mã hóa địa chỉ: Base58, Bech32, Base32 kèm CRC, EIP-55 (Chương 3)."""
import base64

from minichain.bam import keccak256, sha256d

_58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def base58(b: bytes) -> str:
    so, chuoi = int.from_bytes(b, "big"), ""
    while so:
        so, du = divmod(so, 58)
        chuoi = _58[du] + chuoi
    return "1" * (len(b) - len(b.lstrip(b"\0"))) + chuoi     # mỗi byte 0 ở đầu là một số 1


def base58check(phien_ban: int, du_lieu: bytes) -> str:
    b = bytes([phien_ban]) + du_lieu
    return base58(b + sha256d(b)[:4])


def _bch(cac_so) -> int:
    """Tổng kiểm BCH của BIP-173 trên dãy số 5 bit."""
    he_so = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)
    c = 1
    for v in cac_so:
        cao, c = c >> 25, (c & 0x1FFFFFF) << 5 ^ v
        for i in range(5):
            if cao >> i & 1:
                c ^= he_so[i]
    return c


def nhom_5bit(b: bytes) -> list:
    bit = "".join(f"{x:08b}" for x in b)
    bit += "0" * (-len(bit) % 5)
    return [int(bit[i:i+5], 2) for i in range(0, len(bit), 5)]


def bech32(dau: str, phien_ban: int, du_lieu: bytes) -> str:
    """Địa chỉ SegWit: phiên bản 0 dùng Bech32, từ 1 trở lên dùng Bech32m (BIP-350)."""
    so = [phien_ban] + nhom_5bit(du_lieu)
    mo = [ord(c) >> 5 for c in dau] + [0] + [ord(c) & 31 for c in dau]
    t = _bch(mo + so + [0] * 6) ^ (1 if phien_ban == 0 else 0x2BC830A3)
    so += [t >> 5 * (5 - i) & 31 for i in range(6)]
    return dau + "1" + "".join(_32[v] for v in so)


def bech32_dung(chuoi: str) -> bool:
    dau, du = chuoi.rsplit("1", 1)
    if any(c not in _32 for c in du):
        return False
    so = [_32.index(c) for c in du]
    mo = [ord(c) >> 5 for c in dau] + [0] + [ord(c) & 31 for c in dau]
    return _bch(mo + so) == (1 if so[0] == 0 else 0x2BC830A3)


def crc16(b: bytes) -> int:
    c = 0
    for x in b:
        c ^= x << 8
        for _ in range(8):
            c = (c << 1 ^ 0x1021 if c & 0x8000 else c << 1) & 0xFFFF
    return c


def strkey(phien_ban: int, du_lieu: bytes) -> str:
    """Địa chỉ Stellar (SEP-23): phiên bản 6 cho khóa công khai, chữ đầu là G."""
    b = bytes([phien_ban << 3]) + du_lieu
    return base64.b32encode(b + crc16(b).to_bytes(2, "little")).decode().rstrip("=")


def eip55(dia_chi: bytes) -> str:
    """Viết hoa chữ số thứ i khi chữ số thứ i của Keccak-256 từ 8 trở lên."""
    c = dia_chi.hex()
    h = keccak256(c.encode()).hex()
    return "0x" + "".join(x.upper() if int(h[i], 16) >= 8 else x for i, x in enumerate(c))
