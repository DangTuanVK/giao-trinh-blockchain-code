"""Hàm băm: vector thử, hiệu ứng thác lũ, ba nền tảng băm khác nhau."""
import hashlib
import random
from minichain.bam import bot_bien, keccak256, sha256, sha256d


def khac_bit(a: bytes, b: bytes) -> int:
    return sum(bin(x ^ y).count("1") for x, y in zip(a, b))


for ten, f in [("SHA-256", sha256), ("SHA-256 hai lần", sha256d),
               ("Keccak-256", keccak256),
               ("SHA3-256", lambda m: hashlib.sha3_256(m).digest())]:
    print(f"{ten:16s} abc  -> {f(b'abc').hex()}")
    print(f"{'':16s} rỗng -> {f(b'').hex()}")
for n in (0, 3, 135, 136, 137, 500):            # đối chiếu với thư viện chuẩn
    assert bot_bien(bytes(n), 0x06) == hashlib.sha3_256(bytes(n)).digest()

a, b = "An trả Bình 70".encode(), "An trả Bình 71".encode()
print("\nthông điệp 1:", sha256(a).hex())
print("thông điệp 2:", sha256(b).hex())
print("bit vào khác:", khac_bit(a, b), " bit ra khác:", khac_bit(sha256(a), sha256(b)))

random.seed(2026)
dem = []
for _ in range(10000):
    m = bytearray(random.randbytes(32))
    h = sha256(m)
    k = random.randrange(256)
    m[k // 8] ^= 1 << (k % 8)
    dem.append(khac_bit(h, sha256(m)))
tb = sum(dem) / len(dem)
dl = (sum((x - tb) ** 2 for x in dem) / len(dem)) ** 0.5
print(f"10000 lần lật một bit: trung bình {tb:.2f}, độ lệch chuẩn {dl:.2f},"
      f" nhỏ nhất {min(dem)}, lớn nhất {max(dem)}")
