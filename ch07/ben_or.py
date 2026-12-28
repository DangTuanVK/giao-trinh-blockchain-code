"""Đồng thuận ngẫu nhiên Ben-Or với lỗi dừng, và một lịch chạy vô hạn."""
import random
from itertools import combinations, product
from math import comb


def da_so(phieu, n):
    """Giá trị có hơn n/2 phiếu trong các phiếu nhận được, hoặc None."""
    return next((v for v in (0, 1) if 2 * phieu.count(v) > n), None)


def vong(x, nghe1, nghe2, xu):
    """Một vòng. nghe1[i], nghe2[i] là các nút mà nút i nhận được tin.

    Trả về giá trị mới, quyết định của từng nút và số nút tung xu.
    """
    n, f, moi, chot, tung = len(x), len(x) - len(nghe1[0]), [], [], 0
    bao = [da_so([x[j] for j in nghe1[i]], n) for i in range(n)]
    for i in range(n):
        co = [bao[j] for j in nghe2[i] if bao[j] is not None]
        chot.append(co[0] if len(co) > f else None)
        if co:
            moi.append(co[0])
        else:
            moi.append(xu(i))
            tung += 1
    return moi, chot, tung


def vet_can(n=3, f=1):
    """Mọi đầu vào, mọi cách giao tin, mọi kết quả đồng xu của một vòng."""
    tap = list(combinations(range(n), n - f))
    dem = co_chot = 0
    for x in product((0, 1), repeat=n):
        for a in product(tap, repeat=n):
            for b in product(tap, repeat=n):
                for xu in product((0, 1), repeat=n):
                    moi, chot, _ = vong(x, a, b, lambda i: xu[i])
                    c = {v for v in chot if v is not None}
                    assert len(c) <= 1
                    if c:
                        co_chot += 1
                        assert set(moi) == c    # vòng sau mọi nút cùng chốt
                    if len(set(x)) == 1:
                        assert c == set(x)
                    dem += 1
    return dem, co_chot


def ket_cuc(x, tap, luat):
    """Các quyết định có thể tới từ x khi 'tung xu' là một luật tất định."""
    thay, cho, ra = {tuple(x)}, [tuple(x)], set()
    while cho:
        y = cho.pop()
        for a in product(tap, repeat=3):
            for b in product(tap, repeat=3):
                moi, chot, _ = vong(y, a, b, luat)
                ra |= {v for v in chot if v is not None}
                if tuple(moi) not in thay:
                    thay.add(tuple(moi))
                    cho.append(tuple(moi))
    return sorted(ra)


def nghe_doi_thu(x, f):
    """Đối thủ giấu f phiếu của giá trị đang đông hơn."""
    n = len(x)
    dong = max((0, 1), key=x.count)
    thu_tu = sorted(range(n), key=lambda j: x[j] == dong)
    return [thu_tu[:n - f]] * n


def so_vong(n, f, lich, xu_chung=False):
    """Số vòng tới khi mọi nút quyết định."""
    x, r = [i % 2 for i in range(n)], 0
    while True:
        r += 1
        if lich == "đối thủ":
            a = b = nghe_doi_thu(x, f)
        else:
            a = [random.sample(range(n), n - f) for _ in range(n)]
            b = [random.sample(range(n), n - f) for _ in range(n)]
        c = random.randrange(2)
        x, chot, _ = vong(x, a, b, lambda i: c if xu_chung
                          else random.randrange(2))
        if None not in chot:
            return r


if __name__ == "__main__":
    random.seed(7)
    x = [0, 0, 1]
    print("chạy tay, n = 3, f = 1, đầu vào", x)
    kich = [([(0, 2), (1, 2), (0, 2)], [(0, 1), (0, 1), (1, 2)], (0, 1, 0)),
            ([(0, 2), (0, 1), (1, 2)], [(0, 2), (0, 1), (1, 2)], (0, 0, 0)),
            ([(0, 1), (0, 1), (0, 2)], [(0, 1), (0, 1), (1, 2)], (0, 0, 0))]
    for r, (a, b, xu) in enumerate(kich, 1):
        bao = [da_so([x[j] for j in s], 3) for s in a]
        x, chot, tung = vong(x, a, b, lambda i: xu[i])
        print(f"  vòng {r}: báo {bao}, tung xu {tung}, giá trị {x},"
              f" quyết định {chot}")
    print("vét cạn một vòng: %d trường hợp, %d có quyết định, không sai"
          % vet_can())
    tap = list(combinations(range(3), 2))
    print("thay đồng xu bằng luật 'luôn lấy 1':")
    for x in ([0, 0, 0], [0, 0, 1], [0, 1, 1], [1, 1, 1]):
        print("  từ", x, "có thể quyết định", ket_cuc(x, tap, lambda i: 1))
    x, t = [0, 0, 1], 0
    while t < 1000:
        x, chot, _ = vong(x, [(0, 1), (1, 2), (1, 2)],
                          [(0, 1), (0, 1), (1, 2)], lambda i: 1)
        assert chot == [None] * 3 and x == [0, 0, 1]
        t += 1
    print(f"  một lịch cố định giữ {x} sau {t} vòng, chưa nút nào quyết định")
    print("số vòng trung bình (1000 lần chạy):")
    print("  n   f   ngẫu nhiên   đối thủ   lý thuyết   đối thủ, xu chung")
    for n, f in ((3, 1), (5, 2), (7, 3), (9, 4), (9, 1), (21, 2)):
        can = n // 2 + 1 + f
        p = 2 * sum(comb(n, k) for k in range(can, n + 1)) / 2 ** n
        tb = lambda *a: sum(so_vong(n, f, *a) for _ in range(1000)) / 1000
        print(f"  {n:<3} {f:<3} {tb('ngẫu nhiên'):>9.2f} "
              f"{tb('đối thủ'):>10.2f} {1 + 1 / p:>10.2f}"
              f" {tb('đối thủ', True):>12.2f}")
