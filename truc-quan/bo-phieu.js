// Bỏ phiếu kín và quỹ che giấu cho trang phieu-kin.html, theo phuluc/bo_phieu_kin.py và ch15/phieu_kin.py. Mã minh họa.
"use strict";
var BoPhieu = (() => {
const nd = typeof module !== "undefined";
const M = nd ? require("./minichain.js") : { sha256, noi, chu, tuByte, soByte, hex };
const Mk = nd ? require("./merkle.js") : Merkle, { K1: E, nen } = nd ? require("./vi.js") : Vi;
const n = E.n, md = x => (x % n + n) % n, cb = s => M.chu(s);
const doi = P => P && [P[0], (E.p - P[1]) % E.p], tru = (P, Q) => E.cong(P, doi(Q)), nhan = (k, P) => k ? P === null ? null : E.nhan(k, P) : null;
const bang = (P, Q) => P && Q ? P[0] === Q[0] && P[1] === Q[1] : P === Q;
const so = nhan0 => M.tuByte(M.sha256(cb("ngau nhien:" + nhan0))) % n;
function thachThuc(nhan0, diem, them = "") {
  const t = M.sha256(cb(nhan0)), m = M.noi(...diem.map(P => P ? nen(P) : new Uint8Array(33)), cb(them));
  return M.tuByte(M.sha256(M.noi(t, t, m))) % n;
}
// --- cách 1: lá phiếu mã hóa D = rG, C = vG + rQ; ngau(tên) cho số ngẫu nhiên ---
function bo(Q, v, ten, ngau) {
  const r = ngau("r"), k = ngau("k"), D = nhan(r), C = E.cong(nhan(BigInt(v)), nhan(r, Q));
  const b = v ? 1 : 0, g = 1 - b, c = [0n, 0n], s = [0n, 0n], R = [null, null], X = [C, tru(C, E.G)];
  c[g] = ngau("c"); s[g] = ngau("s");
  R[g] = [tru(nhan(s[g]), nhan(c[g], D)), tru(nhan(s[g], Q), nhan(c[g], X[g]))];
  R[b] = [nhan(k), nhan(k, Q)];
  c[b] = md(thachThuc("phieu", [Q, D, C, ...R[0], ...R[1]], ten) - c[g]);
  s[b] = md(k + c[b] * r);
  return { ten, D, C, R, c, s };
}
function kiemPhieu(Q, p) {
  const { D, C, R, c, s, ten } = p, X = [C, tru(C, E.G)];
  if (md(c[0] + c[1]) !== thachThuc("phieu", [Q, D, C, ...R[0], ...R[1]], ten)) return false;
  return [0, 1].every(i => bang(nhan(s[i]), E.cong(R[i][0], nhan(c[i], D))) && bang(nhan(s[i], Q), E.cong(R[i][1], nhan(c[i], X[i]))));
}
const tong = ds => ds.reduce((a, p) => [E.cong(a[0], p.D), E.cong(a[1], p.C)], [null, null]);
function phanMo(si, D, k) {
  const T = nhan(si, D), A = [nhan(k), nhan(k, D)], c = thachThuc("mo", [nhan(si), D, T, ...A]);
  return [T, A, md(k + c * si)];
}
function kiemMo(Qi, D, [T, A, z]) {
  const c = thachThuc("mo", [Qi, D, T, ...A]);
  return bang(nhan(z), E.cong(A[0], nhan(c, Qi))) && bang(nhan(z, D), E.cong(A[1], nhan(c, T)));
}
function mo(C, phan, toiDa) {
  for (const T of phan) C = tru(C, T);
  for (let t = 0, X = null; t <= toiDa; t++) { if (bang(X, C)) return t; X = E.cong(X, E.G); }
  return null;
}
// --- cách 2: thẻ cử tri trong cây Merkle và nullifier ---
const the = a => M.sha256(M.noi(cb("the cu tri"), a)), nullifier = (a, cuoc) => M.sha256(M.noi(cb("null"), a, cb(cuoc)));
const goc = ds => Mk.goc(Mk.cay(ds)), duong = (ds, i) => Mk.bangChung(Mk.cay(ds), i);
const thuoc = (d, dg, g) => M.hex(Mk.kiem(d, dg).pop()) === M.hex(g);
class Cuoc {
  constructor(ten, dsThe) { Object.assign(this, { ten, goc: goc(dsThe), daBo: new Set(), dem: [0, 0] }); }
  bo(nf, v, w) {
    const h = M.hex(nf);
    if (v !== 0 && v !== 1) return "từ chối: lựa chọn không hợp lệ";
    if (this.daBo.has(h)) return "từ chối: đã bỏ phiếu";
    if (!thuoc(the(w.a), w.duong, this.goc) || M.hex(nullifier(w.a, this.ten)) !== h) return "từ chối: chứng minh sai";
    this.daBo.add(h); this.dem[v]++;
    return "chấp nhận";
  }
}
// --- quỹ che giấu của Chương 15 ---
const PT = 2n ** 64n - 2n ** 32n + 1n, b8 = v => M.soByte((BigInt(v) % PT + PT) % PT, 8);
const khoa = a => M.sha256(M.noi(cb("khoa"), a)), phieu = (v, c, rho) => M.sha256(M.noi(cb("phieu"), b8(v), c, rho));
const nf = (a, rho) => M.sha256(M.noi(cb("null"), a, rho));
class Quy {
  constructor() { this.phieu = []; this.goc = new Set(); this.daDung = new Set(); }
  gocNay() { return goc(this.phieu); }
  them(cm) { this.phieu.push(cm); this.goc.add(M.hex(this.gocNay())); }
  lap(i, v, a, rho, ra) {                   // [phần công khai, nhân chứng]
    return [{ goc: this.gocNay(), null: nf(a, rho), ra: ra.map(r => phieu(...r)) }, { v, a, rho, ra, duong: duong(this.phieu, i) }];
  }
  loi(ck, w) {                              // mệnh đề nào của Chương 15 không thỏa
    if (!thuoc(phieu(w.v, khoa(w.a), w.rho), w.duong, ck.goc)) return "phiếu không có trong cây";
    if (M.hex(nf(w.a, w.rho)) !== M.hex(ck.null)) return "nullifier sai";
    if (w.ra.some((r, j) => M.hex(phieu(...r)) !== M.hex(ck.ra[j]) || r[0] < 0 || r[0] >= 2 ** 32)) return "phiếu mới sai";
    return w.ra.reduce((s, r) => s + r[0], 0) === w.v ? "" : "tổng tiền vào và ra khác nhau";
  }
  chi(ck, w) {
    if (!this.goc.has(M.hex(ck.goc))) return "từ chối: gốc lạ";
    if (this.daDung.has(M.hex(ck.null))) return "từ chối: phiếu đã chi";
    if (this.loi(ck, w)) return "từ chối: chứng minh sai";
    this.daDung.add(M.hex(ck.null)); ck.ra.forEach(c => this.them(c));
    return "chấp nhận";
  }
}
return { E, nen, nhan, so, bo, kiemPhieu, tong, phanMo, kiemMo, mo, the, nullifier, goc, duong, Cuoc, khoa, phieu, Quy };
})();
if (typeof module !== "undefined") module.exports = BoPhieu;
