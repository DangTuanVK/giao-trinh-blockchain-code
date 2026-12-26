# Biến và hàm dùng chung; mang.sh và các kịch bản khác nạp bằng lệnh source.
# Cần: peer, orderer, osnadmin, cryptogen, configtxgen, configtxlator trong PATH
# và FABRIC_SRC trỏ tới mã nguồn Fabric (lấy sampleconfig).
: "${FABRIC_SRC:?đặt FABRIC_SRC tới thư mục mã nguồn Fabric}"
LAB=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
D=${LAB_DIR:-$LAB/du-lieu}; KENH=kenhlohang; CC=lohang
OC=$D/crypto-config/ordererOrganizations/example.com/orderers/orderer.example.com
ORD="-o 127.0.0.1:17050 --tls --cafile $OC/tls/ca.crt"
export FABRIC_LOGGING_SPEC=${FABRIC_LOGGING_SPEC:-error}

cong() { echo $((17041 + 10 * $1)); }          # cổng của peer tổ chức $1
thumuc() { echo "$D/crypto-config/peerOrganizations/org$1.example.com"; }
nut() { echo "$(thumuc "$1")/peers/peer0.org$1.example.com"; }

la() {   # la <số tổ chức> [Admin|User1]: đóng vai một người dùng của tổ chức
  export FABRIC_CFG_PATH=$D/config CORE_PEER_TLS_ENABLED=true
  export CORE_PEER_LOCALMSPID=Org$1MSP CORE_PEER_ADDRESS=127.0.0.1:$(cong "$1")
  export CORE_PEER_TLS_ROOTCERT_FILE=$(nut "$1")/tls/ca.crt
  export CORE_PEER_MSPCONFIGPATH=$(thumuc "$1")/users/${2:-Admin}@org$1.example.com/msp
}

toi() {  # toi <số tổ chức>...: các peer được xin chứng thực
  for i in "$@"; do
    echo "--peerAddresses 127.0.0.1:$(cong "$i") --tlsRootCertFiles $(nut "$i")/tls/ca.crt"
  done
}
