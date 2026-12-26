"""Thanh toán qua nút trung gian bằng HTLC: thành công, hủy, và hạn sai."""
from minichain.bam import sha256

R = sha256(b"anh cua Chi")
H = sha256(R)


def chay(han: dict, chi_mo: int, binh_thay: int) -> dict:
    """An -> Bình (101) và Bình -> Chi (100), cùng khóa băm H.

    Chi dùng R ở khối `chi_mo` (None: không dùng); Bình dùng lại R từ khối
    `binh_thay`. `han` là khối mà từ đó người trả lấy lại được tiền."""
    du = {"An": 0, "Bình": 0, "Chi": 0}
    chi_nhan = chi_mo is not None and chi_mo < han["BC"]
    if chi_nhan:
        assert sha256(R) == H
        du["Bình"] -= 100
        du["Chi"] += 100
    if chi_nhan and binh_thay < han["AB"]:
        du["An"] -= 101
        du["Bình"] += 101
    return du


tot, xau = {"BC": 100, "AB": 140}, {"BC": 100, "AB": 100}
print("H = SHA256(R) =", H.hex()[:16] + "...")
print("thành công               :", chay(tot, 50, 51))
print("Chi không nhận           :", chay(tot, None, 0))
print("Chi mở sát hạn, cách 40  :", chay(tot, 99, 105))
print("Chi mở sát hạn, cùng hạn :", chay(xau, 99, 105))


def tuyen(so: int, phi: list, khoang: list, cuoi: int, cao: int) -> list:
    """Tính ngược số tiền và hạn cho từng chặng từ người nhận về người gửi."""
    ra = [(so, cao + cuoi)]
    for (co_so, ti_le), d in zip(reversed(phi), reversed(khoang)):
        s, h = ra[0]
        ra.insert(0, (s + co_so + s * ti_le // 10**6, h + d))
    return ra


print("\ntuyến An -> Bình -> Dung -> Chi, 1 000 000 msat tới Chi")
for i, (s, h) in enumerate(tuyen(10**6, [(1000, 200), (1000, 500)],
                                 [80, 40], 18, 900_000)):
    print("  chặng %d: %9d msat, hạn khối %d" % (i + 1, s, h))
