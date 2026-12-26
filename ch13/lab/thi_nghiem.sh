#!/bin/bash
# Các thí nghiệm của lab; kết quả ghi vào ../ket-qua/lab_*.txt.
set -u
source "$(dirname "$0")/chung.sh"
R=$LAB/../ket-qua; TAM=$D/lam; mkdir -p "$TAM"

rut() {  # rút gọn đầu ra của lệnh peer: mã xác nhận, kết quả hoặc lỗi
  sed -nE -e 's/.*txid \[([0-9a-f]{8})[0-9a-f]*\] committed with status \(([A-Z_]+)\).*/   giao dịch \1: \2/p' \
    -e 's/.*result: status:200 payload:"(.*)" *$/   kết quả: \1/p' \
    -e 's/.*(Error: .*)/   \1/p' | sed -E -e 's/ - proposal response:.*//' \
    -e 's/ \(base64\):.*//' \
    -e 's/(message:"[^"]*").*/\1/' | uniq | grep -v 'Error: transaction invalidated' \
    | while IFS= read -r x; do printf '%b\n' "$x"; done
}
goi() {  # goi <tổ chức> "<peer chứng thực>" '<đối số JSON>' [transient]
  la "$1" User1; echo "\$ Org$1 gửi $3 | chứng thực: Org${2// /, Org}"
  FABRIC_LOGGING_SPEC=info peer chaincode invoke $ORD -C $KENH -n $CC $(toi $2) -c "$3" \
      ${4:+--transient "$4"} --waitForEvent 2>&1 | rut
}
hoi() {  # hoi <tổ chức> '<đối số JSON>' [transient]: truy vấn, không ghi khối
  la "$1" User1; echo "\$ Org$1 hỏi $2"
  peer chaincode query -C $KENH -n $CC -c "$2" ${3:+--transient "$3"} 2>&1 \
      | sed -E -e 's/.*(message:"[^"]*").*/Lỗi: \1/' \
      -e 's/transaction ID: [0-9a-f]*: //' -e 's/^$/(rỗng)/' \
      -e 's/^/   /'
}

{ goi 1 "1 2" '{"Args":["TaoLo","LO01","cà phê"]}'
  goi 3 "1 3" '{"Args":["ChuyenLo","LO01","Org3MSP"]}'
  goi 1 "1 2" '{"Args":["ChuyenLo","LO01","Org2MSP"]}'
  goi 2 "2 3" '{"Args":["ChuyenLo","LO01","Org3MSP"]}'
  hoi 3 '{"Args":["XemLo","LO01"]}'
  hoi 1 '{"Args":["LichSu","LO01"]}'; } > "$R/lab_vong_doi.txt"

{ goi 1 "1" '{"Args":["TaoLo","LO02","hồ tiêu"]}'
  hoi 1 '{"Args":["XemLo","LO02"]}'
  goi 1 "1 2" '{"Args":["GhiGio","LO01"]}'; } > "$R/lab_chinh_sach.txt"

{ goi 1 "1 2" '{"Args":["TaoLo","LO03","gạo"]}'
  goi 1 "1 2" '{"Args":["ChuyenLo","LO03","Org2MSP"]}' > "$TAM/a" &
  goi 1 "1 2" '{"Args":["ChuyenLo","LO03","Org3MSP"]}' > "$TAM/b" &
  wait; cat "$TAM/a" "$TAM/b"
  hoi 1 '{"Args":["XemLo","LO03"]}'; } > "$R/lab_xung_dot.txt"

GIA='{"gia":100}'; B=$(printf %s "$GIA" | base64 -w0); T="{\"gia\":\"$B\"}"
{ goi 1 "1 2" '{"Args":["DatGia","LO01"]}' "$T"
  for i in 1 2 3; do hoi $i '{"Args":["XemGia","LO01"]}'; done
  hoi 3 '{"Args":["KiemGia","LO01"]}' "$T"
  S="{\"gia\":\"$(printf %s '{"gia":99}' | base64 -w0)\"}"
  hoi 3 '{"Args":["KiemGia","LO01"]}' "$S"
  echo "\$ mã băm tính ngoài chuỗi: $(printf %s "$GIA" | sha256sum | cut -c1-16)..."
} > "$R/lab_rieng_tu.txt"

# Tải mọi khối từ peer Org3 (bản của peer có cờ xác nhận, bản của nút sắp
# thứ tự thì không) và giải mã thành JSON
la 3
N=$(peer channel getinfo -c $KENH | grep -o '"height":[0-9]*' | cut -d: -f2)
for ((k = 0; k < N; k++)); do
  peer channel fetch $k "$TAM/k$k.block" -c $KENH 2>/dev/null
  configtxlator proto_decode --type common.Block --input "$TAM/k$k.block" \
      --output "$TAM/k$k.json"
done
python3 "$LAB/doc_khoi.py" "$TAM" "$N" > "$R/lab_khoi.txt"
{ echo "\$ tìm chuỗi \"gia\":100 trong $N khối thô của kênh"
  echo "   số khối chứa giá: $(cat "$TAM"/k*.block | grep -a -c '"gia":100')"
} >> "$R/lab_rieng_tu.txt"
