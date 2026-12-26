"""Schnorr: ví dụ thu nhỏ, véc-tơ kiểm thử BIP-340 và hai cách cộng khóa."""
import hashlib

from minichain.duong_cong import NHO as E, SECP256K1, schnorr_kiem, schnorr_ky

n = E.n


def thach_thuc(R, Q, m: int) -> int:
    """e = SHA256(x_R, x_Q, m) mod 31, mỗi số một byte."""
    return hashlib.sha256(bytes([R[0], Q[0], m])).digest()[-1] % n


def ky(d, k, m):
    R, Q = E.nhan(k), E.nhan(d)
    e = thach_thuc(R, Q, m)
    return R, (k + e*d) % n, e


def kiem(Q, m, R, s) -> bool:
    return E.nhan(s) == E.cong(R, E.nhan(thach_thuc(R, Q, m), Q))


def he_so(Q, ds) -> int:
    """Hệ số gộp khóa phụ thuộc cả danh sách, như MuSig2."""
    b = bytes(v for P in ds for v in P)
    return hashlib.sha256(b + bytes(Q)).digest()[-1] % (n - 1) + 1


if __name__ == "__main__":
    d, k, m = 7, 10, 17
    R, s, e = ky(d, k, m)
    Q = E.nhan(d)
    print(f"Một người ký: Q={Q} R={R} e={e} s={s};  sG={E.nhan(s)}",
          f"R+eQ={E.cong(R, E.nhan(e, Q))} ->", kiem(Q, m, R, s))

    # Tấn công khóa giả mạo: Bình công bố Q_B = Q' - Q_A
    da, d_gia = 7, 12
    QA, Q1 = E.nhan(da), E.nhan(d_gia)
    QB = E.cong(Q1, E.doi(QA))
    tong = E.cong(QA, QB)
    R, s, _ = ky(d_gia, 9, m)
    print(f"Khóa giả mạo: Q_A={QA} Q_B={QB} tổng={tong}; Bình ký một mình ->", kiem(tong, m, R, s))

    db = 12
    ds = [E.nhan(da), E.nhan(db)]
    a = [he_so(P, ds) for P in ds]
    Qg = E.cong(E.nhan(a[0], ds[0]), E.nhan(a[1], ds[1]))
    ka, kb = 5, 9
    R = E.cong(E.nhan(ka), E.nhan(kb))
    e = thach_thuc(R, Qg, m)
    sa, sb = (ka + e*a[0]*da) % n, (kb + e*a[1]*db) % n
    print(f"Gộp khóa: a={a} khóa gộp={Qg} R={R} e={e} s_A={sa} s_B={sb}",
          f"s={(sa+sb) % n} ->", kiem(Qg, m, R, (sa + sb) % n))

    ck = schnorr_ky(3, bytes(32))                       # véc-tơ số 0 của BIP-340
    px = SECP256K1.nhan(3)[0].to_bytes(32, "big")
    print("BIP-340, véc-tơ 0:", ck.hex()[:16] + "..." + ck.hex()[-16:], schnorr_kiem(px, bytes(32), ck))
    assert ck.hex().upper() == ("E907831F80848D1069A5371B402410364BDF1C5F8307B0084C55F1CE2DCA8215"
                                "25F66A4A85EA8B71E482A74F382D2CE5EBEEE8FDB2172F477DF4900D310536C0")
