"""Ed25519: véc-tơ kiểm thử của RFC 8032 và chữ ký thứ hai khi bỏ điều kiện S < L."""
from minichain import ed25519 as ed

hat = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
A = ed.khoa_cong_khai(hat)
ck = ed.ky(hat, b"")
print("khóa công khai", A.hex())
print("R =", ck[:32].hex())
print("S =", ck[32:].hex())
assert A.hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
assert ck.hex() == ("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
                    "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
print("kiểm:", ed.kiem(A, b"", ck), "| thông điệp khác:", ed.kiem(A, b"x", ck))

S = int.from_bytes(ck[32:], "little")
ck2 = ck[:32] + (S + ed.L).to_bytes(32, "little")
print("chữ ký uốn (R, S + L): không chặn S ->", ed.kiem(A, b"", ck2, chan_S=False),
      "| theo RFC 8032 ->", ed.kiem(A, b"", ck2))
