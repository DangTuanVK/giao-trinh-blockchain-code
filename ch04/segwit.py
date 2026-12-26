"""Giao dịch SegWit của BIP-143: mã băm để ký, txid, wtxid, kích thước ảo."""
from giai_ma_btc import doc_der, giai_ma, ma_hoa
from minichain.bam import sha256d
from minichain.duong_cong import SECP256K1 as E, ecdsa_kiem, giai_nen

TX = bytes.fromhex(
    "01000000000102fff7f7881a8099afa6940d42d1e7f6362bec38171ea3edf433541db4e4"
    "ad969f00000000494830450221008b9d1dc26ba6a9cb62127b02742fa9d754cd3bebf337"
    "f7a55d114c8e5cdd30be022040529b194ba3f9281a99f2b1c0a19c0489bc22ede944ccf4"
    "ecbab4cc618ef3ed01eeffffffef51e1b804cc89d182d279655c3aa89e815b1b309fe287"
    "d9b2b55d57b90ec68a0100000000ffffffff02202cb206000000001976a9148280b37df3"
    "78db99f66f85c95a783a76ac7a6d5988ac9093510d000000001976a9143bde42dbee7e4d"
    "be6a21b2d50ce2f0167faa815988ac000247304402203609e17b84f6a7d30c80bfa610b5"
    "b4542f32a8a0d5447a12fb1366d7f01cc44a0220573a954c4518331561406f90300e8f33"
    "58f51928d43c212a8caed02de67eebee0121025476c2e83188368da1ff3e292e7acafcdb"
    "3566bb0ad253f62fc70f07aeee635711000000")


def bam_ky_v0(t, i, khoa_bam, tien) -> bytes:
    """BIP-143, SIGHASH_ALL, đầu vào P2WPKH; ký cả số tiền được chi."""
    le = lambda n, d: n.to_bytes(d, "little")
    o, n, _, seq = t["vao"][i]
    return sha256d(
        le(t["version"], 4)
        + sha256d(b"".join(a + le(b, 4) for a, b, _, _ in t["vao"]))
        + sha256d(b"".join(le(s, 4) for *_, s in t["vao"]))
        + o + le(n, 4) + b"\x19\x76\xa9\x14" + khoa_bam + b"\x88\xac"
        + le(tien, 8) + le(seq, 4)
        + sha256d(b"".join(le(v, 8) + bytes([len(p)]) + p for v, p in t["ra"]))
        + le(t["locktime"], 4) + le(1, 4))


def ghi_der(r, s):
    phan = b""
    for x in (r, s):
        x = x.to_bytes(x.bit_length() // 8 + 1, "big")
        phan += b"\x02" + bytes([len(x)]) + x
    return b"\x30" + bytes([len(phan)]) + phan


t, _ = giai_ma(TX)
assert ma_hoa(t, witness=True) == TX
z = bam_ky_v0(t, 1, bytes.fromhex("1d0f172a0ecb48aee1be1f2687d2963ae33f71a1"), 6 * 10**8)
print("mã băm để ký:", z.hex())
ck, khoa = t["witness"][1]
r, s = doc_der(ck[:-1])
print("chữ ký hợp lệ:", ecdsa_kiem(E, giai_nen(khoa), int.from_bytes(z, "big"), r, s))

b, w = len(ma_hoa(t)), len(TX) - len(ma_hoa(t))
print(f"cơ bản {b} byte, witness {w} byte, trọng lượng {4*b + w}, "
      f"kích thước ảo {-(-(4*b + w) // 4)}")


def hai_ma(t):
    return (sha256d(ma_hoa(t))[::-1].hex()[:16],
            sha256d(ma_hoa(t, witness=True))[::-1].hex()[:16])


print("txid, wtxid ban đầu            :", *hai_ma(t))
t1 = {**t, "witness": [[], [ghi_der(r, E.n - s) + b"\x01", khoa]]}
print("đổi s của đầu vào SegWit       :", *hai_ma(t1))
o, n, script, seq = t["vao"][0]
r0, s0 = doc_der(script[1:-1])
moi = ghi_der(r0, E.n - s0) + b"\x01"
t2 = {**t, "vao": [(o, n, bytes([len(moi)]) + moi, seq), t["vao"][1]]}
print("đổi s của đầu vào kiểu cũ      :", *hai_ma(t2))
