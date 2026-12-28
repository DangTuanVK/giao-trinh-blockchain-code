"""Hai cách bỏ phiếu kín cho trang truc-quan/phieu-kin.html (Phụ lục D).

Cách 1 che lá phiếu: phiếu mã hóa bằng ElGamal mũ, chỉ tổng được mở, và cần
đủ mọi người giữ khóa. Cách 2 che người bỏ: phiếu kèm nullifier.
Mã minh họa: số ngẫu nhiên lấy từ nhãn cố định để chạy lại được."""
from minichain import merkle
from minichain.bam import sha256
from minichain.duong_cong import SECP256K1 as E
from minichain.duong_cong import bam_nhan, nen
from minichain.zk import tru

TEN = ["An", "Bình", "Chi", "Dung", "Em"]


def so(nhan: str) -> int:
    return int.from_bytes(sha256(("ngau nhien:" + nhan).encode()), "big") % E.n


def thach_thuc(nhan: str, diem: list, them: str = "") -> int:
    m = b"".join(nen(P) if P else bytes(33) for P in diem) + them.encode()
    return int.from_bytes(bam_nhan(nhan, m), "big") % E.n


# --- cách 1: mã hóa lá phiếu ------------------------------------------------
def bo(Q, v: int, ten: str, nhan: str) -> dict:
    """D = rG, C = vG + rQ, kèm chứng minh v = 0 hoặc v = 1."""
    r, k = so(nhan + "/r"), so(nhan + "/k")
    D, C = E.nhan(r), E.cong(E.nhan(v), E.nhan(r, Q))
    b = 1 if v else 0                       # nhánh khai là đúng
    c, s, R = [0, 0], [0, 0], [None, None]
    g = 1 - b                               # nhánh mô phỏng
    c[g], s[g] = so(nhan + "/c"), so(nhan + "/s")
    X = [C, tru(C, E.G)]
    R[g] = (tru(E.nhan(s[g]), E.nhan(c[g], D)),
            tru(E.nhan(s[g], Q), E.nhan(c[g], X[g])))
    R[b] = (E.nhan(k), E.nhan(k, Q))
    c[b] = (thach_thuc("phieu", [Q, D, C, *R[0], *R[1]], ten) - c[g]) % E.n
    s[b] = (k + c[b] * r) % E.n
    return {"ten": ten, "D": D, "C": C, "R": R, "c": c, "s": s}


def kiem_phieu(Q, p: dict) -> bool:
    D, C, R, c, s = (p[x] for x in ("D", "C", "R", "c", "s"))
    if sum(c) % E.n != thach_thuc("phieu", [Q, D, C, *R[0], *R[1]], p["ten"]):
        return False
    X = [C, tru(C, E.G)]
    return all(E.nhan(s[i]) == E.cong(R[i][0], E.nhan(c[i], D))
               and E.nhan(s[i], Q) == E.cong(R[i][1], E.nhan(c[i], X[i]))
               for i in (0, 1))


def tong(ds: list) -> tuple:
    D = C = None
    for p in ds:
        D, C = E.cong(D, p["D"]), E.cong(C, p["C"])
    return D, C


def phan_mo(si: int, D, nhan: str) -> tuple:
    """Phần giải mã T = si D, kèm chứng minh dùng đúng khóa của Qi = si G."""
    T, k = E.nhan(si, D), so(nhan + "/mo")
    A = (E.nhan(k), E.nhan(k, D))
    c = thach_thuc("mo", [E.nhan(si), D, T, *A])
    return T, A, (k + c * si) % E.n


def kiem_mo(Qi, D, pm: tuple) -> bool:
    T, A, z = pm
    c = thach_thuc("mo", [Qi, D, T, *A])
    return (E.nhan(z) == E.cong(A[0], E.nhan(c, Qi))
            and E.nhan(z, D) == E.cong(A[1], E.nhan(c, T)))


def mo(C, phan: list, toi_da: int):
    """Tìm t với tG = C - tổng các phần giải mã; None nếu không thấy."""
    for T in phan:
        C = tru(C, T)
    X = None
    for t in range(toi_da + 1):
        if X == C:
            return t
        X = E.cong(X, E.G)
    return None


# --- cách 2: nullifier ------------------------------------------------------
def the(a: bytes) -> bytes:
    return sha256(b"the cu tri" + a)


def nullifier(a: bytes, cuoc: str) -> bytes:
    return sha256(b"null" + a + cuoc.encode())


class Cuoc:
    """Cuộc bỏ phiếu mở cho danh sách thẻ cử tri trong một cây Merkle."""
    def __init__(self, ten: str, ds_the: list):
        self.ten, self.goc = ten, merkle.goc(ds_the)
        self.da_bo, self.dem = set(), [0, 0]

    def quan_he(self, nf: bytes, w: dict) -> bool:      # hệ thật: zk-SNARK
        return (merkle.kiem(the(w["a"]), w["duong"], self.goc)
                and nullifier(w["a"], self.ten) == nf)

    def bo(self, nf: bytes, v: int, w: dict) -> str:
        if v not in (0, 1):
            return "từ chối: lựa chọn không hợp lệ"
        if nf in self.da_bo:
            return "từ chối: đã bỏ phiếu"
        if not self.quan_he(nf, w):
            return "từ chối: chứng minh sai"
        self.da_bo.add(nf)
        self.dem[v] += 1
        return "chấp nhận"


if __name__ == "__main__":
    ngan = lambda P: nen(P).hex()[:16]
    khoa = [so("giu/%d" % i) for i in range(3)]
    Qi = [E.nhan(s) for s in khoa]
    Q = E.cong(E.cong(Qi[0], Qi[1]), Qi[2])
    print("khóa chung Q:", ngan(Q))
    phieu = [bo(Q, v, t, t) for t, v in zip(TEN, (1, 0, 1, 1, 0))]
    for p in phieu:
        print("  %-5s D %s C %s hợp lệ: %s"
              % (p["ten"], ngan(p["D"]), ngan(p["C"]), kiem_phieu(Q, p)))
    D, C = tong(phieu)
    pm = [phan_mo(s, D, "giu%d" % i) for i, s in enumerate(khoa)]
    print("phần giải mã đúng:", [kiem_mo(q, D, x) for q, x in zip(Qi, pm)])
    for n in (1, 2, 3):
        print("%d người giữ khóa mở được:" % n, mo(C, [x[0] for x in pm[:n]], 25))
    gian = bo(Q, 5, "Dung", "Dung")
    print("Dung mã hóa số 5, hợp lệ:", kiem_phieu(Q, gian))
    D, C = tong([*phieu[:3], gian, phieu[4]])
    print("  nếu bỏ qua kiểm tra, tổng:", mo(C, [E.nhan(s, D) for s in khoa], 25))
    print("Bình chép phiếu của An, hợp lệ:",
          kiem_phieu(Q, dict(phieu[0], ten="Bình")))
    r = mo(phieu[0]["C"], [E.nhan(s, phieu[0]["D"]) for s in khoa], 25)
    print("cả ba thông đồng, phiếu của An:", r)

    print("\nnullifier")
    bm = {t: sha256(t.encode()) for t in TEN + ["Giang"]}
    ds = [the(bm[t]) for t in TEN]
    c1, c2 = Cuoc("Ngân sách 2027", ds), Cuoc("Bầu lớp trưởng", ds)

    def lap(cuoc, t, i):
        return (nullifier(bm[t], cuoc.ten),
                {"a": bm[t], "duong": merkle.bang_chung(ds, i)})

    def thu(cuoc, t, i, v):
        nf, w = lap(cuoc, t, i)
        print("  %-14s %-5s %d %s %s" % (cuoc.ten, t, v, nf.hex()[:16],
                                         cuoc.bo(nf, v, w)))
    print("  gốc", c1.goc.hex()[:16])
    thu(c1, "An", 0, 1)
    thu(c1, "Bình", 1, 0)
    thu(c1, "An", 0, 0)
    thu(c1, "Giang", 0, 1)
    thu(c2, "An", 0, 1)
    print("  kết quả", c1.dem, c2.dem)
