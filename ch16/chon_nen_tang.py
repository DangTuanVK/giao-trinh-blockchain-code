"""Quy trình chọn loại sổ cái, theo các câu hỏi của Wüst và Gervais (2018)."""
from collections import namedtuple

BaiToan = namedtuple("BaiToan", "ten luu nhieu_ben ben_tin biet_ten tin_nhau cong_khai")


def chon(b: BaiToan) -> str:
    if not b.luu:
        return "không cần cơ sở dữ liệu"
    if not b.nhieu_ben:
        return "cơ sở dữ liệu thường"
    if b.ben_tin:
        return "cơ sở dữ liệu do bên được tin vận hành"
    if not b.biet_ten:
        return "chuỗi khối không cấp phép"
    if b.tin_nhau:
        return "cơ sở dữ liệu dùng chung"
    if b.cong_khai:
        return "chuỗi cấp phép, công khai để kiểm chứng"
    return "chuỗi cấp phép, riêng"


BAI = [
    #        tên                                  lưu  nhiều tin  tên  nhau công khai
    BaiToan("Sổ kho nội bộ của một công ty", 1, 0, 0, 1, 1, 0),
    BaiToan("Đăng ký môn học trong một trường", 1, 1, 1, 1, 1, 0),
    BaiToan("Truy xuất nguồn gốc giữa bốn công ty", 1, 1, 0, 1, 0, 0),
    BaiToan("Văn bằng, ai cũng kiểm được", 1, 1, 0, 1, 0, 1),
    BaiToan("Thanh toán giữa người lạ, không tổ chức", 1, 1, 0, 0, 0, 1),
    BaiToan("CBDC bán lẻ", 1, 1, 1, 1, 0, 0),
]

if __name__ == "__main__":
    for b in BAI:
        print("%-42s -> %s" % (b.ten, chon(b)))
