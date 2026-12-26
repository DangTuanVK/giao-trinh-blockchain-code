"""Chữ ký lưới thu nhỏ theo khuôn ML-DSA: vì sao phải ký lại khi z lớn.

Bản học tập: hệ số là số nguyên thay cho đa thức, thách thức nhỏ nên KHÔNG
an toàn. Giữ đúng cấu trúc cam kết, thách thức, trả lời và hai phép loại."""
import random
from hashlib import sha256
from math import exp

Q, K = 8380417, 4                       # mô-đun của ML-DSA, ma trận 4x4
ETA, C_MAX = 2, 20                      # |hệ số bí mật|, |thách thức|
BETA = ETA * C_MAX
G1, G2 = 400, (Q - 1) // 88             # miền của y, bước làm tròn


def giua(x: int, m: int) -> int:
    """Đại diện của x mod m trong khoảng (-m/2, m/2]."""
    x %= m
    return x - m if x > m // 2 else x


def tach(w: int) -> tuple:
    """w = w1 * 2*G2 + w0 với |w0| <= G2."""
    w0 = giua(w % Q, 2 * G2)
    return (0, w0 - 1) if w % Q - w0 == Q - 1 else ((w % Q - w0) // (2*G2), w0)


def nhan(A, x):
    return [sum(a * b for a, b in zip(h, x)) % Q for h in A]


def thach(m: bytes, w1: list) -> int:
    h = int.from_bytes(sha256(m + repr(w1).encode()).digest(), "big")
    return h % (2 * C_MAX + 1) - C_MAX


def sinh(ng) -> tuple:
    A = [[ng.randrange(Q) for _ in range(K)] for _ in range(K)]
    s1, s2 = ([ng.randint(-ETA, ETA) for _ in range(K)] for _ in range(2))
    return (A, [(a + b) % Q for a, b in zip(nhan(A, s1), s2)]), (s1, s2)


def ky(pk, sk, m: bytes, ng, loai=True) -> tuple:
    (A, _), (s1, s2) = pk, sk
    lan = 0
    while True:
        lan += 1
        y = [ng.randint(-G1 + 1, G1) for _ in range(K)]
        w = nhan(A, y)
        c = thach(m, [tach(x)[0] for x in w])
        z = [a + c * b for a, b in zip(y, s1)]
        r = [tach(a - c * b)[1] for a, b in zip(w, s2)]
        if not loai or (max(map(abs, z)) < G1 - BETA
                        and max(map(abs, r)) < G2 - BETA):
            return z, c, lan


def kiem(pk, m: bytes, z, c) -> bool:
    A, t = pk
    w = [(a - c * b) % Q for a, b in zip(nhan(A, z), t)]
    return (max(map(abs, z)) < G1 - BETA
            and c == thach(m, [tach(x)[0] for x in w]))


if __name__ == "__main__":
    ng = random.Random(15)
    pk, sk = sinh(ng)
    z, c, lan = ky(pk, sk, b"An tra Binh 30", ng)
    print("chữ ký đúng:", kiem(pk, b"An tra Binh 30", z, c),
          "| đổi thông điệp:", kiem(pk, b"An tra Binh 31", z, c))
    N = 100_000
    for loai in (False, True):
        tu, mau, tong = [0] * K, 0, 0
        for i in range(N):
            z, c, lan = ky(pk, sk, b"%d" % i, ng, loai)
            tong += lan
            mau += c * c
            tu = [a + c * b for a, b in zip(tu, z)]
        print("có loại   " if loai else "không loại", "| ước lượng s1:",
              [round(a / mau, 2) for a in tu], f"| {tong / N:.2f} lần thử")
    print("s1 thật:", sk[0])
    p = (1 - 78 / 2**17)**1024 * (1 - 78 / 95232)**1024
    print(f"ML-DSA-44: xác suất nhận mỗi lần khoảng {p:.3f}, "
          f"trung bình {1 / p:.2f} lần; e^-x: {exp(-1024*78*(2**-17+1/95232)):.3f}")
