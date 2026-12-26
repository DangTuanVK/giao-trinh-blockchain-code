"""Kiểm gốc Merkle và mã khối của khối Bitcoin số 100 000 (dữ liệu thật)."""
import struct
from minichain.bam import sha256d

TXID = ["8c14f0db3df150123e6f3dbbf30f8b955a8249b62ac1d1ff16284aefa3d06d87",
        "fff2525b8931402dd09222c50775608f75787bd2b87e56995a7bdd30f79702c4",
        "6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec4",
        "e9a66845e05d5abc0ad04ec80f774a7e585c6e8db975962d069a522137b80c1d"]
TRUOC = "000000000002d01c1fccc21636b607dfd930d31d01c3a62104612a1719011250"


def dao(s: str) -> bytes:                       # Bitcoin hiển thị byte đảo ngược
    return bytes.fromhex(s)[::-1]


t = [dao(x) for x in TXID]
u01, u23 = sha256d(t[0] + t[1]), sha256d(t[2] + t[3])
r = sha256d(u01 + u23)
print("u01 =", u01[::-1].hex())
print("u23 =", u23[::-1].hex())
print("gốc =", r[::-1].hex())

tieu_de = (struct.pack("<i", 1) + dao(TRUOC) + r
           + struct.pack("<III", 1293623863, 0x1B04864C, 274148111))
print("tiêu đề:", len(tieu_de), "byte; mã khối =", sha256d(tieu_de)[::-1].hex())

# Bằng chứng cho giao dịch số 2: hai giá trị băm anh em t3 và u01
v = sha256d(t[2] + t[3])
print("kiểm giao dịch số 2:", sha256d(u01 + v) == r)
