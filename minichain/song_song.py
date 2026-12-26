"""Thực thi song song: xếp lịch theo khóa, lạc quan, MVCC (Chương 10).

Giao dịch là (đọc, ghi, thời gian): hai tập khóa và số đơn vị thời gian.
"""
import heapq


def xung_dot(a, b) -> bool:
    """Hai giao dịch không giao hoán: một bên ghi khóa bên kia dùng."""
    return bool(a[1] & (b[0] | b[1]) or b[1] & a[0])


def lap_lich_khoa(gd: list, w: int) -> tuple:
    """Xếp lịch tham lam theo thứ tự, tập khóa khai báo trước.

    Trả về (thời gian hoàn thành, thời điểm bắt đầu từng giao dịch)."""
    luong = [0] * w                     # thời điểm mỗi luồng rảnh
    doc_xong, ghi_xong = {}, {}         # khóa -> lúc nhả khóa đọc, ghi
    bat_dau = []
    for doc, ghi, t in gd:
        som = max([0] + [ghi_xong.get(k, 0) for k in doc | ghi]
                  + [doc_xong.get(k, 0) for k in ghi])
        i = min(range(w), key=lambda j: (max(luong[j], som), -luong[j]))
        s = max(luong[i], som)
        luong[i] = s + t
        for k in doc:
            doc_xong[k] = max(doc_xong.get(k, 0), s + t)
        for k in ghi:
            ghi_xong[k] = s + t
        bat_dau.append(s)
    return max(luong), bat_dau


def lac_quan(gd: list, w: int) -> tuple:
    """Chạy trước, kiểm sau: giao dịch đã đọc giá trị cũ thì chạy lại.

    Trả về (thời gian hoàn thành, số lần chạy, thứ tự hoàn thành)."""
    truoc = [[j for j in range(i) if gd[j][1] & gd[i][0]]
             for i in range(len(gd))]           # các bên ghi đứng trước
    cho, dang, xong, doi = list(range(len(gd))), [], {}, {}
    gio, ranh, lan = 0, w, 0
    while cho or dang:
        while cho and ranh:                     # luồng rảnh nhận việc
            i = heapq.heappop(cho)
            heapq.heappush(dang, (gio + gd[i][2], i, gio))
            ranh, lan = ranh - 1, lan + 1
        gio, i, bat_dau = heapq.heappop(dang)
        ranh += 1
        thieu = [j for j in truoc[i] if j not in xong]
        if thieu:                               # bên ghi chưa xong
            doi.setdefault(thieu[-1], []).append(i)
        elif any(xong[j] > bat_dau for j in truoc[i]):
            heapq.heappush(cho, i)              # đã đọc giá trị cũ
        else:
            xong[i] = gio
            for j in doi.pop(i, []):
                heapq.heappush(cho, j)
    return gio, lan, sorted(xong, key=lambda i: (xong[i], i))


def mvcc(gd: list, w: int) -> tuple:
    """Mô phỏng tất cả trên cùng ảnh chụp, sau đó kiểm tuần tự.

    Trả về (thời gian mô phỏng, danh sách hợp lệ)."""
    luong = [0] * w
    for _, _, t in gd:
        luong[luong.index(min(luong))] += t
    da_ghi, hop_le = set(), []
    for doc, ghi, _ in gd:
        ok = not doc & da_ghi           # phiên bản đã đọc còn đúng?
        hop_le.append(ok)
        if ok:
            da_ghi |= ghi
    return max(luong), hop_le
