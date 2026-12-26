"""Mô hình tài chính phi tập trung thu nhỏ (Chương 12)."""
from math import sqrt


def ra_san(a: int, b: int, v: int, phi=3) -> int:
    """Lượng nhận khi đưa v vào nhóm (a, b); phí phần nghìn."""
    v *= 1000 - phi
    return b * v // (a * 1000 + v)


def ton_that(r: float) -> float:
    """Tổn thất tạm thời khi giá thay đổi r lần (số âm là lỗ)."""
    return 2 * sqrt(r) / (1 + r) - 1


class NhomTapTrung:
    """Thanh khoản tập trung: vị thế (L, giá thấp, giá cao)."""

    def __init__(self, gia: float, phi=0.003):
        self.s, self.phi, self.vi_the = sqrt(gia), phi, []

    def them(self, L: float, thap: float, cao: float) -> tuple:
        """Thêm vị thế; trả về lượng x và y phải nộp."""
        a, b = sqrt(thap), sqrt(cao)
        self.vi_the.append((L, a, b))
        s = min(max(self.s, a), b)
        return L * (1 / s - 1 / b), L * (s - a)

    def thanh_khoan(self, s: float, len_: bool) -> float:
        """Tổng L của các vị thế chứa căn giá s theo chiều đi."""
        return sum(L for L, a, b in self.vi_the
                   if (a <= s < b if len_ else a < s <= b))

    def mua_x(self, y: float) -> tuple:
        """Đưa y vào, căn giá tăng; trả về (x nhận, y dùng, các đoạn)."""
        con, x, doan = y * (1 - self.phi), 0.0, []
        moc = sorted({m for _, a, b in self.vi_the for m in (a, b)})
        while con > 1e-12:
            tiep = [m for m in moc if m > self.s]
            if not tiep:
                break                       # hết thanh khoản
            L, dich = self.thanh_khoan(self.s, True), tiep[0]
            if L:
                can = L * (dich - self.s)   # y cần để tới mốc kế tiếp
                if can > con:
                    dich = self.s + con / L
                    can = con
                x += L * (1 / self.s - 1 / dich)
                con -= can
                doan.append((L, self.s ** 2, dich ** 2, can))
            self.s = dich
        return x, y - con / (1 - self.phi), doan


class KhoanVay:
    """Thế chấp c đơn vị x, nợ d đơn vị y."""

    def __init__(self, c, d, nguong=0.8, thuong=0.05):
        self.c, self.d = c, d
        self.nguong, self.thuong = nguong, thuong

    def suc_khoe(self, gia: float) -> float:
        return self.c * gia * self.nguong / self.d if self.d else 1e9

    def thanh_ly(self, gia: float, ti_le=0.5) -> tuple:
        """Trả hộ một phần nợ, nhận thế chấp kèm phần thưởng."""
        if self.suc_khoe(gia) >= 1:
            raise ValueError("khoản vay còn an toàn")
        tra = self.d * ti_le
        nhan = tra * (1 + self.thuong) / gia
        if nhan > self.c:                   # thế chấp không đủ
            nhan, tra = self.c, self.c * gia / (1 + self.thuong)
        self.c -= nhan
        self.d -= tra
        return tra, nhan


def lai_suat(u: float, nut=0.8, thap=0.04, cao=0.75) -> float:
    """Lãi vay năm theo mức sử dụng u, gấp khúc tại `nut`."""
    if u <= nut:
        return thap * u / nut
    return thap + cao * (u - nut) / (1 - nut)
