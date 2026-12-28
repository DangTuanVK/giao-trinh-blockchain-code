"""Tăng dần số nút hỏng: khi nào giao thức ba pha dừng hoặc chốt mâu thuẫn."""
import sys

sys.path.insert(0, "ch07")
from pbft import cum


def hai_mat(m, x, dung, n) -> None:
    """Nút x bỏ phiếu a cho nửa đầu các nút đúng, b cho nửa sau."""
    nua = (len(dung) + 1) // 2
    x.nhan = lambda *_: None

    def gui(loai, *them):
        for k, j in enumerate(dung):
            m.gui(x.i, j, loai, (0, "a" if k < nua else "b", *them))

    if x.i == 0:
        gui("đề xuất", ())
    m.hen(50, lambda: gui("chuẩn bị"))
    m.hen(100, lambda: gui("cam kết"))


def thu(n: int, hong: int, kieu: str) -> dict:
    """Các nút 0..hong-1 hỏng; trả về quyết định của những nút đúng."""
    m, ds = cum(n)
    dung = list(range(hong, n))
    for x in ds:
        if x.i >= hong:
            x.bat_dau()
        elif kieu == "hai mặt":
            hai_mat(m, x, dung, n)
        else:
            x.nhan = lambda *_: None
    m.chay(8000)
    return {i: ds[i].chot for i in dung}


def tom_tat(kq: dict) -> str:
    chot = [c[2] for c in kq.values() if c]
    if not chot:
        return "dừng"
    if len(set(chot)) > 1:
        return "mâu thuẫn"
    return "đủ" if len(chot) == len(kq) else f"chốt {len(chot)}/{len(kq)}"


if __name__ == "__main__":
    for kieu in ("im lặng", "hai mặt"):
        print(f"nút hỏng {kieu}; cột là số nút hỏng 0..5")
        for n in (4, 7, 10, 13):
            o = [tom_tat(thu(n, h, kieu)) for h in range(6) if h < n]
            print(f"  n = {n:2}, f = {(n - 1) // 3}: " + " | ".join(o))
