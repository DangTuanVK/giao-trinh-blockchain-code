"""Dữ liệu tối đa mỗi năm suy từ giới hạn khối và nhịp khối."""
NAM = 365.25 * 86400
BANG = [                                    # (tên, byte mỗi khối, giây)
    ("Bitcoin, 4 triệu byte", 4_000_000, 600),
    ("Bitcoin, 1,5 triệu byte", 1_500_000, 600),
    ("Ethereum, 27.675 byte", 27_675, 12),
    ("Ethereum, 8 MiB", 8 * 2**20, 12),
]
for ten, b, s in BANG:
    print(f"{ten:<26}{b / s / 1000:>9.1f} kB/s {b * NAM / s / 1e9:>10.0f} GB/năm")
for ten, b, s in (("Bitcoin", 80, 600), ("Ethereum", 642, 12)):
    print(f"tiêu đề {ten:<18}{b * NAM / s / 1e6:>9.1f} MB/năm")
