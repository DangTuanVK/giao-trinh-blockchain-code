"""Cam kết giá thầu: mã băm đơn thuần bị dò, mã băm có chuỗi ngẫu nhiên không bị dò."""
import hashlib
import secrets


def H(*phan: bytes) -> bytes:
    return hashlib.sha256(b"".join(phan)).digest()


def do_gia(C: bytes, muoi: bytes = b""):
    """Thử mọi mức giá là bội của 1000 đồng, dưới một tỉ đồng."""
    for k in range(1_000_000):
        if H(muoi, str(1000 * k).encode()) == C:
            return 1000 * k, k + 1
    return None, 1_000_000


gia = 734_000_000
print("không có chuỗi ngẫu nhiên:", do_gia(H(str(gia).encode())))
s = secrets.token_bytes(32)
C = H(s, str(gia).encode())
print("có chuỗi ngẫu nhiên:      ", do_gia(C))
print("mở cam kết (s, giá):      ", H(s, str(gia).encode()) == C)
