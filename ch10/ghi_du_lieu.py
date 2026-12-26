"""Giá ghi 1024 byte theo từng nơi lưu, và giới hạn của bộ nhớ."""
from minichain.may_ao import MayAo, hop_ngu

A, H = "a1" * 20, "b2" * 20
DU = b"\xff" * 1024


def gas(ma: str, den=H, du=b"") -> int:
    m = MayAo()
    m.lay(H).ma = hop_ngu(ma)
    return m.giao_dich(A, den, du, gas=5_000_000).gas - 21000


chep = "PUSH 1024 PUSH 0 PUSH 0 CODECOPY "
print("bộ nhớ      ", gas(" ".join(
    f"PUSH 1 PUSH {32 * i} MSTORE" for i in range(32)) + " STOP"))
print("lưu trữ tạm ", gas(" ".join(
    f"PUSH 1 PUSH {i} TSTORE" for i in range(32)) + " STOP"))
print("nhật ký     ", gas(chep + "PUSH 1024 PUSH 0 LOG0 STOP"))
print("dữ liệu gọi ", gas("STOP", H, DU))
# mã khởi tạo 6104005ff3 (PUSH2 1024, PUSH0, RETURN) trả về 1024 byte 0
print("mã hợp đồng ", gas("PUSH 0x6104005ff3 PUSH 0 MSTORE "
                          "PUSH 5 PUSH 27 PUSH 0 CREATE STOP"))
print("lưu trữ     ", gas(" ".join(
    f"PUSH 1 PUSH {i} SSTORE" for i in range(32)) + " STOP"))

print("\nbộ nhớ lớn nhất mua được")
for g in (30_000, 1_000_000, 1 << 24):
    lo, hi = 0, 1 << 20
    while lo < hi:
        w = (lo + hi + 1) // 2
        lo, hi = (w, hi) if 3 * w + w * w // 512 <= g else (lo, w - 1)
    print(f"{g:9} gas: {lo:6} từ = {lo * 32 / 1024:7.0f} KiB")
