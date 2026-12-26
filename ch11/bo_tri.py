"""Bố trí lưu trữ của Solidity: gói biến, ánh xạ, mảng động."""
from minichain.abi import HopDong
from minichain.bam import keccak256
from minichain.may_ao import MayAo

A, B = "a1" * 20, "b2" * 20


def u256(x: int) -> bytes:
    return x.to_bytes(32, "big")


def o_anh_xa(khoa: int, o: int) -> int:
    """Ô của phần tử khoa trong ánh xạ khai báo ở ô o."""
    return int.from_bytes(keccak256(u256(khoa) + u256(o)), "big")


def o_mang(i: int, o: int) -> int:
    """Ô của phần tử i trong mảng động khai báo ở ô o."""
    return int.from_bytes(keccak256(u256(o)), "big") + i


if __name__ == "__main__":
    m = MayAo()
    h = HopDong(m, "BoTri", A)
    h.goi(A, "ghi", B, 9)
    h.goi(A, "ghi", A, 5)
    kho = m.lay(h.dia_chi).kho
    ten = {o_anh_xa(int(B, 16), 3): "diem[B]",
           o_anh_xa(int(A, 16), 3): "diem[A]",
           o_mang(0, 4): "day_[0]", o_mang(1, 4): "day_[1]"}
    for o, v in sorted(kho.items()):
        if v:
            so = f"{o}" if o < 100 else f"{o:064x}"[:8] + ".."
            print(f"ô {so:11} {v:064x} {ten.get(o, '')}")
    v = kho[1]
    print("tách ô 1: chu =", f"{v % 2**160:040x}"[:8] + "..",
          "| han =", v >> 160 & (1 << 64) - 1, "| mo =", v >> 224 & 255)

    print("\n số phần tử   gas đọc lưu trữ   gas đọc dữ liệu gọi")
    for n in (2, 20, 100):
        while kho.get(4, 0) < n:                # ô 4 giữ độ dài mảng
            h.goi(A, "ghi", B, 7)
            kho = m.lay(h.dia_chi).kho
        g1 = h.goi(A, "tong").gas
        g2 = h.goi(A, "tongGoi", [7] * n).gas
        print(f"{n:8} {g1:16} {g2:18}")
