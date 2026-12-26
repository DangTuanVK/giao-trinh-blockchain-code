"""ECDSA trên secp256k1 và P-256, đối chiếu ví dụ của RFC 6979 và của EIP-155."""
import hashlib

from minichain.duong_cong import (P256, SECP256K1, ecdsa_khoi_phuc, ecdsa_kiem,
                                  ecdsa_ky, so_k)

# RFC 6979, phụ lục A.2.5: P-256, SHA-256, thông điệp "sample"
d = 0xC9AFA9D845BA75166B5C215767B1D6934E50C3DB36E89B127B8A622B120F6721
h = hashlib.sha256(b"sample").digest()
k = so_k(P256.n, d, h)
r, s, _ = ecdsa_ky(P256, d, int.from_bytes(h, "big"), k, s_thap=False)
print(f"P-256, 'sample'\n  k = {k:064x}\n  r = {r:064x}\n  s = {s:064x}")
assert k == 0xA6E3C57DD01ABE90086538398355DD4C3B17AA873382B0F24D6129493D8AAD60
assert r == 0xEFD48B2AACB6A8FD1140DD9CD45E81D69D2C877B56AAF991C34D0EA84EAF3716
assert s == 0xF7CB1C942D657C41D436C7A1B6E29F65F3E900DBB9AFF4064DC4AB2F843ACDA8
print("  khớp RFC 6979; s cao:", s > P256.n // 2, "-> Fabric dùng n - s")

# EIP-155: khóa gồm 32 byte 0x46, mã băm để ký daf5a779...
d = int.from_bytes(b"\x46" * 32, "big")
h = bytes.fromhex("daf5a779ae972f972197303d7b574746c7ef83eadac0f2791ad23db92e4c8e53")
z = int.from_bytes(h, "big")
r, s, v = ecdsa_ky(SECP256K1, d, z, so_k(SECP256K1.n, d, h))
Q = SECP256K1.nhan(d)
print(f"secp256k1, giao dịch mẫu của EIP-155\n  r = {r:064x}\n  s = {s:064x}\n  v = {v}")
assert r == 0x28EF61340BD939BC2195FE537567866003E1A15D3C71FF63E1590620AA636276
assert s == 0x67CBE9D8997F761AECB703304B3800CCF555C9F3DC64214B297FB1966A3B6D83
print("  kiểm:", ecdsa_kiem(SECP256K1, Q, z, r, s),
      "| khôi phục đúng khóa công khai:", ecdsa_khoi_phuc(SECP256K1, z, r, s, v) == Q)
