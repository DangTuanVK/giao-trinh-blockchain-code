// Dữ liệu của trang kiến trúc minichain; kiem.js đối chiếu với mã Python.
"use strict";
(() => {
// các phần của một nút: tên, tệp, phương thức chính, chương, vai trò
const PHAN = {
  nguoi: { ten: "Người dùng", tep: "khoa.py", ham: ["Khoa.ky"], ch: 3, x: 85, y: 90, w: 140,
    vai: "Giữ khóa bí mật và ký giao dịch. Khóa nằm ngoài nút: nút chỉ nhận giao dịch đã ký." },
  vung: { ten: "Vùng chờ", tep: "giao_dich.py", ham: ["VungCho.them", "VungCho.chon"], ch: 4, x: 340, y: 90,
    vai: "Giữ các giao dịch chưa vào khối. Mỗi người gửi có tối đa một giao dịch cho mỗi số thứ tự; muốn thay phải trả phí cao hơn." },
  tao: { ten: "Tạo khối", tep: "pow.py", ham: ["ChuoiPoW.tao", "dao"], ch: 8, x: 600, y: 90,
    vai: "Chạy thử các giao dịch để tính hai gốc, điền tiêu đề, sau đó thử nonce cho tới khi mã khối đạt mục tiêu." },
  mang: { ten: "Nút mạng", tep: "mang.py", ham: ["NutKhoi.nhan", "NutKhoi.thong_bao"], ch: 6, x: 860, y: 90,
    vai: "Trao đổi khối với láng giềng bằng ba thông điệp: báo có khối, xin khối, gửi khối. Khối chưa có khối cha được giữ lại trong lúc xin khối cha." },
  so: { ten: "Trạng thái", tep: "giao_dich.py", ham: ["TrangThai.loi", "TrangThai.ap_dung"], ch: 4, x: 340, y: 230,
    vai: "Số dư và số thứ tự của mọi tài khoản tại đỉnh của chuỗi. Mỗi giao dịch được kiểm số thứ tự, số dư và chữ ký trước khi áp dụng." },
  kiem: { ten: "Kiểm và nối khối", tep: "khoi.py", ham: ["Chuoi.nhan", "Chuoi._chuyen"], ch: 5, x: 600, y: 230,
    vai: "Cửa vào duy nhất của mọi khối, kể cả khối do nút tự tạo. Phần này kiểm khối, chọn nhánh và chuyển đỉnh." },
  dong: { ten: "Quy tắc đồng thuận", tep: "pow.py", ham: ["ChuoiPoW.loi_dong_thuan", "ChuoiPoW.tot_hon"], ch: 8, x: 860, y: 230,
    vai: "Hai phương thức thay được: khối có hợp lệ theo giao thức hay không, và nhánh nào tốt hơn. Bản bằng chứng cổ phần ở pos.py định nghĩa lại đúng hai phương thức này." },
  cay: { ten: "Cây khối", tep: "khoi.py", ham: ["Chuoi.cao", "Chuoi.nhan"], ch: 5, x: 340, y: 370,
    vai: "Mọi khối hợp lệ đã nhận, gồm cả nhánh phụ, và vị trí của đỉnh. Mỗi khối trỏ tới khối cha bằng mã băm." },
  hoan: { ten: "Dữ liệu hoàn tác", tep: "khoi.py", ham: ["Chuoi._noi", "Chuoi._go"], ch: 5, x: 600, y: 370,
    vai: "Bản ghi cũ của các tài khoản mà từng khối đã đổi. Nút dùng dữ liệu này để gỡ khối khi chuyển sang nhánh khác." },
  matma: { ten: "Công cụ mật mã", tep: "merkle.py", nhan: "bam, merkle, ed25519", ham: ["goc", "bang_chung"], ch: 2, x: 860, y: 370,
    vai: "Hàm băm (bam.py), cây Merkle (merkle.py) và chữ ký Ed25519 (ed25519.py). Các phần khác đều gọi tới nhóm này nên hình không vẽ mũi tên." },
  lang: { ten: "Nút khác", tep: "mang.py", ham: ["Mang.gui"], ch: 6, x: 1065, y: 90, w: 120,
    vai: "Mỗi nút chạy cùng phần mềm và giữ bản sao riêng của cây khối và trạng thái." },
};
const NOI = [["nguoi", "vung"], ["vung", "tao"], ["so", "tao"], ["tao", "kiem"], ["kiem", "dong"],
  ["kiem", "cay"], ["kiem", "so"], ["kiem", "hoan"], ["kiem", "mang"], ["mang", "lang"]];
// mô-đun lõi: số dòng, chương, mô-đun được nạp, vị trí trên hình, việc chính
const MO_DUN = {
  bam: [61, 2, [], 300, 430, "SHA-256 và Keccak-256."],
  ed25519: [86, 3, [], 640, 430, "Số học trên đường cong và chữ ký Ed25519 theo RFC 8032."],
  merkle: [44, 2, ["bam"], 130, 330, "Gốc Merkle và bằng chứng thành viên."],
  khoa: [26, 3, ["bam", "ed25519"], 640, 330, "Cặp khóa, địa chỉ 20 byte, ký và kiểm."],
  giao_dich: [110, 4, ["bam", "khoa"], 500, 230, "Giao dịch, trạng thái tài khoản và vùng chờ."],
  khoi: [168, 5, ["bam", "giao_dich", "merkle"], 260, 130, "Tiêu đề, khối, cây khối và tổ chức lại chuỗi."],
  pow: [113, 8, ["khoi"], 140, 35, "Bằng chứng công việc: đào, điều chỉnh độ khó, chọn chuỗi theo tổng công."],
  pos: [167, 9, ["bam", "khoa", "khoi"], 530, 35, "Bằng chứng cổ phần: chọn người đề xuất, bỏ phiếu, chung cuộc."],
  mang: [76, 6, [], 790, 130, "Mạng mô phỏng và nút trao đổi khối. Không nạp mô-đun nào: nút nhận một đối tượng chuỗi khi khởi tạo."],
};
const ra = { PHAN, NOI, MO_DUN };
if (typeof module !== "undefined") module.exports = ra; else window.KienTruc = ra;
})();
