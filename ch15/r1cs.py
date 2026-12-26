"""Từ phép tính x^3 + x + 5 = 35 tới R1CS và đa thức (QAP), trên F_97."""
P = 97
# nhân chứng: (1, y, x, v1, v2); v1 = x*x, v2 = v1*x, y = v2 + x + 5
A = [[0, 0, 1, 0, 0], [0, 0, 0, 1, 0], [5, 0, 1, 0, 1]]
B = [[0, 0, 1, 0, 0], [0, 0, 1, 0, 0], [1, 0, 0, 0, 0]]
C = [[0, 0, 0, 1, 0], [0, 0, 0, 0, 1], [0, 1, 0, 0, 0]]


def nhan_chung(x: int) -> list:
    v1 = x * x % P
    v2 = v1 * x % P
    return [1, (v2 + x + 5) % P, x, v1, v2]


def tich(h, z):
    return sum(a * b for a, b in zip(h, z)) % P


def r1cs(z) -> list:
    return [tich(a, z) * tich(b, z) % P == tich(c, z)
            for a, b, c in zip(A, B, C)]


# --- đa thức: danh sách hệ số, bậc thấp trước ---
def cong(f, g):
    n = max(len(f), len(g))
    return [((f[i] if i < len(f) else 0) + (g[i] if i < len(g) else 0)) % P
            for i in range(n)]


def nhan(f, g):
    r = [0] * (len(f) + len(g) - 1)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            r[i + j] = (r[i + j] + a * b) % P
    return r


def noi_suy(ys):
    """Lagrange qua các điểm (1, y1), (2, y2), ..."""
    f = [0]
    for i, y in enumerate(ys, 1):
        t, m = [y], 1
        for j in range(1, len(ys) + 1):
            if j != i:
                t, m = nhan(t, [-j % P, 1]), m * (i - j)
        f = cong(f, [a * pow(m, -1, P) % P for a in t])
    return f


def chia(f, g):
    f, q = f[:], [0] * max(1, len(f) - len(g) + 1)
    for i in range(len(f) - len(g), -1, -1):
        q[i] = f[i + len(g) - 1] * pow(g[-1], -1, P) % P
        for j, b in enumerate(g):
            f[i + j] = (f[i + j] - q[i] * b) % P
    return q, f[:len(g) - 1]


def gia_tri(f, t):
    return sum(a * pow(t, i, P) for i, a in enumerate(f)) % P


Z = nhan(nhan([-1 % P, 1], [-2 % P, 1]), [-3 % P, 1])   # triệt tiêu ở 1,2,3


def qap(z):
    a, b, c = (noi_suy([tich(h, z) for h in M]) for M in (A, B, C))
    p = cong(nhan(a, b), [-x % P for x in c])
    return a, b, c, p, *chia(p, Z)


z = nhan_chung(3)
print("nhân chứng (1, y, x, v1, v2) =", z, "| ràng buộc:", r1cs(z))
a, b, c, p, h, du = qap(z)
print("a(t) =", a, "| b(t) =", b, "| c(t) =", c)
print("p(t) =", p, "| h(t) =", h, "| dư =", du)
t = 10
print("tại t = 10: a*b - c =", (gia_tri(a, t)*gia_tri(b, t) - gia_tri(c, t)) % P,
      "| h*Z =", gia_tri(h, t) * gia_tri(Z, t) % P)

x = z[:]
x[2], x[3] = 4, 9                               # khai x = 4, giữ v1 = 9
print("nhân chứng sai:", x, "| ràng buộc:", r1cs(x))
a, b, c, p, h, du = qap(x)
dung = [t for t in range(P) if gia_tri(p, t) == gia_tri(h, t)*gia_tri(Z, t) % P]
print("dư =", du, "| đẳng thức vẫn đúng tại", len(dung), "trên", P, "điểm:", dung)
