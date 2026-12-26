"""Phí: phí cơ sở EIP-1559, phí theo kích thước ảo, cha trả cho con."""


def phi_co_so(b: int, dung: int, gioi_han: int) -> int:
    """Phí cơ sở của khối kế tiếp theo EIP-1559, tính trên số nguyên."""
    muc_tieu = gioi_han // 2
    if dung == muc_tieu:
        return b
    lech = b * abs(dung - muc_tieu) // muc_tieu // 8
    return b + max(lech, 1) if dung > muc_tieu else b - lech


def chia_phi(gas, b, toi_da, uu_tien):
    """Phí bị đốt và phần trả người tạo khối, tính bằng wei."""
    if toi_da < b:
        raise ValueError("phí tối đa thấp hơn phí cơ sở")
    thuong = min(uu_tien, toi_da - b)
    return gas * b, gas * thuong


if __name__ == "__main__":
    GH, GWEI = 60_000_000, 10**9
    b, day = GWEI, []
    for i in range(12):
        b = phi_co_so(b, GH, GH)
        day.append(round(b / GWEI, 3))
    print("12 khối đầy :", day)
    b, rong = GWEI, []
    for i in range(12):
        b = phi_co_so(b, 0, GH)
        rong.append(round(b / GWEI, 3))
    print("12 khối rỗng:", rong)
    b, k = GWEI, 0
    while b < 10 * GWEI:
        b, k = phi_co_so(b, GH, GH), k + 1
    print("số khối đầy để phí cơ sở tăng 10 lần:", k, "=", 12 * k, "giây")

    dot, thuong = chia_phi(21000, 2 * GWEI, 5 * GWEI, GWEI)
    print("chuyển 21000 gas: đốt", dot / GWEI, "gwei, thưởng", thuong / GWEI,
          "gwei, tổng", (dot + thuong) / 10**18, "ETH")

    # Cha trả cho con: mức phí của gói
    cha, con = (200, 200), (150, 5050)                   # (vbyte, satoshi)
    print("riêng cha", cha[1] / cha[0], "| riêng con", round(con[1] / con[0], 2),
          "| cả gói", (cha[1] + con[1]) / (cha[0] + con[0]), "sat/vB")
