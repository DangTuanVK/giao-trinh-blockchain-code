"""Token đại diện tài sản thực: chuyển có điều kiện, trần sở hữu nước ngoài,
đóng băng, chia thu nhập. Tham số trần chỉ để minh họa."""


class TokenTaiSan:
    def __init__(self, phat_hanh: str, tong: int, tran_nn: float):
        self.ph, self.tong, self.tran = phat_hanh, tong, tran_nn
        self.du = {phat_hanh: tong}
        self.ho_so = {phat_hanh: "VN"}          # người đã được kiểm danh tính
        self.bang, self.nhat_ky = set(), []

    def nuoc_ngoai(self) -> int:
        return sum(v for k, v in self.du.items() if self.ho_so[k] != "VN")

    def ly_do(self, tu: str, toi: str, so: int) -> str:
        """Trả về lý do từ chối, hoặc chuỗi rỗng."""
        if tu in self.bang or toi in self.bang:
            return "tài khoản bị đóng băng"
        if toi not in self.ho_so:
            return "bên nhận chưa được kiểm danh tính"
        if so <= 0 or self.du.get(tu, 0) < so:
            return "số dư không đủ"
        them = so * ((self.ho_so[toi] != "VN") - (self.ho_so[tu] != "VN"))
        if them > 0 and self.nuoc_ngoai() + them > self.tran * self.tong:
            return "vượt trần sở hữu nước ngoài"
        return ""

    def chuyen(self, tu: str, toi: str, so: int) -> str:
        ly = self.ly_do(tu, toi, so)
        if ly:
            return "từ chối: " + ly
        self.du[tu] -= so
        self.du[toi] = self.du.get(toi, 0) + so
        return "chấp nhận"

    def dong_bang(self, ai: str, can_cu: str) -> None:
        self.bang.add(ai)
        self.nhat_ky.append((ai, can_cu))

    def chia(self, tien: int) -> dict:
        """Chia theo tỉ lệ, làm tròn xuống; phần dư trả về bên phát hành."""
        phan = {k: tien * v // self.tong for k, v in self.du.items() if v}
        phan[self.ph] = phan.get(self.ph, 0) + tien - sum(phan.values())
        return phan


if __name__ == "__main__":
    t = TokenTaiSan("Công ty", 1000, tran_nn=0.49)
    t.ho_so.update({"An": "VN", "Bình": "VN", "Mai": "SG", "Lee": "KR"})
    for lenh in (("Công ty", "An", 300), ("Công ty", "Mai", 400),
                 ("Công ty", "Lee", 100), ("Mai", "Lee", 100),
                 ("An", "Dung", 10)):
        print("%-8s -> %-5s %4d: %s" % (*lenh, t.chuyen(*lenh)))
    t.dong_bang("Mai", "văn bản số 12")
    print("đóng băng Mai; Mai -> An 50:", t.chuyen("Mai", "An", 50))
    print("nước ngoài giữ", t.nuoc_ngoai(), "| chia 9999:", t.chia(9999))
