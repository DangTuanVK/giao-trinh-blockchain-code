"""Độ sẵn sàng của mạng cấp phép theo chính sách và số nút sắp thứ tự."""
from math import comb


def it_nhat(k: int, n: int, p: float) -> float:
    """Xác suất ít nhất k trong n bên hoạt động, độc lập, mỗi bên p."""
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


if __name__ == "__main__":
    cum = {"Raft 1": (1, 1), "Raft 3": (2, 3), "BFT 4": (3, 4)}
    for p in (0.99, 0.999):
        print(f"mỗi tổ chức và mỗi nút sẵn sàng {p:.1%}; giờ dừng mỗi năm")
        print("chính sách  ", *(f"{t:>8}" for t in cum))
        for k, n in ((1, 3), (2, 3), (3, 3), (3, 5)):
            gio = [(1 - it_nhat(k, n, p) * it_nhat(q, m, p)) * 8760
                   for q, m in cum.values()]
            print(f"{k} trên {n}    ", *(f"{g:8.1f}" for g in gio))
