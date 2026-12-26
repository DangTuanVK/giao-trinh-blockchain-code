"""Giải mã một giao dịch loại 2 thật của Ethereum và khôi phục người gửi."""
from minichain.bam import keccak256
from minichain.duong_cong import SECP256K1, ecdsa_khoi_phuc
from minichain.ma_hoa import eip55
from minichain.tuan_tu import rlp, rlp_doc

TX = bytes.fromhex(
    "02f8b401824ccd850147d3570085174876e800830493e09457e114b691db790c35207b2e"
    "685d4a43181e606180b844a9059cbb0000000000000000000000000d48d1012b33500f7f"
    "bd0c620884c2b79b3387c1000000000000000000000000000000000000000000000c9c39"
    "1f28c60f6d5c00c080a065bbb58a2e5c580ca99d7374eebc35bce0e01a6d12f5d01021b5"
    "e57343d97d65a00991de992795c5bbe7c7d4e8cad2eb80ed740dbee87485cb5d4bd8199d"
    "e2eef4")
TEN = ["mã chuỗi", "nonce", "phí ưu tiên tối đa", "phí tối đa", "giới hạn gas",
       "đến", "giá trị", "dữ liệu gọi", "danh sách truy cập", "y_parity", "r", "s"]


def dia_chi(Q) -> bytes:
    return keccak256(b"".join(v.to_bytes(32, "big") for v in Q))[12:]


def so(b: bytes) -> int:
    return int.from_bytes(b, "big")


def nguoi_gui(tx: bytes) -> bytes:
    """Địa chỉ người gửi, suy từ chữ ký của giao dịch loại 2."""
    truong = rlp_doc(tx[1:])
    z = so(keccak256(tx[:1] + rlp(truong[:9])))
    v, r, s = (so(x) for x in truong[9:])
    if not 0 < s <= SECP256K1.n // 2:
        raise ValueError("s không ở dạng thấp")
    return dia_chi(ecdsa_khoi_phuc(SECP256K1, z, r, s, v))


if __name__ == "__main__":
    truong = rlp_doc(TX[1:])
    print(f"{len(TX)} byte, loại {TX[0]}, mã 0x{keccak256(TX).hex()}")
    for ten, x in zip(TEN, truong):
        if ten in ("đến", "dữ liệu gọi", "r", "s"):
            h = x.hex()
            print(f"  {ten:<20}{h if len(h) <= 40 else h[:16] + '...' + h[-8:]} ({len(x)} byte)")
        else:
            print(f"  {ten:<20}{so(x) if isinstance(x, bytes) else x}")
    d = truong[7]
    print("lời gọi: hàm", d[:4].hex(), "| tới", eip55(d[16:36]), "| lượng", so(d[36:]))
    print("người gửi:", eip55(nguoi_gui(TX)))

    # Giao dịch cũ của EIP-155: v mang cả mã chuỗi
    goc = [9, 20 * 10**9, 21000, b"\x35" * 20, 10**18, b""]
    r = 0x28EF61340BD939BC2195FE537567866003E1A15D3C71FF63E1590620AA636276
    s = 0x67CBE9D8997F761AECB703304B3800CCF555C9F3DC64214B297FB1966A3B6D83
    print("EIP-155, byte để ký", len(rlp(goc + [1, 0, 0])), "| mã băm",
          keccak256(rlp(goc + [1, 0, 0])).hex()[:16])
    tx = rlp(goc + [37, r, s])
    print("giao dịch", len(tx), "byte, mã", keccak256(tx).hex()[:16], "| mã chuỗi", (37 - 35) // 2)
