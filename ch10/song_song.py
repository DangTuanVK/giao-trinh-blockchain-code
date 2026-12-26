"""So sánh tuần tự, khóa khai báo trước, lạc quan và MVCC."""
import random

from minichain.song_song import lac_quan, lap_lich_khoa, mvcc

N, TK = 400, 2000


def tao(nong: float, hat=10):
    """N lệnh chuyển tiền; tỉ lệ `nong` gửi vào cùng một tài khoản."""
    r = random.Random(hat)
    gd, lenh = [], []
    for _ in range(N):
        a = r.randrange(1, TK)
        b = 0 if r.random() < nong else r.randrange(1, TK)
        gd.append(({a, b}, {a, b}, 1))
        lenh.append((a, b, r.randrange(1, 100)))
    return gd, lenh


def chay(lenh, thu_tu):
    """Thực hiện lần lượt; lệnh thiếu số dư bị bỏ qua."""
    so_du = dict.fromkeys(range(TK), 50)
    for i in thu_tu:
        a, b, v = lenh[i]
        if so_du[a] >= v:
            so_du[a] -= v
            so_du[b] += v
    return so_du


if __name__ == "__main__":
    print(f"{N} giao dịch, mỗi giao dịch 1 đơn vị; tăng tốc so với tuần tự")
    print("  nóng  luồng   khóa  lạc quan  (số lần chạy)  chặn trên")
    for nong in (0, 0.1, 0.5, 1):
        gd, lenh = tao(nong)
        chuan = chay(lenh, range(N))
        h = sum(0 in x[1] for x in gd)
        for w in (4, 16, 64):
            t1, bd = lap_lich_khoa(gd, w)
            t2, lan, tt = lac_quan(gd, w)
            assert chay(lenh, sorted(range(N), key=lambda i: (bd[i], i))
                        ) == chuan == chay(lenh, tt)
            tren = N / max(h, N / w)
            print(f"{nong:6.0%} {w:6} {N/t1:6.1f} {N/t2:9.1f} "
                  f"{lan:15} {tren:10.1f}")
    print("trạng thái cuối trùng với chạy tuần tự trong mọi trường hợp")
    print("\nMVCC, một lô: tỉ lệ giao dịch bị đánh dấu không hợp lệ")
    for nong in (0, 0.1, 0.5, 1):
        gd, _ = tao(nong)
        ra = []
        for k in (10, 100, 400):
            tot = sum(sum(mvcc(gd[i:i+k], 16)[1])
                      for i in range(0, N, k))
            ra.append(f"lô {k}: {1 - tot / N:5.1%}")
        print(f"{nong:6.0%}", "  ".join(ra))
