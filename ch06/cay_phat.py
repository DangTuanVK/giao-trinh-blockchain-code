"""Cây phát tán theo tầng: vị trí con, số chặng, băng thông của người phát."""


def con(i: int, F: int, n: int) -> list:
    """Vị trí con của nút i trong dãy n nút đã xáo trộn, độ rộng F."""
    if i == 0:
        return list(range(1, min(F, n - 1) + 1))
    o = (i - 1) % F
    dau = (i - o) * F + o + 1
    return [x for x in range(dau, dau + F * F, F) if x < n]


if __name__ == "__main__":
    print("11 nút, F = 2:", {i: con(i, 2, 11) for i in range(5)})
    for F, n in ((2, 11), (200, 3700), (200, 40201)):
        tang, xet, thay = 0, [0], {0}
        while xet:
            xet = [c for i in xet for c in con(i, F, n)]
            assert not thay & set(xet)
            thay |= set(xet)
            tang += bool(xet)
        assert len(thay) == n
        print(f"F = {F}, {n} nút: mọi nút nhận đúng một lần, "
              f"{tang + 1} chặng kể từ người phát")
    S, tau, n = 10_485_760, 0.2, 3700
    print(f"gửi trực tiếp {n} nút: {S * n * 8 / tau / 1e12:.2f} Tbit/s; "
          f"qua cây, mã xóa gấp đôi: {2 * S * 8 / tau / 1e9:.2f} Gbit/s")
