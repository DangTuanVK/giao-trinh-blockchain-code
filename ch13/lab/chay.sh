#!/bin/bash
# Chạy trọn lab: dựng mạng, triển khai chaincode, thí nghiệm, dọn dẹp.
set -eu
cd "$(dirname "$0")"
trap './mang.sh xoa' EXIT
./mang.sh tao; ./mang.sh chay; ./trien_khai.sh; ./thi_nghiem.sh; ./cau_hinh.sh
