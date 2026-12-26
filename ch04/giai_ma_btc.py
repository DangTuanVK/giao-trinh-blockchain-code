"""Giải mã giao dịch f4184fc5... (khối 170) từng byte và kiểm chữ ký."""
from minichain.bam import sha256d
from minichain.duong_cong import SECP256K1, ecdsa_kiem
from minichain.tuan_tu import compact_size

TX = bytes.fromhex(
    "0100000001c997a5e56e104102fa209c6a852dd90660a20b2d9c352423edce25857fcd37"
    "04000000004847304402204e45e16932b8af514961a1d3a1a25fdf3f4f7732e9d624c6c6"
    "1548ab5fb8cd410220181522ec8eca07de4860a4acdd12909d831cc56cbbac4622082221"
    "a8768d1d0901ffffffff0200ca9a3b00000000434104ae1a62fe09c5f51b13905f07f06b"
    "99a2f7159b2225f374cd378d71302fa28414e7aab37397f554a7df5f142c21c1b7303b8a"
    "0626f1baded5c72a704f7e6cd84cac00286bee0000000043410411db93e1dcdb8a016b49"
    "840f8c53bc1eb68a382e97b1482ecad7b148a6909a5cb2e0eaddfb84ccf9744464f82e16"
    "0bfa9b8b64f9d4c03f999b8643f656b412a3ac00000000")


class Doc:
    """Con trỏ đọc, ghi lại vị trí và tên của từng trường."""

    def __init__(self, b):
        self.b, self.i, self.bang = b, 0, []

    def lay(self, n, ten):
        x = self.b[self.i:self.i+n]
        if len(x) < n:
            raise ValueError("thiếu byte ở " + ten)
        self.bang.append((self.i, n, ten, x))
        self.i += n
        return x

    def so(self, n, ten):
        return int.from_bytes(self.lay(n, ten), "little")

    def dem(self, ten):
        """CompactSize, từ chối dạng dài hơn cần thiết."""
        dau = self.b[self.i]
        dai = {0xFD: 2, 0xFE: 4, 0xFF: 8}.get(dau, 0)
        x = self.lay(1 + dai, ten)
        n = int.from_bytes(x[1:], "little") if dai else dau
        if compact_size(n) != x:
            raise ValueError("CompactSize không tối giản")
        return n


def giai_ma(b: bytes):
    d = Doc(b)
    t = {"version": d.so(4, "version"),
         "vao": [], "ra": [], "witness": []}
    segwit = b[4:6] == b"\x00\x01"
    if segwit:
        d.lay(2, "marker, flag")
    for i in range(d.dem("số đầu vào")):
        txid = d.lay(32, f"vào {i}: mã giao dịch trước")
        chi_so = d.so(4, f"vào {i}: chỉ số đầu ra")
        dai = d.dem(f"vào {i}: độ dài script")
        script = d.lay(dai, f"vào {i}: scriptSig")
        seq = d.so(4, f"vào {i}: nSequence")
        t["vao"].append((txid, chi_so, script, seq))
    for i in range(d.dem("số đầu ra")):
        tien = d.so(8, f"ra {i}: số tiền")
        t["ra"].append((tien, d.lay(d.dem(f"ra {i}: độ dài script"),
                                    f"ra {i}: scriptPubKey")))
    if segwit:
        t["witness"] = [[d.lay(d.dem("độ dài mục"), "mục witness")
                         for _ in range(d.dem("số mục witness"))]
                        for _ in t["vao"]]
    t["locktime"] = d.so(4, "nLockTime")
    if d.i != len(b):
        raise ValueError("thừa byte")
    return t, d.bang


def ma_hoa(t, witness=False) -> bytes:
    """Ngược với giai_ma; witness=False cho dạng dùng để tính txid."""
    b = t["version"].to_bytes(4, "little")
    if witness and t["witness"]:
        b += b"\x00\x01"
    b += compact_size(len(t["vao"]))
    for txid, i, script, seq in t["vao"]:
        b += txid + i.to_bytes(4, "little") + compact_size(len(script)) + script
        b += seq.to_bytes(4, "little")
    b += compact_size(len(t["ra"]))
    for tien, script in t["ra"]:
        b += tien.to_bytes(8, "little") + compact_size(len(script)) + script
    if witness:
        for muc in t["witness"]:
            b += compact_size(len(muc))
            b += b"".join(compact_size(len(m)) + m for m in muc)
    return b + t["locktime"].to_bytes(4, "little")


def bam_ky_cu(t, i, script_chi) -> bytes:
    """Mã băm để ký kiểu cũ, SIGHASH_ALL: thay script đầu vào i."""
    vao = [(o, n, script_chi if j == i else b"", s)
           for j, (o, n, _, s) in enumerate(t["vao"])]
    return sha256d(ma_hoa({**t, "vao": vao}) + (1).to_bytes(4, "little"))


def doc_der(b: bytes):
    """Chữ ký DER: 30 dài 02 dài r 02 dài s."""
    lr = b[3]
    ls = b[5+lr]
    if b[0] != 0x30 or b[2] != 2 or b[4+lr] != 2 or len(b) != 6 + lr + ls:
        raise ValueError("sai DER")
    return (int.from_bytes(b[4:4+lr], "big"),
            int.from_bytes(b[6+lr:], "big"))


if __name__ == "__main__":
    t, bang = giai_ma(TX)
    print(f"{len(TX)} byte, mã giao dịch {sha256d(TX)[::-1].hex()}")
    for vt, n, ten, x in bang:
        h = x.hex()
        print(f"{vt:>4} {n:>3}  {ten:<27} {h if len(h) <= 24 else h[:16] + '...' + h[-4:]}")
    assert ma_hoa(t) == TX
    print("đầu ra (BTC):", [tien / 10**8 for tien, _ in t["ra"]])

    # Đầu ra được chi trả cho cùng khóa với tiền thừa: 41 <65 byte> ac
    script_chi = t["ra"][1][1]
    Q = (int.from_bytes(script_chi[2:34], "big"),
         int.from_bytes(script_chi[34:66], "big"))
    z = bam_ky_cu(t, 0, script_chi)
    ck = t["vao"][0][2][1:]
    r, s = doc_der(ck[:-1])
    print("mã băm để ký:", z.hex())
    print("kiểu băm:", ck[-1], "| chữ ký hợp lệ:",
          ecdsa_kiem(SECP256K1, Q, int.from_bytes(z, "big"), r, s))
    t2 = {**t, "ra": [(t["ra"][0][0] + 1, t["ra"][0][1]), t["ra"][1]]}
    z2 = bam_ky_cu(t2, 0, script_chi)
    print("tăng đầu ra 0 thêm 1 satoshi:",
          ecdsa_kiem(SECP256K1, Q, int.from_bytes(z2, "big"), r, s))
