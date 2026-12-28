// Sáu nơi ghi 1024 byte, theo ch10/ghi_du_lieu.py: [tên, nơi lưu và thời hạn, hợp ngữ, dữ liệu gọi]
"use strict";
var GiaGhi = (() => {
const lap = f => Array.from({ length: 32 }, (_, i) => f(i)).join(" ") + " STOP", RONG = new Uint8Array(0);
return { GHI: [
  ["bộ nhớ", "Mất khi lời gọi kết thúc", lap(i => `PUSH 1 PUSH ${32 * i} MSTORE`), RONG],
  ["lưu trữ tạm", "Mất khi giao dịch kết thúc", lap(i => `PUSH 1 PUSH ${i} TSTORE`), RONG],
  ["nhật ký", "Nằm trong biên nhận, hợp đồng không đọc lại được", "PUSH 1024 PUSH 0 PUSH 0 CODECOPY PUSH 1024 PUSH 0 LOG0 STOP", RONG],
  ["dữ liệu gọi", "Nằm trong giao dịch, chỉ lời gọi này đọc được", "STOP", new Uint8Array(1024).fill(255)],
  ["mã hợp đồng", "Còn mãi, không sửa được", "PUSH 0x6104005ff3 PUSH 0 MSTORE PUSH 5 PUSH 27 PUSH 0 CREATE STOP", RONG],
  ["lưu trữ", "Còn mãi, sửa được", lap(i => `PUSH 1 PUSH ${i} SSTORE`), RONG],
] };
})();
if (typeof module !== "undefined") module.exports = GiaGhi;
