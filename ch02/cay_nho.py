"""Cây Merkle năm giao dịch: dựng, chứng minh, kiểm, thử gian lận."""
from minichain.merkle import bam_la, bam_nut, bang_chung, cac_tang, goc, kiem
from minichain.bam import sha256, sha256d

gd = [f"tx{i}".encode() for i in range(5)]
for k, u in enumerate(cac_tang(gd)):
    print(f"tầng {k}:", " ".join(v.hex()[:8] for v in u))
r = goc(gd)
for i in (2, 4):
    c = bang_chung(gd, i)
    print(f"bằng chứng của tx{i}:", [(p, v.hex()[:8]) for p, v in c], kiem(gd[i], c, r))
print("tx9 với bằng chứng của tx2:", kiem(b"tx9", bang_chung(gd, 2), r))

# Cây không phân biệt lá và nút trong: nút trong giả làm lá
def goc_tho(ds):
    u = [sha256(d) for d in ds]
    while len(u) > 1:
        u = [sha256(u[i] + u[i+1]) for i in range(0, len(u), 2)]
    return u[0]

bon = gd[:4]
la = [sha256(d) for d in bon]
hai = [la[0] + la[1], la[2] + la[3]]
print("\ncây thô, 4 giao dịch:   ", goc_tho(bon).hex()[:16])
print("cây thô, 2 'giao dịch' 64 byte:", goc_tho(hai).hex()[:16])
print("cây có tiền tố:", goc(bon).hex()[:16], "khác", goc(hai).hex()[:16])

# Nhân đôi phần tử cuối như Bitcoin: hai danh sách khác nhau, cùng gốc
def goc_nhan_doi(u):
    u = list(u)
    while len(u) > 1:
        if len(u) % 2:
            u.append(u[-1])
        u = [sha256d(u[i] + u[i+1]) for i in range(0, len(u), 2)]
    return u[0]

a, b, c = (sha256d(x) for x in gd[:3])
print("\nnhân đôi: (a,b,c)  ", goc_nhan_doi([a, b, c]).hex()[:16])
print("nhân đôi: (a,b,c,c)", goc_nhan_doi([a, b, c, c]).hex()[:16])
print("đẩy lên:  3 lá", goc(gd[:3]).hex()[:16], " 4 lá", goc(gd[:3] + gd[2:3]).hex()[:16])

# Cách đẩy nút lẻ lên cho đúng cây của RFC 6962 (chia ở lũy thừa 2 lớn nhất nhỏ hơn n)
def goc_rfc(ds):
    if len(ds) == 1:
        return bam_la(ds[0])
    k = 1
    while 2 * k < len(ds):
        k *= 2
    return bam_nut(goc_rfc(ds[:k]), goc_rfc(ds[k:]))

print("trùng RFC 6962 với n = 1..200:",
      all(goc([bytes([i]) for i in range(n)]) == goc_rfc([bytes([i]) for i in range(n)])
          for n in range(1, 201)))
