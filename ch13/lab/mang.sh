#!/bin/bash
# Mạng thử: một nút sắp thứ tự, ba peer (Org1, Org2, Org3), không cần Docker.
# Dùng: ./mang.sh tao | chay | dung | xoa
set -eu
source "$(dirname "$0")/chung.sh"
case "${1:-}" in
tao)     # sinh chứng thư, cấu hình và khối nguyên thủy của kênh
  [ -e "$D" ] && { echo "$D đã tồn tại"; exit 1; }
  mkdir -p "$D/config" "$D/log" "$D/data"
  cp "$FABRIC_SRC/sampleconfig/orderer.yaml" "$D/config/"
  sed -e "s#name: ccaas_builder#name: lab_ccaas#" \
      -e "s#path: /opt/hyperledger/ccaas_builder#path: $LAB/builder#" \
      "$FABRIC_SRC/sampleconfig/core.yaml" > "$D/config/core.yaml"
  cp "$LAB/configtx.yaml" "$D/"
  cd "$D"
  cryptogen generate --config="$LAB/crypto-config.yaml" --output=crypto-config
  FABRIC_CFG_PATH=$D configtxgen -profile KenhLoHang -channelID $KENH \
      -outputBlock genesis.block
  ;;
chay)    # khởi động bốn tiến trình; lần đầu thì cho các nút tham gia kênh
  ( export FABRIC_CFG_PATH=$D/config FABRIC_LOGGING_SPEC=info
    export ORDERER_GENERAL_LISTENADDRESS=127.0.0.1 ORDERER_GENERAL_LISTENPORT=17050
    export ORDERER_GENERAL_LOCALMSPID=OrdererMSP ORDERER_GENERAL_LOCALMSPDIR=$OC/msp
    export ORDERER_GENERAL_TLS_ENABLED=true ORDERER_GENERAL_BOOTSTRAPMETHOD=none
    export ORDERER_GENERAL_TLS_PRIVATEKEY=$OC/tls/server.key
    export ORDERER_GENERAL_TLS_CERTIFICATE=$OC/tls/server.crt
    export ORDERER_GENERAL_TLS_ROOTCAS=$OC/tls/ca.crt
    export ORDERER_CHANNELPARTICIPATION_ENABLED=true
    export ORDERER_FILELEDGER_LOCATION=$D/data/orderer
    export ORDERER_CONSENSUS_WALDIR=$D/data/orderer/etcdraft/wal
    export ORDERER_CONSENSUS_SNAPDIR=$D/data/orderer/etcdraft/snap
    export ORDERER_OPERATIONS_LISTENADDRESS=127.0.0.1:18443
    export ORDERER_ADMIN_LISTENADDRESS=127.0.0.1:17443
    nohup orderer > "$D/log/orderer.log" 2>&1 & echo $! > "$D/orderer.pid" )
  for i in 1 2 3; do
    ( la $i; N=$(nut $i); c=$(cong $i); export FABRIC_LOGGING_SPEC=info
      export CORE_PEER_MSPCONFIGPATH=$N/msp CORE_PEER_ID=peer0.org$i.example.com
      export CORE_PEER_TLS_CERT_FILE=$N/tls/server.crt
      export CORE_PEER_TLS_KEY_FILE=$N/tls/server.key
      export CORE_PEER_LISTENADDRESS=127.0.0.1:$c
      export CORE_PEER_CHAINCODEADDRESS=127.0.0.1:$((c + 1))
      export CORE_PEER_CHAINCODELISTENADDRESS=127.0.0.1:$((c + 1))
      export CORE_PEER_GOSSIP_BOOTSTRAP=127.0.0.1:$c
      export CORE_PEER_GOSSIP_EXTERNALENDPOINT=127.0.0.1:$c
      export CORE_OPERATIONS_LISTENADDRESS=127.0.0.1:$((18443 + i)) CORE_VM_ENDPOINT=
      export CORE_PEER_FILESYSTEMPATH=$D/data/peer$i
      export CORE_LEDGER_SNAPSHOTS_ROOTDIR=$D/data/peer$i/snapshots
      nohup peer node start > "$D/log/peer$i.log" 2>&1 & echo $! > "$D/peer$i.pid" )
  done
  sleep 4
  if [ ! -e "$D/da-tham-gia" ]; then
    osnadmin channel join --channelID $KENH --config-block "$D/genesis.block" \
        -o 127.0.0.1:17443
    sleep 2
    for i in 1 2 3; do ( la $i; peer channel join -b "$D/genesis.block" ); done
    touch "$D/da-tham-gia"
  fi
  ;;
dung)    # chỉ dừng các tiến trình do kịch bản này khởi động (theo tệp .pid)
  for f in "$D"/*.pid; do
    [ -e "$f" ] || continue
    kill "$(cat "$f")" 2>/dev/null || true; rm -f "$f"
  done
  ;;
xoa)
  "$0" dung; sleep 1
  [ -e "$D/genesis.block" ] && rm -rf "$D"
  ;;
*) echo "Dùng: $0 tao | chay | dung | xoa"; exit 1 ;;
esac
