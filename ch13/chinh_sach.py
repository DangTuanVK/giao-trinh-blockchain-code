"""Chính sách chứng thực: tập nhỏ nhất, ngưỡng tự chứng thực và ngưỡng chặn."""
from minichain.cap_phep import gop, hoac, nguong, tap_toi_thieu, va

A, B, C, D, E = "Org1 Org2 Org3 Org4 Org5".split()
CS = [
    ("OR(1, 2, 3)", hoac(A, B, C)),
    ("AND(1, 2, 3)", va(A, B, C)),
    ("OutOf(2, 1, 2, 3)", (2, [A, B, C])),
    ("AND(1, OR(2, 3))", va(A, hoac(B, C))),
    ("OutOf(3, 1..5)", (3, [A, B, C, D, E])),
]
print("chính sách          tập nhỏ nhất                      tự chứng thực  chặn")
for ten, cs in CS:
    tap = ["".join(o[-1] for o in sorted(t)) for t in tap_toi_thieu(cs)]
    f, c = nguong(cs)
    print("%-18s  %-32s  %13d  %4d" % (ten, " ".join(tap), f, c))

print("\nsố chữ ký cần của chính sách gộp trên n tổ chức")
print("n         " + "".join("%4d" % n for n in range(1, 9)))
for q in ("ANY", "MAJORITY", "ALL"):
    print("%-10s" % q + "".join("%4d" % gop(q, [A]*n)[0] for n in range(1, 9)))
