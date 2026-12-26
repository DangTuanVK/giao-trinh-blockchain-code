"""Bảng định tuyến và tra cứu theo khoảng cách XOR."""
import random


def bang(toi: int, nut, k: int, rng) -> list:
    """Mỗi ngăn i giữ tối đa k nút có khoảng cách dài đúng i bit."""
    ngan = {}
    for x in nut:
        if x != toi:
            ngan.setdefault((x ^ toi).bit_length(), []).append(x)
    return [x for ds in ngan.values()
            for x in (ds if len(ds) <= k else rng.sample(ds, k))]


def tra(bat_dau: int, dich: int, cac_bang: dict, k: int, alpha: int = 3):
    """Trả về k nút gần đích, vòng đầu tiên biết đích, số nút đã hỏi."""
    gan = lambda ds: sorted(ds, key=lambda x: x ^ dich)[:k]
    L, da_hoi, vong = gan(cac_bang[bat_dau]), set(), 0
    thay = 0 if dich in L else None
    while True:
        hoi = [x for x in L if x not in da_hoi][:alpha]
        if not hoi:
            return L, thay, len(da_hoi)
        vong += 1
        for y in hoi:
            da_hoi.add(y)
            L = gan(set(L) | set(gan(cac_bang[y])))
        if thay is None and dich in L:
            thay = vong


if __name__ == "__main__":
    rng = random.Random(1)
    nut = [0b0010, 0b0011, 0b0110, 0b1001, 0b1011, 0b1100, 0b1110]
    toi = 0b0011
    print("nút 0011:", {i: [format(x, "04b") for x in nut
                            if x != toi and (x ^ toi).bit_length() == i]
                        for i in range(4, 0, -1)})
    b = {0b0011: [0b0010, 0b0110, 0b1001], 0b1001: [0b1011, 0b1100, 0b0010],
         0b1100: [0b1110, 0b1001, 0b0110]}
    x, dich = toi, 0b1110
    while x != dich:
        y = min(b[x], key=lambda z: z ^ dich)
        print(f"  {x:04b} (cách {x ^ dich:2}) hỏi -> {y:04b} (cách {y ^ dich})")
        x = y

    print("   N   mục trong bảng  biết đích ở vòng  số nút hỏi")
    for n in (100, 1000, 5000):
        nut = [rng.getrandbits(64) for _ in range(n)]
        cac = {x: bang(x, nut, 16, rng) for x in nut}
        kq = []
        for _ in range(200):
            a, d = rng.sample(nut, 2)
            L, vong, hoi = tra(a, d, cac, 16)
            assert L[0] == d
            kq.append((len(cac[a]), vong, hoi))
        tb = [sum(c) / len(kq) for c in zip(*kq)]
        print(f"{n:>5} {tb[0]:>13.0f} {tb[1]:>16.2f} {tb[2]:>12.1f}")
