"""Kích thước bằng chứng và chi phí dựng cây."""
import math
import time
from minichain.merkle import bang_chung, goc, kiem

print("   số lá  giá trị băm  bằng chứng (byte)  cả danh sách mã (byte)")
for n in (4, 256, 4096, 65536, 1048576):
    k = math.ceil(math.log2(n))
    print(f"{n:8d} {k:12d} {32*k:18d} {32*n:23d}")
ds = [i.to_bytes(4, "big") for i in range(65536)]
t = time.perf_counter(); r = goc(ds); t1 = time.perf_counter() - t
c = bang_chung(ds, 12345)
t = time.perf_counter(); ok = kiem(ds[12345], c, r); t2 = time.perf_counter() - t
print(f"65536 lá: dựng cây {t1*1e3:.0f} ms, kiểm một bằng chứng {t2*1e6:.0f} us,"
      f" {len(c)} giá trị băm, {ok}")
