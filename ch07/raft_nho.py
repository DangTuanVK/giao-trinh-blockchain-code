"""Raft thu nhỏ: bầu cử, sao chép nhật ký và quy tắc cam kết."""


class Nut:
    def __init__(self, ten):
        self.ten, self.ky, self.bau_cho = ten, 0, None
        self.nk, self.cam_ket = [], 0       # nhật ký: (nhiệm kỳ, lệnh)

    def xin_phieu(self, ky: int, ung_vien: str, dau_nk: tuple) -> bool:
        """Bỏ phiếu khi ứng viên có nhật ký không cũ hơn của mình."""
        if ky > self.ky:
            self.ky, self.bau_cho = ky, None
        cua_toi = (self.nk[-1][0] if self.nk else 0, len(self.nk))
        if (ky < self.ky or self.bau_cho not in (None, ung_vien)
                or dau_nk < cua_toi):
            return False
        self.bau_cho = ung_vien
        return True

    def ghi(self, ky: int, truoc: int, ky_truoc: int, muc: list,
            cam_ket: int) -> bool:
        """Nhận các mục sau vị trí `truoc`; từ chối nếu không khớp."""
        if ky < self.ky:
            return False
        self.ky = ky
        if truoc > len(self.nk) or (truoc and
                                    self.nk[truoc - 1][0] != ky_truoc):
            return False
        for i, m in enumerate(muc):
            if len(self.nk) > truoc + i and self.nk[truoc + i][0] != m[0]:
                del self.nk[truoc + i:]     # mục mâu thuẫn bị thay
            if len(self.nk) == truoc + i:
                self.nk.append(m)
        self.cam_ket = max(self.cam_ket, min(cam_ket, truoc + len(muc)))
        return True


def bau(uv: Nut, toi: list, n: int) -> bool:
    uv.ky, uv.bau_cho = uv.ky + 1, uv.ten
    dau = (uv.nk[-1][0] if uv.nk else 0, len(uv.nk))
    phieu = 1 + sum(x.xin_phieu(uv.ky, uv.ten, dau) for x in toi)
    return phieu * 2 > n


def sao_chep(ld: Nut, toi: list, n: int) -> None:
    """Gửi phần còn thiếu; mục của nhiệm kỳ này đủ quá bán thì cam kết."""
    co = 1
    for x in toi:
        for truoc in range(len(ld.nk), -1, -1):     # lùi tới chỗ khớp
            ky_truoc = ld.nk[truoc - 1][0] if truoc else 0
            if x.ghi(ld.ky, truoc, ky_truoc, ld.nk[truoc:], ld.cam_ket):
                co += 1
                break
            if x.ky > ld.ky:
                break
    if co * 2 > n and ld.nk and ld.nk[-1][0] == ld.ky:
        ld.cam_ket = len(ld.nk)


def xem(*ds):
    for x in ds:
        print(f"    {x.ten} kỳ {x.ky}:",
              " ".join(f"{l}/{k}" + ("*" if i < x.cam_ket else "")
                       for i, (k, l) in enumerate(x.nk)))


if __name__ == "__main__":
    s1, s2, s3 = nut = [Nut(f"S{i}") for i in (1, 2, 3)]
    print("1. S1 thắng cử:", bau(s1, [s2, s3], 3))
    s1.nk.append((1, "x"))
    sao_chep(s1, [s2, s3], 3)
    print("2. S1 cam kết x"); xem(*nut)
    s1.nk.append((1, "y"))
    sao_chep(s1, [], 3)
    print("3. S1 bị cô lập và nhận y"); xem(s1)
    print("4. S2 thắng cử:", bau(s2, [s3], 3))
    s2.nk.append((2, "z"))
    sao_chep(s2, [s3], 3)
    xem(s2, s3)
    sao_chep(s2, [s1, s3], 3)
    print("5. S1 trở lại, y bị thay bằng z"); xem(*nut)
    s2.nk.append((2, "t"))
    sao_chep(s2, [s3], 3)
    print("6. t cam kết khi S1 vắng; S1 xin phiếu:", bau(s1, [s2, s3], 3),
          "| S3 xin phiếu:", bau(s3, [s1, s2], 3))
