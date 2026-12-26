"""Các cách mã hóa số nguyên và danh sách của năm nền tảng (Chương 4)."""


def compact_size(n: int) -> bytes:
    """Số đếm của Bitcoin: 1, 3, 5 hoặc 9 byte, little-endian."""
    if n < 0xFD:
        return bytes([n])
    for dau, dai in ((0xFD, 2), (0xFE, 4), (0xFF, 8)):
        if n < 1 << 8*dai:
            return bytes([dau]) + n.to_bytes(dai, "little")
    raise ValueError("số quá lớn")


def compact_u16(n: int) -> bytes:
    """Số đếm của Solana: mỗi byte mang 7 bit, tối đa 3 byte."""
    if not 0 <= n < 1 << 16:
        raise ValueError("ngoài khoảng 16 bit")
    return varint(n)


def varint(n: int) -> bytes:
    """Số nguyên của Protocol Buffers: mỗi byte mang 7 bit thấp trước."""
    ra = bytearray()
    while n >= 0x80:
        ra.append(n & 0x7F | 0x80)
        n >>= 7
    ra.append(n)
    return bytes(ra)


def xdr_u32(n: int) -> bytes:
    return n.to_bytes(4, "big")


def xdr_opaque(b: bytes) -> bytes:
    """Chuỗi byte độ dài thay đổi của XDR: độ dài, dữ liệu, đệm bội 4."""
    return xdr_u32(len(b)) + b + bytes(-len(b) % 4)


# --- RLP của Ethereum ---
def rlp(x) -> bytes:
    """Mã hóa số nguyên, chuỗi byte hoặc danh sách lồng nhau."""
    if isinstance(x, int):
        x = x.to_bytes((x.bit_length() + 7) // 8, "big")    # 0 -> rỗng
    if isinstance(x, (bytes, bytearray)):
        if len(x) == 1 and x[0] < 0x80:
            return bytes(x)
        return _dau(len(x), 0x80) + bytes(x)
    than = b"".join(rlp(y) for y in x)
    return _dau(len(than), 0xC0) + than


def _dau(dai: int, goc: int) -> bytes:
    if dai <= 55:
        return bytes([goc + dai])
    b = dai.to_bytes((dai.bit_length() + 7) // 8, "big")
    return bytes([goc + 55 + len(b)]) + b


def rlp_doc(b: bytes):
    x, cuoi = _doc(b, 0)
    if cuoi != len(b):
        raise ValueError("thừa byte")
    return x


def _doc(b: bytes, i: int):
    d = b[i]
    if d < 0x80:
        return b[i:i+1], i + 1
    goc = 0x80 if d < 0xC0 else 0xC0
    dai, i = d - goc, i + 1
    if dai > 55:
        k = dai - 55
        dai, i = int.from_bytes(b[i:i+k], "big"), i + k
        if dai <= 55:
            raise ValueError("độ dài không ở dạng ngắn nhất")
    cuoi = i + dai
    if cuoi > len(b):
        raise ValueError("thiếu byte")
    if goc == 0x80:
        if dai == 1 and b[i] < 0x80:
            raise ValueError("một byte nhỏ phải viết trực tiếp")
        return b[i:cuoi], cuoi
    ds = []
    while i < cuoi:
        x, i = _doc(b, i)
        ds.append(x)
    if i != cuoi:
        raise ValueError("phần tử tràn khỏi danh sách")
    return ds, cuoi
