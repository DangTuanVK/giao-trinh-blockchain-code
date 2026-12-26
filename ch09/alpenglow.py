"""Hai đường chốt của Alpenglow: ngưỡng và thời gian trên năm nút A-E."""
CO_PHAN = {"A": 30, "B": 25, "C": 20, "D": 15, "E": 10}


def ket_cuc(phieu: dict) -> str:
    """phieu: nút -> khối được notarize, "skip" hoặc None (ngừng chạy)."""
    w = {}
    for v, x in phieu.items():
        w[x] = w.get(x, 0) + CO_PHAN[v]
    khoi = {b: c for b, c in w.items() if b not in ("skip", None)}
    b, c = max(khoi.items(), key=lambda x: x[1], default=(None, 0))
    if c >= 80:
        return f"{b} chốt nhanh, {c}%"
    if c >= 60:                             # những nút này bỏ phiếu vòng hai
        return f"{b} chốt chậm, hai vòng {c}%"
    if w.get("skip", 0) >= 60:
        return f"bỏ slot, {w['skip']}%"
    ra = [f"SafeToNotar({b})" for b, c in khoi.items()
          if c >= 40 or c >= 20 and c + w.get("skip", 0) >= 60]
    if w.get("skip", 0) + sum(khoi.values()) - c >= 40:
        ra.append("SafeToSkip")
    return "chưa có kết cục, phiếu dự phòng: " + (", ".join(ra) or "chờ")


def thoi_gian(tre: dict, nguong: int) -> float:
    """Độ trễ nhỏ nhất d để các nút cách nhau không quá d đủ cổ phần."""
    from itertools import combinations
    ds = [S for k in range(1, 6) for S in combinations(CO_PHAN, k)
          if sum(CO_PHAN[v] for v in S) >= nguong]
    return min(max((tre[a, b] for a, b in combinations(S, 2)), default=0)
               for S in ds)


for ten, p in {
        "E ngừng": dict(A="b", B="b", C="b", D="b", E=None),
        "D bỏ slot, E ngừng": dict(A="b", B="b", C="b", D="skip", E=None),
        "lãnh đạo ngừng": dict.fromkeys("ABCDE", "skip"),
        "hai khối": dict(A="b", B="b", C="b'", D="skip", E="skip")}.items():
    print(f"{ten:<20}: {ket_cuc(p)}")

VUNG = {"A": "Âu", "B": "Âu", "C": "Mỹ", "D": "Mỹ", "E": "Á"}
KM = {frozenset(("Âu",)): 10, frozenset(("Mỹ",)): 30,
      frozenset(("Âu", "Mỹ")): 45, frozenset(("Âu", "Á")): 90,
      frozenset(("Mỹ", "Á")): 80}
for ten, vung in (("phân tán", VUNG),
                  ("C về châu Âu", {**VUNG, "C": "Âu"})):
    tre = {(a, b): KM[frozenset((vung[a], vung[b]))]
           for a in vung for b in vung if a < b}
    n, c = thoi_gian(tre, 80), thoi_gian(tre, 60)
    print(f"{ten}: một vòng 80% {n} ms, hai vòng 60% 2 x {c} ms, "
          f"chốt sau {min(n, 2 * c)} ms")
