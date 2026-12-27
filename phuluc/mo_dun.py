"""Đọc quan hệ giữa các mô-đun của minichain và cỡ các cấu trúc dữ liệu."""
import ast
import glob
import os

from minichain.giao_dich import GiaoDich
from minichain.khoa import Khoa
from minichain.khoi import Chuoi
from minichain.pos import ChuoiPoS
from minichain.pow import ChuoiPoW

TM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
dung, dong = {}, {}
for f in sorted(glob.glob(os.path.join(TM, "minichain", "*.py"))):
    ten = os.path.basename(f)[:-3]
    if ten == "__init__":
        continue
    s = open(f, encoding="utf-8").read()
    dong[ten], dung[ten] = s.count("\n"), set()
    for n in ast.walk(ast.parse(s)):
        if isinstance(n, ast.ImportFrom) and n.module == "minichain":
            dung[ten] |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module[:10] == "minichain.":
            dung[ten].add(n.module[10:])

tang = {}                                   # 0: không dùng mô-đun nào khác
while len(tang) < len(dung):
    moi = {m: 1 + max([tang[x] for x in d], default=-1)
           for m, d in dung.items() if m not in tang and d <= tang.keys()}
    assert moi, "có vòng phụ thuộc"
    tang.update(moi)
for i in range(max(tang.values()) + 1):
    print(f"tầng {i}:")
    for m in sorted(x for x in tang if tang[x] == i):
        ds = ", ".join(sorted(dung[m]))
        print(f"  {m:<10} {dong[m]:>3} dòng  {ds}".rstrip())
print(len(dong), "mô-đun,", sum(dong.values()), "dòng")

an, binh = Khoa.tu_ten("An"), Khoa.tu_ten("Bình")
SO = {an.dia_chi: 100, binh.dia_chi: 20}
g = GiaoDich(1, an.cong_khai, 0, binh.dia_chi, 30, 1).ky(an)
print("giao dịch không ghi chú:", len(g.ra_byte()), "byte")
pos = ChuoiPoS(1, SO, {an.dia_chi: 1})
for ten, k in (("Chuoi", Chuoi(1, SO).tao([g], 10, an.dia_chi)),
               ("ChuoiPoW", ChuoiPoW(1, SO).tao([g], 10, an.dia_chi)),
               ("ChuoiPoS", pos.tao_ky([g], 10, an))):
    print(f"tiêu đề của {ten}: {len(k.tieu_de.ra_byte())} byte")
