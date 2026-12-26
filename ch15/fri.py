"""FRI trên F_97: chứng minh một dãy giá trị gần với đa thức bậc thấp."""
import random

from minichain import merkle
from minichain.bam import sha256

P, W = 97, pow(5, 6, 97)                # W sinh nhóm con 16 phần tử


def la(x: int) -> bytes:
    return b"%d" % x


def gap(v: list, mien: list, z: int) -> list:
    """f'(x^2) = (f(x) + f(-x))/2 + z (f(x) - f(-x))/(2x)."""
    m = len(v) // 2                     # mien[i + m] = -mien[i]
    return [((v[i] + v[i + m]) + z * (v[i] - v[i + m]) * pow(mien[i], -1, P))
            * pow(2, -1, P) % P for i in range(m)]


def thach(goc: list) -> int:
    return int.from_bytes(sha256(b"".join(goc)), "big")


def chung_minh(v: list, vong: int, hoi: int) -> tuple:
    """`vong` lần gập, sau đó `hoi` truy vấn; lớp cuối được gửi nguyên."""
    mien, lop, goc = [pow(W, i, P) for i in range(len(v))], [v], []
    for _ in range(vong):
        goc.append(merkle.goc([la(x) for x in lop[-1]]))
        lop.append(gap(lop[-1], mien, thach(goc) % P))
        mien = [x * x % P for x in mien[:len(mien) // 2]]
    mo = []
    for q in range(hoi):
        i = thach(goc + [bytes(lop[-1]), bytes([q])]) % len(v)
        duong = []
        for u in lop[:-1]:
            m = len(u) // 2
            i %= m
            d = [la(x) for x in u]
            duong.append([(u[j], merkle.bang_chung(d, j)) for j in (i, i + m)])
        mo.append(duong)
    return goc, lop[-1], mo


def kiem(n: int, cm: tuple) -> bool:
    goc, cuoi, mo = cm
    if len(set(cuoi)) != 1:                         # bậc < 1: hằng số
        return False
    for q, duong in enumerate(mo):
        i, m, x0 = thach(goc + [bytes(cuoi), bytes([q])]) % n, n, None
        g = W
        for k, cap in enumerate(duong):
            m //= 2
            tren, i = i, i % m
            for (gt, bc), j in zip(cap, (i, i + m)):
                if not merkle.kiem(la(gt), bc, goc[k]):
                    return False
            if x0 is not None and cap[tren // m][0] != x0:
                return False                        # không khớp lớp trước
            z = thach(goc[:k + 1]) % P
            a, b = cap[0][0], cap[1][0]
            x0 = gap([a, b], [pow(g, i, P)], z)[0]
            g = g * g % P
        if x0 != cuoi[i]:
            return False
    return True


if __name__ == "__main__":
    D = [pow(W, i, P) for i in range(16)]
    f = [17, 73, 10, 0]                             # a(t) của ví dụ QAP
    v = [sum(c * pow(x, k, P) for k, c in enumerate(f)) % P for x in D]
    print("miền :", D)
    print("f    :", v)
    v1 = gap(v, D, 3)
    v2 = gap(v1, [x * x % P for x in D[:8]], 5)
    print("gập 3:", v1, "= 42 + 10x:",
          v1 == [(42 + 10 * x * x) % P for x in D[:8]])
    print("gập 5:", v2)
    print("chứng minh trung thực:", kiem(16, chung_minh(v, 2, 4)))
    ng = random.Random(15)
    print("\nsửa k giá trị, lớp cuối ép về hằng số: tỉ lệ lọt qua s truy vấn")
    print("k    s=1    s=2    s=4")
    for k in (1, 4, 6, 8):
        dong = []
        for s in (1, 2, 4):
            lot = 0
            for _ in range(2000):
                u = v[:]
                for i in ng.sample(range(16), k):
                    u[i] = (u[i] + ng.randrange(1, P)) % P
                goc, cuoi, mo = chung_minh(u, 2, 0)
                pho = max(set(cuoi), key=cuoi.count)
                # truy vấn i lọt khi lớp cuối tại i trùng giá trị đã ép
                lot += all(cuoi[ng.randrange(16) % 4] == pho
                           for _ in range(s))
            dong.append(lot / 2000)
        print(f"{k:2} " + " ".join(f"{x:6.3f}" for x in dong))
