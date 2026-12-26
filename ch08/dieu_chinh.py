"""Hai cách điều chỉnh độ khó khi sức băm đổi đột ngột."""
import random


def bitcoin(suc_bam, chu_ky: int, N=2016, nhip=600.0, rng=None) -> list:
    """Độ khó đổi mỗi N khối, đo qua N - 1 khoảng, kẹp bốn lần."""
    D, t, ra = suc_bam(0) * nhip, 0.0, []
    for i in range(chu_ky):
        bat_dau = t
        for j in range(N):
            t += rng.expovariate(suc_bam(t) / D) if rng else D / suc_bam(t)
            dau = t if j == 0 else dau
        ra.append((i, D, (t - bat_dau) / N, t))
        thuc = min(max(t - dau, N * nhip / 4), N * nhip * 4)
        D *= N * nhip / thuc
    return ra


def ethereum(suc_bam, so: int, D: float, rng) -> list:
    """Quy tắc Homestead (EIP-2, bỏ bom độ khó): sửa sau mỗi khối."""
    t, ra = 0.0, []
    for _ in range(so):
        dt = rng.expovariate(suc_bam(t) / D)
        t += dt
        D = max(D + D // 2048 * max(1 - int(dt) // 10, -99), 131072)
        ra.append((t, D, dt))
    return ra


if __name__ == "__main__":
    NGAY = 86400
    print("Bitcoin, sức băm còn một nửa từ ngày 0 (không ngẫu nhiên):")
    for i, D, tb, t in bitcoin(lambda t: 1.0 if t <= 0 else 0.5, 4):
        print(f"  chu kỳ {i}: độ khó {D / 600:.4f}, nhịp {tb:6.1f} s, "
              f"kết thúc ngày {t / NGAY:.1f}")
    print("Bitcoin, sức băm tăng 8 lần:")
    for i, D, tb, t in bitcoin(lambda t: 1.0 if t <= 0 else 8.0, 4):
        print(f"  chu kỳ {i}: độ khó {D / 600:.4f}, nhịp {tb:6.1f} s, "
              f"kết thúc ngày {t / NGAY:.1f}")

    rng = random.Random(8)
    x = ethereum(lambda t: 1e9, 60000, 14e9, rng)
    on = sum(d for _, _, d in x[20000:]) / 40000
    print(f"Quy tắc mỗi khối, sức băm không đổi: nhịp {on:.2f} s")
    D0 = sum(D for _, D, _ in x[20000:]) / 40000
    for he_so in (0.5, 8.0):
        y = ethereum(lambda t: 1e9 * he_so, 60000, D0, rng)
        dich = D0 * he_so
        i = next(i for i, (_, D, _) in enumerate(y)
                 if abs(D / dich - 1) < 0.05)
        print(f"  sức băm x{he_so}: vào trong 5% của mức mới sau {i} khối, "
              f"{y[i][0] / 3600:.1f} giờ")
