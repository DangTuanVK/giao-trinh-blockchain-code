// Bằng chứng cổ phần: chọn người đề xuất, phiếu, biện minh, chốt, LMD-GHOST; theo minichain/pos.py và ch09/.
"use strict";
var PoS = (() => {
const M = typeof module !== "undefined" ? require("./minichain.js") : { Khoa, Chuoi, Khoi, Nut, Mang, GiaoDich, sha256, noi, chu, soByte, tuByte, tuHex, hex, kyEd, kiemEd };
const { noi: n, chu: c, soByte: b, hex: hx } = M;
const diaChi = k => hx(M.sha256(n(c("dia chi:"), k)).subarray(0, 20)), tong = o => Object.values(o).reduce((x, y) => x + y, 0);
function nguoiDeXuat(hat, slot, coPhan) {
  let x = M.tuByte(M.sha256(n(hat, b(slot, 8)))) % BigInt(tong(coPhan));
  for (const d of Object.keys(coPhan).sort()) { if (x < BigInt(coPhan[d])) return d; x -= BigInt(coPhan[d]); }
}
class KhoiPoS extends M.Khoi {              // tiêu đề có thêm slot, khóa và chữ ký
  than() { return n(c("minichain/khoi:"), super.raByte(), b(this.tieuDe.slot, 8)); }
  raByte() { return n(this.than(), this.tieuDe.khoa, this.tieuDe.chuKy); }
}
class Phieu {                               // nguon, dich: [chiều cao, mã khối]
  constructor(khoa, nguon, dich) { Object.assign(this, { khoa, nguon, dich }); }
  than() { return n(c("minichain/phieu:"), ...[this.nguon, this.dich].map(([h, m]) => n(b(h, 8), M.tuHex(m)))); }
  ky(k) { this.chuKy = M.kyEd(k.hat, this.than()); return this; }
  dung() { return M.kiemEd(this.khoa, this.than(), this.chuKy); }
}
// a, b: [chiều cao nguồn, chiều cao đích], hai phiếu khác nhau của cùng một khóa
function loiPhieu(x, y) {
  if (x[1] === y[1]) return "phiếu kép";
  return x[0] < y[0] && y[1] < x[1] || y[0] < x[0] && x[1] < y[1] ? "phiếu bao" : "";
}
class ChuoiPoS extends M.Chuoi {
  constructor(soDu, coPhan) {
    super(soDu); this.coPhan = coPhan; this.bienMinh = new Set([this.goc]); this.chot = this.goc; this.moiNhat = new Map(); this.lienKet = new Map();
  }
  taoKy(gds, slot, k) {
    const cu = this.thucThi(gds, k.diaChi), t = { chieuCao: this.cao() + 1, truoc: this.dinh, slot, khoa: k.congKhai, thoiGian: slot, nguoiTao: k.diaChi };
    const khoi = new KhoiPoS(t, gds);
    khoi.tieuDe = { ...t, ...this.gocCua(gds) }; this.traLai(cu);
    khoi.tieuDe.chuKy = M.kyEd(k.hat, khoi.than());
    return khoi;
  }
  gocCua(gds) {                             // gốc giao dịch và gốc trạng thái, tính bằng cây Merkle của minichain
    const cay = ds => { let u = ds.length ? ds.map(d => M.sha256(n([0], d))) : [M.sha256(new Uint8Array())]; while (u.length > 1) { const t = []; for (let i = 0; i < u.length; i += 2) t.push(i + 1 < u.length ? M.sha256(n([1], u[i], u[i + 1])) : u[i]); u = t; } return hx(u[0]); };
    return { gocGd: cay(gds.map(g => g.raByte())), gocTt: cay([...this.tt.tk].sort((x, y) => x[0] < y[0] ? -1 : 1).map(([d, [v, so]]) => n(M.tuHex(d), b(v, 8), b(so, 8)))) };
  }
  nhan(k) {
    const t = k.tieuDe, ma = k.ma();
    if (this.khoi.has(ma)) return "đã có";
    if (!this.khoi.has(t.truoc)) return "chưa có khối cha";
    const cha = this.tieuDe(t.truoc);
    if (t.chieuCao !== cha.chieuCao + 1 || t.thoiGian <= cha.thoiGian) return "sai chiều cao hoặc thời gian";
    if (t.slot <= (cha.slot || 0)) return "sai slot";
    const d = nguoiDeXuat(M.tuHex(this.goc), t.slot, this.coPhan);
    if (diaChi(t.khoa) !== d || t.nguoiTao !== d) return "sai người đề xuất";
    if (!M.kiemEd(t.khoa, k.than(), t.chuKy)) return "sai chữ ký";
    this.khoi.set(ma, k);
    return this.ghost() === ma ? this.chuyen(ma) : "nhánh phụ";
  }
  toTien(ma) { return this.duong(ma).reverse(); }
  diemCao(ma = this.dinh) { return this.toTien(ma).find(m => this.bienMinh.has(m)); }
  boPhieu(k) { const s = this.diemCao(); return new Phieu(k.congKhai, [this.cao(s), s], [this.cao(), this.dinh]).ky(k); }
  nhanPhieu(p) {
    const d = diaChi(p.khoa), [hs, s] = p.nguon, [ht, t] = p.dich;
    if (!(d in this.coPhan) || !p.dung()) return "sai chữ ký";
    if (!this.khoi.has(t) || !this.toTien(t).includes(s) || hs >= ht) return "liên kết sai";
    if (hs !== this.cao(s) || ht !== this.cao(t)) return "sai chiều cao";
    const cu = this.moiNhat.get(d); if (!cu || cu.dich[0] < ht) this.moiNhat.set(d, p);
    const l = s + t; if (!this.lienKet.has(l)) this.lienKet.set(l, { s, t, phieu: new Map() });
    this.lienKet.get(l).phieu.set(d, p);
    const kq = this.xetBienMinh(s, t), dich = this.ghost();
    return kq || (dich === this.dinh ? "nhận" : this.chuyen(dich));
  }
  xetBienMinh(s, t) {
    const co = [...this.lienKet.get(s + t).phieu.keys()].reduce((x, d) => x + this.coPhan[d], 0);
    if (!this.bienMinh.has(s) || this.bienMinh.has(t) || 3 * co < 2 * tong(this.coPhan)) return "";
    this.bienMinh.add(t);
    let kq = "biện minh khối " + this.cao(t);
    if (this.cao(t) === this.cao(s) + 1 && this.cao(s) > this.cao(this.chot)) { this.chot = s; kq = "chốt khối " + this.cao(s); }
    for (const x of [...this.lienKet.values()]) if (x.s === t) kq = this.xetBienMinh(x.s, x.t) || kq;
    return kq;
  }
  ghost() {
    const w = new Map(), con = new Map();
    for (const [d, p] of this.moiNhat) for (const m of this.toTien(p.dich[1])) w.set(m, (w.get(m) || 0) + this.coPhan[d]);
    for (const [m, k] of this.khoi) { const t = k.tieuDe.truoc; if (!con.has(t)) con.set(t, []); con.get(t).push(m); }
    let x = [...this.bienMinh].reduce((p, m) => this.cao(m) > this.cao(p) ? m : p);
    while (con.has(x)) x = con.get(x).reduce((p, m) => (w.get(m) || 0) > (w.get(p) || 0) || (w.get(m) || 0) === (w.get(p) || 0) && m > p ? m : p);
    return x;
  }
}
// --- bốn nút của ch09/bon_nut.py ---
const SLOT = 1000, TEN = [..."ABCD"];
class NutPoS extends M.Nut {
  constructor(m, ten, chuoi, ke, k) { super(m, ten, chuoi, ke); Object.assign(this, { k, daKy: 0, phieuCho: [], be: [] }); }
  slotMoi(slot) {
    const ch = this.chuoi;
    if (nguoiDeXuat(M.tuHex(ch.goc), slot, ch.coPhan) === this.k.diaChi) this.xuLy(null, ch.taoKy(this.be.filter(g => !ch.tt.loi(g)).slice(0, 1), slot, this.k));
    this.mang.hen(SLOT / 2, () => this.boPhieu());
  }
  boPhieu() {
    if (this.chuoi.dinh === this.chuoi.goc) return;
    const p = this.chuoi.boPhieu(this.k);
    if (p.dich[0] <= this.daKy) return;     // không ký hai phiếu cùng đích
    this.daKy = p.dich[0];
    for (const x of this.ke) this.mang.gui(this.ten, x, "phieu", p);
    this.nhan(this.ten, "phieu", p);
  }
  nhan(tu, loai, dl) {
    if (loai !== "phieu") super.nhan(tu, loai, dl);
    else if (this.chuoi.nhanPhieu(dl) === "liên kết sai") this.phieuCho.push(dl);
  }
  xuLy(tu, k) { super.xuLy(tu, k); const cho = this.phieuCho; this.phieuCho = []; for (const p of cho) this.nhan(tu, "phieu", p); }
}
class BonNut {
  constructor() {
    const an = new M.Khoa("An"), binh = new M.Khoa("Bình"), k = Object.fromEntries(TEN.map(t => [t, new M.Khoa("trình xác thực " + t)]));
    this.cp = Object.fromEntries(TEN.map(t => [k[t].diaChi, 25])); this.ten = Object.fromEntries(TEN.map(t => [k[t].diaChi, t]));
    this.mang = new M.Mang(50); this.slot = 0; this.tat = new Set(); this.chia = false;
    for (const t of TEN) new NutPoS(this.mang, t, new ChuoiPoS({ [an.diaChi]: 100, [binh.diaChi]: 20 }, this.cp), TEN.filter(u => u !== t), k[t])
      .be = [0, 1, 2, 3, 4].map(i => M.GiaoDich.ky(an, i, binh.diaChi, 10, 1));
    this.nut = this.mang.nut; this.goc = this.nut.A.chuoi.goc;
    this.mang.cat = (x, y) => this.tat.has(x) || this.tat.has(y) || this.chia && "AB".includes(x) !== "AB".includes(y);
  }
  deXuat(slot) { return this.ten[nguoiDeXuat(M.tuHex(this.goc), slot, this.cp)]; }
  tiep() {
    this.slot++;
    for (const t of TEN) if (!this.tat.has(t)) this.nut[t].slotMoi(this.slot);
    this.mang.chay(this.slot * SLOT);
  }
  noiLai() {                                // sau khi nối mạng hoặc bật nút: trao đổi đỉnh và phiếu
    for (const t of TEN) {
      const x = this.nut[t], p = x.chuoi.moiNhat.get(x.k.diaChi); x.thongBao(x.chuoi.dinh);
      if (p) for (const u of x.ke) this.mang.gui(t, u, "phieu", p);
    }
  }
}
// --- cây khối của ch09/ghost.py ---
const CHA = { K1: "G", L1: "K1", L2: "L1", L3: "L2", M1: "K1", N1: "M1", N2: "M1" }, CO_PHAN = { A: 30, B: 25, C: 20, D: 15, E: 10 };
const daiCua = x => x in CHA ? 1 + daiCua(CHA[x]) : 1;
function trongSo(phieu) { const w = {}; for (const [v, x0] of Object.entries(phieu)) for (let x = x0; x; x = CHA[x]) w[x] = (w[x] || 0) + CO_PHAN[v]; return w; }
function ghost(phieu) {
  const w = trongSo(phieu), ra = ["G"];
  for (;;) {
    const con = Object.keys(CHA).filter(m => CHA[m] === ra[ra.length - 1]);
    if (!con.length) return ra;
    ra.push(con.reduce((p, m) => (w[m] || 0) > (w[p] || 0) || (w[m] || 0) === (w[p] || 0) && m > p ? m : p));
  }
}
const phatTuongQuan = p => Math.min(1, 1 / 4096 + Math.min(3 * p, 1));
return { nguoiDeXuat, Phieu, loiPhieu, ChuoiPoS, BonNut, TEN, CHA, CO_PHAN, daiCua, trongSo, ghost, phatTuongQuan };
})();
if (typeof module !== "undefined") module.exports = PoS;
