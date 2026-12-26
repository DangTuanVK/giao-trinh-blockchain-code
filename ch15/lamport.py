"""Chữ ký một lần Lamport và WOTS từ hàm băm; hậu quả khi dùng lại khóa."""
import random

from minichain.bam import sha256


def bit(m: bytes) -> list:
    h = int.from_bytes(sha256(m), "big")
    return [h >> i & 1 for i in range(256)]


def sinh(hat: bytes) -> tuple:
    sk = [[sha256(hat + bytes([i, b])) for b in (0, 1)] for i in range(256)]
    return sk, [[sha256(x) for x in c] for c in sk]


def ky(sk, m):
    return [sk[i][b] for i, b in enumerate(bit(m))]


def kiem(pk, m, ck) -> bool:
    return all(sha256(x) == pk[i][b] for i, (x, b) in enumerate(zip(ck, bit(m))))


sk, pk = sinh(b"hat giong cua An")
m = "An trả Bình 30".encode()
ck = ky(sk, m)
print("kiểm:", kiem(pk, m, ck), "| sửa số tiền:",
      kiem(pk, "An trả Bình 90".encode(), ck))
print("chữ ký %d byte, khóa công khai %d byte" % (256 * 32, 512 * 32))

ng = random.Random(15)
print("\nsố lần dùng một khóa   số vị trí lộ cả hai nửa   xác suất giả một thông điệp")
for lan in (1, 2, 3, 5, 10):
    lo = [set() for _ in range(256)]
    for j in range(lan):
        for i, b in enumerate(bit(b"thong diep %d" % j)):
            lo[i].add(b)
    ca2 = sum(len(s) == 2 for s in lo)
    print("%20d   %23d   2^-%d" % (lan, ca2, 256 - ca2))


def wots(w: int) -> tuple:
    """(số chuỗi, byte chữ ký) của WOTS với cơ số w cho mã băm 256 bit."""
    lg = w.bit_length() - 1
    l1 = -(-256 // lg)
    tong, l2 = l1 * (w - 1), 1
    while w**l2 <= tong:
        l2 += 1
    return l1 + l2, 32 * (l1 + l2)


print("\nWOTS:", ", ".join("w = %d: %d chuỗi, %d byte" % (w, *wots(w))
                          for w in (4, 16, 256)))
