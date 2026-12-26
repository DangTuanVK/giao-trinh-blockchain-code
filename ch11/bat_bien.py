"""Kiểm bất biến bằng dãy lời gọi ngẫu nhiên, có rút gọn phản ví dụ."""
import random

from minichain.abi import HopDong
from minichain.may_ao import MayAo

NGUOI = ["a1" * 20, "b2" * 20, "c3" * 20]


def token():
    m = MayAo()
    t = HopDong(m, "TranSoLoi", NGUOI[0])
    return t, lambda: sum(t.xem("balanceOf", x) for x in NGUOI) == 1000


def lenh_token(r):
    v = r.choice([0, 1, 7, 500, 1000, 2**255, 2**256 - 1, 2**128])
    den = [r.choice(NGUOI) for _ in range(r.randrange(1, 4))]
    return r.choice(NGUOI), "guiNhieu", den, v


def erc20():
    m = MayAo()
    t = HopDong(m, "Token", NGUOI[0], 1000)
    return t, lambda: sum(t.xem("balanceOf", x) for x in NGUOI) == 1000


def lenh_erc20(r):
    v = r.choice([0, 1, 7, 500, 1000, 2**255, 2**256 - 1])
    a, b, c = (r.choice(NGUOI) for _ in range(3))
    return r.choice([(a, "transfer", b, v), (a, "approve", b, v),
                     (a, "transferFrom", b, c, v)])


def vi_pham(tao, day) -> int:
    """Chạy dãy lệnh; trả về số lệnh đã chạy khi bất biến sai, hoặc 0."""
    t, dung = tao()
    for i, (ai, ten, *tri) in enumerate(day, 1):
        if t.goi(ai, ten, *tri).ok and not dung():
            return i
    return 0


def rut_gon(tao, day) -> list:
    """Bỏ dần từng lệnh mà vẫn còn vi phạm."""
    i = 0
    while i < len(day):
        ngan = day[:i] + day[i+1:]
        if vi_pham(tao, ngan):
            day = ngan
        else:
            i += 1
    return day


def tim(tao, lenh, so_day, dai, hat=1):
    r = random.Random(hat)
    for k in range(1, so_day + 1):
        day = [lenh(r) for _ in range(dai)]
        n = vi_pham(tao, day)
        if n:
            return k, n, rut_gon(tao, day[:n])
    return None


if __name__ == "__main__":
    print("bất biến: tổng số dư của ba người bằng 1000")
    k, n, day = tim(token, lenh_token, 100, 30)
    print(f"TranSoLoi: vi phạm ở dãy {k}, lệnh thứ {n}; rút gọn còn "
          f"{len(day)} lệnh:")
    for ai, ten, den, v in day:
        print(f"   {ai[:2]}.{ten}({[x[:2] for x in den]}, "
              f"{'2^' + str(v.bit_length() - 1) if v > 9999 else v})")
    print("Token: 100 dãy x 30 lệnh ->",
          tim(erc20, lenh_erc20, 100, 30) or "không tìm thấy vi phạm")
