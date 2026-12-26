"""Sáu lệnh chuyển tiền trên hai luồng: khóa, lạc quan, MVCC."""
from minichain.song_song import lac_quan, lap_lich_khoa, mvcc, xung_dot

LENH = ["An Bình", "Chi Dũng", "Bình Chi", "Em Phúc", "An Giang",
        "Dũng Em"]
gd = [(set(x.split()), set(x.split()), 1) for x in LENH]

print("cặp xung đột:", " ".join(
    f"T{i+1}-T{j+1}" for i in range(6) for j in range(i + 1, 6)
    if xung_dot(gd[i], gd[j])))
xong, bat_dau = lap_lich_khoa(gd, 2)
print("khóa    : bắt đầu", bat_dau, "| hết", xong, "đơn vị")
xong, lan, thu_tu = lac_quan(gd, 2)
print("lạc quan: hết", xong, "đơn vị,", lan, "lần chạy, thứ tự",
      [f"T{i+1}" for i in thu_tu])
xong, hop_le = mvcc(gd, 2)
print("MVCC    : mô phỏng", xong, "đơn vị, hợp lệ",
      [f"T{i+1}" for i, ok in enumerate(hop_le) if ok])
