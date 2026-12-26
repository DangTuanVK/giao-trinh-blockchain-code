"""Cây Merkle Patricia: bốn khóa mẫu, bằng chứng, và chi phí cập nhật."""
import random

from minichain import patricia as p
from minichain.bam import keccak256
from minichain.tuan_tu import rlp

MUC = [(b"do", b"verb"), (b"dog", b"puppy"), (b"doge", b"coin"),
       (b"horse", b"stallion")]


def dung(muc):
    cay = None
    for k, v in muc:
        cay = p.chen(cay, p.nua_byte(k), v)
    return cay


def in_cay(nut, lui=0, nhan=""):
    if nut is None:
        return
    b = rlp(p.cau_truc(nut))
    ten = {"la": "lá", "mr": "mở rộng", "nh": "nhánh"}[nut[0]]
    duong = "" if nut[0] == "nh" else " <" + "".join(f"{x:x}" for x in nut[1]) + ">"
    gt = "" if nut[0] == "mr" or not nut[2] else f" = {nut[2].decode()}"
    bam = " " + keccak256(b).hex()[:8] if len(b) >= 32 or not lui else ""
    print("  " * lui + f"{nhan}{ten}{duong}{gt} [{len(b)} byte{bam}]")
    if nut[0] == "mr":
        in_cay(nut[2], lui + 1)
    elif nut[0] == "nh":
        for i, c in enumerate(nut[1]):
            in_cay(c, lui + 1, f"{i:x}: ")


def so_nut(nut, k):
    """Số nút trên đường tới khóa k, tức số nút phải băm lại khi sửa."""
    n = 1
    while nut[0] != "la":
        if nut[0] == "nh":
            nut, k = nut[1][k[0]], k[1:]
        else:
            nut, k = nut[2], k[len(nut[1]):]
        n += 1
    return n


if __name__ == "__main__":
    cay = dung(MUC)
    in_cay(cay)
    r = p.goc(cay)
    print("gốc:", r.hex())
    print("đảo thứ tự chèn, cùng gốc:", p.goc(dung(MUC[::-1])) == r)

    c = p.bang_chung(cay, p.nua_byte(b"doge"))
    print("bằng chứng của doge:", [len(b) for b in c], "=", sum(map(len, c)), "byte ->",
          p.kiem(r, p.nua_byte(b"doge"), c))
    c2 = p.bang_chung(cay, p.nua_byte(b"cat"))
    print("cat vắng mặt:", [len(b) for b in c2], "->", p.kiem(r, p.nua_byte(b"cat"), c2))
    c[-1] = c[-1].replace(b"coin", b"coim")
    try:
        p.kiem(r, p.nua_byte(b"doge"), c)
    except ValueError as e:
        print("sửa giá trị trong bằng chứng:", e)

    rnd = random.Random(5)
    print("số tài khoản, số nút trung bình trên đường, byte bằng chứng trung bình")
    cay, ks = None, []
    for i in range(1, 4097):
        k = p.nua_byte(rnd.randbytes(32))
        cay = p.chen(cay, k, bytes(70))
        ks.append(k)
        if i in (64, 512, 4096):
            mau = rnd.sample(ks, 30)
            dem = [so_nut(cay, k) for k in mau]
            dai = [sum(map(len, p.bang_chung(cay, k))) for k in mau]
            print(f"  {i:>6} {sum(dem)/30:>6.2f} {sum(dai)/30:>8.0f}")
