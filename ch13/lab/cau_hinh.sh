#!/bin/bash
# Đọc ảo, chính sách theo khóa, và đổi cấu hình khi kênh đang chạy.
# Kết quả ghi vào ../ket-qua/lab_{doc_ao,theo_khoa,cau_hinh}.txt.
set -u
source "$(dirname "$0")/chung.sh"; source "$LAB/goi.sh"
R=$LAB/../ket-qua; TAM=$D/lam; mkdir -p "$TAM"

{ goi 2 "1 2" '{"Args":["TaoLo","LO07","chè"]}' > "$TAM/a" & sleep 0.4
  goi 1 "1 2" '{"Args":["DemLo","sang"]}' > "$TAM/b"; wait
  cat "$TAM/a" "$TAM/b"
  goi 1 "1 2" '{"Args":["DemLo","sang"]}'; } > "$R/lab_doc_ao.txt"

{ goi 1 "1 2" '{"Args":["TaoLo","LO08","ngô"]}'
  goi 1 "1 2" '{"Args":["KhoaLo","LO08"]}'
  goi 1 "2 3" '{"Args":["ChuyenLo","LO08","Org3MSP"]}'
  goi 1 "1 3" '{"Args":["ChuyenLo","LO08","Org3MSP"]}'; } > "$R/lab_theo_khoa.txt"

quan_tri() {  # quan_tri <số tổ chức | ord>: đóng vai quản trị viên
  if [ "$1" = ord ]; then la 1
    export CORE_PEER_LOCALMSPID=OrdererMSP
    export CORE_PEER_MSPCONFIGPATH=$D/crypto-config/ordererOrganizations/example.com/users/Admin@example.com/msp
  else la "$1"; fi
}
cap_nhat() {  # cap_nhat "<bên ký>" <việc> [đối số]: lập, ký và gửi cập nhật
  ky=$1; shift; la 1; cd "$TAM"
  peer channel fetch config ch.pb $ORD -c $KENH 2>/dev/null
  configtxlator proto_decode --type common.Block --input ch.pb --output ch.json
  python3 "$LAB/sua_cau_hinh.py" ch.json moi.json "$@"
  configtxlator proto_encode --type common.Config --input ch.json.cu --output cu.pb
  configtxlator proto_encode --type common.Config --input moi.json --output moi.pb
  configtxlator compute_update --channel_id $KENH --original cu.pb \
      --updated moi.pb --output up.pb
  configtxlator proto_decode --type common.ConfigUpdate --input up.pb --output up.json
  python3 - > goi.json <<P
import json
print(json.dumps({"payload": {"header": {"channel_header": {"channel_id": "$KENH",
    "type": 2}}, "data": {"config_update": json.load(open("up.json"))}}}))
P
  configtxlator proto_encode --type common.Envelope --input goi.json --output goi.pb
  echo "\$ $* | ký: $ky"
  for o in $ky; do quan_tri "$o"; peer channel signconfigtx -f goi.pb; cuoi=$o; done
  # Bên ký cuối cùng gửi giao dịch lên nút sắp thứ tự
  quan_tri "$cuoi"
  if peer channel update -f goi.pb $ORD -c $KENH > gui.log 2>&1; then
    echo "   đã nhận"
  else grep -oE 'implicit policy evaluation failed.*' gui.log | head -1 \
      | sed -E -e 's/ to be satisfied.*//' -e 's/^/   từ chối: /'; fi
  cd "$LAB"; sleep 3
}
do_tre() {   # thời gian từ lúc gọi tới khi peer báo đã ghi, từng lệnh một
  la 1 User1
  for k in 1 2 3 4 5 6; do
    t0=$(date +%s%N)
    peer chaincode invoke $ORD -C $KENH -n $CC $(toi 1 2) --waitForEvent \
        -c "{\"Args\":[\"TaoLo\",\"$1$k\",\"x\"]}" > /dev/null 2>&1
    echo $((($(date +%s%N) - t0) / 1000000))
  done | sort -n | awk '{a[NR]=$1} END{printf "   6 lệnh tuần tự: %.2f tới %.2f s\n", a[1]/1000, a[NR]/1000}'
  t0=$(date +%s%N)
  for k in 0 1 2 3 4 5 6 7 8 9; do
    peer chaincode invoke $ORD -C $KENH -n $CC $(toi 1 2) --waitForEvent \
        -c "{\"Args\":[\"TaoLo\",\"$1d$k\",\"x\"]}" > /dev/null 2>&1 &
  done; wait
  awk -v a=$t0 -v b=$(date +%s%N) \
      'BEGIN{printf "   10 lệnh cùng lúc: xong sau %.2f s\n", (b - a) / 1e9}'
}
{ echo "thời hạn cắt khối 2 s"; do_tre A
  cap_nhat "1 2" han 500ms
  cap_nhat "ord" han 500ms
  echo "sau khi cập nhật"; do_tre B
  cap_nhat "1" tatca
  cap_nhat "1 2" tatca
  goi 1 "1 2" '{"Args":["TaoLo","LO09","đậu"]}'
  goi 1 "1 2 3" '{"Args":["TaoLo","LO09","đậu"]}'; } > "$R/lab_cau_hinh.txt"
