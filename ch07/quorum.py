"""Kích thước quorum: hai quorum phải chung nút đúng, và phải lập được quorum."""
from itertools import combinations


def quorum(n: int, f: int, byzantine: bool):
    """Các cỡ Q thỏa cả an toàn và tính sống."""
    chung = f + 1 if byzantine else 1       # số nút chung tối thiểu
    return [q for q in range(1, n + 1) if 2 * q - n >= chung and q <= n - f]


if __name__ == "__main__":
    print("n   lỗi dừng: f, Q    Byzantine: f, Q, số nút chung")
    for n in range(3, 11):
        fd, fb = (n - 1) // 2, (n - 1) // 3
        qd, qb = quorum(n, fd, False)[0], quorum(n, fb, True)[0]
        assert qb == -(-(n + fb + 1) // 2)
        print(f"{n:<3} {fd:>9}, {qd:<8} {fb:>9}, {qb}, {2 * qb - n}")
    print("n = 3f, f = 1..5:", [quorum(3 * f, f, True) for f in range(1, 6)])
    Q = [set(q) for q in combinations(range(7), 5)]
    print("n = 7, Q = 5: phần chung nhỏ nhất của", len(Q), "quorum là",
          min(len(a & b) for a in Q for b in Q))
