// Xác suất nhánh bí mật đuổi kịp sau z xác nhận, theo ch08/duoi_kip.py. q là phần sức băm của kẻ tấn công.
"use strict";
var DuoiKip = (() => {
const BO_CUOC = 40;                         // mô phỏng dừng khi thiếu 40 khối
function chinhXac(q, z) {                   // số khối bí mật theo nhị thức âm
  const p = 1 - q; if (q >= p) return 1;
  let tong = 0, a = p ** z, b = q ** z;
  for (let i = 0; i <= z; i++) { tong += a - b; a *= q * (z + i) / (i + 1); b *= p * (z + i) / (i + 1); }
  return Math.max(0, 1 - tong);
}
function nakamoto(q, z) {                   // công thức trong bài báo Bitcoin, dùng phân phối Poisson
  const p = 1 - q; if (q >= p) return 1;
  const lam = z * q / p; let tong = 0, po = Math.exp(-lam);
  for (let i = 0; i <= z; i++) { tong += po * (1 - (q / p) ** (z - i)); po *= lam / (i + 1); }
  return Math.max(0, 1 - tong);
}
function motLan(q, z, rng) {                // true khi nhánh bí mật đuổi kịp
  let that = 0, bi = 0;
  while (that < z) if (rng() < q) bi++; else that++;
  let thieu = z - bi;
  while (thieu > 0 && thieu < BO_CUOC) thieu += rng() < q ? -1 : 1;
  return thieu <= 0;
}
function canCho(q, nguong = .001) { if (q >= .5) return Infinity; let z = 1; while (chinhXac(q, z) >= nguong) z++; return z; }
// khoản tiền mà kỳ vọng thu bằng doanh thu đào bị mất, thưởng R mỗi khối
const hoaVon = (q, z, R = 3.13) => q >= .5 ? 0 : z * q / (1 - q) * R / chinhXac(q, z);
return { chinhXac, nakamoto, motLan, canCho, hoaVon, BO_CUOC };
})();
if (typeof module !== "undefined") module.exports = DuoiKip;
