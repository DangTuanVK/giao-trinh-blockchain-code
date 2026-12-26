"""Phát một khối trên đồ thị ngẫu nhiên: đẩy toàn bộ, hỏi trước, gửi căn n."""
import heapq
import math
import random

N, BAC, BYTE, MA = 2000, 8, 1_000_000, 36   # nút, số láng giềng tối thiểu, khối, thông báo
BIT_MS = 50_000                             # đường lên 50 Mbit/s


def do_thi(rng):
    ke = [set() for _ in range(N)]
    for a in range(N):
        while len(ke[a]) < BAC:             # nối thêm tới khi đủ BAC láng giềng
            b = rng.randrange(N)
            if b != a:
                ke[a].add(b)
                ke[b].add(a)
    return [sorted(x) for x in ke]


def phat(ke, cach, rng):
    """Trả về thời điểm có khối của từng nút và tổng byte đã gửi."""
    co, ranh, da_xin = {}, [0.0] * N, set()
    byte, stt = 0, 0
    hang = [(0.0, 0, "khoi", 0, 0)]

    def gui(t, a, b, loai):
        nonlocal byte, stt
        n = BYTE if loai == "khoi" else MA
        byte += n
        bat_dau = max(t, ranh[a]) if loai == "khoi" else t
        xong = bat_dau + n * 8 / BIT_MS     # các khối xếp hàng ở đường lên
        if loai == "khoi":
            ranh[a] = xong
        stt += 1
        heapq.heappush(hang, (xong + tre[min(a, b), max(a, b)], stt,
                              loai, a, b))

    tre = {(a, b): rng.uniform(10, 150) for a in range(N)
           for b in ke[a] if a < b}
    while hang:
        t, _, loai, a, b = heapq.heappop(hang)
        if loai == "co" and b not in co and b not in da_xin:
            da_xin.add(b)
            gui(t, b, a, "xin")
        elif loai == "xin":
            gui(t, b, a, "khoi")
        elif loai == "khoi" and b not in co:
            co[b] = t
            ds = [x for x in ke[b] if x != a]
            rng.shuffle(ds)
            k = {"đẩy": len(ds), "hỏi trước": 0,
                 "căn n": math.ceil(math.sqrt(len(ds)))}[cach]
            for i, x in enumerate(ds):
                gui(t, b, x, "khoi" if i < k else "co")
    return sorted(co.values()), byte


if __name__ == "__main__":
    ke = do_thi(random.Random(6))
    tb = sum(map(len, ke)) / N
    print(f"{N} nút, mỗi nút trung bình {tb:.1f} liên kết, khối 1 MB")
    print("cách        50% nút (s)  99% nút (s)  số bản khối mỗi nút")
    for cach in ("đẩy", "căn n", "hỏi trước"):
        t, byte = phat(ke, cach, random.Random(7))
        assert len(t) == N
        print(f"{cach:<11} {t[N // 2] / 1000:>10.2f} {t[N * 99 // 100] / 1000:>12.2f}"
              f" {byte / N / BYTE:>15.2f}")
