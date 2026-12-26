"""Ghép từng byte một giao dịch Solana và một giao dịch Stellar, cùng cặp khóa."""
from minichain import ed25519
from minichain.bam import sha256
from minichain.ma_hoa import base58, strkey
from minichain.tuan_tu import compact_u16, xdr_opaque, xdr_u32

HA, HB = bytes([1]) * 32, bytes([2]) * 32                # hạt giống ví dụ
A, B = ed25519.khoa_cong_khai(HA), ed25519.khoa_cong_khai(HB)


def ghep(truong):
    """In bảng vị trí và trả về chuỗi byte."""
    b = b""
    for ten, x in truong:
        h = x.hex()
        print(f"  {len(b):>4} {len(x):>3}  {ten:<30} {h if len(h) <= 24 else h[:16] + '...'}")
        b += x
    return b


def solana(lamport: int, blockhash: bytes):
    dl = (2).to_bytes(4, "little") + lamport.to_bytes(8, "little")
    return [("số chữ ký, chỉ đọc có/không ký", bytes([1, 0, 1])),
            ("số tài khoản", compact_u16(3)),
            ("tài khoản 0: A", A), ("tài khoản 1: B", B),
            ("tài khoản 2: System Program", bytes(32)),
            ("blockhash gần đây", blockhash),
            ("số lệnh", compact_u16(1)),
            ("lệnh: chỉ số chương trình", b"\x02"),
            ("lệnh: các tài khoản", compact_u16(2) + b"\x00\x01"),
            ("lệnh: độ dài dữ liệu", compact_u16(len(dl))),
            ("lệnh: mã 2 và số lamport", dl)]


def stellar(stroop: int, so: int, het_han: int):
    u64 = lambda n: n.to_bytes(8, "big")
    return [("nguồn: loại khóa, A", xdr_u32(0) + A),
            ("phí tối đa", xdr_u32(100)), ("số thứ tự", u64(so)),
            ("điều kiện: thời gian", xdr_u32(1)),
            ("  từ, đến", u64(0) + u64(het_han)),
            ("ghi chú: không", xdr_u32(0)), ("số thao tác", xdr_u32(1)),
            ("  nguồn riêng: không", xdr_u32(0)),
            ("  loại: thanh toán", xdr_u32(1)),
            ("  đến: loại khóa, B", xdr_u32(0) + B),
            ("  tài sản: gốc", xdr_u32(0)), ("  số lượng", u64(stroop)),
            ("mở rộng: không", xdr_u32(0))]


print("Solana, 0,01 SOL từ", base58(A)[:8], "tới", base58(B)[:8])
td = ghep(solana(10**7, bytes([7]) * 32))
ck = ed25519.ky(HA, td)
tx = compact_u16(1) + ck + td
print(f"  thông điệp {len(td)} byte, giao dịch {len(tx)} byte")
print("  mã giao dịch = chữ ký:", base58(ck)[:16] + "...")

print("Stellar, 30 XLM từ", strkey(6, A)[:8], "tới", strkey(6, B)[:8])
td = ghep(stellar(30 * 10**7, 2**32 + 1, 1800000000))
for ten in ("Public Global Stellar Network ; September 2015",
            "Test SDF Network ; September 2015"):
    ma = sha256(sha256(ten.encode()) + xdr_u32(2) + td)
    print(f"  mã trên '{ten[:16]}...': {ma.hex()[:16]}")
    if ten.startswith("Public"):
        ck = ed25519.ky(HA, ma)
bao = xdr_u32(2) + td + xdr_u32(1) + A[-4:] + xdr_opaque(ck)
print(f"  thân {len(td)} byte, bao thư có một chữ ký {len(bao)} byte, chữ ký {ck.hex()[:16]}")
