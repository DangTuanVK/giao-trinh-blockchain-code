#!/bin/bash
# Chạy lại toàn bộ ví dụ (tối đa 6 tiến trình song song), ghi kết quả vào ket-qua/.
cd "$(dirname "$0")" || exit 1
export PYTHONPATH="$PWD" PYTHONDONTWRITEBYTECODE=1
chay() {
    kq="$(dirname "$1")/ket-qua/$(basename "$1" .py).txt"
    python3 "$1" > "$kq" && echo "xong $1" || { echo "LỖI $1"; return 1; }
}
export -f chay
printf '%s\n' ch*/*.py phuluc/*.py | xargs -P 6 -I{} bash -c 'chay {}'
