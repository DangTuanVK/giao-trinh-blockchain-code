"""Đổi thành viên của cụm: khi nào hai cấu hình có quorum rời nhau."""
from itertools import combinations
from ch07.raft_nho import Nut, sao_chep, xem


def qua_ban(S):
    return [set(c) for c in combinations(sorted(S), len(S) // 2 + 1)]


def byzantine(S):
    n = len(S)
    q = -(-(n + (n - 1) // 3 + 1) // 2)
    return [set(c) for c in combinations(sorted(S), q)]


def giao_nho_nhat(cu, moi, loai):
    return min(((len(a & b), sorted(a), sorted(b))
                for a in loai(cu) for b in loai(moi)), key=lambda t: t[0])


def bau_theo(uv, toi, cau_hinh):
    """Bầu cử, chỉ đếm phiếu của các nút trong cấu hình của ứng viên."""
    uv.ky, uv.bau_cho = uv.ky + 1, uv.ten
    dau = (uv.nk[-1][0], len(uv.nk))
    phieu = {uv.ten} | {x.ten for x in toi
                        if x.xin_phieu(uv.ky, uv.ten, dau)}
    return 2 * len(phieu & cau_hinh) > len(cau_hinh)


def hai_thay_doi(muc_rong):
    """Hai lãnh đạo ở hai nhiệm kỳ, mỗi bên đổi một nút (cụm 4 nút)."""
    s = {i: Nut(f"S{i}") for i in range(1, 6)}
    ten = lambda *k: {f"S{i}" for i in k}
    for i in (1, 2, 3, 4, 5):
        s[i].ky, s[i].nk, s[i].cam_ket = 1, [(1, "C")], 1
    s[1].bau_cho = "S1"
    if muc_rong:                            # S1 phải cam kết mục rỗng trước
        s[1].nk.append((1, "rỗng"))
        sao_chep(s[1], [s[2], s[3], s[4]], 4)
    s[1].nk.append((1, "D"))                # D = {S1..S5}: thêm S5
    sao_chep(s[1], [s[5]], 5)
    print("    S2 thắng nhiệm kỳ 2:",
          bau_theo(s[2], [s[3], s[4]], ten(1, 2, 3, 4)))
    if muc_rong:
        s[2].nk.append((2, "rỗng"))
        sao_chep(s[2], [s[3], s[4]], 4)
    s[2].nk.append((2, "E"))                # E = {S2, S3, S4}: bớt S1
    sao_chep(s[2], [s[3]], 3)
    xem(s[1], s[2], s[3], s[4], s[5])
    s[1].ky = 2
    print("    S1 thắng nhiệm kỳ 3 theo D:",
          bau_theo(s[1], [s[4], s[5]], ten(1, 2, 3, 4, 5)))


if __name__ == "__main__":
    cu = set(range(1, 4))
    print("quá bán, từ cấu hình {1, 2, 3}:")
    for moi in ({1, 2, 3, 4}, {1, 2}, {1, 2, 3, 4, 5}, {3, 4, 5}):
        print(f"  sang {sorted(moi)}: phần chung nhỏ nhất, ví dụ",
              giao_nho_nhat(cu, moi, qua_ban))
    for n in range(2, 10):
        S = set(range(n))
        assert giao_nho_nhat(S, S | {n}, qua_ban)[0] >= 1
    print("thêm một nút, n = 2..9: luôn có nút chung")
    print("thêm hai nút: rời nhau được khi n =",
          [n for n in range(2, 10) if giao_nho_nhat(
              set(range(n)), set(range(n + 2)), qua_ban)[0] == 0])
    print("Byzantine, n nút sang m nút: phần chung nhỏ nhất, f + 1 cần có")
    for n, m in ((4, 5), (4, 6), (4, 7), (7, 8), (7, 9), (7, 10)):
        g = giao_nho_nhat(set(range(n)), set(range(m)), byzantine)[0]
        print(f"  {n} sang {m}: {g}, cần {(n - 1) // 3 + 1}")
    print("hai thay đổi ở hai nhiệm kỳ, không có mục rỗng:")
    hai_thay_doi(False)
    print("có mục rỗng:")
    hai_thay_doi(True)
