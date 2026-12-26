"""Kiểm phiên bản khi ghi khối kiểu Fabric: năm giao dịch trong một khối."""

tt = {"An": (100, (4, 0)), "Bình": (20, (4, 1)), "Chi": (0, (3, 0))}
KHOI = 5
V4, V41, V3 = (4, 0), (4, 1), (3, 0)
gds = [                                     # (tên, tập đọc, tập ghi)
    ("T0 An->Bình 30", {"An": V4, "Bình": V41}, {"An": 70, "Bình": 50}),
    ("T1 An->Chi 40", {"An": V4, "Chi": V3}, {"An": 60, "Chi": 40}),
    ("T2 ghi Chi=5, không đọc", {}, {"Chi": 5}),
    ("T3 đọc Bình cũ", {"Bình": V41}, {"Ghi chú": "x"}),
    ("T4 tạo Dũng", {"Dũng": None}, {"Dũng": 1}),
]


def ghi_khoi(tt, gds, so_khoi):
    """Kiểm tuần tự; trả về cờ hợp lệ của từng giao dịch."""
    co = []
    for i, (_, doc, ghi) in enumerate(gds):
        hop_le = all((tt[k][1] if k in tt else None) == pb
                     for k, pb in doc.items())
        if hop_le:
            for k, v in ghi.items():
                tt[k] = (v, (so_khoi, i))
        co.append(hop_le)
    return co


if __name__ == "__main__":
    co = ghi_khoi(tt, gds, KHOI)
    for (ten, *_), c in zip(gds, co):
        print(f"{ten:<25}{'hợp lệ' if c else 'xung đột phiên bản'}")
    for k, (v, pb) in tt.items():
        print(f"  {k:<8} {v!s:<4} phiên bản {pb}")
