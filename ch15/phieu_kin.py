"""Quỹ che giấu: phiếu là cam kết trong cây Merkle, chi tiêu bằng nullifier.

Quan hệ được kiểm trực tiếp trên nhân chứng; hệ thật thay bằng zk-SNARK để
người kiểm không nhìn thấy nhân chứng."""
from minichain import merkle
from minichain.bam import sha256

P = 2**64 - 2**32 + 1               # phép cộng số tiền lấy mô-đun P


def b8(v: int) -> bytes:
    return (v % P).to_bytes(8, "big")


def khoa(bi_mat: bytes) -> bytes:
    return sha256(b"khoa" + bi_mat)


def phieu(v: int, chu: bytes, rho: bytes) -> bytes:
    return sha256(b"phieu" + b8(v) + chu + rho)


def nullifier(bi_mat: bytes, rho: bytes) -> bytes:
    return sha256(b"null" + bi_mat + rho)


def quan_he(cong_khai: dict, w: dict) -> bool:
    """Mệnh đề mà chứng minh phải bảo đảm."""
    cm = phieu(w["v"], khoa(w["bi_mat"]), w["rho"])
    return (merkle.kiem(cm, w["duong"], cong_khai["goc"])
            and nullifier(w["bi_mat"], w["rho"]) == cong_khai["null"]
            and [phieu(*r) for r in w["ra"]] == cong_khai["ra"]
            and all(0 <= r[0] < 2**32 for r in w["ra"])
            and (w["v"] - sum(r[0] for r in w["ra"])) % P == 0)


class Quy:
    def __init__(self):
        self.phieu, self.goc, self.da_dung = [], set(), set()

    def them(self, cm: bytes):
        self.phieu.append(cm)
        self.goc.add(merkle.goc(self.phieu))

    def chi(self, ck: dict, w: dict) -> str:
        if ck["goc"] not in self.goc:
            return "từ chối: gốc lạ"
        if ck["null"] in self.da_dung:
            return "từ chối: phiếu đã chi"
        if not quan_he(ck, w):                  # hệ thật: kiem(vk, ck, pi)
            return "từ chối: chứng minh sai"
        self.da_dung.add(ck["null"])
        for cm in ck["ra"]:
            self.them(cm)
        return "chấp nhận"


ten = {t: sha256(t.encode()) for t in ("An", "Bình", "Chi", "Dung")}
q = Quy()
for i, (t, v) in enumerate((("An", 100), ("Bình", 20), ("Chi", 100), ("Dung", 5))):
    q.them(phieu(v, khoa(ten[t]), sha256(b"rho%d" % i)))


def lap(t, i, v, ra):
    rho = sha256(b"rho%d" % i)
    w = {"v": v, "bi_mat": ten[t], "rho": rho, "ra": ra,
         "duong": merkle.bang_chung(q.phieu, i)}
    ck = {"goc": merkle.goc(q.phieu), "null": nullifier(ten[t], rho),
          "ra": [phieu(*r) for r in ra]}
    return ck, w


ra = [(30, khoa(ten["Bình"]), sha256(b"r1")), (70, khoa(ten["An"]), sha256(b"r2"))]
ck, w = lap("An", 0, 100, ra)
print("công khai: gốc", ck["goc"].hex()[:8], "| nullifier", ck["null"].hex()[:8],
      "| phiếu mới", [c.hex()[:8] for c in ck["ra"]])
print("An chi phiếu 100 -> 30 + 70 :", q.chi(ck, w))
print("chi lại cùng phiếu          :", q.chi(*lap("An", 0, 100, ra)))
print("Dung chi phiếu 5 -> 50      :",
      q.chi(*lap("Dung", 3, 5, [(50, khoa(ten["Dung"]), sha256(b"r3"))])))
print("Dung dùng phiếu của Chi     :",
      q.chi(*lap("Dung", 2, 100, [(100, khoa(ten["Dung"]), sha256(b"r4"))])))
print("phiếu trong cây:", len(q.phieu), "| nullifier:", len(q.da_dung))
