"""Phân rã gas của một lần chuyển token do solc biên dịch."""
from collections import Counter

from minichain.abi import HopDong, loi_goi
from minichain.may_ao import MayAo

A, B, C = "a1" * 20, "b2" * 20, "c3" * 20
LUU_TRU = {"SLOAD", "SSTORE"}


def do(m, t, *tri):
    """Gas của từng loại lệnh, tính bằng hiệu gas giữa hai bước."""
    vet = []
    m.theo_vet = lambda k, pc, ten: vet.append((ten, k.gas))
    b = t.goi(*tri)
    m.theo_vet = None
    theo = Counter()
    for (ten, g), (_, g2) in zip(vet, vet[1:]):
        theo[ten] += g - g2
    return b, theo, len(vet)


m = MayAo()
t = HopDong(m, "Token", A, 100)
d = loi_goi("transfer(address,uint256)", B, 30)
khong = d.count(0)
print("dữ liệu:", len(d), "byte,", khong, "byte 0")
print("triển khai:", t.tao.gas, "gas,", len(m.lay(t.dia_chi).ma), "byte mã")
for ten, tri in (("B chưa có token", (A, "transfer", B, 30)),
                 ("B đã có token", (A, "transfer", B, 30)),
                 ("A chuyển hết", (A, "transfer", B, 40)),
                 ("A thiếu số dư", (A, "transfer", C, 1))):
    b, theo, n = do(m, t, *tri)
    goc = 21000 + 4 * khong + 16 * (len(d) - khong)
    luu = sum(theo[x] for x in LUU_TRU)
    log = sum(v for x, v in theo.items() if x.startswith("LOG"))
    khac = sum(theo.values()) - luu - log
    print(f"{ten:16} ok={b.ok!s:5} gas {b.gas:6} | nội tại {goc} "
          f"lưu trữ {luu:5} nhật ký {log:4} khác {khac:4} | {n} lệnh")
