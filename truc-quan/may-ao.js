// Máy ảo kiểu EVM viết lại từ minichain/may_ao.py: khung gọi, gas (quy tắc Osaka), lưu trữ, hoàn tác.
// Không có hợp đồng dựng sẵn. Mã minh họa.
"use strict";
var MayAoJs = (() => {
const nd = typeof module !== "undefined";
const X = nd ? require("./minichain.js") : { hex, tuHex, noi, soByte, tuByte };
const { keccak256 } = nd ? require("./vi.js") : Vi;
const M = 1n << 256n, moc = x => BigInt.asUintN(256, x), dau = x => BigInt.asIntN(256, x);

// --- bảng lệnh và giá ---
const TEN = {};
const dat = (goc, ds) => ds.split(" ").forEach((t, i) => { if (t !== "-") TEN[goc + i] = t; });
dat(0x00, "STOP ADD MUL SUB DIV SDIV MOD SMOD ADDMOD MULMOD EXP SIGNEXTEND");
dat(0x10, "LT GT SLT SGT EQ ISZERO AND OR XOR NOT BYTE SHL SHR SAR CLZ");
dat(0x20, "KECCAK256");
dat(0x30, "ADDRESS BALANCE ORIGIN CALLER CALLVALUE CALLDATALOAD CALLDATASIZE CALLDATACOPY CODESIZE CODECOPY GASPRICE EXTCODESIZE - RETURNDATASIZE RETURNDATACOPY EXTCODEHASH");
dat(0x42, "TIMESTAMP NUMBER - - CHAINID SELFBALANCE");
dat(0x50, "POP MLOAD MSTORE MSTORE8 SLOAD SSTORE JUMP JUMPI PC MSIZE GAS JUMPDEST TLOAD TSTORE MCOPY PUSH0");
dat(0xf0, "CREATE CALL - RETURN DELEGATECALL CREATE2 - - - - STATICCALL - - REVERT INVALID");
for (let i = 1; i <= 32; i++) TEN[0x5f + i] = "PUSH" + i;
for (let i = 1; i <= 16; i++) { TEN[0x7f + i] = "DUP" + i; TEN[0x8f + i] = "SWAP" + i; }
for (let i = 0; i < 5; i++) TEN[0xa0 + i] = "LOG" + i;
const MA = Object.fromEntries(Object.entries(TEN).map(([m, t]) => [t, Number(m)]));
const GIA = Object.fromEntries(Object.values(TEN).map(t => [t, 3]));
const datGia = (g, ds) => { for (const t of ds.split(" ")) GIA[t] = g; };
datGia(2, "ADDRESS ORIGIN CALLER CALLVALUE CALLDATASIZE CODESIZE GASPRICE RETURNDATASIZE TIMESTAMP NUMBER CHAINID POP PC MSIZE GAS PUSH0");
datGia(5, "MUL DIV SDIV MOD SMOD SIGNEXTEND SELFBALANCE CLZ");
datGia(0, "STOP RETURN REVERT SLOAD SSTORE BALANCE EXTCODESIZE EXTCODEHASH CALL DELEGATECALL STATICCALL");
datGia(8, "ADDMOD MULMOD JUMP"); datGia(10, "JUMPI EXP"); datGia(100, "TLOAD TSTORE"); datGia(32000, "CREATE CREATE2");
Object.assign(GIA, { JUMPDEST: 1, KECCAK256: 30, LOG0: 375, LOG1: 750, LOG2: 1125, LOG3: 1500, LOG4: 1875 });

const doDai = x => x ? x.toString(2).length : 0;
function mu(a, b) { let r = 1n; for (; b; b >>= 1n) { if (b & 1n) r = moc(r * a); a = moc(a * a); } return r; }
const TINH = {
  ADD: (a, b) => a + b, MUL: (a, b) => a * b, SUB: (a, b) => a - b, DIV: (a, b) => b ? a / b : 0n, MOD: (a, b) => b ? a % b : 0n,
  SDIV: (a, b) => b ? dau(a) / dau(b) : 0n, SMOD: (a, b) => b ? dau(a) % dau(b) : 0n,
  ADDMOD: (a, b, n) => n ? (a + b) % n : 0n, MULMOD: (a, b, n) => n ? a * b % n : 0n, EXP: mu,
  SIGNEXTEND: (i, x) => i > 30n ? x : BigInt.asIntN(8 * Number(i) + 8, x),
  LT: (a, b) => a < b, GT: (a, b) => a > b, SLT: (a, b) => dau(a) < dau(b), SGT: (a, b) => dau(a) > dau(b), EQ: (a, b) => a === b, ISZERO: a => a === 0n,
  AND: (a, b) => a & b, OR: (a, b) => a | b, XOR: (a, b) => a ^ b, NOT: a => ~a,
  BYTE: (i, x) => i < 32n ? x >> 8n * (31n - i) & 255n : 0n, SHL: (n, x) => n < 256n ? x << n : 0n, SHR: (n, x) => n < 256n ? x >> n : 0n,
  SAR: (n, x) => dau(x) >> (n < 255n ? n : 255n), CLZ: x => BigInt(256 - doDai(x)),
};

class DungMay extends Error {}              // dừng bất thường: khung mất toàn bộ gas
class HoanTac extends Error { constructor(ra) { super("hoàn tác"); this.ra = ra; } }
const RONG = new Uint8Array(0);
const dc = x => BigInt.asUintN(160, x).toString(16).padStart(40, "0");
const so = d => BigInt("0x" + d);
// 'dai' byte từ vị trí 'tu', thiếu thì thêm byte 0
function catByte(b, tu, dai) { const r = new Uint8Array(dai); r.set(b.subarray(Math.min(tu, b.length), Math.min(tu + dai, b.length))); return r; }
function dichNhay(ma) {
  const r = new Set();
  for (let i = 0; i < ma.length; i++) { if (ma[i] === 0x5b) r.add(i); else if (ma[i] >= 0x60 && ma[i] <= 0x7f) i += ma[i] - 0x5f; }
  return r;
}
const taoTk = () => ({ soDu: 0n, so: 0, ma: RONG, kho: new Map() });

class MayAo {
  constructor() { this.tk = new Map(); this.theoVet = this.theoKhung = null; this.dauGd("0".repeat(40)); }
  dauGd(goc) {
    this.goc = goc; this.tam = new Map(); this.nhatKy = []; this.hoan = 0; this.dau = new Map(); this.amO = new Set();
    this.am = new Set([goc]); for (let i = 1; i < 18; i++) this.am.add(i.toString(16).padStart(40, "0"));
  }
  lay(d) { if (!this.tk.has(d)) this.tk.set(d, taoTk()); return this.tk.get(d); }
  chup() {
    return { tk: new Map([...this.tk].map(([d, t]) => [d, { ...t, kho: new Map(t.kho) }])), tam: new Map(this.tam), n: this.nhatKy.length, hoan: this.hoan, am: new Set(this.am), amO: new Set(this.amO) };
  }
  tra(a) { this.tk = a.tk; this.tam = a.tam; this.nhatKy.length = a.n; this.hoan = a.hoan; this.am = a.am; this.amO = a.amO; }
  // một khung: trả [thành công, dữ liệu]; gas còn lại nằm ở k.gas
  goiKhung(k, den) {
    const anh = this.chup(), bao = (loai, x) => { if (this.theoKhung) this.theoKhung(loai, k, x); };
    if (k.tien && den) {
      if (this.lay(k.goi).soDu < k.tien) { bao("thieu"); return [false, RONG]; }
      this.lay(k.goi).soDu -= k.tien; this.lay(den).soDu += k.tien;
    }
    bao("vao");
    try { const r = this.chay(k); bao("ra"); return [true, r]; } catch (e) {
      if (!(e instanceof HoanTac || e instanceof DungMay)) throw e;
      this.tra(anh); k.loi = e.message;
      if (e instanceof DungMay) k.gas = 0;
      bao("huy", e.message); return [false, e.ra || RONG];
    }
  }
  tru(k, g) { if (g > k.gas) throw new DungMay("hết gas"); k.gas -= g; }
  mo(k, tu, dai) {
    if (!dai) return;
    const cu = k.boNho.length / 32, moi = Math.ceil((tu + dai) / 32);
    if (moi > cu) {
      this.tru(k, 3 * (moi - cu) + Math.floor(moi * moi / 512) - Math.floor(cu * cu / 512));
      const b = new Uint8Array(32 * moi); b.set(k.boNho); k.boNho = b;
    }
  }
  cham(d) { const g = this.am.has(d) ? 100 : 2600; this.am.add(d); return g; }
  chay(k) {
    const { ma, nganXep: s } = k, dich = dichNhay(ma); let pc = 0;
    const lay = () => { if (!s.length) throw new DungMay("ngăn xếp thiếu toán hạng"); return s.pop(); }, laySo = () => Number(lay());
    while (pc < ma.length) {
      const b = ma[pc], ten = TEN[b];
      if (!ten || ten === "INVALID") throw new DungMay("lệnh không hợp lệ");
      if (this.theoVet) this.theoVet(k, pc, ten);
      this.tru(k, GIA[ten]);
      if (b >= 0x60 && b <= 0x7f) { const n = b - 0x5f; s.push(X.tuByte(catByte(ma, pc + 1, n))); pc += n; }
      else if (b >> 4 === 8) { const i = b - 0x7f; if (s.length < i) throw new DungMay("ngăn xếp thiếu toán hạng"); s.push(s[s.length - i]); }
      else if (b >> 4 === 9) {
        const i = s.length - (b - 0x8e), c = s.length - 1;
        if (i < 0) throw new DungMay("ngăn xếp thiếu toán hạng");
        [s[c], s[i]] = [s[i], s[c]];
      } else if (ten === "JUMP" || ten === "JUMPI") {
        const den = laySo();
        if (ten === "JUMP" || lay()) { if (!dich.has(den)) throw new DungMay("đích nhảy sai"); pc = den; continue; }
      } else if (ten === "STOP") return RONG;
      else if (ten === "RETURN" || ten === "REVERT") {
        const a = laySo(), n = laySo(); this.mo(k, a, n);
        const r = n ? k.boNho.slice(a, a + n) : RONG;
        if (ten === "REVERT") throw new HoanTac(r);
        return r;
      } else if (ten === "PC") s.push(BigInt(pc));
      else if (ten === "JUMPDEST") ;
      else if (TINH[ten]) {
        const f = TINH[ten]; if (s.length < f.length) throw new DungMay("ngăn xếp thiếu toán hạng");
        if (ten === "EXP") this.tru(k, 50 * Math.ceil(doDai(s[s.length - 2]) / 8));
        s.push(moc(BigInt(f(...Array.from({ length: f.length }, lay)))));
      } else this.lenh(k, ten, lay, laySo);
      if (s.length > 1024) throw new DungMay("tràn ngăn xếp");
      pc++;
    }
    return RONG;
  }
  lenh(k, ten, lay, laySo) {
    const s = k.nganXep, MT = {
      ADDRESS: () => so(k.diaChi), ORIGIN: () => so(this.goc), CALLER: () => so(k.goi), CALLVALUE: () => k.tien, CALLDATASIZE: () => k.duLieu.length, CODESIZE: () => k.ma.length,
      GASPRICE: () => 1, RETURNDATASIZE: () => k.traVe.length, TIMESTAMP: () => 1800000000, NUMBER: () => 1, CHAINID: () => 1, SELFBALANCE: () => this.lay(k.diaChi).soDu, MSIZE: () => k.boNho.length, GAS: () => k.gas, PUSH0: () => 0 };
    if (MT[ten]) { s.push(BigInt(MT[ten]())); return; }
    const chiDoc = () => { if (k.tinh) throw new DungMay("ghi trong khung chỉ đọc"); }, tu32 = n => Math.ceil(n / 32);
    const chep = (nguon, a, tu, n) => { this.tru(k, 3 * tu32(n)); this.mo(k, ten === "MCOPY" ? Math.max(a, tu) : a, n); if (n) k.boNho.set(catByte(nguon(), tu, n), a); };
    if (ten.startsWith("LOG")) {
      const a = laySo(), n = laySo(); chiDoc(); this.tru(k, 8 * n); this.mo(k, a, n);
      const cd = Array.from({ length: Number(ten[3]) }, lay); this.nhatKy.push([k.diaChi, cd, k.boNho.slice(a, a + n)]); return;
    }
    switch (ten) {
      case "POP": lay(); break;
      case "CALLDATALOAD": s.push(X.tuByte(catByte(k.duLieu, laySo(), 32))); break;
      case "MLOAD": { const a = laySo(); this.mo(k, a, 32); s.push(X.tuByte(k.boNho.subarray(a, a + 32))); break; }
      case "MSTORE": { const a = laySo(), v = lay(); this.mo(k, a, 32); k.boNho.set(X.soByte(v, 32), a); break; }
      case "MSTORE8": { const a = laySo(), v = lay(); this.mo(k, a, 1); k.boNho[a] = Number(v & 255n); break; }
      case "KECCAK256": { const a = laySo(), n = laySo(); this.tru(k, 6 * tu32(n)); this.mo(k, a, n); s.push(X.tuByte(keccak256(k.boNho.slice(a, a + n)))); break; }
      case "CALLDATACOPY": chep(() => k.duLieu, laySo(), laySo(), laySo()); break;
      case "CODECOPY": chep(() => k.ma, laySo(), laySo(), laySo()); break;
      case "MCOPY": chep(() => k.boNho, laySo(), laySo(), laySo()); break;
      case "RETURNDATACOPY": { const a = laySo(), tu = laySo(), n = laySo(); if (tu + n > k.traVe.length) throw new DungMay("đọc quá dữ liệu trả về"); chep(() => k.traVe, a, tu, n); break; }
      case "BALANCE": case "EXTCODESIZE": case "EXTCODEHASH": {
        const d = dc(lay()); this.tru(k, this.cham(d)); const t = this.tk.get(d) || taoTk();
        s.push(ten === "BALANCE" ? t.soDu : ten === "EXTCODESIZE" ? BigInt(t.ma.length) : this.tk.has(d) ? X.tuByte(keccak256(t.ma)) : 0n); break;
      }
      case "TLOAD": s.push(this.tam.get(k.diaChi + lay()) || 0n); break;
      case "TSTORE": { chiDoc(); const o = lay(); this.tam.set(k.diaChi + o, lay()); break; }
      case "SLOAD": { const o = lay(), kh = k.diaChi + o; this.tru(k, this.amO.has(kh) ? 100 : 2100); this.amO.add(kh); s.push(this.lay(k.diaChi).kho.get(o) || 0n); break; }
      case "SSTORE": { chiDoc(); const o = lay(); this.ghiKho(k, o, lay()); break; }
      case "CREATE": case "CREATE2": {
        const tien = lay(), a = laySo(), n = laySo(), muoi = ten === "CREATE2" ? lay() : null; chiDoc();
        this.tru(k, (muoi === null ? 2 : 8) * tu32(n)); this.mo(k, a, n);
        const gas = k.gas - Math.floor(k.gas / 64); k.gas -= gas;
        const r = this.tao(k.diaChi, k.boNho.slice(a, a + n), tien, gas, k.sau + 1, muoi);
        k.traVe = r.ra; k.gas += r.gas; s.push(r.ok ? so(r.diaChi) : 0n); break;
      }
      default: this.goi(k, ten, lay, laySo);
    }
  }
  ghiKho(k, o, moi) {                       // giá theo (giá trị đầu giao dịch, hiện tại, mới)
    if (k.gas <= 2300) throw new DungMay("không đủ gas dự phòng");
    const kh = k.diaChi + o, kho = this.lay(k.diaChi).kho, nay = kho.get(o) || 0n;
    if (!this.dau.has(kh)) this.dau.set(kh, nay);
    const d = this.dau.get(kh), lanh = this.amO.has(kh) ? 0 : 2100; this.amO.add(kh);
    this.tru(k, lanh + (moi === nay || d !== nay ? 100 : d === 0n ? 20000 : 2900));
    if (moi !== nay) {
      if (d) this.hoan += 4800 * ((moi === 0n) - (nay === 0n));
      if (d === moi && d !== nay) this.hoan += d === 0n ? 19900 : 2800;
    }
    kho.set(o, moi);
  }
  goi(k, ten, lay, laySo) {                 // CALL, DELEGATECALL, STATICCALL
    let gas = laySo(); const den = dc(lay()), tien = ten === "CALL" ? lay() : 0n, a = laySo(), n = laySo(), ra = laySo(), dai = laySo();
    if (tien && k.tinh) throw new DungMay("ghi trong khung chỉ đọc");
    this.mo(k, a, n); this.mo(k, ra, dai);
    const moi = !this.tk.has(den);
    this.tru(k, this.cham(den) + (tien ? 9000 + 25000 * moi : 0));
    gas = Math.min(gas, k.gas - Math.floor(k.gas / 64)); this.tru(k, gas);      // giữ lại 1/64
    const uy = ten === "DELEGATECALL", c = khung({ diaChi: uy ? k.diaChi : den, goi: uy ? k.goi : k.diaChi, ma: (this.tk.get(den) || taoTk()).ma,
      duLieu: k.boNho.slice(a, a + n), tien: uy ? k.tien : tien, gas: gas + (tien ? 2300 : 0), tinh: k.tinh || ten === "STATICCALL", sau: k.sau + 1 });
    let ok = false; k.traVe = RONG;
    if (c.sau <= 1024) [ok, k.traVe] = this.goiKhung(c, uy ? null : den);
    k.gas += c.gas;
    const chep = Math.min(dai, k.traVe.length); if (chep) k.boNho.set(k.traVe.subarray(0, chep), ra);
    k.nganXep.push(BigInt(ok));
  }
  tao(goi, maTao, tien, gas, sau = 0, muoi = null) {
    const t = this.lay(goi); let goc;
    if (muoi === null) {
      const b = t.so ? X.tuHex((h => h.length % 2 ? "0" + h : h)(t.so.toString(16))) : RONG;
      const r = X.noi([0x94], X.tuHex(goi), b.length === 1 && b[0] < 128 ? b : X.noi([128 + b.length], b)); goc = X.noi([192 + r.length], r);
    } else goc = X.noi([255], X.tuHex(goi), X.soByte(muoi, 32), keccak256(maTao));
    const d = X.hex(keccak256(goc).subarray(12)); t.so++; this.am.add(d);
    const k = khung({ diaChi: d, goi, ma: maTao, tien, gas, sau, tao: true }), anh = this.chup();
    this.lay(d).so = 1;
    const [ok, ra] = this.goiKhung(k, d);
    if (ok && k.gas >= 200 * ra.length) { this.lay(d).ma = ra; return { ok, diaChi: d, ra: RONG, gas: k.gas - 200 * ra.length }; }
    this.tra(anh); return { ok: false, diaChi: null, ra: ok ? RONG : ra, gas: ok ? 0 : k.gas };
  }
  giaoDich(goi, den, duLieu = RONG, tien = 0n, gas = 1000000) {
    this.dauGd(goi);
    const khong = duLieu.reduce((n, x) => n + !x, 0), dai = duLieu.length - khong;
    const g = 21000 + 4 * khong + 16 * dai + (den ? 0 : 32000 + 2 * Math.ceil(duLieu.length / 32)), san = 21000 + 10 * khong + 40 * dai;
    if (gas < Math.max(g, san)) throw Error(`giới hạn gas thấp hơn ${Math.max(g, san)} gas, mức tối thiểu của giao dịch này`);
    let ok, ra, con, d = den, loi;
    if (!den) ({ ok, ra, gas: con, diaChi: d } = this.tao(goi, duLieu, tien, gas - g));
    else {
      this.lay(goi).so++; this.am.add(den);
      const k = khung({ diaChi: den, goi, ma: this.lay(den).ma, duLieu, tien, gas: gas - g });
      [ok, ra] = this.goiKhung(k, den); con = k.gas; loi = k.loi;
    }
    let dung = gas - con; const hoan = ok ? Math.min(this.hoan, Math.floor(dung / 5)) : 0; dung -= hoan;
    return { ok, ra, gas: Math.max(dung, san), noiTai: g, hoan, diaChi: d, loi };
  }
}
const khung = o => ({ duLieu: RONG, tien: 0n, gas: 0, tinh: false, sau: 0, nganXep: [], boNho: RONG, traVe: RONG, ...o });

// hợp ngữ: 'PUSH 5 ADD nhan: JUMPDEST', PUSH @nhan chiếm 2 byte, chú thích sau dấu ;
function hopNgu(s) {
  const r = [], nhan = {}, cho = [], ds = s.replace(/;.*$/gm, "").split(/\s+/).filter(Boolean);
  for (let i = 0; i < ds.length; i++) {
    const t = ds[i];
    if (t.endsWith(":")) nhan[t.slice(0, -1)] = r.length;
    else if (t === "PUSH") {
      const x = ds[++i];
      if (x === undefined) throw Error("PUSH thiếu giá trị");
      if (x[0] === "@") { cho.push([r.length + 1, x.slice(1)]); r.push(0x61, 0, 0); continue; }
      if (!/^(0x[0-9a-fA-F]+|\d+)$/.test(x) || BigInt(x) >= M) throw Error(`PUSH ${x}: giá trị phải là số nguyên không âm dưới 2^256`);
      const v = BigInt(x), n = Math.ceil(doDai(v) / 8); r.push(0x5f + n, ...(n ? X.soByte(v, n) : []));
    } else if (/^PUSH[1-9]/.test(t) || MA[t] === undefined) throw Error(/^PUSH/.test(t) ? "Viết PUSH kèm giá trị, ví dụ PUSH 5" : "Không có lệnh " + t);
    else r.push(MA[t]);
  }
  for (const [i, t] of cho) { if (nhan[t] === undefined) throw Error("Không có nhãn " + t); r[i] = nhan[t] >> 8; r[i + 1] = nhan[t] & 255; }
  return { ma: Uint8Array.from(r), nhan };
}
function dichNguoc(ma) {                    // [{pc, ten, so}]
  const r = [];
  for (let i = 0; i < ma.length; i++) {
    const n = ma[i] >= 0x60 && ma[i] <= 0x7f ? ma[i] - 0x5f : 0;
    r.push({ pc: i, ten: TEN[ma[i]] || "?", so: n ? X.tuByte(catByte(ma, i + 1, n)) : null }); i += n;
  }
  return r;
}

// --- gọi hàm của hợp đồng Solidity, chỉ các kiểu uint256 và address ---
const loiGoi = (khai, ...tri) => X.noi(keccak256(X.noi(new TextEncoder().encode(khai))).subarray(0, 4), ...tri.map(v => X.soByte(typeof v === "string" ? so(v) : v, 32)));
return { MayAo, hopNgu, dichNguoc, loiGoi, TEN, GIA };
})();
if (typeof module !== "undefined") module.exports = MayAoJs;
