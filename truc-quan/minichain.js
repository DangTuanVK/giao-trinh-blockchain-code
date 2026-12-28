// Lõi minichain viết lại bằng JavaScript cho trang trực quan.
// Cùng định dạng byte với code/minichain/, nên mã băm trùng với bản Python.
// Mã minh họa, không dùng để bảo vệ tài sản.
"use strict";

// --- byte ---
const hex = b => Array.from(b, x => x.toString(16).padStart(2, "0")).join("");
const tuHex = s => Uint8Array.from(s.match(/../g) || [], x => parseInt(x, 16));
const chu = s => new TextEncoder().encode(s);
const noi = (...ds) => {
  const r = new Uint8Array(ds.reduce((n, d) => n + d.length, 0));
  let i = 0;
  for (const d of ds) { r.set(d, i); i += d.length; }
  return r;
};
const soByte = (n, dai) => tuHex(BigInt(n).toString(16).padStart(2 * dai, "0"));
const tuByte = b => BigInt("0x" + hex(b));

// --- SHA-256 và SHA-512: hằng số lấy từ phần lẻ của căn các số nguyên tố ---
function nguyenTo(n) {
  const r = [];
  for (let k = 2; r.length < n; k++) if (r.every(p => k % p)) r.push(k);
  return r;
}
function can(n, bac) {                      // phần nguyên của căn bậc `bac`
  let a = 0n, b = 1n << BigInt(Math.ceil(n.toString(2).length / bac) + 1);
  while (b - a > 1n) {
    const m = (a + b) >> 1n;
    if (m ** BigInt(bac) <= n) a = m; else b = m;
  }
  return a;
}
const le = (p, bac, bit) =>
  BigInt.asUintN(bit, can(BigInt(p) << BigInt(bit * bac), bac));
const K256 = Int32Array.from(nguyenTo(64), p => Number(le(p, 3, 32)) | 0);
const H256 = Int32Array.from(nguyenTo(8), p => Number(le(p, 2, 32)) | 0);
const K512 = nguyenTo(80).map(p => le(p, 3, 64));
const H512 = nguyenTo(8).map(p => le(p, 2, 64));

function dem(m, khoi, dai) {                // đệm 1, các số 0, độ dài
  const n = Math.ceil((m.length + 1 + dai) / khoi) * khoi;
  const r = new Uint8Array(n);
  r.set(m); r[m.length] = 0x80;
  r.set(soByte(m.length * 8, 8), n - 8);
  return r;
}

function sha256(m, theoDoi) {               // theoDoi nhận trạng thái sau mỗi vòng
  const d = dem(m, 64, 8), h = Int32Array.from(H256), w = new Int32Array(64);
  const q = (x, n) => x >>> n | x << 32 - n;
  for (let o = 0; o < d.length; o += 64) {
    for (let i = 0; i < 16; i++) {
      const j = o + 4 * i;
      w[i] = d[j] << 24 | d[j + 1] << 16 | d[j + 2] << 8 | d[j + 3];
    }
    for (let i = 16; i < 64; i++) {
      const x = w[i - 15], y = w[i - 2];
      w[i] = w[i - 16] + (q(x, 7) ^ q(x, 18) ^ x >>> 3) + w[i - 7]
        + (q(y, 17) ^ q(y, 19) ^ y >>> 10) | 0;
    }
    let [a, b, c, e4, e, f, g, k] = h;
    if (theoDoi) theoDoi([...h]);
    for (let i = 0; i < 64; i++) {
      const t1 = k + (q(e, 6) ^ q(e, 11) ^ q(e, 25)) + (e & f ^ ~e & g)
        + K256[i] + w[i] | 0;
      const t2 = (q(a, 2) ^ q(a, 13) ^ q(a, 22)) + (a & b ^ a & c ^ b & c) | 0;
      k = g; g = f; f = e; e = e4 + t1 | 0;
      e4 = c; c = b; b = a; a = t1 + t2 | 0;
      if (theoDoi) theoDoi([a, b, c, e4, e, f, g, k]);
    }
    [a, b, c, e4, e, f, g, k].forEach((x, i) => { h[i] = h[i] + x | 0; });
  }
  return Uint8Array.from({ length: 32 }, (_, i) => h[i >> 2] >>> 24 - 8 * (i % 4));
}

function sha512(m, theoDoi) {
  const M = (1n << 64n) - 1n, d = dem(m, 128, 16), h = [...H512];
  const q = (x, n) => (x >> n | x << 64n - n) & M;
  for (let o = 0; o < d.length; o += 128) {
    const w = [];
    for (let i = 0; i < 16; i++) w.push(tuByte(d.subarray(o + 8 * i, o + 8 * i + 8)));
    for (let i = 16; i < 80; i++) {
      const x = w[i - 15], y = w[i - 2];
      w.push(w[i - 16] + (q(x, 1n) ^ q(x, 8n) ^ x >> 7n) + w[i - 7]
        + (q(y, 19n) ^ q(y, 61n) ^ y >> 6n) & M);
    }
    let [a, b, c, e4, e, f, g, k] = h;
    if (theoDoi) theoDoi([...h]);
    for (let i = 0; i < 80; i++) {
      const t1 = k + (q(e, 14n) ^ q(e, 18n) ^ q(e, 41n))
        + (e & f ^ (~e & M) & g) + K512[i] + w[i];
      const t2 = (q(a, 28n) ^ q(a, 34n) ^ q(a, 39n)) + (a & b ^ a & c ^ b & c);
      k = g; g = f; f = e; e = e4 + t1 & M;
      e4 = c; c = b; b = a; a = t1 + t2 & M;
      if (theoDoi) theoDoi([a, b, c, e4, e, f, g, k]);
    }
    [a, b, c, e4, e, f, g, k].forEach((x, i) => { h[i] = h[i] + x & M; });
  }
  return noi(...h.map(x => soByte(x, 8)));
}

// --- Ed25519 (RFC 8032) ---
const P = 2n ** 255n - 19n;
const L = 2n ** 252n + 27742317777372353535851937790883648493n;
const mod = (x, n = P) => (x % n + n) % n;
function mu(x, e) {
  let r = 1n;
  for (x = mod(x); e; e >>= 1n) { if (e & 1n) r = r * x % P; x = x * x % P; }
  return r;
}
const nghich = x => mu(x, P - 2n);
const D = mod(-121665n * nghich(121666n)), CAN = mu(2n, (P - 1n) / 4n);
function cong(p, q) {
  const a = (p[1] - p[0]) * (q[1] - q[0]) % P, b = (p[1] + p[0]) * (q[1] + q[0]) % P;
  const c = 2n * p[3] * q[3] % P * D % P, d = 2n * p[2] * q[2] % P;
  const e = b - a, f = d - c, g = d + c, h = b + a;
  return [mod(e * f), mod(g * h), mod(f * g), mod(e * h)];
}
function nhan(k, q) {
  let r = [0n, 1n, 1n, 0n];
  for (; k; k >>= 1n) { if (k & 1n) r = cong(r, q); q = cong(q, q); }
  return r;
}
const soLE = b => tuByte(Uint8Array.from(b).reverse());
const byteLE = n => soByte(n, 32).reverse();
function nen(q) {
  const z = nghich(q[2]);
  return byteLE(q[1] * z % P | (q[0] * z % P & 1n) << 255n);
}
function giaiNen(b) {
  const v = soLE(b), y = v & (1n << 255n) - 1n, dau = v >> 255n;
  if (y >= P) return null;
  const x2 = mod((y * y - 1n) * nghich(D * y * y + 1n));
  let x = mu(x2, (P + 3n) / 8n);
  if (mod(x * x - x2)) x = x * CAN % P;
  if (mod(x * x - x2) || !x && dau) return null;
  if ((x & 1n) !== dau) x = P - x;
  return [x, y, 1n, x * y % P];
}
const B = giaiNen(byteLE(4n * nghich(5n) % P));
const bamL = (...ds) => soLE(sha512(noi(...ds))) % L;
function kyEd(hat, m) {
  const { a, tienTo, A } = hat, r = bamL(tienTo, m), R = nen(nhan(r, B));
  return noi(R, byteLE((r + bamL(R, A, m) * a) % L));
}
const daKiem = new Map();                   // nhớ kết quả, ba nút kiểm cùng chữ ký
function tinhLaiR(A, m, ck) {                // S·B - h·A, bằng R khi chữ ký đúng
  const S = soLE(ck.subarray(32)), q = giaiNen(A);
  if (!q || S >= L) return null;
  const h = bamL(ck.subarray(0, 32), A, m);
  return nen(cong(nhan(S, B), nhan(h, [P - q[0], q[1], 1n, P - q[3]])));
}
function kiemEd(A, m, ck) {
  const khoa = hex(A) + hex(ck) + hex(sha256(m));
  if (!daKiem.has(khoa)) {
    const r = tinhLaiR(A, m, ck);
    daKiem.set(khoa, !!r && hex(r) === hex(ck.subarray(0, 32)));
  }
  return daKiem.get(khoa);
}

// --- khóa, giao dịch, trạng thái, vùng chờ ---
const diaChi = k => hex(sha256(noi(chu("dia chi:"), k)).subarray(0, 20));
function tachKhoa(hatGiong) {                // hạt giống 32 byte -> số bí mật, tiền tố, khóa công khai
  const h = sha512(hatGiong), a = soLE(h.subarray(0, 32)) & (1n << 254n) - 8n | 1n << 254n;
  return { a, tienTo: h.subarray(32), A: nen(nhan(a, B)) };
}
class Khoa {
  constructor(ten, hatGiong = sha256(chu("giao trinh:" + ten))) {
    this.ten = ten;
    this.hatGiong = hatGiong;
    this.hat = tachKhoa(hatGiong);
    this.congKhai = this.hat.A;
    this.diaChi = diaChi(this.congKhai);
  }
}

const MIEN = chu("minichain/giao-dich:");
class GiaoDich {
  constructor(o) { Object.assign(this, o); }   // chuoi, khoa, so, den, tien, phi, chuKy
  get gui() { return diaChi(this.khoa); }
  truong() {                                // các trường của phần thân, theo thứ tự byte
    return { phienBan: [1], chuoi: soByte(this.chuoi, 4), khoa: this.khoa,
      so: soByte(this.so, 8), den: tuHex(this.den), tien: soByte(this.tien, 8),
      phi: soByte(this.phi, 8), daiGhiChu: [0, 0] };
  }
  than() { return noi(...Object.values(this.truong())); }
  ma() { return hex(sha256(this.than())); }
  raByte() { return noi(this.than(), this.chuKy); }
  static ky(k, so, den, tien, phi) {
    const g = new GiaoDich({ chuoi: 1, khoa: k.congKhai, so, den, tien, phi });
    g.chuKy = kyEd(k.hat, noi(MIEN, g.than()));
    return g;
  }
}

class TrangThai {
  constructor(soDu) {
    this.tk = new Map(Object.entries(soDu).map(([d, v]) => [d, [v, 0]]));
  }
  loi(g) {
    const [soDu, so] = this.tk.get(g.gui) || [0, 0];
    if (g.so !== so) return `số thứ tự ${g.so}, cần ${so}`;
    if (soDu < g.tien + g.phi) return `số dư ${soDu} không đủ ${g.tien + g.phi}`;
    return kiemEd(g.khoa, noi(MIEN, g.than()), g.chuKy) ? "" : "sai chữ ký";
  }
  apDung(g, nguoiTao) {
    const x = this.tk.get(g.gui);
    x[0] -= g.tien + g.phi; x[1]++;
    for (const [d, v] of [[g.den, g.tien], [nguoiTao, g.phi]]) {
      if (!this.tk.has(d)) this.tk.set(d, [0, 0]);
      this.tk.get(d)[0] += v;
    }
  }
}

class VungCho {
  constructor() { this.gd = new Map(); }
  them(g) {
    const k = g.gui + g.so, cu = this.gd.get(k);
    if (cu && g.phi * 100 < cu.phi * 110) return "phí thay thế quá thấp";
    this.gd.set(k, g);
    return cu ? "thay thế" : "nhận";
  }
  chon(tt, toiDa = 10) {
    const ke = new Map([...tt.tk].map(([d, x]) => [d, x[1]])), ra = [];
    while (ra.length < toiDa) {
      const dau = [...this.gd.values()].filter(g => g.so === (ke.get(g.gui) || 0));
      if (!dau.length) break;
      const g = dau.reduce((a, b) =>
        b.phi > a.phi || b.phi === a.phi && b.ma() > a.ma() ? b : a);
      ra.push(g);
      ke.set(g.gui, g.so + 1);
    }
    return ra;
  }
}

// --- cây Merkle, tiêu đề, khối ---
function tangMerkle(ds) {                   // các tầng, từ lá lên gốc
  let u = ds.length ? ds.map(d => sha256(noi([0], d))) : [sha256(new Uint8Array())];
  const r = [u];
  while (u.length > 1) {
    const t = [];
    for (let i = 0; i < u.length; i += 2)
      t.push(i + 1 < u.length ? sha256(noi([1], u[i], u[i + 1])) : u[i]);
    r.push(u = t);
  }
  return r;
}
const goc = ds => tangMerkle(ds).pop()[0];
const gocGiaoDich = gds => hex(goc(gds.map(g => g.raByte())));
const gocTrangThai = tt => hex(goc([...tt.tk].sort((a, b) => a[0] < b[0] ? -1 : 1)
  .map(([d, [v, so]]) => noi(tuHex(d), soByte(v, 8), soByte(so, 8)))));

const mucTieu = b => (BigInt(b) & 0x7FFFFFn) << 8n * ((BigInt(b) >> 24n) - 3n);
const thuGon = T => {                       // đủ cho các mục tiêu dùng ở đây
  let m = Math.ceil(T.toString(2).length / 8), d = Number(T >> BigInt(8 * (m - 3)));
  if (d & 0x800000) { d >>= 8; m++; }
  return m * 2 ** 24 + d;
};
const congCua = b => Number(2n ** 256n / (mucTieu(b) + 1n));

class Khoi {
  constructor(t, giaoDich) { this.tieuDe = t; this.giaoDich = giaoDich; }
  truong() {                                // các trường của tiêu đề, theo thứ tự byte
    const t = this.tieuDe;
    const r = { phienBan: [1], chieuCao: soByte(t.chieuCao, 8), truoc: tuHex(t.truoc),
      gocGd: tuHex(t.gocGd), gocTt: tuHex(t.gocTt), thoiGian: soByte(t.thoiGian, 8),
      nguoiTao: tuHex(t.nguoiTao) };
    if (t.mucTieu) { r.mucTieu = soByte(t.mucTieu, 4); r.nonce = soByte(t.nonce, 8); }
    return r;
  }
  raByte() { return noi(...Object.values(this.truong())); }
  ma() { return this._ma || (this._ma = hex(sha256(this.raByte()))); }
  dao() {                                   // thử nonce 0, 1, 2, ...
    const T = mucTieu(this.tieuDe.mucTieu);
    for (this.tieuDe.nonce = 0; ; this.tieuDe.nonce++) {
      this._ma = null;
      if (BigInt("0x" + this.ma()) <= T) return this;
    }
  }
}

// --- chuỗi có bằng chứng công việc ---
class Chuoi {
  constructor(soDu, nhip = 1000, chuKy = 4, tran = 2n ** 246n - 1n) {
    Object.assign(this, { nhip, chuKy, tran });
    this.tt = new TrangThai(soDu);
    const g = new Khoi({ chieuCao: 0, truoc: "00".repeat(32), gocGd: gocGiaoDich([]),
      gocTt: gocTrangThai(this.tt), thoiGian: 0, nguoiTao: "00".repeat(20) }, []);
    this.goc = this.dinh = g.ma();
    this.khoi = new Map([[this.goc, g]]);
    this.hoanTac = new Map();
    this.tongCong = new Map([[this.goc, 0]]);
  }
  tieuDe(ma) { return this.khoi.get(ma).tieuDe; }
  cao(ma = this.dinh) { return this.tieuDe(ma).chieuCao; }
  duong(ma = this.dinh) {                   // các khối từ gốc tới ma
    const r = [];
    for (; ; ma = this.tieuDe(ma).truoc) { r.unshift(ma); if (ma === this.goc) return r; }
  }
  thucThi(gds, nguoiTao) {
    const cu = new Map();
    for (const g of gds) {
      const lyDo = this.tt.loi(g);
      if (lyDo) {
        this.traLai(cu);
        throw Error(`giao dịch ${g.ma().slice(0, 8)}: ${lyDo}`);
      }
      for (const d of [g.gui, g.den, nguoiTao])
        if (!cu.has(d)) cu.set(d, this.tt.tk.has(d) ? [...this.tt.tk.get(d)] : null);
      this.tt.apDung(g, nguoiTao);
    }
    return cu;
  }
  traLai(cu) {
    for (const [d, x] of cu) x ? this.tt.tk.set(d, x) : this.tt.tk.delete(d);
  }
  noiKhoi(ma) {
    const k = this.khoi.get(ma), cu = this.thucThi(k.giaoDich, k.tieuDe.nguoiTao);
    if (gocTrangThai(this.tt) !== k.tieuDe.gocTt) {
      this.traLai(cu);
      throw Error("sai gốc trạng thái");
    }
    this.hoanTac.set(ma, cu);
    this.dinh = ma;
  }
  goKhoi() {
    this.traLai(this.hoanTac.get(this.dinh));
    this.hoanTac.delete(this.dinh);
    this.dinh = this.tieuDe(this.dinh).truoc;
  }
  mucTieuKe(cha) {
    const t = this.tieuDe(cha);
    if (t.chieuCao === 0) return thuGon(this.tran);
    if (t.chieuCao % this.chuKy) return t.mucTieu;
    let x = t;
    for (let i = 1; i < this.chuKy; i++) x = this.tieuDe(x.truoc);
    const mong = (this.chuKy - 1) * this.nhip;
    const thuc = Math.min(Math.max(t.thoiGian - x.thoiGian, mong >> 2), mong * 4);
    const T = mucTieu(t.mucTieu) * BigInt(thuc) / BigInt(mong);
    return thuGon(T < this.tran ? T : this.tran);
  }
  tao(gds, thoiGian, nguoiTao) {
    const cu = this.thucThi(gds, nguoiTao), gocTt = gocTrangThai(this.tt);
    this.traLai(cu);
    return new Khoi({ chieuCao: this.cao() + 1, truoc: this.dinh,
      gocGd: gocGiaoDich(gds), gocTt, thoiGian, nguoiTao,
      mucTieu: this.mucTieuKe(this.dinh), nonce: 0 }, gds).dao();
  }
  nhan(k) {
    const t = k.tieuDe, ma = k.ma();
    if (this.khoi.has(ma)) return "đã có";
    if (!this.khoi.has(t.truoc)) return "chưa có khối cha";
    const cha = this.tieuDe(t.truoc);
    if (t.chieuCao !== cha.chieuCao + 1 || t.thoiGian <= cha.thoiGian)
      return "sai chiều cao hoặc thời gian";
    if (t.gocGd !== gocGiaoDich(k.giaoDich)) return "sai gốc giao dịch";
    if (t.mucTieu !== this.mucTieuKe(t.truoc)) return "sai mục tiêu";
    if (BigInt("0x" + ma) > mucTieu(t.mucTieu)) return "thiếu công";
    this.khoi.set(ma, k);
    this.tongCong.set(ma, this.tongCong.get(t.truoc) + congCua(t.mucTieu));
    if (this.tongCong.get(ma) <= this.tongCong.get(this.dinh)) return "nhánh phụ";
    return this.chuyen(ma);
  }
  chuyen(dich) {
    const cu = this.duong(), moi = this.duong(dich);
    let i = 0;
    while (cu[i] === moi[i]) i++;
    const bo = cu.slice(i);
    for (const _ of bo) this.goKhoi();
    let m;
    try {
      for (m of moi.slice(i)) this.noiKhoi(m);
    } catch (e) {                           // nhánh mới sai: quay về nhánh cũ
      while (this.dinh !== cu[i - 1]) this.goKhoi();
      for (const x of bo) this.noiKhoi(x);
      const sai = new Set([m]);
      for (const [a, k] of this.khoi) if (sai.has(k.tieuDe.truoc)) sai.add(a);
      for (const a of sai) this.khoi.delete(a);
      return `từ chối, ${e.message}`;
    }
    return bo.length ? `tổ chức lại, gỡ ${bo.length} khối` : "nối vào đỉnh";
  }
}

// --- mạng mô phỏng và nút ---
class Mang {
  constructor(tre = 50) {
    Object.assign(this, { t: 0, hang: [], stt: 0, tre, nut: {}, dem: {} });
    this.cat = () => false;
    this.khiGui = () => {};                 // giao diện vẽ thông điệp
  }
  hen(sau, viec) {
    this.hang.push([this.t + sau, this.stt++, viec]);
    this.hang.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  }
  gui(a, b, loai, dl) {
    this.dem[loai] = (this.dem[loai] || 0) + 1;
    const mat = this.cat(a, b);
    this.khiGui(a, b, loai, mat, dl);
    if (!mat) this.hen(this.tre, () => this.nut[b].nhan(a, loai, dl));
  }
  chay(den = Infinity) {
    while (this.hang.length && this.hang[0][0] <= den) {
      const [t, , viec] = this.hang.shift();
      this.t = t;
      viec();
    }
    if (den < Infinity) this.t = den;
  }
}

class Nut {
  constructor(mang, ten, chuoi, ke) {
    Object.assign(this, { mang, ten, chuoi, ke, cho: new Map(), daXin: new Set(),
      vungCho: new VungCho(), nhatKy: [] });
    this.khiXuLy = () => {};
    mang.nut[ten] = this;
  }
  tao(nguoiTao) {
    const gds = this.vungCho.chon(this.chuoi.tt);
    const k = this.chuoi.tao(gds, Math.floor(this.mang.t), nguoiTao);
    this.xuLy(null, k);
    return k;
  }
  thongBao(ma, tru) {
    for (const b of this.ke) if (b !== tru) this.mang.gui(this.ten, b, "co", ma);
  }
  xin(tu, ma) {
    if (this.chuoi.khoi.has(ma) || this.daXin.has(ma)) return;
    this.daXin.add(ma);
    this.mang.gui(this.ten, tu, "xin", ma);
  }
  nhan(tu, loai, dl) {
    if (loai === "co") this.xin(tu, dl);
    else if (loai === "xin" && this.chuoi.khoi.has(dl))
      this.mang.gui(this.ten, tu, "khoi", this.chuoi.khoi.get(dl));
    else if (loai === "khoi") this.xuLy(tu, dl);
  }
  xuLy(tu, k) {
    const kq = this.chuoi.nhan(k), ma = k.ma(), cha = k.tieuDe.truoc;
    this.daXin.delete(ma);
    this.khiXuLy(this, k, kq, tu);
    if (kq === "chưa có khối cha") {
      if (!this.cho.has(cha)) this.cho.set(cha, []);
      this.cho.get(cha).push([tu, k]);
      this.xin(tu, cha);
    } else if (this.chuoi.khoi.has(ma) && kq !== "đã có") {
      this.nhatKy.push([this.mang.t, kq]);
      this.thongBao(ma, tu);
      const con = this.cho.get(ma) || [];
      this.cho.delete(ma);
      for (const c of con) this.xuLy(...c);
    }
  }
}

if (typeof module !== "undefined")
  module.exports = { hex, tuHex, noi, soByte, tuByte, tachKhoa, chu, sha256, sha512, kyEd, kiemEd, tinhLaiR, Khoa, GiaoDich, TrangThai, Chuoi, Khoi, Mang, Nut };
