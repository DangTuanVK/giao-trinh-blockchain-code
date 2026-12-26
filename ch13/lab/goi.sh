# Hàm gọi và hỏi chaincode, dùng chung cho các kịch bản thí nghiệm.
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
