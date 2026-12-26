#!/bin/bash
# Biên dịch và triển khai chaincode lohang theo vòng đời: đóng gói, cài đặt,
# phê chuẩn (từng tổ chức), cam kết (một giao dịch cho cả kênh).
set -eu
source "$(dirname "$0")/chung.sh"
mkdir -p "$D/lam"; cd "$D/lam"

# 1. Biên dịch: dùng thư viện có sẵn trong mã nguồn Fabric nếu máy ngoại tuyến
if [ "${NGOAI_TUYEN:-0}" = 1 ]; then
  echo "{\"Replace\":{\"$FABRIC_SRC/lohang/main.go\":\"$LAB/chaincode/main.go\"}}" > ov.json
  ( cd "$FABRIC_SRC" && go build -overlay "$D/lam/ov.json" -o "$D/lam/lohang" ./lohang )
else
  ( cp -r "$LAB/chaincode" nguon && cd nguon && go mod tidy && go build -o ../lohang . )
fi

# 2. Từng tổ chức đóng gói, cài đặt, chạy tiến trình chaincode và phê chuẩn
DN="-C $KENH -n $CC -v 1.0 --sequence 1 --collections-config $LAB/tap-du-lieu.json"
for i in 1 2 3; do
  mkdir -p g$i
  echo "{\"address\":\"127.0.0.1:$((19000 + i))\",\"dial_timeout\":\"10s\",\"tls_required\":false}" > g$i/connection.json
  echo "{\"type\":\"ccaas\",\"label\":\"${CC}_org$i\"}" > g$i/metadata.json
  ( cd g$i; tar czf code.tar.gz connection.json; tar czf ../goi$i.tar.gz metadata.json code.tar.gz )
  la $i
  ID=$(peer lifecycle chaincode calculatepackageid goi$i.tar.gz)
  peer lifecycle chaincode install goi$i.tar.gz
  CHAINCODE_ID=$ID CHAINCODE_SERVER_ADDRESS=127.0.0.1:$((19000 + i)) \
      nohup ./lohang > "$D/log/cc$i.log" 2>&1 & echo $! > "$D/cc$i.pid"
  peer lifecycle chaincode approveformyorg $ORD $DN --package-id "$ID"
done

# 3. Cam kết: cần chứng thực của đa số tổ chức (chính sách LifecycleEndorsement)
la 1; peer lifecycle chaincode commit $ORD $DN $(toi 1 2)
sleep 1; peer lifecycle chaincode querycommitted -C $KENH -n $CC
