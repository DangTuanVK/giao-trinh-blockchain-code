"""Đường cong y^2 = x^3 + ax + b trên F_p, chữ ký ECDSA và Schnorr (Chương 3).

Mã minh họa: chưa chạy trong thời gian hằng nên không dùng để bảo vệ tài sản.
"""
import hashlib
import hmac


class DuongCong:
    def __init__(self, p, a, b, G, n):
        self.p, self.a, self.b, self.G, self.n = p, a, b, G, n

    def thuoc(self, P) -> bool:
        return P is None or (P[1]**2 - P[0]**3 - self.a*P[0] - self.b) % self.p == 0

    def cong(self, P, Q):
        """P + Q; điểm vô cực được biểu diễn bằng None."""
        if P is None:
            return Q
        if Q is None:
            return P
        (x1, y1), (x2, y2), p = P, Q, self.p
        if x1 == x2 and (y1 + y2) % p == 0:
            return None                              # P + (-P)
        if P == Q:
            k = (3*x1*x1 + self.a) * pow(2*y1, -1, p) % p    # tiếp tuyến
        else:
            k = (y2 - y1) * pow(x2 - x1, -1, p) % p          # cát tuyến
        x3 = (k*k - x1 - x2) % p
        return x3, (k*(x1 - x3) - y1) % p

    def nhan(self, k: int, P=None):
        """kP bằng nhân đôi và cộng; mặc định P là điểm sinh G."""
        P, R = self.G if P is None else P, None
        while k > 0:
            if k & 1:
                R = self.cong(R, P)
            P = self.cong(P, P)
            k >>= 1
        return R

    def doi(self, P):
        return None if P is None else (P[0], -P[1] % self.p)


SECP256K1 = DuongCong(
    2**256 - 2**32 - 977, 0, 7,
    (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8),
    0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141)
P256 = DuongCong(
    2**256 - 2**224 + 2**192 + 2**96 - 1, -3,
    0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B,
    (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
     0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5),
    0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551)
NHO = DuongCong(43, 0, 7, (2, 12), 31)      # ví dụ thu nhỏ của Chương 3


# --- ECDSA ---------------------------------------------------------------
def so_k(n: int, d: int, h: bytes) -> int:
    """Số dùng một lần k sinh tất định theo RFC 6979 (n dài 256 bit)."""
    mac = lambda khoa, m: hmac.new(khoa, m, hashlib.sha256).digest()
    x = d.to_bytes(32, "big") + (int.from_bytes(h, "big") % n).to_bytes(32, "big")
    K, V = bytes(32), b"\x01" * 32
    for dau in (b"\x00", b"\x01"):
        K = mac(K, V + dau + x)
        V = mac(K, V)
    while True:
        V = mac(K, V)
        k = int.from_bytes(V, "big")
        if 1 <= k < n:
            return k
        K = mac(K, V + b"\x00")
        V = mac(K, V)


def ecdsa_ky(E: DuongCong, d: int, z: int, k: int, s_thap=True):
    """Trả về (r, s, v); v là tính chẵn lẻ của tung độ R."""
    R = E.nhan(k)
    r = R[0] % E.n
    s = pow(k, -1, E.n) * (z + r*d) % E.n
    if r == 0 or s == 0:
        raise ValueError("chọn k khác")
    v = R[1] & 1
    if s_thap and s > E.n // 2:
        s, v = E.n - s, v ^ 1
    return r, s, v


def ecdsa_kiem(E: DuongCong, Q, z: int, r: int, s: int) -> bool:
    if not (1 <= r < E.n and 1 <= s < E.n) or Q is None or not E.thuoc(Q):
        return False
    w = pow(s, -1, E.n)
    X = E.cong(E.nhan(z*w % E.n), E.nhan(r*w % E.n, Q))
    return X is not None and X[0] % E.n == r


def nang_x(E: DuongCong, x: int, le: int):
    """Điểm có hoành độ x và tung độ có tính chẵn lẻ cho trước (p chia 4 dư 3)."""
    c = (x**3 + E.a*x + E.b) % E.p
    y = pow(c, (E.p + 1) // 4, E.p)
    if y*y % E.p != c:
        return None
    return x, (y if y & 1 == le else E.p - y)


def ecdsa_khoi_phuc(E: DuongCong, z: int, r: int, s: int, v: int):
    """Khóa công khai suy từ chữ ký: Q = r^-1 (sR - zG)."""
    R = nang_x(E, r, v)
    w = pow(r, -1, E.n)
    return E.cong(E.nhan(s*w % E.n, R), E.nhan(-z*w % E.n))


def nen(P) -> bytes:
    """Dạng nén 33 byte: 02 hoặc 03 theo tính chẵn lẻ của y, sau đó là x."""
    return bytes([2 + (P[1] & 1)]) + P[0].to_bytes(32, "big")


def giai_nen(b: bytes, E: DuongCong = SECP256K1):
    if b[0] == 4:
        return int.from_bytes(b[1:33], "big"), int.from_bytes(b[33:65], "big")
    return nang_x(E, int.from_bytes(b[1:], "big"), b[0] & 1)


# --- Schnorr theo BIP-340 --------------------------------------------------
def bam_nhan(nhan: str, m: bytes) -> bytes:
    t = hashlib.sha256(nhan.encode()).digest()
    return hashlib.sha256(t + t + m).digest()


def schnorr_ky(d0: int, m: bytes, phu: bytes = bytes(32)) -> bytes:
    E, n = SECP256K1, SECP256K1.n
    P = E.nhan(d0)
    d = d0 if P[1] % 2 == 0 else n - d0
    px = P[0].to_bytes(32, "big")
    t = (d ^ int.from_bytes(bam_nhan("BIP0340/aux", phu), "big")).to_bytes(32, "big")
    k0 = int.from_bytes(bam_nhan("BIP0340/nonce", t + px + m), "big") % n
    R = E.nhan(k0)
    k = k0 if R[1] % 2 == 0 else n - k0
    rx = R[0].to_bytes(32, "big")
    e = int.from_bytes(bam_nhan("BIP0340/challenge", rx + px + m), "big") % n
    return rx + ((k + e*d) % n).to_bytes(32, "big")


def schnorr_kiem(px: bytes, m: bytes, ck: bytes) -> bool:
    E, n = SECP256K1, SECP256K1.n
    P = nang_x(E, int.from_bytes(px, "big"), 0)
    r, s = int.from_bytes(ck[:32], "big"), int.from_bytes(ck[32:], "big")
    if P is None or r >= E.p or s >= n:
        return False
    e = int.from_bytes(bam_nhan("BIP0340/challenge", ck[:32] + px + m), "big") % n
    R = E.cong(E.nhan(s), E.nhan(n - e, P))                      # R = sG - eP
    return R is not None and R[1] % 2 == 0 and R[0] == r
