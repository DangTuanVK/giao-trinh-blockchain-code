"""Vì sao Raft không đếm bản sao của mục thuộc nhiệm kỳ cũ."""
from ch07.raft_nho import Nut, bau, sao_chep, xem


def kich_ban(dem_muc_cu: bool) -> None:
    s = [Nut(f"S{i}") for i in range(1, 6)]
    s1, s2, s3, s4, s5 = s
    bau(s1, [s2, s3], 5)                    # nhiệm kỳ 1
    s1.nk.append((1, "a"))
    sao_chep(s1, [s2, s3, s4, s5], 5)
    bau(s1, [s2, s3], 5)                    # nhiệm kỳ 2, b chỉ tới S2
    s1.nk.append((2, "b"))
    sao_chep(s1, [s2], 5)
    s5.ky = 2
    bau(s5, [s3, s4], 5)                    # nhiệm kỳ 3, c chỉ ở S5
    s5.nk.append((3, "c"))
    s1.ky = 3
    bau(s1, [s2, s3], 5)                    # nhiệm kỳ 4, S1 chép tiếp b
    sao_chep(s1, [s2, s3], 5)
    if dem_muc_cu:
        s1.cam_ket = 2                      # sai: b đã ở 3 trên 5 nút
    xem(s1, s3, s5)
    s5.ky = 4
    print("    S5 thắng nhiệm kỳ 5:", bau(s5, [s2, s3, s4], 5))
    sao_chep(s5, [s2, s3, s4], 5)
    s5.nk.append((5, "d"))
    sao_chep(s5, [s2, s3, s4], 5)
    xem(s1, s5)
    mat = s1.cam_ket > 1 and s5.nk[1] != s1.nk[1]
    print("    mục đã cam kết bị thay:", mat)


print("đếm cả mục nhiệm kỳ cũ:"); kich_ban(True)
print("chỉ đếm mục nhiệm kỳ hiện tại:"); kich_ban(False)
