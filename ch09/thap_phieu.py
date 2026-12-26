"""Tháp phiếu của TowerBFT: thời gian khóa tăng gấp đôi."""


def bo_phieu(thap: list, s: int, goc=None):
    """Cập nhật tháp [(slot, số xác nhận)] khi bỏ phiếu cho slot s."""
    while thap and thap[-1][0] + 2 ** thap[-1][1] < s:
        thap.pop()                          # phiếu đỉnh đã hết hạn
    if len(thap) == 31:
        goc = thap.pop(0)[0]                # phiếu đáy thành gốc: chốt
    thap.append((s, 1))
    d = len(thap)
    for i, (x, c) in enumerate(thap):
        if d > i + c:
            thap[i] = (x, c + 1)
    return goc


if __name__ == "__main__":
    thap = []
    for s in (1, 2, 3, 4, 9, 10, 11, 18):
        bo_phieu(thap, s)
        print(f"  phiếu {s:>2}:", " ".join(
            f"({x},{c})" + f"≤{x + 2 ** c}" for x, c in thap))
    thap, goc = [], None
    for s in range(1, 34):
        goc = bo_phieu(thap, s, goc)
        if s in (31, 32, 33):
            print(f"sau {s} phiếu liên tiếp: gốc {goc}, đáy {thap[0]}, "
                  f"khóa {2 ** thap[0][1]} slot")
    print("chốt sau 32 slot:", 32 * 0.4, "s ở 400 ms,", 32 * 0.2,
          "s ở 200 ms")
