"""Tấn công kéo dài độ dài: nối thêm dữ liệu mà không biết khóa bí mật."""
import hashlib
import hmac
import struct

def _nguyen_to(k):
    ds, n = [], 2
    while len(ds) < k:
        if all(n % p for p in ds):
            ds.append(n)
        n += 1
    return ds

def _can(p, bac):                       # 32 bit đầu phần lẻ của căn bậc 2 hoặc 3
    a = p << (32 * bac)
    x = 1 << ((a.bit_length() + bac - 1) // bac)
    while True:
        y = ((bac - 1) * x + a // x ** (bac - 1)) // bac
        if y >= x:
            return x & 0xFFFFFFFF
        x = y

K = [_can(p, 3) for p in _nguyen_to(64)]
IV = [_can(p, 2) for p in _nguyen_to(8)]

def _r(x, k):
    return ((x >> k) | (x << (32 - k))) & 0xFFFFFFFF

def nen(H, khoi):
    """Hàm nén của SHA-256: trạng thái 32 byte, khối 64 byte."""
    w = list(struct.unpack(">16I", khoi))
    for t in range(16, 64):
        s0 = _r(w[t-15], 7) ^ _r(w[t-15], 18) ^ (w[t-15] >> 3)
        s1 = _r(w[t-2], 17) ^ _r(w[t-2], 19) ^ (w[t-2] >> 10)
        w.append((w[t-16] + s0 + w[t-7] + s1) & 0xFFFFFFFF)
    a, b, c, d, e, f, g, h = H
    for t in range(64):
        t1 = (h + (_r(e, 6) ^ _r(e, 11) ^ _r(e, 25))
              + ((e & f) ^ (~e & g)) + K[t] + w[t]) & 0xFFFFFFFF
        t2 = ((_r(a, 2) ^ _r(a, 13) ^ _r(a, 22))
              + ((a & b) ^ (a & c) ^ (b & c))) & 0xFFFFFFFF
        a, b, c, d, e, f, g, h = (t1+t2) & 0xFFFFFFFF, a, b, c, \
            (d + t1) & 0xFFFFFFFF, e, f, g
    return [(x + y) & 0xFFFFFFFF for x, y in zip(H, (a, b, c, d, e, f, g, h))]

def dem(so_byte):
    """Phần đệm của một thông điệp dài so_byte byte."""
    return b"\x80" + bytes((55 - so_byte) % 64) + struct.pack(">Q", 8 * so_byte)

def bam(m, H=None, da_nen=0):
    H, m = list(H or IV), m + dem(da_nen + len(m))
    for i in range(0, len(m), 64):
        H = nen(H, m[i:i+64])
    return struct.pack(">8I", *H)

if __name__ == "__main__":
    for n in (0, 3, 55, 56, 64, 200):
        assert bam(bytes(n)) == hashlib.sha256(bytes(n)).digest()
    print("tự cài đặt trùng hashlib")
    khoa = b"bi mat 16 byte.."                       # kẻ tấn công không biết
    lenh = b"nhan=Binh&tien=70"
    the = hashlib.sha256(khoa + lenh).digest()       # lược đồ sai: H(khóa || lệnh)
    # Kẻ tấn công chỉ biết: the, lenh và độ dài khóa (16)
    dai = 16 + len(lenh)
    noi = b"&tien=9000"
    H = struct.unpack(">8I", the)
    the_gia = bam(noi, H, dai + len(dem(dai)))
    lenh_gia = lenh + dem(dai) + noi
    print("thẻ giả:", the_gia.hex()[:16], " độ dài lệnh giả:", len(lenh_gia))
    print("bên nhận kiểm H(khóa || lệnh):",
          hashlib.sha256(khoa + lenh_gia).digest() == the_gia)
    dung = hmac.new(khoa, lenh, hashlib.sha256).digest()
    gia = bam(noi, struct.unpack(">8I", dung), dai + len(dem(dai)))
    print("cùng cách với HMAC:",
          hmac.new(khoa, lenh_gia, hashlib.sha256).digest() == gia)
