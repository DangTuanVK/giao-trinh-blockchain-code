"""Từ một dãy 32 byte bí mật tới địa chỉ trên bốn nền tảng và định danh khóa của Fabric."""
import hashlib

from minichain import ed25519
from minichain.bam import keccak256, sha256
from minichain.duong_cong import P256, SECP256K1 as E, bam_nhan, nang_x, nen
from minichain.ma_hoa import base58, base58check, bech32, bech32_dung, eip55, strkey


def hash160(b: bytes) -> bytes:
    return hashlib.new("ripemd160", sha256(b)).digest()


def taproot(Q) -> bytes:
    """Khóa đầu ra không có cây script: Q' = Q + H(x_Q)G (BIP-341)."""
    x = Q[0].to_bytes(32, "big")
    t = int.from_bytes(bam_nhan("TapTweak", x), "big")
    return E.cong(nang_x(E, Q[0], 0), E.nhan(t))[0].to_bytes(32, "big")


def dia_chi_eth(Q) -> str:
    toa_do = b"".join(v.to_bytes(32, "big") for v in Q)
    return eip55(keccak256(toa_do)[12:])


if __name__ == "__main__":
    bi_mat = b"\x46" * 32
    d = int.from_bytes(bi_mat, "big")
    Q = E.nhan(d)
    print("secp256k1, dạng nén:", nen(Q).hex())
    print("Bitcoin P2PKH :", base58check(0, hash160(nen(Q))))
    p2wpkh = bech32("bc", 0, hash160(nen(Q)))
    print("Bitcoin P2WPKH:", p2wpkh)
    print("Bitcoin P2TR  :", bech32("bc", 1, taproot(Q)))
    print("Ethereum      :", dia_chi_eth(Q))
    assert dia_chi_eth(Q) == "0x9d8A62f656a8d1615C1294fd71e9CFb3E4855A4F"     # EIP-155

    A = ed25519.khoa_cong_khai(bi_mat)
    print("Ed25519       :", A.hex())
    print("Solana        :", base58(A))
    print("Stellar       :", strkey(6, A))

    F = P256.nhan(d)
    diem = b"\x04" + F[0].to_bytes(32, "big") + F[1].to_bytes(32, "big")
    print("Fabric, SKI   :", sha256(diem).hex())

    sai = p2wpkh[:10] + ("q" if p2wpkh[10] != "q" else "p") + p2wpkh[11:]
    print("Bech32 đúng:", bech32_dung(p2wpkh), "| sai một ký tự:", bech32_dung(sai))
