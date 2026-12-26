"""Phí dữ liệu trên Ethereum: calldata, blob, và phí mỗi giao dịch rollup."""
from math import exp

BLOB = 131072                       # byte
GAS_BLOB = 2**17                    # gas blob mỗi blob
CO_SO, GIA_BLOB = 59_581_183, 3_347_124     # wei, khối 26618941 (12/2026)
Q = 11_684_671                      # hệ số cập nhật sau bản nâng cấp BPO2

calldata = BLOB * 40 * CO_SO        # giá sàn 40 gas mỗi byte khác 0
blob = GAS_BLOB * GIA_BLOB
print("128 KB qua calldata: %.3e ETH" % (calldata / 1e18))
print("128 KB qua blob    : %.3e ETH, rẻ hơn %.0f lần"
      % (blob / 1e18, calldata / blob))
print("một giao dịch rollup dùng 142 byte blob: %.2e ETH"
      % (blob * 142 / BLOB / 1e18))
print("một lệnh chuyển ETH trên L1 (21000 gas): %.2e ETH"
      % (21000 * CO_SO / 1e18))

print("\nhệ số tăng giá blob sau mỗi khối (mục tiêu 14, tối đa 21)")
for b in (14, 16, 18, 21):
    f = exp((b - 14) * GAS_BLOB / Q)
    print("  %d blob: x%.4f mỗi khối, x%.3g sau 100 khối" % (b, f, f**100))
print("băng thông mục tiêu: %.0f KB/s" % (14 * BLOB / 12 / 1000))
