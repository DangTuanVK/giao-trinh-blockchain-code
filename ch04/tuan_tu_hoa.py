"""Vì sao cần tuần tự hóa chính tắc; năm cách mã hóa số nguyên."""
import json

from minichain.bam import sha256
from minichain.tuan_tu import (compact_size, compact_u16, rlp, rlp_doc,
                               varint, xdr_opaque, xdr_u32)


def ngan(b):
    return sha256(b).hex()[:16]


print("1. Nối chuỗi không có ranh giới")
for tien, phi in (("11", "5"), ("1", "15")):
    print(f"   tiền={tien:<2} phí={phi:<2} -> '{tien + phi}'  {ngan((tien + phi).encode())}")

print("2. Một nội dung JSON, ba chuỗi byte")
for s in ('{"den":"Bình","tien":30}', '{"tien":30,"den":"Bình"}',
          '{"den": "B\\u00ecnh", "tien": 3e1}'):
    print(f"   {ngan(s.encode())}  {s}  -> {json.loads(s) == {'den': 'Bình', 'tien': 30}}")

print("3. Số nguyên")
print(f"   {'n':>10}  {'CompactSize':<12}{'compact-u16':<13}{'varint':<12}{'RLP':<12}XDR uint32")
for n in (0, 1, 127, 128, 252, 253, 16383, 16384, 65535, 65536, 10**9):
    u16 = compact_u16(n).hex() if n < 65536 else "-"
    print(f"   {n:>10}  {compact_size(n).hex():<12}{u16:<13}{varint(n).hex():<12}"
          f"{rlp(n).hex():<12}{xdr_u32(n).hex()}")

print("4. Chuỗi và danh sách")
print("   RLP('dog')           ", rlp(b"dog").hex())
print("   RLP(['cat','dog'])   ", rlp([b"cat", b"dog"]).hex())
print("   RLP([[],[[]]])       ", rlp([[], [[]]]).hex())
print("   RLP(56 byte 'a')     ", rlp(b"a" * 56).hex()[:12] + "...")
print("   XDR opaque('dog')    ", xdr_opaque(b"dog").hex())

print("5. Dạng không chính tắc bị từ chối")
for x in ("8101", "b801ff", "83646f", "c18100"):
    try:
        rlp_doc(bytes.fromhex(x)); print("  ", x, "được nhận")
    except (ValueError, IndexError) as e:
        print(f"   {x:<7} {e}")
