"""Sắp lại giao dịch trong khối để giảm xung đột đọc ghi (Fabric++)."""
import random


def hop_le(ds: list) -> int:
    """Số giao dịch qua phép kiểm phiên bản; ds gồm các cặp (đọc, ghi)."""
    da_ghi, dem = set(), 0
    for doc, ghi in ds:
        if not doc & da_ghi:
            da_ghi |= ghi
            dem += 1
    return dem


def sap_lai(ds: list) -> tuple:
    """Trả về (thứ tự, các giao dịch bị loại); chỉ số theo ds."""
    con, thu_tu, loai = set(range(len(ds))), [], []
    # i phải đứng trước j khi j ghi một khóa mà i đọc
    ghi = {}
    for j, (_, g) in enumerate(ds):
        for k in g:
            ghi.setdefault(k, set()).add(j)
    sau = {i: set().union(*(ghi.get(k, set()) for k in ds[i][0])) - {i}
           for i in con}
    truoc = {j: {i for i in con if j in sau[i]} for j in con}
    while con:
        tu_do = [j for j in sorted(con) if not truoc[j] & con]
        if tu_do:                           # không ai phải đứng trước j
            thu_tu.append(tu_do[0])
            con.remove(tu_do[0])
        else:                               # chu trình: bỏ nút nhiều cạnh nhất
            x = max(sorted(con), key=lambda v: len(truoc[v] & con)
                    + len(sau[v] & con))
            loai.append(x)
            con.remove(x)
    return thu_tu, loai


if __name__ == "__main__":
    vd = [({"a"}, {"b"}), ({"b"}, {"c"}), ({"c"}, {"d"}), ({"d"}, {"d"}),
          ({"e", "a"}, {"e"}), ({"e"}, {"a"})]
    tt, bo = sap_lai(vd)
    print("thứ tự gốc  T0..T5: hợp lệ", hop_le(vd))
    print("thứ tự mới ", *(f"T{i}" for i in tt), "| loại", *(f"T{i}" for i in bo),
          "| hợp lệ", hop_le([vd[i] for i in tt]))
    ng = random.Random(13)
    print("\nkhối 100 giao dịch, 1000 khóa, trung bình 50 khối")
    print("đọc  ghi  gốc     sắp lại")
    for d, g in ((1, 1), (2, 1), (4, 1), (4, 2), (8, 2)):
        a = b = 0
        for _ in range(50):
            ds = [(set(ng.sample(range(1000), d)), set(ng.sample(range(1000), g)))
                  for _ in range(100)]
            a += hop_le(ds)
            tt, _ = sap_lai(ds)
            moi = hop_le([ds[i] for i in tt])
            assert moi == len(tt)           # mọi giao dịch giữ lại đều hợp lệ
            b += moi
        print(f"{d:3} {g:4} {a / 50:5.1f}% {b / 50:8.1f}%")
    print("mỗi giao dịch đọc và ghi cùng một khóa trong 100 khóa:")
    ds = [({k}, {k}) for k in (ng.randrange(100) for _ in range(100))]
    print("  gốc %d, sắp lại %d" % (hop_le(ds), len(sap_lai(ds)[0])))
