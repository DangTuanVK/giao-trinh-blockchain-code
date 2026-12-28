// Ba pha thực thi, sắp thứ tự, kiểm tra và chính sách chứng thực, theo minichain/cap_phep.py.
"use strict";
var Fabric = (() => {
const M = typeof module !== "undefined" ? require("./minichain.js") : { Khoa, kyEd, kiemEd, chu };
// --- chính sách: tên tổ chức hoặc [n, [chính sách con]] ---
const thoa = (cs, ky) => typeof cs === "string" ? ky.has(cs) : cs[1].filter(c => thoa(c, ky)).length >= cs[0];
const toChuc = cs => typeof cs === "string" ? new Set([cs]) : new Set(cs[1].flatMap(c => [...toChuc(c)]));
const va = (...c) => [c.length, c], hoac = (...c) => [1, c];
function tapCon(ds) {                       // mọi tập con khác rỗng, tập nhỏ trước, theo thứ tự từ điển
  const r = [], di = (i, t, k) => { if (t.length === k) { r.push(t); return; } for (let j = i; j < ds.length; j++) di(j + 1, [...t, ds[j]], k); };
  for (let k = 1; k <= ds.length; k++) di(0, [], k);
  return r;
}
function tapToiThieu(cs) {
  const ra = [];
  for (const t of tapCon([...toChuc(cs)].sort())) if (thoa(cs, new Set(t)) && !ra.some(r => r.every(x => t.includes(x)))) ra.push(t);
  return ra;
}
function nguong(cs) {                       // [ít nhất để tự chứng thực, ít nhất để chặn]
  const ds = [...toChuc(cs)].sort();
  return [Math.min(...tapToiThieu(cs).map(t => t.length)), tapCon(ds).find(t => !thoa(cs, new Set(ds.filter(x => !t.includes(x))))).length];
}
// --- peer và giao dịch; trạng thái: khóa -> [giá trị, [khối, vị trí]] ---
const dongGoi = (doc, ghi) => { const x = o => Object.entries(o).sort((a, b) => a[0] < b[0] ? -1 : 1); return M.chu(JSON.stringify([x(doc), x(ghi)])); };
class Peer {
  constructor(ten, cs, ds) { Object.assign(this, { ten, cs, ds, khoa: ds[ten], tt: new Map(), cao: 0 }); }
  chungThuc(ham, ...doi) {
    const doc = {}, ghi = {};
    ham({ nut: this.ten, lay: k => { const [v, pb] = this.tt.get(k) || [null, null]; doc[k] = pb; return v; }, dat: (k, v) => { ghi[k] = v; } }, ...doi);
    return { doc, ghi, ky: M.kyEd(this.khoa.hat, dongGoi(doc, ghi)) };
  }
  xacNhan(khoi) {
    this.cao++;
    return khoi.map((gd, i) => {
      const m = dongGoi(gd.doc, gd.ghi), ky = new Set(Object.entries(gd.ky).filter(([t, s]) => this.ds[t] && M.kiemEd(this.ds[t].congKhai, m, s)).map(x => x[0]));
      if (!thoa(this.cs, ky)) return "ENDORSEMENT_POLICY_FAILURE";
      if (Object.entries(gd.doc).some(([k, pb]) => String((this.tt.get(k) || [null, null])[1]) !== String(pb))) return "MVCC_READ_CONFLICT";
      for (const [k, v] of Object.entries(gd.ghi)) this.tt.set(k, [v, [this.cao, i]]);
      return "VALID";
    });
  }
}
function lapGiaoDich(ds, ham, ...doi) {
  const tl = ds.map(p => [p.ten, p.chungThuc(ham, ...doi)]);
  if (new Set(tl.map(([, x]) => String(dongGoi(x.doc, x.ghi)))).size !== 1) throw Object.assign(Error("các peer trả về tập đọc ghi khác nhau"), { tl });
  return { doc: tl[0][1].doc, ghi: tl[0][1].ghi, ky: Object.fromEntries(tl.map(([t, x]) => [t, x.ky])) };
}
const nap = (mp, ten, so) => mp.dat(ten, so);
function chuyen(mp, tu, den, so) {
  const a = mp.lay(tu), b = mp.lay(den);
  if (a < so) throw Error("không đủ số dư");
  mp.dat(tu, a - so); mp.dat(den, b + so);
}
// --- khóa nóng: mỗi giao dịch đọc và ghi một khóa; giao dịch đầu tiên của mỗi khóa hợp lệ ---
const hopLe = ks => { const da = new Set(); return ks.map(k => !da.has(k) && !!da.add(k)); };
const tiLe = (K, B) => K * (1 - (1 - 1 / K) ** B) / B;
return { thoa, toChuc, va, hoac, tapToiThieu, nguong, Peer, lapGiaoDich, nap, chuyen, hopLe, tiLe };
})();
if (typeof module !== "undefined") module.exports = Fabric;
