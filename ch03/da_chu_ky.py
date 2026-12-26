"""Chính sách nhiều người ký: 2-trên-3 và trọng số có ngưỡng, trên cùng một thông điệp."""
from minichain.khoa import Khoa, kiem


def dat_nguong(m: bytes, nguoi_ky: dict, nguong: int, chu_ky: list):
    """nguoi_ky: khóa -> trọng số; chu_ky: danh sách (khóa, chữ ký)."""
    tong, da_dem = 0, set()
    for pk, ck in chu_ky:
        if pk in da_dem or pk not in nguoi_ky:
            continue                     # mỗi người chỉ tính một lần
        if kiem(pk, m, ck):
            da_dem.add(pk)
            tong += nguoi_ky[pk]
    return tong >= nguong


an, binh, chi = (Khoa.tu_ten(t) for t in ("An", "Bình", "Chi"))
m = "chuyển 30 từ quỹ chung sang Chi".encode()
ky = {k: (k.cong_khai, k.ky(m)) for k in (an, binh, chi)}

deu = {k.cong_khai: 1 for k in (an, binh, chi)}
print("2-trên-3:")
print("  An, Chi        ->", dat_nguong(m, deu, 2, [ky[an], ky[chi]]))
print("  An, An         ->", dat_nguong(m, deu, 2, [ky[an], ky[an]]))
print("  chỉ Bình       ->", dat_nguong(m, deu, 2, [ky[binh]]))

trong_so = {an.cong_khai: 3, binh.cong_khai: 2, chi.cong_khai: 1}
print("trọng số An 3, Bình 2, Chi 1:")
for nguong, ten in ((1, "thấp"), (3, "trung bình"), (5, "cao")):
    kq = {n: dat_nguong(m, trong_so, nguong, [ky[k] for k in ds]) for n, ds in
          {"An": [an], "Bình+Chi": [binh, chi], "An+Bình": [an, binh]}.items()}
    print(f"  ngưỡng {ten} = {nguong}:", kq)
