"""Người giữ các slot cuối epoch chọn hạt giống RANDAO: tính đúng và ví dụ."""
from math import comb

N = 32                                      # số slot mỗi epoch
TOI_DA = 6                                  # xét tối đa 2^6 lựa chọn


def phan_phoi(a: float, n: int = N) -> dict:
    """p[tong, duoi]: xác suất có tong slot, trong đó duoi slot cuối liền."""
    p = {(n, n): a ** n}
    for t in range(n):                      # t slot cuối, slot trước đó mất
        for s in range(n - t):
            p[s + t, t] = (comb(n - t - 1, s) * a ** (s + t)
                           * (1 - a) ** (n - s - t))
    return p


def mot_epoch(a: float, k: int, n: int = N):
    """Chọn tốt nhất trong 2^k hạt giống; trả về (kỳ vọng, phân phối k mới)."""
    p = phan_phoi(a, n)
    le = [sum(v for (s, _), v in p.items() if s == j) for j in range(n + 1)]
    gia = [bin(x).count("1") for x in range(2 ** k)]    # số slot phải bỏ

    def duoi_muc(d, bang):                  # Pr[điểm < d] hoặc Pr[điểm <= d]
        return lambda g: sum(le[:max(0, min(n, d + g - (not bang)) + 1)])

    ky_vong, moi = 0.0, [0.0] * (n + 1)
    for i, g in enumerate(gia):
        for d in range(-g, n - g + 1):      # lựa chọn i thắng với điểm d
            thang = 1.0
            nho, bang = duoi_muc(d, False), duoi_muc(d, True)
            for j, h in enumerate(gia):
                if j != i:                  # hòa thì lấy lựa chọn đứng trước
                    thang *= nho(h) if j < i else bang(h)
            ky_vong += d * le[d + g] * thang
            for t in range(d + g + 1):
                moi[t] += p.get((d + g, t), 0) * thang
    return ky_vong, moi


def dai_han(a: float) -> float:
    """Phần slot trung bình khi mỗi epoch chọn theo điểm cao nhất."""
    kq = []
    for k in range(TOI_DA + 1):
        kv, m = mot_epoch(a, k)
        kq.append((kv, m[:TOI_DA] + [sum(m[TOI_DA:])]))
    q = [1.0] + [0.0] * TOI_DA
    for _ in range(60):                     # lặp tới phân phối dừng của k
        q = [sum(q[k] * kq[k][1][t] for k in range(TOI_DA + 1))
             for t in range(TOI_DA + 1)]
    return sum(q[k] * kq[k][0] for k in range(TOI_DA + 1)) / N


if __name__ == "__main__":
    print("epoch 2 slot, cổ phần 30%, giữ một slot cuối:")
    b = [0.49, 0.42, 0.09]
    print("  giữ khối:", 2 * 0.3, " được chọn:", round(mot_epoch(.3, 1, 2)[0], 4))
    print("epoch 32 slot: số slot trung bình sau khi trừ số slot bỏ")
    for a in (0.1, 0.3):
        print(f"  cổ phần {a:.0%}:", "  ".join(
            f"k = {k}: {mot_epoch(a, k)[0]:.3f}" for k in range(5)))
    print("phần slot dài hạn:")
    for a in (0.1, 0.2, 0.3, 0.4):
        x = dai_han(a)
        print(f"  cổ phần {a:.0%}: {x:.4f}, tăng {100 * (x / a - 1):.1f}%")
