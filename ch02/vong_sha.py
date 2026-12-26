"""In các vòng đầu và cuối của hàm nén SHA-256 với thông điệp abc."""
import struct
from ch02.keo_dai import IV, K, _r, dem, bam

w = list(struct.unpack(">16I", b"abc" + dem(3)))
for t in range(16, 64):
    s0 = _r(w[t-15], 7) ^ _r(w[t-15], 18) ^ (w[t-15] >> 3)
    s1 = _r(w[t-2], 17) ^ _r(w[t-2], 19) ^ (w[t-2] >> 10)
    w.append((w[t-16] + s0 + w[t-7] + s1) & 0xFFFFFFFF)
print("w0 =", f"{w[0]:08x}", " w15 =", f"{w[15]:08x}", " w16 =", f"{w[16]:08x}")
h = list(IV)
print("đầu    ", *(f"{x:08x}" for x in h))
for t in range(64):
    a, b, c, d, e, f, g, i = h
    t1 = (i + (_r(e, 6) ^ _r(e, 11) ^ _r(e, 25)) + ((e & f) ^ (~e & g)) + K[t] + w[t]) & 0xFFFFFFFF
    t2 = ((_r(a, 2) ^ _r(a, 13) ^ _r(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) & 0xFFFFFFFF
    h = [(t1 + t2) & 0xFFFFFFFF, a, b, c, (d + t1) & 0xFFFFFFFF, e, f, g]
    if t == 0:
        print("vòng 0: T1 =", f"{t1:08x}", " T2 =", f"{t2:08x}")
    if t in (0, 1, 63):
        print(f"sau {t:2d} ", *(f"{x:08x}" for x in h))
ra = [(x + y) & 0xFFFFFFFF for x, y in zip(IV, h)]
print("đầu ra ", *(f"{x:08x}" for x in ra))
assert struct.pack(">8I", *ra) == bam(b"abc")
