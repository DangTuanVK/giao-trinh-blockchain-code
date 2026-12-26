"""Tỉ lệ giao dịch hợp lệ khi nhiều giao dịch trong một khối ghi cùng khóa."""
import random

from minichain.song_song import mvcc

ng = random.Random(13)


def do(K: int, B: int, lan: int = 400) -> float:
    """K khóa đều nhau, khối B giao dịch, mỗi giao dịch đọc và ghi 1 khóa."""
    ok = 0
    for _ in range(lan):
        k = [{ng.randrange(K)} for _ in range(B)]
        ok += sum(mvcc([(x, x, 1) for x in k], 4)[1])
    return ok / (lan * B)


print("số khóa  cỡ khối  mô phỏng  công thức")
for K in (1, 10, 100, 1000):
    for B in (10, 100):
        ct = K * (1 - (1 - 1/K)**B) / B
        print("%7d  %7d  %7.1f%%  %8.1f%%" % (K, B, 100*do(K, B), 100*ct))

print("\nbộ đếm chung, 100 lần cộng trong một khối")
chung = mvcc([({"tong"}, {"tong"}, 1)] * 100, 4)[1]
rieng = mvcc([(set(), {"tong~%d" % i}, 1) for i in range(100)], 4)[1]
print("  mọi giao dịch ghi khóa 'tong':       %3d hợp lệ" % sum(chung))
print("  mỗi giao dịch ghi khóa 'tong~<mã>':  %3d hợp lệ" % sum(rieng))
