# Mã nguồn của sách "Giáo trình Công nghệ Blockchain"

Mã nguồn đi kèm sách **Giáo trình Công nghệ Blockchain -- Nguyên lý, nền tảng và ứng dụng** (TS. Đặng Minh Tuấn).
Trong sách, đường dẫn bắt đầu bằng `code/` tính từ thư mục gốc của kho này. Sách đang được biên soạn; kho được bổ sung
theo từng chương.

> **Cảnh báo.** Mã được viết để minh họa và giảng dạy, chưa được kiểm toán. Không dùng các hàm mật mã trong kho để bảo vệ
> dữ liệu hay tài sản thật.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `minichain/` | Chuỗi khối thu nhỏ dùng xuyên suốt sách: sổ cái, hàm băm, cây Merkle, chữ ký, ví, giao dịch, khối, cây Merkle Patricia, mạng mô phỏng, bằng chứng công việc, bằng chứng cổ phần, máy ảo EVM, ABI, lập lịch song song, mô hình tài chính, chuỗi cấp phép, kênh thanh toán, rollup, chứng minh không tiết lộ |
| `chNN/an_toan.py` | Tính các con số trong phần lập luận an toàn của chương 2, 3, 6, 8, 9, 12 và 14 |
| `hopdong/` | Hợp đồng Solidity của chương 11 và 12, mã đã dịch `bien-dich.json`, chương trình dịch `bien_dich.py` |
| `ch01/` | Chương 1: thứ tự lệnh, sửa nhật ký, hai lệnh xung đột trong mạng có trễ, tiền điện tử ngoại tuyến |
| `ch02/` | Chương 2: hàm băm, va chạm, kéo dài độ dài, cây Merkle, ví nhẹ, khối Bitcoin số 100 000 |
| `ch03/` | Chương 3: đường cong elliptic, thuật toán giải logarit rời rạc, ECDSA, Schnorr, Ed25519, BLS, đường cong yếu (Smart, MOV) và BLS12-381, địa chỉ, ví phân cấp, chữ ký ngưỡng |
| `ch04/` | Chương 4: UTXO và tài khoản, phát lại, giải mã giao dịch của năm nền tảng, phí, vùng chờ |
| `ch05/` | Chương 5: tiêu đề khối, tổ chức lại chuỗi, cây Merkle Patricia, bộ lọc Bloom, LSM, MVCC, bản chụp |
| `ch06/` | Chương 6: lan truyền, Kademlia, khối rút gọn, mã xóa, cây phát, che khuất, đồng bộ, mảnh Merkle |
| `ch07/` | Chương 7: tướng Byzantine, quorum, Raft, giao thức ba pha, FLP, Ben-Or, HotStuff, đổi thành viên cụm, thỏa thuận liên bang |
| `ch08/` | Chương 8: đào, điều chỉnh độ khó, tổng công, xác suất đuổi kịp, đào ích kỷ, nhóm đào, timewarp, giữ lại khối, phí, thuê sức băm |
| `ch09/` | Chương 9: chọn người đề xuất, LMD-GHOST, Casper FFG, Proof of History, Alpenglow, thưởng phạt, VRF, giữ khối, đổi tập trình xác thực |
| `ch10/` | Chương 10: ba kiểu máy ảo, khung thực thi, gas, ghi dữ liệu, chạy song song |
| `ch11/` | Chương 11: bố trí lưu trữ, tái nhập, tràn số, hợp đồng ủy nhiệm, bộ kiểm bất biến, quỹ cổ phần |
| `ch12/` | Chương 12: sàn tích không đổi, tổn thất tạm thời, thanh khoản tập trung, cho vay, nguồn giá, giao dịch kẹp, đồng ổn định |
| `ch13/` | Chương 13: chính sách chứng thực, ba pha và mã xác nhận, khóa nóng, dò giá trị từ mã băm, cắt khối, sắp xếp lại trong khối, độ sẵn sàng của chính sách; `ch13/lab/` chạy một mạng Fabric thật ba tổ chức |
| `ch14/` | Chương 14: kênh thanh toán, HTLC, định tuyến, rollup lạc quan, lối thoát, lấy mẫu dữ liệu, phí blob, cầu nối, tìm tuyến, chiếm chỗ trên kênh, tiền cọc của rollup, nén lô, phủ cột dữ liệu, đổi chéo nguyên tử, gói tin giữa hai chuỗi, giới hạn lượng rút |
| `ch15/` | Chương 15: gom địa chỉ, giao thức Schnorr, giao dịch che số tiền, R1CS và QAP, phiếu và nullifier, chu kỳ trong thuật toán Shor, chữ ký Lamport, kích thước chữ ký hậu lượng tử, tập ẩn danh hiệu dụng, địa chỉ ẩn, ElGamal xoắn, chứng minh tích trong, FRI, chữ ký lưới thu nhỏ |
| `ch16/` | Chương 16: chọn loại sổ cái, truy xuất nguồn gốc có neo, chứng nhận tiết lộ chọn lọc, token tài sản thực, CBDC hai tầng, ngưỡng khóa vận hành, chi phí neo, quy mô hòa vốn, kiểm tra ngẫu nhiên, trả lãi trái phiếu token, bù trừ đa phương, xác thực văn bằng khi khóa bị lộ |
| `phuluc/` | Phụ lục D: quan hệ giữa các mô-đun của minichain, mạng ba nút có đứt mạng và tổ chức lại, thêm một quy tắc đồng thuận, số liệu của ba trang thí nghiệm về tấn công 51%, máy ảo và tái nhập, hai cách bỏ phiếu kín |
| `truc-quan/` | [Bộ thí nghiệm trên trình duyệt](https://dangtuanvk.github.io/giao-trinh-blockchain-code/truc-quan/), hoặc mở `truc-quan/index.html` khi không có mạng. Mười sáu trang: mã băm với chín hàm chọn được (`bam.html`), cây Merkle (`merkle.html`), chữ ký số với sáu lược đồ (`chu-ky.html`), địa chỉ ví (`vi.html`), kiến trúc nút (`kien-truc.html`), tự dựng chuỗi với ba ví và trình duyệt khối (`chuoi.html`), mạng ba nút (`mang.html`), đồng thuận Byzantine (`dong-thuan.html`), tấn công 51% (`tan-cong-51.html`), bằng chứng cổ phần (`co-phan.html`), máy ảo từng lệnh (`may-ao.html`), tấn công tái nhập trên mã byte của `Quy.sol` (`tai-nhap.html`), sàn tự động (`san.html`), giao dịch Fabric (`fabric.html`), kênh thanh toán (`kenh.html`), bỏ phiếu kín (`phieu-kin.html`). Sửa `Quy.sol` xong cần chạy `hopdong/bien_dich.py` và `hopdong/xuat_js.py`. `node truc-quan/kiem.js` so mọi phép tính với kết quả Python và kiểm liên kết giữa các trang |
| `chNN/ket-qua/`, `phuluc/ket-qua/` | Kết quả chạy được in trong sách |

## Chạy

Cần Python 3 (khi biên soạn dùng 3.10), chỉ dùng thư viện chuẩn.

```bash
git clone https://github.com/DangTuanVK/giao-trinh-blockchain-code code
cd code
./chay.sh                              # chạy mọi ví dụ, ghi đè ket-qua/
PYTHONPATH=. python3 ch02/cay_nho.py   # chạy một ví dụ
```

Các ví dụ chạy hợp đồng dùng `hopdong/bien-dich.json` có sẵn. Chỉ khi sửa tệp `.sol` mới cần `solc` 0.9.0:
`cd hopdong && SOLC=/đường/dẫn/solc python3 bien_dich.py`. Một số hợp đồng có lỗi cố ý để học, không triển khai lên mạng
thật.

Mọi kết quả đều lặp lại được, trừ dòng đo thời gian của `ch02/kich_thuoc.py` và mã giao dịch của `ch13/lab/`.

Bài lab Fabric cần các tệp chạy của Hyperledger Fabric 3.1.5 (`peer`, `orderer`, `configtxgen`, `cryptogen`, `osnadmin`, `configtxlator`) và Go trong `PATH`, biến `FABRIC_SRC` trỏ tới mã nguồn Fabric; chạy bằng `cd ch13/lab && ./chay.sh`.

## Giấy phép

MIT, xem [LICENSE](LICENSE). Danh sách từ `ch03/tu_bip39.txt` lấy từ BIP-39 (kho `bitcoin/bips`).
