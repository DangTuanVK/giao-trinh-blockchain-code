"""Mã hóa ABI của Solidity và nạp hợp đồng đã biên dịch (Chương 11)."""
import json
import os
import re

from minichain.bam import keccak256

M = 1 << 256


def chon_ham(khai: str) -> bytes:
    """Bốn byte chọn hàm, vd. 'transfer(address,uint256)'."""
    return keccak256(khai.encode())[:4]


def _kieu(khai: str) -> list:
    trong = khai[khai.index("(") + 1:-1]
    return trong.split(",") if trong else []


def _dong(k: str) -> bool:
    return k in ("bytes", "string") or k.endswith("[]")


def _tinh(k: str, v) -> bytes:
    if k == "address":
        v = int(v, 16)
    elif k.startswith("bytes"):
        return v.ljust(32, b"\0")
    return (int(v) % M).to_bytes(32, "big")


def ma_hoa(kieu: list, tri: list) -> bytes:
    """Phần đầu 32 byte mỗi tham số; dữ liệu động nằm ở phần đuôi."""
    dau, duoi = b"", b""
    for k, v in zip(kieu, tri):
        if not _dong(k):
            dau += _tinh(k, v)
            continue
        dau += (32 * len(kieu) + len(duoi)).to_bytes(32, "big")
        v = v.encode() if k == "string" else v
        if k.endswith("[]"):
            than = b"".join(_tinh(k[:-2], x) for x in v)
        else:
            than = v.ljust((len(v) + 31) // 32 * 32, b"\0")
        duoi += len(v).to_bytes(32, "big") + than
    return dau + duoi


def giai_ma(kieu: list, b: bytes) -> list:
    ra = []
    for i, k in enumerate(kieu):
        x = int.from_bytes(b[32*i:32*i+32], "big")
        if _dong(k):
            n = int.from_bytes(b[x:x+32], "big")
            d = b[x+32:x+32+n]
            ra.append(d.decode() if k == "string" else d)
        elif k == "address":
            ra.append(f"{x:040x}")
        elif k == "bool":
            ra.append(bool(x))
        elif k.startswith("int"):
            ra.append(x - M if x >> 255 else x)
        elif k.startswith("bytes"):
            ra.append(b[32*i:32*i+32])
        else:
            ra.append(x)
    return ra


def loi_goi(khai: str, *tri) -> bytes:
    return chon_ham(khai) + ma_hoa(_kieu(khai), list(tri))


THU_MUC = os.path.join(os.path.dirname(os.path.dirname(__file__)), "hopdong")


def nap(ten: str) -> dict:
    """Đọc hopdong/bien-dich.json do hopdong/bien_dich.py tạo."""
    with open(os.path.join(THU_MUC, "bien-dich.json"),
              encoding="utf-8") as f:
        return json.load(f)[ten]


class HopDong:
    """Hợp đồng đã triển khai; gọi hàm theo tên khai báo trong ABI."""

    def __init__(self, may, ten: str, nguoi: str, *tri, tien=0,
                 dia_chi=None):
        self.may, self.ten, d = may, ten, nap(ten)
        self.ham = {h.split("(")[0]: (h, ra) for h, ra in d["ham"].items()}
        self.ham.update({h: (h, ra) for h, ra in d["ham"].items()})
        self.loi = {chon_ham(x): x for x in d["loi"]}
        self.su_kien = {keccak256(x.encode()): x for x in d["su_kien"]}
        self.dia_chi = dia_chi
        if dia_chi is None:
            ma = bytes.fromhex(d["ma"]) + ma_hoa(d["tao"], list(tri))
            self.tao = may.giao_dich(nguoi, None, ma, tien, 10_000_000)
            if not self.tao.ok:
                raise ValueError(self.giai_loi(self.tao.ra))
            self.dia_chi = self.tao.dia_chi

    def goi(self, nguoi, ten, *tri, tien=0, gas=5_000_000):
        """Gửi giao dịch gọi hàm; trả về biên nhận."""
        return self.may.giao_dich(nguoi, self.dia_chi, loi_goi(
            self.ham[ten][0], *tri), tien, gas)

    def xem(self, ten, *tri, nguoi="00" * 20):
        """Đọc không tốn phí; một giá trị thì trả thẳng giá trị đó."""
        khai, ra = self.ham[ten]
        ok, b = self.may.xem(self.dia_chi, loi_goi(khai, *tri), nguoi)
        if not ok:
            raise ValueError(self.giai_loi(b))
        x = giai_ma(ra, b)
        return x[0] if len(x) == 1 else x

    def giai_loi(self, b: bytes) -> str:
        """Dữ liệu hoàn tác -> tên lỗi và tham số."""
        co = {chon_ham("Error(string)"): "Error(string)",
              chon_ham("Panic(uint256)"): "Panic(uint256)", **self.loi}
        khai = co.get(b[:4])
        if khai is None:
            return "hoàn tác, không có dữ liệu" if not b else b.hex()
        x = giai_ma(_kieu(khai), b[4:])
        if khai.startswith("Panic"):
            return f"Panic(0x{x[0]:02x})"
        return re.sub(r"\(.*", "", khai) + "(" + ", ".join(
            f'"{v}"' if isinstance(v, str) and len(v) != 40 else str(v)
            for v in x) + ")"
