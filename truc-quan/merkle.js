// Cây Merkle với quy tắc chọn được, bằng chứng thành viên và phép kiểm (ch02/cay_nho.py).
"use strict";
var Merkle = (() => {
const lib = typeof module !== "undefined" ? require("./minichain.js") : { sha256, noi };
const { noi: ghep, sha256: bam } = lib, doi = d => bam(bam(d));
const QUY_TAC = {
  sach: { la: d => bam(ghep([0], d)), nut: (x, y) => bam(ghep([1], x, y)) },   // có tiền tố, đẩy nút lẻ lên
  tho: { la: d => bam(d), nut: (x, y) => bam(ghep(x, y)) },                            // không có tiền tố
  bitcoin: { la: doi, nut: (x, y) => doi(ghep(x, y)), nhanDoi: true },         // nhân đôi nút lẻ
};
function cay(ds, qt = QUY_TAC.sach) {       // các tầng, từ lá lên gốc
  const r = [ds.map(qt.la)];
  while (r[r.length - 1].length > 1) {
    const u = r[r.length - 1], t = [];
    if (u.length % 2 && qt.nhanDoi) u.push(u[u.length - 1]);
    for (let i = 0; i < u.length; i += 2) t.push(i + 1 < u.length ? qt.nut(u[i], u[i + 1]) : u[i]);
    r.push(t);
  }
  return r;
}
const goc = tang => tang[tang.length - 1][0];
function bangChung(tang, i) {               // nút anh em ở mỗi tầng; tang và viTri để vẽ
  const r = [];
  for (let k = 0; k < tang.length - 1; k++, i >>= 1)
    if ((i ^ 1) < tang[k].length) r.push({ phia: i & 1 ? "trái" : "phải", bam: tang[k][i ^ 1], tang: k, viTri: i ^ 1 });
  return r;
}
function kiem(d, chung, qt = QUY_TAC.sach) { // mọi giá trị tính được, giá trị cuối là gốc
  const r = [qt.la(d)];
  for (const c of chung) { const v = r[r.length - 1]; r.push(c.phia === "trái" ? qt.nut(c.bam, v) : qt.nut(v, c.bam)); }
  return r;
}
return { QUY_TAC, cay, goc, bangChung, kiem };
})();
if (typeof module !== "undefined") module.exports = Merkle;
