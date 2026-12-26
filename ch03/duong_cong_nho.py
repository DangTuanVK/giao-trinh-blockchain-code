"""Nhóm điểm của y^2 = x^3 + 7 trên F_43: 30 điểm và điểm vô cực."""
from minichain.duong_cong import NHO as E

diem = [(x, y) for x in range(E.p) for y in range(E.p) if E.thuoc((x, y))]
print(f"số điểm kể cả điểm vô cực: {len(diem) + 1}")
bang = [E.nhan(k) for k in range(1, E.n + 1)]
for k in range(0, 30, 6):
    print("  ".join(f"{k+i+1:2}G={str(bang[k+i]):9}" for i in range(6)))
print("31G =", bang[30], "(điểm vô cực)")
assert sorted(bang[:30]) == diem                    # G sinh toàn bộ nhóm

# 11G bằng nhân đôi và cộng: 11 = 8 + 2 + 1
print("G, 2G, 4G, 8G =", [E.nhan(2**i) for i in range(4)])
print("G + 2G =", E.cong(E.nhan(1), E.nhan(2)), " 3G + 8G =", E.cong(E.nhan(3), E.nhan(8)))

# logarit rời rạc: thử lần lượt được vì nhóm chỉ có 31 phần tử
Q = E.nhan(7)
k = next(k for k in range(1, E.n) if E.nhan(k) == Q)
print("tìm d từ Q =", Q, "-> d =", k)
