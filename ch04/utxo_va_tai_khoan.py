"""Cùng ba khoản chuyển ghi theo mô hình đầu ra chưa chi và mô hình tài khoản."""


class SoUTXO:
    """Tập đầu ra chưa chi: (mã giao dịch, chỉ số) -> (chủ, số tiền)."""

    def __init__(self, ban_dau):
        self.utxo = {("goc", i): x for i, x in enumerate(ban_dau)}

    def ap_dung(self, ma, vao, ra, nguoi_ky):
        """Kiểm và áp dụng; trả về phí, hoặc báo lỗi mà không sửa gì."""
        if len(set(vao)) != len(vao):
            raise ValueError("một đầu vào xuất hiện hai lần")
        tong_vao = 0
        for o in vao:
            if o not in self.utxo:
                raise ValueError(f"{o} đã chi hoặc không tồn tại")
            chu, tien = self.utxo[o]
            if chu not in nguoi_ky:
                raise ValueError(f"thiếu chữ ký của {chu}")
            tong_vao += tien
        phi = tong_vao - sum(tien for _, tien in ra)
        if phi < 0 or any(tien <= 0 for _, tien in ra):
            raise ValueError("đầu ra vượt đầu vào")
        for o in vao:
            del self.utxo[o]
        for i, x in enumerate(ra):
            self.utxo[ma, i] = x
        return phi

    def so_du(self, ten):
        return sum(t for chu, t in self.utxo.values() if chu == ten)


def in_so(s):
    for (ma, i), (chu, tien) in s.utxo.items():
        print(f"    {ma}:{i}  {chu:<5} {tien}")


if __name__ == "__main__":
    s = SoUTXO([("An", 100), ("Bình", 20)])
    print("ban đầu"); in_so(s)
    print("tx1: An trả Bình 30, phí", s.ap_dung(
        "tx1", [("goc", 0)], [("Bình", 30), ("An", 69)], {"An"})); in_so(s)
    print("tx2: Bình trả Chi 45, phí", s.ap_dung(
        "tx2", [("goc", 1), ("tx1", 0)], [("Chi", 45), ("Bình", 4)],
        {"Bình"})); in_so(s)
    print("số dư:", {t: s.so_du(t) for t in ("An", "Bình", "Chi")})
    for mo_ta, vao, ra, ky in (
            ("chi lại tx1:0", [("tx1", 0)], [("An", 30)], {"Bình"}),
            ("lặp đầu vào", [("tx1", 1)] * 2, [("An", 138)], {"An"}),
            ("in thêm tiền", [("tx1", 1)], [("An", 70)], {"An"}),
            ("An chi tiền của Chi", [("tx2", 0)], [("An", 45)], {"An"})):
        try:
            s.ap_dung("txsai", vao, ra, ky)
        except ValueError as e:
            print(f"{mo_ta}: từ chối, {e}")
