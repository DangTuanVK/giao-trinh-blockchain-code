"""Tiền cọc và động cơ giám sát trong rollup lạc quan."""
import random


def coc_toi_thieu(V: float, q: float, w: int) -> float:
    """Cọc để công bố sai có lợi nhuận kỳ vọng âm; w người giám sát độc lập,
    mỗi người vắng mặt với xác suất q."""
    p = q**w
    return V * p / (1 - p)


def tro_choi(D, thuong, c, V, f, g, lan=200_000, hat=14):
    """Lợi nhuận trung bình của (bên công bố, người giám sát) khi bên công bố
    gian lận với xác suất f và người giám sát kiểm với xác suất g."""
    ng, a, b = random.Random(hat), 0.0, 0.0
    for _ in range(lan):
        gian, kiem = ng.random() < f, ng.random() < g
        if gian:
            a += -D if kiem else V
        if kiem:
            b += (thuong * D if gian else 0) - c
    return a / lan, b / lan


if __name__ == "__main__":
    print("cọc tối thiểu (USD) khi tài sản có thể mất là 100 triệu USD")
    print("  w    q = 0,1      q = 0,01")
    for w in (1, 2, 3, 5):
        print(f"{w:3} {coc_toi_thieu(1e8, .1, w):12,.0f}"
              f" {coc_toi_thieu(1e8, .01, w):12,.0f}")
    V, D, c, t = 1000, 100, 1, 0.5
    g, f = V / (V + D), c / (t * D)
    print(f"\ncân bằng với V={V}, D={D}, c={c}, thưởng {t:.0%} cọc: "
          f"kiểm g = {g:.3f}, gian lận f = {f:.3f}")
    for ff, gg in ((f, g), (0.1, g), (f, 0.99)):
        a, b = tro_choi(D, t, c, V, ff, gg)
        print(f"  f={ff:.3f} g={gg:.3f}: bên công bố {a:7.3f}, giám sát {b:7.3f}")
