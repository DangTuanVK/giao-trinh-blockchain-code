"""Chữ ký Ed25519 theo RFC 8032 (Chương 3); mã minh họa, không chạy thời gian hằng."""
import hashlib

P = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, -1, P) % P
_CAN = pow(2, (P - 1) // 4, P)              # căn bậc hai của -1
O = (0, 1, 1, 0)                            # phần tử trung hòa, tọa độ (X, Y, Z, T)


def cong(p1, p2):
    a = (p1[1] - p1[0]) * (p2[1] - p2[0]) % P
    b = (p1[1] + p1[0]) * (p2[1] + p2[0]) % P
    c, d = 2*p1[3]*p2[3]*D % P, 2*p1[2]*p2[2] % P
    e, f, g, h = b - a, d - c, d + c, b + a
    return e*f % P, g*h % P, f*g % P, e*h % P


def nhan(k: int, Q):
    R = O
    while k > 0:
        if k & 1:
            R = cong(R, Q)
        Q = cong(Q, Q)
        k >>= 1
    return R


def nen(Q) -> bytes:
    """32 byte: tung độ viết byte thấp trước, bit cao nhất là tính chẵn lẻ của x."""
    z = pow(Q[2], -1, P)
    x, y = Q[0]*z % P, Q[1]*z % P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def giai_nen(b: bytes):
    """Trả về điểm, hoặc None nếu 32 byte không ứng với điểm nào trên đường cong."""
    v = int.from_bytes(b, "little")
    y, dau = v & ((1 << 255) - 1), v >> 255
    if y >= P:
        return None
    x2 = (y*y - 1) * pow(D*y*y + 1, -1, P) % P
    x = pow(x2, (P + 3) // 8, P)
    if (x*x - x2) % P:
        x = x * _CAN % P
    if (x*x - x2) % P or (x == 0 and dau):
        return None
    if x & 1 != dau:
        x = P - x
    return x, y, 1, x*y % P


B = giai_nen((4 * pow(5, -1, P) % P).to_bytes(32, "little"))    # điểm cơ sở, y = 4/5


def _bam(*phan) -> int:
    return int.from_bytes(hashlib.sha512(b"".join(phan)).digest(), "little")


def tach_khoa(hat_giong: bytes):
    """Hạt giống 32 byte -> (số vô hướng a, tiền tố bí mật)."""
    h = hashlib.sha512(hat_giong).digest()
    a = int.from_bytes(h[:32], "little") & ((1 << 254) - 8) | (1 << 254)
    return a, h[32:]


def khoa_cong_khai(hat_giong: bytes) -> bytes:
    return nen(nhan(tach_khoa(hat_giong)[0], B))


def ky(hat_giong: bytes, m: bytes) -> bytes:
    a, tien_to = tach_khoa(hat_giong)
    A = nen(nhan(a, B))
    r = _bam(tien_to, m) % L                 # nonce tất định
    R = nen(nhan(r, B))
    h = _bam(R, A, m) % L
    return R + ((r + h*a) % L).to_bytes(32, "little")


def kiem(A: bytes, m: bytes, ck: bytes, chan_S=True) -> bool:
    S, Q = int.from_bytes(ck[32:], "little"), giai_nen(A)
    if Q is None or (chan_S and S >= L):
        return False
    h = _bam(ck[:32], A, m) % L
    am_Q = (P - Q[0], Q[1], 1, P - Q[3])
    return nen(cong(nhan(S, B), nhan(h, am_Q))) == ck[:32]   # SB - hA
