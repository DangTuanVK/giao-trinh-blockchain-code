"""Máy ảo kiểu EVM cho minichain: khung gọi, gas, lưu trữ (Chương 10)."""
from dataclasses import dataclass, field

from minichain.bam import keccak256, sha256
from minichain.duong_cong import SECP256K1, ecdsa_khoi_phuc

M = 1 << 256
TEN = {0x00: "STOP", 0x01: "ADD", 0x02: "MUL", 0x03: "SUB", 0x04: "DIV",
       0x05: "SDIV", 0x06: "MOD", 0x07: "SMOD", 0x08: "ADDMOD",
       0x09: "MULMOD", 0x0a: "EXP", 0x0b: "SIGNEXTEND", 0x10: "LT",
       0x11: "GT", 0x12: "SLT", 0x13: "SGT", 0x14: "EQ", 0x15: "ISZERO",
       0x16: "AND", 0x17: "OR", 0x18: "XOR", 0x19: "NOT", 0x1a: "BYTE",
       0x1b: "SHL", 0x1c: "SHR", 0x1d: "SAR", 0x1e: "CLZ",
       0x20: "KECCAK256", 0x30: "ADDRESS", 0x31: "BALANCE",
       0x32: "ORIGIN", 0x33: "CALLER", 0x34: "CALLVALUE",
       0x35: "CALLDATALOAD", 0x36: "CALLDATASIZE", 0x37: "CALLDATACOPY",
       0x38: "CODESIZE", 0x39: "CODECOPY", 0x3a: "GASPRICE",
       0x3b: "EXTCODESIZE", 0x3d: "RETURNDATASIZE",
       0x3e: "RETURNDATACOPY", 0x3f: "EXTCODEHASH", 0x42: "TIMESTAMP",
       0x43: "NUMBER", 0x46: "CHAINID", 0x47: "SELFBALANCE", 0x50: "POP",
       0x51: "MLOAD", 0x52: "MSTORE", 0x53: "MSTORE8", 0x54: "SLOAD",
       0x55: "SSTORE", 0x56: "JUMP", 0x57: "JUMPI", 0x58: "PC",
       0x59: "MSIZE", 0x5a: "GAS", 0x5b: "JUMPDEST", 0x5c: "TLOAD",
       0x5d: "TSTORE", 0x5e: "MCOPY", 0x5f: "PUSH0", 0xf0: "CREATE",
       0xf1: "CALL", 0xf3: "RETURN", 0xf4: "DELEGATECALL",
       0xf5: "CREATE2", 0xfa: "STATICCALL", 0xfd: "REVERT",
       0xfe: "INVALID"}
TEN.update({0x5f + i: f"PUSH{i}" for i in range(1, 33)})
TEN.update({0x7f + i: f"DUP{i}" for i in range(1, 17)})
TEN.update({0x8f + i: f"SWAP{i}" for i in range(1, 17)})
TEN.update({0xa0 + i: f"LOG{i}" for i in range(5)})
MA = {t: m for m, t in TEN.items()}

GIA = dict.fromkeys(TEN.values(), 3)        # giá cố định, quy tắc Osaka
GIA.update(dict.fromkeys("""ADDRESS ORIGIN CALLER CALLVALUE CALLDATASIZE
    CODESIZE GASPRICE RETURNDATASIZE TIMESTAMP NUMBER CHAINID POP PC
    MSIZE GAS PUSH0""".split(), 2))
GIA.update(dict.fromkeys("""MUL DIV SDIV MOD SMOD SIGNEXTEND
    SELFBALANCE CLZ""".split(), 5))
GIA.update(dict.fromkeys("""STOP RETURN REVERT SLOAD SSTORE BALANCE
    EXTCODESIZE EXTCODEHASH CALL DELEGATECALL STATICCALL""".split(), 0))
GIA.update(ADDMOD=8, MULMOD=8, JUMP=8, JUMPI=10, JUMPDEST=1, EXP=10,
           KECCAK256=30, TLOAD=100, TSTORE=100, CREATE=32000,
           CREATE2=32000, LOG0=375, LOG1=750, LOG2=1125, LOG3=1500,
           LOG4=1875)


class DungMay(Exception):
    """Dừng bất thường: khung mất toàn bộ gas."""


class HoanTac(Exception):
    """REVERT: hủy thay đổi, trả lại gas còn lại và dữ liệu."""


@dataclass
class TaiKhoan:
    so_du: int = 0
    so: int = 0
    ma: bytes = b""
    kho: dict = field(default_factory=dict)     # lưu trữ: ô -> giá trị


@dataclass
class Khung:
    """Một lời gọi: mã chạy trên lưu trữ của `dia_chi`."""
    dia_chi: str
    goi: str                    # bên gọi (msg.sender)
    ma: bytes
    du_lieu: bytes = b""
    tien: int = 0
    gas: int = 0
    tinh: bool = False          # khung chỉ đọc
    sau: int = 0                # độ sâu
    ngan_xep: list = field(default_factory=list)
    bo_nho: bytearray = field(default_factory=bytearray)
    tra_ve: bytes = b""         # dữ liệu trả về của lời gọi con


def dau(x: int) -> int:
    """Số có dấu ở dạng bù hai."""
    return x - M if x >> 255 else x


def dc(x: int) -> str:
    return x.to_bytes(32, "big")[12:].hex()


def dich_nhay(ma: bytes) -> set:
    """Vị trí JUMPDEST nằm ngoài dữ liệu của PUSH."""
    ra, i = set(), 0
    while i < len(ma):
        if ma[i] == 0x5b:
            ra.add(i)
        i += ma[i] - 0x5e if 0x60 <= ma[i] <= 0x7f else 1
    return ra


class MayAo:
    """Trạng thái thế giới và trình thông dịch."""

    def __init__(self, chuoi=1, khoi=1, gio=1_800_000_000):
        self.tk, self.chuoi, self.khoi, self.gio = {}, chuoi, khoi, gio
        self.theo_vet = None                # hàm gọi trước mỗi lệnh
        self._dau_giao_dich("00" * 20)

    def _dau_giao_dich(self, goc: str) -> None:
        self.goc, self.tam, self.nhat_ky, self.hoan = goc, {}, [], 0
        self.am = {goc} | {f"{i:040x}" for i in range(1, 18)}
        self.am_o, self.dau_gd = set(), {}

    def lay(self, d: str) -> TaiKhoan:
        return self.tk.setdefault(d, TaiKhoan())

    # --- ảnh chụp để hoàn tác ---
    def _chup(self):
        return ({d: TaiKhoan(t.so_du, t.so, t.ma, dict(t.kho))
                 for d, t in self.tk.items()}, dict(self.tam),
                len(self.nhat_ky), self.hoan, set(self.am), set(self.am_o))

    def _tra(self, anh) -> None:
        self.tk, self.tam, n, self.hoan, self.am, self.am_o = anh
        del self.nhat_ky[n:]

    # --- một khung ---
    def goi_khung(self, k: Khung, den=None) -> tuple:
        """Chuyển tiền, chạy mã; trả (thành công, dữ liệu, gas còn)."""
        anh = self._chup()
        if k.tien and den:
            if self.lay(k.goi).so_du < k.tien:
                return False, b"", k.gas
            self.lay(k.goi).so_du -= k.tien
            self.lay(den).so_du += k.tien
        try:
            if den and int(den, 16) in TIEN_BIEN_DICH:
                gia, ham = TIEN_BIEN_DICH[int(den, 16)]
                self.tru(k, gia + 12 * ((len(k.du_lieu) + 31) // 32)
                         * (int(den, 16) == 2))
                return True, ham(k.du_lieu), k.gas
            return True, self.chay(k), k.gas
        except HoanTac as e:
            self._tra(anh)
            return False, e.args[0], k.gas
        except (DungMay, IndexError):       # IndexError: thiếu toán hạng
            self._tra(anh)
            return False, b"", 0

    def tru(self, k: Khung, g: int) -> None:
        if g > k.gas:
            raise DungMay("hết gas")
        k.gas -= g

    def mo(self, k: Khung, dau: int, dai: int) -> None:
        """Mở rộng bộ nhớ tới dau + dai, trả phí theo số từ."""
        if not dai:
            return
        cu, moi = len(k.bo_nho) // 32, (dau + dai + 31) // 32
        if moi > cu:
            self.tru(k, 3 * (moi - cu) + moi ** 2 // 512 - cu ** 2 // 512)
            k.bo_nho.extend(bytes(32 * (moi - cu)))

    def cham(self, d: str) -> int:
        """Giá truy cập tài khoản: lạnh 2600, ấm 100."""
        gia = 100 if d in self.am else 2600
        self.am.add(d)
        return gia

    def chay(self, k: Khung) -> bytes:
        """Vòng lặp chính: đọc mã lệnh, trừ gas, thực hiện."""
        pc, ma, s, dich = 0, k.ma, k.ngan_xep, dich_nhay(k.ma)
        while pc < len(ma):
            ten = TEN.get(ma[pc])
            if ten is None or ten == "INVALID":
                raise DungMay("lệnh không hợp lệ")
            if self.theo_vet:
                self.theo_vet(k, pc, ten)
            self.tru(k, GIA[ten])
            if ma[pc] >> 5 == 3:                        # PUSH1..PUSH32
                n = ma[pc] - 0x5f
                s.append(int.from_bytes(ma[pc+1:pc+1+n].ljust(n, b"\0"),
                                        "big"))
                pc += n
            elif ma[pc] >> 4 == 8:                      # DUP1..DUP16
                s.append(s[-(ma[pc] - 0x7f)])
            elif ma[pc] >> 4 == 9:                      # SWAP1..SWAP16
                i = ma[pc] - 0x8e
                s[-1], s[-i] = s[-i], s[-1]
            elif ten in ("JUMP", "JUMPI"):
                den = s.pop()
                if ten == "JUMP" or s.pop():
                    if den not in dich:
                        raise DungMay("đích nhảy sai")
                    pc = den
                    continue
            elif ten == "STOP":
                return b""
            elif ten in ("RETURN", "REVERT"):
                a, n = s.pop(), s.pop()
                self.mo(k, a, n)
                ra = bytes(k.bo_nho[a:a+n])
                if ten == "REVERT":
                    raise HoanTac(ra)
                return ra
            elif ten == "PC":
                s.append(pc)
            elif ten == "JUMPDEST":
                pass
            elif ten in TINH:                           # tính toán thuần
                n, ham = TINH[ten]
                if ten == "EXP":
                    self.tru(k, 50 * ((s[-2].bit_length() + 7) // 8))
                x = [s.pop() for _ in range(n)]
                s.append(ham(*x) % M)
            else:
                getattr(self, "l_" + LOP[ten])(k, ten)
            if len(s) > 1024:
                raise DungMay("tràn ngăn xếp")
            pc += 1
        return b""

    # --- môi trường ---
    def l_moi_truong(self, k, ten) -> None:
        k.ngan_xep.append({
            "ADDRESS": lambda: int(k.dia_chi, 16),
            "ORIGIN": lambda: int(self.goc, 16),
            "CALLER": lambda: int(k.goi, 16), "CALLVALUE": lambda: k.tien,
            "CALLDATASIZE": lambda: len(k.du_lieu),
            "CODESIZE": lambda: len(k.ma), "GASPRICE": lambda: 1,
            "RETURNDATASIZE": lambda: len(k.tra_ve),
            "TIMESTAMP": lambda: self.gio, "NUMBER": lambda: self.khoi,
            "CHAINID": lambda: self.chuoi,
            "SELFBALANCE": lambda: self.lay(k.dia_chi).so_du,
            "MSIZE": lambda: len(k.bo_nho), "GAS": lambda: k.gas,
            "PUSH0": lambda: 0}[ten]())

    def l_tai_khoan(self, k, ten) -> None:
        d = dc(k.ngan_xep.pop())
        self.tru(k, self.cham(d))
        t = self.tk.get(d, TaiKhoan())
        k.ngan_xep.append(
            t.so_du if ten == "BALANCE" else len(t.ma)
            if ten == "EXTCODESIZE" else int.from_bytes(
                keccak256(t.ma), "big") if d in self.tk else 0)

    # --- bộ nhớ ---
    def l_bo_nho(self, k, ten) -> None:
        s = k.ngan_xep
        a = s.pop()
        if ten == "POP":
            return
        if ten == "CALLDATALOAD":
            s.append(int.from_bytes(k.du_lieu[a:a+32].ljust(32, b"\0"),
                                    "big"))
        elif ten == "MLOAD":
            self.mo(k, a, 32)
            s.append(int.from_bytes(k.bo_nho[a:a+32], "big"))
        elif ten == "MSTORE":
            self.mo(k, a, 32)
            k.bo_nho[a:a+32] = s.pop().to_bytes(32, "big")
        elif ten == "MSTORE8":
            self.mo(k, a, 1)
            k.bo_nho[a] = s.pop() & 255
        elif ten == "KECCAK256":
            n = s.pop()
            self.tru(k, 6 * ((n + 31) // 32))
            self.mo(k, a, n)
            s.append(int.from_bytes(keccak256(bytes(k.bo_nho[a:a+n])),
                                    "big"))
        else:                                           # nhóm lệnh chép
            tu, n = s.pop(), s.pop()
            self.tru(k, 3 * ((n + 31) // 32))
            self.mo(k, max(a, tu) if ten == "MCOPY" else a, n)
            nguon = {"CALLDATACOPY": k.du_lieu, "CODECOPY": k.ma,
                     "RETURNDATACOPY": k.tra_ve, "MCOPY": k.bo_nho}[ten]
            if ten == "RETURNDATACOPY" and tu + n > len(nguon):
                raise DungMay("đọc quá dữ liệu trả về")
            k.bo_nho[a:a+n] = bytes(nguon[tu:tu+n]).ljust(n, b"\0")

    # --- lưu trữ ---
    def l_kho(self, k, ten) -> None:
        s, kho, o = k.ngan_xep, self.lay(k.dia_chi).kho, k.ngan_xep.pop()
        khoa = (k.dia_chi, o)
        if ten in ("SSTORE", "TSTORE") and k.tinh:
            raise DungMay("ghi trong khung chỉ đọc")
        if ten == "TLOAD":
            s.append(self.tam.get(khoa, 0))
        elif ten == "TSTORE":
            self.tam[khoa] = s.pop()
        elif ten == "SLOAD":
            self.tru(k, 100 if khoa in self.am_o else 2100)
            self.am_o.add(khoa)
            s.append(kho.get(o, 0))
        else:
            self.ghi_kho(k, kho, o, khoa, s.pop())

    def ghi_kho(self, k, kho, o, khoa, moi) -> None:
        """SSTORE: giá theo (giá trị đầu giao dịch, hiện tại, mới)."""
        if k.gas <= 2300:
            raise DungMay("không đủ gas dự phòng")
        nay = kho.get(o, 0)
        dau_gd = self.dau_gd.setdefault(khoa, nay)
        lanh = 0 if khoa in self.am_o else 2100
        self.am_o.add(khoa)
        if moi == nay or dau_gd != nay:         # không đổi, hoặc đã ghi
            gia = 100
        else:
            gia = 20000 if dau_gd == 0 else 2900
        self.tru(k, lanh + gia)
        if moi != nay:                          # phần hoàn gas
            if dau_gd:
                self.hoan += 4800 * ((moi == 0) - (nay == 0))
            if dau_gd == moi and dau_gd != nay:
                self.hoan += 19900 if dau_gd == 0 else 2800
        kho[o] = moi

    def l_nhat_ky(self, k, ten) -> None:
        a, n = k.ngan_xep.pop(), k.ngan_xep.pop()
        if k.tinh:
            raise DungMay("ghi trong khung chỉ đọc")
        self.tru(k, 8 * n)
        self.mo(k, a, n)
        chu_de = [k.ngan_xep.pop() for _ in range(int(ten[3]))]
        self.nhat_ky.append((k.dia_chi, chu_de, bytes(k.bo_nho[a:a+n])))

    # --- lời gọi và tạo hợp đồng ---
    def l_goi(self, k, ten) -> None:
        s = k.ngan_xep
        gas, den = s.pop(), dc(s.pop())
        tien = s.pop() if ten == "CALL" else 0
        a, n, ra, dai = s.pop(), s.pop(), s.pop(), s.pop()
        if tien and k.tinh:
            raise DungMay("ghi trong khung chỉ đọc")
        self.mo(k, a, n)
        self.mo(k, ra, dai)
        moi = den not in self.tk and int(den, 16) not in TIEN_BIEN_DICH
        self.tru(k, self.cham(den) + (9000 + 25000 * moi if tien else 0))
        gas = min(gas, k.gas - k.gas // 64)     # giữ lại 1/64
        self.tru(k, gas)
        uy = ten == "DELEGATECALL"
        con = Khung(k.dia_chi if uy else den, k.goi if uy else k.dia_chi,
                    self.tk.get(den, TaiKhoan()).ma,
                    bytes(k.bo_nho[a:a+n]), k.tien if uy else tien,
                    gas + (2300 if tien else 0),
                    k.tinh or ten == "STATICCALL", k.sau + 1)
        if con.sau > 1024:
            ok, k.tra_ve, con_lai = False, b"", con.gas
        else:
            ok, k.tra_ve, con_lai = self.goi_khung(con, None if uy
                                                   else den)
        k.gas += con_lai
        n = min(dai, len(k.tra_ve))
        k.bo_nho[ra:ra+n] = k.tra_ve[:n]
        s.append(int(ok))

    def l_tao(self, k, ten) -> None:
        s = k.ngan_xep
        tien, a, n = s.pop(), s.pop(), s.pop()
        muoi = s.pop() if ten == "CREATE2" else None
        if k.tinh:
            raise DungMay("ghi trong khung chỉ đọc")
        self.tru(k, (2 if muoi is None else 8) * ((n + 31) // 32))
        self.mo(k, a, n)
        gas = k.gas - k.gas // 64
        k.gas -= gas
        d, k.tra_ve, con = self.tao(k.dia_chi, bytes(k.bo_nho[a:a+n]),
                                    tien, gas, k.sau + 1, muoi)
        k.gas += con
        s.append(int(d or "0", 16))

    def tao(self, goi, ma_tao, tien, gas, sau=0, muoi=None) -> tuple:
        """Chạy mã khởi tạo; kết quả là mã của hợp đồng mới."""
        t = self.lay(goi)
        if muoi is None:
            so = t.so.to_bytes((t.so.bit_length() + 7) // 8, "big")
            so = so if len(so) == 1 and so[0] < 128 else bytes(
                [128 + len(so)]) + so
            goc = b"\x94" + bytes.fromhex(goi) + so
            goc = bytes([192 + len(goc)]) + goc         # RLP(gọi, số)
        else:
            goc = (b"\xff" + bytes.fromhex(goi) + muoi.to_bytes(32, "big")
                   + keccak256(ma_tao))
        d = keccak256(goc)[12:].hex()
        t.so += 1
        self.am.add(d)
        k = Khung(d, goi, ma_tao, b"", tien, gas, False, sau)
        anh = self._chup()
        self.lay(d).so = 1
        ok, ra, con = self.goi_khung(k, d)
        if ok and con >= 200 * len(ra):
            self.lay(d).ma = ra
            return d, b"", con - 200 * len(ra)
        self._tra(anh)
        return None, b"" if ok else ra, 0 if ok else con

    # --- giao dịch ---
    def giao_dich(self, goi, den, du_lieu=b"", tien=0, gas=1_000_000):
        """Chạy một giao dịch; trả về BienNhan."""
        self._dau_giao_dich(goi)
        khong = du_lieu.count(0)
        dai = len(du_lieu) - khong
        g = 21000 + 4 * khong + 16 * dai
        if den is None:
            g += 32000 + 2 * ((len(du_lieu) + 31) // 32)
        san = 21000 + 10 * khong + 40 * dai             # giá sàn EIP-7623
        if gas < max(g, san):
            raise ValueError("giới hạn gas thấp hơn gas nội tại")
        if den is None:
            d, ra, con = self.tao(goi, du_lieu, tien, gas - g)
            ok = d is not None
        else:
            self.lay(goi).so += 1
            self.am.add(den)
            d = den
            ok, ra, con = self.goi_khung(Khung(
                den, goi, self.lay(den).ma, du_lieu, tien, gas - g), den)
        dung = gas - con
        dung -= min(self.hoan, dung // 5) if ok else 0
        return BienNhan(ok, ra, max(dung, san), list(self.nhat_ky), d)

    def xem(self, den, du_lieu=b"", goi="00" * 20) -> tuple:
        """Gọi thử, không giữ thay đổi (như eth_call)."""
        anh, cu = self._chup(), (self.goc, self.dau_gd, self.nhat_ky)
        self.nhat_ky = []
        ok, ra, _ = self.goi_khung(Khung(den, goi, self.lay(den).ma,
                                         du_lieu, 0, 10 ** 8), den)
        self.goc, self.dau_gd, self.nhat_ky = cu
        self._tra(anh)
        return ok, ra


@dataclass
class BienNhan:
    ok: bool
    ra: bytes
    gas: int
    nhat_ky: list
    dia_chi: str


def _sdiv(a, b):
    a, b = dau(a), dau(b)
    return 0 if b == 0 else abs(a) // abs(b) * (1 if a * b > 0 else -1)


def _smod(a, b):
    a, b = dau(a), dau(b)
    return 0 if b == 0 else abs(a) % abs(b) * (1 if a > 0 else -1)


def _mo_dau(i, x):
    n = 8 * i + 7
    return x if i > 30 else (x & ((1 << n) - 1)) - ((x >> n & 1) << n)


TINH = {                                    # tên -> (số toán hạng, hàm)
    "ADD": (2, lambda a, b: a + b), "MUL": (2, lambda a, b: a * b),
    "SUB": (2, lambda a, b: a - b),
    "DIV": (2, lambda a, b: a // b if b else 0),
    "MOD": (2, lambda a, b: a % b if b else 0),
    "SDIV": (2, _sdiv), "SMOD": (2, _smod),
    "ADDMOD": (3, lambda a, b, n: (a + b) % n if n else 0),
    "MULMOD": (3, lambda a, b, n: a * b % n if n else 0),
    "EXP": (2, lambda a, b: pow(a, b, M)), "SIGNEXTEND": (2, _mo_dau),
    "LT": (2, lambda a, b: a < b), "GT": (2, lambda a, b: a > b),
    "SLT": (2, lambda a, b: dau(a) < dau(b)),
    "SGT": (2, lambda a, b: dau(a) > dau(b)),
    "EQ": (2, lambda a, b: a == b), "ISZERO": (1, lambda a: a == 0),
    "AND": (2, lambda a, b: a & b), "OR": (2, lambda a, b: a | b),
    "XOR": (2, lambda a, b: a ^ b), "NOT": (1, lambda a: ~a),
    "BYTE": (2, lambda i, x: x >> 8 * (31 - i) & 255 if i < 32 else 0),
    "SHL": (2, lambda n, x: x << n if n < 256 else 0),
    "SHR": (2, lambda n, x: x >> n if n < 256 else 0),
    "SAR": (2, lambda n, x: dau(x) >> min(n, 255)),
    "CLZ": (1, lambda x: 256 - x.bit_length())}
LOP = dict.fromkeys("BALANCE EXTCODESIZE EXTCODEHASH".split(), "tai_khoan")
LOP.update(dict.fromkeys("""POP MLOAD MSTORE MSTORE8 KECCAK256 MCOPY
    CALLDATALOAD CALLDATACOPY CODECOPY RETURNDATACOPY""".split(), "bo_nho"))
LOP.update(dict.fromkeys("SLOAD SSTORE TLOAD TSTORE".split(), "kho"))
LOP.update(dict.fromkeys(["CALL", "DELEGATECALL", "STATICCALL"], "goi"))
LOP.update(CREATE="tao", CREATE2="tao")
LOP.update({f"LOG{i}": "nhat_ky" for i in range(5)})
for _t in TEN.values():
    LOP.setdefault(_t, "moi_truong")


def _khoi_phuc(b: bytes) -> bytes:
    """Hợp đồng dựng sẵn số 1: địa chỉ từ chữ ký ECDSA."""
    e, v, r, s = (int.from_bytes(b.ljust(128, b"\0")[i:i+32], "big")
                  for i in range(0, 128, 32))
    if v not in (27, 28) or not 0 < r < SECP256K1.n > s > 0:
        return b""
    Q = ecdsa_khoi_phuc(SECP256K1, e, r, s, v - 27)
    return bytes(12) + dia_chi_evm(Q) if Q else b""


def dia_chi_evm(Q) -> bytes:
    """20 byte cuối của Keccak-256(x || y)."""
    return keccak256(b"".join(v.to_bytes(32, "big") for v in Q))[12:]


TIEN_BIEN_DICH = {1: (3000, _khoi_phuc), 2: (60, sha256)}


def hop_ngu(s: str) -> bytes:
    """Hợp ngữ: 'PUSH 5 ADD nhan: JUMPDEST'; PUSH @nhan dùng 2 byte."""
    ra, nhan, cho = bytearray(), {}, []
    it = iter(s.split())
    for t in it:
        if t.endswith(":"):
            nhan[t[:-1]] = len(ra)
        elif t == "PUSH":
            x = next(it)
            if x[0] == "@":
                cho.append((len(ra) + 1, x[1:]))
                ra += b"\x61\0\0"
            else:
                v = int(x, 0)
                n = (v.bit_length() + 7) // 8
                ra += bytes([0x5f + n]) + v.to_bytes(n, "big")
        else:
            ra.append(MA[t])
    for i, t in cho:
        ra[i:i+2] = nhan[t].to_bytes(2, "big")
    return bytes(ra)
