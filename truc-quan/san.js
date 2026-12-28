// Sàn tích không đổi, giao dịch kẹp và tổn thất tạm thời (minichain/tai_chinh.py, ch12/kep.py).
"use strict";
var San = (() => {
function raSan(a, b, v, phi = 3) {          // nhận được khi đưa v vào nhóm (a, b); phí phần nghìn
  const w = BigInt(v) * BigInt(1000 - phi);
  return Number(BigInt(b) * w / (BigInt(a) * 1000n + w));
}
const tonThat = r => 2 * Math.sqrt(r) / (1 + r) - 1;
function toiDa(X, Y, v, itNhat) {           // lượng y lớn nhất mua trước mà lệnh của nạn nhân vẫn khớp
  let lo = 0, hi = 1e6;
  while (lo < hi) {
    const t = Math.floor((lo + hi + 1) / 2), x = raSan(Y, X, t);
    if (raSan(Y + t, X - x, v) >= itNhat) lo = t; else hi = t - 1;
  }
  return lo;
}
function kep(X, Y, v, dungSai) {            // dự trữ [x, y] sau mỗi lệnh ở .du
  const duKien = raSan(Y, X, v), itNhat = Math.floor(duKien * (1 - dungSai)), t = toiDa(X, Y, v, itNhat);
  const mua = raSan(Y, X, t), y1 = Y + t, x1 = X - mua;
  const nhan = raSan(y1, x1, v), y2 = y1 + v, x2 = x1 - nhan;
  const thu = raSan(x2, y2, mua);
  return { duKien, itNhat, t, mua, nhan, thu, lai: thu - t, du: [[X, Y], [x1, y1], [x2, y2], [x2 + mua, y2 - thu]] };
}
return { raSan, tonThat, kep };
})();
if (typeof module !== "undefined") module.exports = San;
