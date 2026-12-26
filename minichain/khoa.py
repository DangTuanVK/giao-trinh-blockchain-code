"""Cặp khóa và địa chỉ của minichain: Ed25519, địa chỉ là 20 byte đầu của mã băm (Chương 3)."""
from minichain import ed25519
from minichain.bam import sha256


class Khoa:
    def __init__(self, hat_giong: bytes):
        self._hat = hat_giong
        self.cong_khai = ed25519.khoa_cong_khai(hat_giong)
        self.dia_chi = dia_chi(self.cong_khai)

    @classmethod
    def tu_ten(cls, ten: str):
        """Khóa cố định cho ví dụ; ví thật cần hạt giống ngẫu nhiên."""
        return cls(sha256(("giao trinh:" + ten).encode()))

    def ky(self, m: bytes) -> bytes:
        return ed25519.ky(self._hat, m)


def dia_chi(cong_khai: bytes) -> str:
    return sha256(b"dia chi:" + cong_khai)[:20].hex()


def kiem(cong_khai: bytes, m: bytes, chu_ky: bytes) -> bool:
    return ed25519.kiem(cong_khai, m, chu_ky)
