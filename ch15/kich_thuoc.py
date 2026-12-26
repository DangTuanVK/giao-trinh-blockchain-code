"""Kích thước chữ ký hậu lượng tử và ảnh hưởng tới khối, giao dịch."""
# (khóa công khai, chữ ký) theo byte: RFC 8032, FIPS 204, FIPS 205, Falcon
LD = {"Ed25519": (32, 64), "ML-DSA-44": (1312, 2420), "ML-DSA-65": (1952, 3309),
      "Falcon-512": (897, 666), "SLH-DSA-128s": (32, 7856),
      "SLH-DSA-128f": (32, 17088)}
THAN = 120                          # phần còn lại của một lệnh chuyển tiền
KHOI = 2_000_000                    # khối giả định 2 MB
print("lược đồ         khóa   chữ ký   giao dịch   lệnh/khối 2 MB   vừa 1232 B   vừa 4096 B")
goc = None
for ten, (k, s) in LD.items():
    gd = THAN + k + s
    goc = goc or gd
    print("%-13s  %5d  %7d  %6d (x%4.1f)  %13d   %-10s   %s"
          % (ten, k, s, gd, gd / goc, KHOI // gd, 
             *("có" if gd <= m else "không" for m in (1232, 4096))))
