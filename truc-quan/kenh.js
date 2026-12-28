// Kênh thanh toán, khóa băm có hạn và khả năng đi qua của tuyến, theo minichain/kenh.py và ch14/. Bản này lược bỏ chữ ký.
"use strict";
var KenhTT = (() => {
const M = typeof module !== "undefined" ? require("./minichain.js") : { sha256, noi, chu, soByte, hex };
const TEN = ["An", "Bình"];
const biMat = (i, n) => M.sha256(M.noi(M.chu("thu hoi" + TEN[i]), M.soByte(n, 8)));
class Kenh {
  constructor(soDu = [100, 20], gop = [60, 20], tre = 144) {
    Object.assign(this, { du: soDu.map((x, i) => x - gop[i]), tre, cao: 0, soGd: 1, tt: [[...gop]], nhan: [new Map(), new Map()], dong: null });
  }
  get nay() { return this.tt[this.tt.length - 1]; }
  tra(i, so) {
    const m = [...this.nay], n = this.tt.length - 1;
    if (!(so > 0 && so <= m[i])) throw Error("vượt số dư trong kênh");
    m[i] -= so; m[1 - i] += so; this.tt.push(m);
    for (const j of [0, 1]) this.nhan[1 - j].set(n, biMat(j, n));
  }
  phat(i, n = this.tt.length - 1) {         // bên i công bố bản cam kết thứ n
    const so = this.tt[n];
    this.soGd++; this.du[1 - i] += so[1 - i];
    this.dong = { i, n, so: so[i], cao: this.cao, dau: so[i] };
  }
  trungPhat() {
    const d = this.dong, s = d && this.nhan[1 - d.i].get(d.n);
    if (!s || M.hex(M.sha256(s)) !== M.hex(M.sha256(biMat(d.i, d.n))) || !d.so) return false;
    this.du[1 - d.i] += d.so; this.soGd++; d.so = 0; d.phat = true; return true;
  }
  rut() {
    const d = this.dong;
    if (!d || this.cao < d.cao + this.tre || !d.so) return false;
    this.du[d.i] += d.so; this.soGd++; d.so = 0; return true;
  }
  dongHopTac() { this.nay.forEach((x, i) => { this.du[i] += x; }); this.soGd++; this.xong = true; }
}
// An -> Bình (101), Bình -> Chi (100), cùng khóa băm; moKhoa là khối Chi mở (null: không mở), thay là khối Bình dùng lại R
function htlc(han, moKhoa, thay) {
  const nhan = moKhoa !== null && moKhoa < han.BC, dung = nhan && thay < han.AB;
  return { nhan, dung, du: [dung ? -101 : 0, (nhan ? -100 : 0) + (dung ? 101 : 0), nhan ? 100 : 0] };
}
const qua = (c, a) => Math.max(0, c + 1 - a) / (c + 1);
const tuyen = (ds, a) => ds.reduce((p, c) => p * qua(c, a), 1);
const toHop = (n, k) => { let r = 1; for (let i = 1; i <= k; i++) r = r * (n - k + i) / i; return r; };
const itNhat = (n, m, p) => { let s = 0; for (let k = m; k <= n; k++) s += toHop(n, k) * p ** k * (1 - p) ** (n - k); return s; };
return { TEN, biMat, Kenh, htlc, tuyen, itNhat };
})();
if (typeof module !== "undefined") module.exports = KenhTT;
