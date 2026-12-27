"""Kiểm số các lập luận an toàn ở Chương 3 trên đường cong thu nhỏ bậc 31."""
from math import log2

n, d, k = 31, 7, 10                 # khóa và nonce của ví dụ Schnorr


def nghich(a, m=n):
    return pow(a, m - 2, m)


# 1. Hai lần chạy cùng R, khác thách thức: trích ra khóa bí mật
e1, e2 = 20, 5
s1, s2 = (k + e1 * d) % n, (k + e2 * d) % n
print(f"trích khóa: s1={s1}, s2={s2}, d = {(s1 - s2) * nghich(e1 - e2) % n}")

# 2. Tạo bộ (R, e, s) hợp lệ mà không dùng d: chọn s, e trước
s, e = 4, 9
log_R = (s - e * d) % n             # chỉ để kiểm; người mô phỏng tính R = sG - eQ
print(f"mô phỏng: s={s}, e={e}, sG = R + eQ:", s % n == (log_R + e * d) % n)
phan_bo = sorted(((k0 + e * d) % n) for k0 in range(n))
print("  s phân bố đều khi k phân bố đều:", phan_bo == list(range(n)))

# 3. Chia sẻ Shamir ngưỡng 2: một phần không loại được giá trị nào của khóa
phan1 = 27
dem = {bm: sum(1 for a in range(n) if (bm + a) % n == phan1) for bm in range(n)}
print("Shamir: số đa thức khớp phần f(1)=27 với từng khóa:", set(dem.values()))

# 4. Địa chỉ và cụm từ
print("địa chỉ 20 byte: xác suất có hai khóa trùng địa chỉ trong N khóa ngẫu nhiên")
for lg in (32, 40, 64):
    print(f"  N = 2^{lg}: cận N^2/2^161 = 2^{2 * lg - 161}")
print("cụm 12 từ, mất j từ ở vị trí đã biết: số ứng viên qua được 4 bit kiểm tra")
for j in (1, 2, 3, 4, 12):
    print(f"  j = {j:>2}: 2^{11 * j - 4}")
v = 1e6                             # giả định: một triệu ứng viên mỗi giây
for j in (2, 4, 6):
    giay = 2 ** (11 * j) / v
    print(f"  dò {j} từ ở 10^6 lần/giây: {giay:.3g} giây = {giay / 86400 / 365.25:.3g} năm")
q = 2 ** 60
print(f"mất mát của quy dẫn: q = 2^60 phép băm, eps = 1: 1/q = 2^{int(-log2(q))}")
