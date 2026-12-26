"""Tấn công chiếm chỗ trên Lightning: vốn cần khóa và phí trả trước."""

O = 483                 # số HTLC tối đa mỗi chiều của một kênh (BOLT 2)
CHANG = 18              # số kênh của nạn nhân nằm trên một tuyến
DL = 2_000_000          # dung lượng một kênh, sat


def von_o(gia_tri: int) -> int:
    """Vốn kẻ tấn công khóa để chiếm hết ô của mọi kênh trên tuyến."""
    return O * gia_tri


print("chiếm hết 483 ô trên tuyến qua", CHANG, "kênh")
for v in (1, 354, 1000):
    print(f"  mỗi HTLC {v:4} sat: khóa {von_o(v):7,} sat của kẻ tấn công,"
          f" chặn {CHANG * DL:,} sat dung lượng")
print("chiếm hết thanh khoản: khóa", f"{DL:,} sat, chặn {CHANG * DL:,}")

# phí trả trước u cho mỗi HTLC bù được doanh thu mất của một kênh khi
# kẻ tấn công thay loạt HTLC mới sau mỗi t phút
print("\nphí trả trước hòa vốn (msat mỗi HTLC), doanh thu kênh 200 sat/ngày")
for phut in (1, 10, 60, 1440):
    loat = 1440 / phut
    print(f"  giữ {phut:5} phút: {200_000 / (O * loat):9.3f}")
