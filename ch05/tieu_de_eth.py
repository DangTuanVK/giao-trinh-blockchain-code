"""Tiêu đề khối gốc của Ethereum: 15 trường RLP, Keccak-256."""
from minichain import patricia
from minichain.bam import keccak256
from minichain.tuan_tu import rlp

h = bytes.fromhex
RONG = patricia.goc(None)                   # gốc của cây rỗng
TRUONG = [
    ("parent_hash", bytes(32)),
    ("ommers_hash", keccak256(rlp([]))),
    ("coinbase", bytes(20)),
    ("state_root", h("d7f8974fb5ac78d9ac099b9ad5018bed"
                     "c2ce0a72dad1827a1709da30580f0544")),
    ("transactions_root", RONG), ("receipt_root", RONG),
    ("bloom", bytes(256)), ("difficulty", 0x400000000), ("number", 0),
    ("gas_limit", 5000), ("gas_used", 0), ("timestamp", 0),
    ("extra_data", h("11bbe8db4e347b4e8c937c1c8370e4b5"
                     "ed33adb3db69cbdb7a38e1e50b1b82fa")),
    ("mix_hash", bytes(32)), ("nonce", (0x42).to_bytes(8, "big"))]

for ten, x in TRUONG:
    s = x if isinstance(x, int) else x.hex()
    if isinstance(s, str) and len(s) > 40:
        s = s[:16] + f"... ({len(x)} byte)"
    print(f"  {ten:<18} {s}")
b = rlp([x for _, x in TRUONG])
print("dài", len(b), "byte; mã băm", keccak256(b).hex())
