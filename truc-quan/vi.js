// Tạo khóa, cụm từ và địa chỉ ví cho trang vi.html, theo minichain/vi.py và ch03/dia_chi.py.
// Mã minh họa, không dùng để bảo vệ tài sản.
"use strict";
(() => {
const nd = typeof module !== "undefined";
const M = nd ? require("./minichain.js") : { hex, tuHex, chu, noi, soByte, tuByte, sha256, sha512, tachKhoa };
const TU = nd ? require("./tu-bip39.js") : TU_BIP39;
const sha256d = b => M.sha256(M.sha256(b));

// --- Keccak-256 ---
const M64 = (1n << 64n) - 1n, quay = (x, k) => (x << k | x >> 64n - k) & M64;
const VONG = (() => {                       // hằng số vòng sinh bằng thanh ghi dịch 8 bit
  const r = []; let s = 1;
  for (let i = 0; i < 24; i++) {
    let h = 0n;
    for (let j = 0; j < 7; j++) {
      if (s & 1) h |= 1n << BigInt((1 << j) - 1);
      s = s & 0x80 ? (s << 1 ^ 0x71) & 0xff : s << 1;
    }
    r.push(h);
  }
  return r;
})();
function keccak256(m) {
  const p = new Uint8Array(Math.floor(m.length / 136 + 1) * 136);
  p.set(m); p[m.length] ^= 1; p[p.length - 1] ^= 0x80;
  let a = new Array(25).fill(0n);
  for (let o = 0; o < p.length; o += 136) {
    for (let i = 0; i < 17; i++) a[i] ^= M.tuByte(p.slice(o + 8 * i, o + 8 * i + 8).reverse());
    for (const rc of VONG) {
      const c = [0, 1, 2, 3, 4].map(x => a[x] ^ a[x + 5] ^ a[x + 10] ^ a[x + 15] ^ a[x + 20]);
      a = a.map((v, i) => v ^ c[(i + 4) % 5] ^ quay(c[(i + 1) % 5], 1n));
      let x = 1, y = 0, t = a[1];
      for (let s = 1; s < 25; s++) {
        [x, y] = [y, (2 * x + 3 * y) % 5];
        const u = a[x + 5 * y]; a[x + 5 * y] = quay(t, BigInt(s * (s + 1) / 2 % 64)); t = u;
      }
      a = a.map((v, i) => v ^ (~a[i - i % 5 + (i + 1) % 5] & M64 & a[i - i % 5 + (i + 2) % 5]));
      a[0] ^= rc;
    }
  }
  return M.noi(...a.slice(0, 4).map(v => M.soByte(v, 8).reverse()));
}

// --- RIPEMD-160 ---
const R1 = [...Array(16).keys()], RO = [7, 4, 13, 1, 10, 6, 15, 3, 12, 0, 9, 5, 2, 14, 11, 8];
const day = r => { const d = [r]; for (let i = 0; i < 4; i++) d.push(d[i].map(x => RO[x])); return d.flat(); };
const CHI = [day(R1), day(R1.map(i => (9 * i + 5) % 16))];
const DICH = ["befc5879bdef6798768db97f7cf9b7dcbd67e9dfe8d65c75bcefef989e56865c9f5b68dc5cdeb856",
  "899bdff5778beec69df7c89b77c76fdb97fb866ecd5edd75f58bee6e69c9c5f885c9c5e68d65fdbb"];
function ripemd160(m, theoDoi) {
  const n = Math.ceil((m.length + 9) / 64) * 64, d = new Uint8Array(n);
  d.set(m); d[m.length] = 0x80; d.set(M.soByte(m.length * 8, 8).reverse(), n - 8);
  const q = (x, k) => x << k | x >>> 32 - k;
  const F = [(x, y, z) => x ^ y ^ z, (x, y, z) => x & y | ~x & z, (x, y, z) => (x | ~y) ^ z, (x, y, z) => x & z | y & ~z, (x, y, z) => x ^ (y | ~z)];
  const K = [[0, 0x5a827999, 0x6ed9eba1, 0x8f1bbcdc, 0xa953fd4e], [0x50a28be6, 0x5c4dd124, 0x6d703ef3, 0x7a6d76e9, 0]];
  let h = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476, 0xc3d2e1f0];
  for (let o = 0; o < n; o += 64) {
    const w = R1.map(i => d[o + 4 * i] | d[o + 4 * i + 1] << 8 | d[o + 4 * i + 2] << 16 | d[o + 4 * i + 3] << 24);
    const vet = [[], []];                     // hai nhánh chạy song song, ghi trạng thái sau mỗi bước
    const kq = [0, 1].map(v => {
      let [a, b, c, e4, e] = h;
      for (let i = 0; i < 80; i++) {
        const j = i >> 4;
        const t = q(a + F[v ? 4 - j : j](b, c, e4) + w[CHI[v][i]] + K[v][j] | 0, parseInt(DICH[v][i], 16)) + e | 0;
        a = e; e = e4; e4 = q(c, 10); c = b; b = t;
        if (theoDoi) vet[v].push([a, b, c, e4, e]);
      }
      return [a, b, c, e4, e];
    });
    if (theoDoi) { theoDoi([...h, ...h]); vet[0].forEach((x, i) => theoDoi([...x, ...vet[1][i]])); }
    h = h.map((_, i) => h[(i + 1) % 5] + kq[0][(i + 2) % 5] + kq[1][(i + 3) % 5] | 0);
  }
  return Uint8Array.from({ length: 20 }, (_, i) => h[i >> 2] >>> 8 * (i % 4));
}

// --- đường cong y^2 = x^3 + ax + b ---
const md = (x, m) => (x % m + m) % m;
function nghich(x, m) {
  let [a, b, u, v] = [md(x, m), m, 1n, 0n];
  while (a) { const t = b / a; [a, b] = [b - t * a, a]; [u, v] = [v - t * u, u]; }
  return md(v, m);
}
class Cong {
  constructor(p, a, b, x, y, n) { Object.assign(this, { p, a, b, n, G: [x, y] }); }
  cong(P, Q) {
    if (!P || !Q) return P || Q;
    const p = this.p, [x1, y1] = P, [x2, y2] = Q;
    if (x1 === x2 && (y1 + y2) % p === 0n) return null;
    const k = x1 === x2 ? md((3n * x1 * x1 + this.a) * nghich(2n * y1, p), p) : md((y2 - y1) * nghich(x2 - x1, p), p);
    const x = md(k * k - x1 - x2, p);
    return [x, md(k * (x1 - x) - y1, p)];
  }
  nhan(k, P = this.G) {
    let r = null;
    for (; k > 0n; k >>= 1n) { if (k & 1n) r = this.cong(r, P); P = this.cong(P, P); }
    return r;
  }
}
const K1 = new Cong(2n ** 256n - 2n ** 32n - 977n, 0n, 7n,
  0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798n, 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8n,
  0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141n);
const P256 = new Cong(2n ** 256n - 2n ** 224n + 2n ** 192n + 2n ** 96n - 1n, -3n,
  0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604Bn,
  0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296n, 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5n,
  0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551n);
const b32 = x => M.soByte(x, 32);
const nen = Q => M.noi([2 + Number(Q[1] & 1n)], b32(Q[0]));

// --- mã hóa thành văn bản ---
const C58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz", C32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l", CB = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
function base58(b) {
  let so = M.tuByte(b), s = "";
  for (; so; so /= 58n) s = C58[Number(so % 58n)] + s;
  return "1".repeat(b.findIndex(x => x)) + s;
}
function giai58(s) {
  let so = 0n;
  for (const c of s) { const i = C58.indexOf(c); if (i < 0) return null; so = so * 58n + BigInt(i); }
  const h = so ? so.toString(16) : "", khong = s.match(/^1*/)[0].length;
  return M.noi(new Uint8Array(khong), M.tuHex(h.length % 2 ? "0" + h : h));
}
function nhom5(b) {
  let bit = Array.from(b, x => x.toString(2).padStart(8, "0")).join("");
  bit += "0".repeat((5 - bit.length % 5) % 5);
  return bit.match(/.{5}/g).map(x => parseInt(x, 2));
}
function bch(ds) {
  const g = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3];
  let c = 1;
  for (const v of ds) { const cao = c >>> 25; c = (c & 0x1FFFFFF) << 5 ^ v; g.forEach((x, i) => { if (cao >> i & 1) c ^= x; }); }
  return c;
}
const moDau = d => [...[...d].map(c => c.charCodeAt(0) >> 5), 0, ...[...d].map(c => c.charCodeAt(0) & 31)];
function bech32(dau, pb, dl) {
  const so = [pb, ...nhom5(dl)], t = bch([...moDau(dau), ...so, 0, 0, 0, 0, 0, 0]) ^ (pb ? 0x2BC830A3 : 1);
  for (let i = 0; i < 6; i++) so.push(t >> 5 * (5 - i) & 31);
  return dau + "1" + so.map(v => C32[v]).join("");
}
function bech32Dung(s) {
  const i = s.lastIndexOf("1"), so = [...s.slice(i + 1)].map(c => C32.indexOf(c));
  return i > 0 && !so.includes(-1) && bch([...moDau(s.slice(0, i)), ...so]) === (so[0] ? 0x2BC830A3 : 1);
}
function crc16(b) {
  let c = 0;
  for (const x of b) { c ^= x << 8; for (let i = 0; i < 8; i++) c = (c & 0x8000 ? c << 1 ^ 0x1021 : c << 1) & 0xffff; }
  return c;
}
const base32 = b => nhom5(b).map(v => CB[v]).join("");
function strkeyDung(s) {
  if (!/^G[A-Z2-7]{55}$/.test(s)) return false;
  const bit = [...s].map(c => CB.indexOf(c).toString(2).padStart(5, "0")).join(""), b = Uint8Array.from(bit.match(/.{8}/g), x => parseInt(x, 2));
  return crc16(b.subarray(0, 33)) === (b[33] | b[34] << 8);
}
function eip55(b) {
  const c = M.hex(b), h = M.hex(keccak256(M.chu(c)));
  return "0x" + [...c].map((x, i) => parseInt(h[i], 16) >= 8 ? x.toUpperCase() : x).join("");
}

// --- BIP-39 và BIP-32 ---
const bitCua = b => Array.from(b, x => x.toString(2).padStart(8, "0")).join("");
function cumTu(entropy) {                   // trả về các nhóm 11 bit, chỉ số và từ
  const bit = bitCua(entropy) + bitCua(M.sha256(entropy)).slice(0, entropy.length / 4);
  return bit.match(/.{11}/g).map(x => ({ bit: x, so: parseInt(x, 2), tu: TU[parseInt(x, 2)] }));
}
function cumDung(ds) {
  const bit = ds.map(t => TU.indexOf(t).toString(2).padStart(11, "0")).join(""), n = bit.length * 32 / 33;
  const e = Uint8Array.from(bit.slice(0, n).match(/.{8}/g), x => parseInt(x, 2));
  return cumTu(e).every((x, i) => x.tu === ds[i]);
}
function hmac512(k, m) {
  if (k.length > 128) k = M.sha512(k);
  const a = new Uint8Array(128); a.set(k);
  return M.sha512(M.noi(a.map(x => x ^ 0x5c), M.sha512(M.noi(a.map(x => x ^ 0x36), m))));
}
async function hatGiong(cum, matKhau = "") {     // PBKDF2-HMAC-SHA512, 2048 vòng
  const mk = M.chu(cum.normalize("NFKD")), muoi = M.chu(("mnemonic" + matKhau).normalize("NFKD"));
  const c = globalThis.crypto && globalThis.crypto.subtle;
  if (c) {
    const k = await c.importKey("raw", mk, "PBKDF2", false, ["deriveBits"]);
    return new Uint8Array(await c.deriveBits({ name: "PBKDF2", hash: "SHA-512", salt: muoi, iterations: 2048 }, k, 512));
  }
  let u = hmac512(mk, M.noi(muoi, [0, 0, 0, 1])); const r = u.slice();
  for (let i = 1; i < 2048; i++) { u = hmac512(mk, u); r.forEach((x, j) => { r[j] = x ^ u[j]; }); }
  return r;
}
const cat = I => ({ d: M.tuByte(I.subarray(0, 32)), c: I.subarray(32) });
const khoaGoc = S => cat(hmac512(M.chu("Bitcoin seed"), S));
function con(cha, i, cung) {
  const dl = cung ? M.noi([0], b32(cha.d)) : nen(K1.nhan(cha.d));
  const x = cat(hmac512(cha.c, M.noi(dl, M.soByte(i + (cung ? 2 ** 31 : 0), 4))));
  return { d: (x.d + cha.d) % K1.n, c: x.c };
}
function theoDuong(S, duong) {              // trả về mọi nút trên đường từ gốc
  const r = [khoaGoc(S)];
  for (const p of duong.split("/").slice(1)) r.push(con(r[r.length - 1], parseInt(p, 10), p.endsWith("'")));
  return r;
}

// --- từ khóa bí mật 32 byte tới địa chỉ: các bước, địa chỉ chia thành [đầu, dữ liệu, tổng kiểm] ---
const KIEU = {
  p2wpkh: { ten: "Bitcoin (bc1q)", duong: "m/84'/0'/0'/0" }, p2tr: { ten: "Bitcoin Taproot (bc1p)", duong: "m/86'/0'/0'/0" },
  p2pkh: { ten: "Bitcoin đời đầu (1…)", duong: "m/44'/0'/0'/0" }, eth: { ten: "Ethereum", duong: "m/44'/60'/0'/0" },
  sol: { ten: "Solana" }, xlm: { ten: "Stellar" }, fabric: { ten: "Fabric" }, mini: { ten: "minichain" },
};
function taoDiaChi(kieu, bm) {
  const { hex } = M, b = [["Khóa bí mật", hex(bm), "Dãy 32 byte ngẫu nhiên. Ai có dãy này thì tiêu được tiền."]];
  const them = (...x) => b.push(x), d = M.tuByte(bm);
  if (["p2wpkh", "p2tr", "p2pkh", "eth"].includes(kieu)) {
    const Q = K1.nhan(d);
    if (kieu === "eth") {
      const xy = M.noi(b32(Q[0]), b32(Q[1])), h = keccak256(xy), dc = eip55(h.subarray(12));
      them("Khóa công khai", hex(xy), "Điểm Q = dG trên secp256k1, ghi đủ hai tọa độ, 64 byte.");
      them("Keccak-256", hex(h), "Băm 64 byte tọa độ thành 32 byte.");
      them("Lấy 20 byte cuối", hex(h.subarray(12)), "Phần này là địa chỉ. 12 byte đầu được lược bỏ.");
      them("Viết hoa theo ERC-55", dc, "Chữ cái viết hoa hay viết thường được quyết định bởi Keccak-256 của chính địa chỉ, tạo thành tổng kiểm.");
      return { buoc: b, diaChi: dc, phan: ["0x", dc.slice(2), ""] };
    }
    them("Khóa công khai", hex(nen(Q)), "Điểm Q = dG trên secp256k1 ở dạng nén: một byte cho tính chẵn lẻ của tung độ, 32 byte hoành độ.");
    if (kieu === "p2tr") {
      const x = b32(Q[0]), nhan = M.sha256(M.chu("TapTweak")), t = M.sha256(M.noi(nhan, nhan, x));
      const y = Q[1] & 1n ? K1.p - Q[1] : Q[1], Q2 = K1.cong([Q[0], y], K1.nhan(M.tuByte(t))), dc = bech32("bc", 1, b32(Q2[0]));
      them("Tính t", hex(t), "Băm có nhãn “TapTweak” của hoành độ. Cây điều kiện chi để trống.");
      them("Tinh chỉnh khóa", hex(b32(Q2[0])), "Hoành độ của Q′ = Q + tG, 32 byte.");
      them("Bech32m", dc, "Thêm phần đầu bc1p và sáu ký tự tổng kiểm.");
      return { buoc: b, diaChi: dc, phan: ["bc1p", dc.slice(4, -6), dc.slice(-6)] };
    }
    const s = M.sha256(nen(Q)), h = ripemd160(s);
    them("SHA-256", hex(s), "Lớp băm thứ nhất, 32 byte.");
    them("RIPEMD-160", hex(h), "Lớp băm thứ hai rút còn 20 byte.");
    if (kieu === "p2wpkh") {
      const dc = bech32("bc", 0, h);
      them("Bech32", dc, "Thêm phần đầu bc1q, viết bằng bảng 32 ký tự và thêm sáu ký tự tổng kiểm.");
      return { buoc: b, diaChi: dc, phan: ["bc1q", dc.slice(4, -6), dc.slice(-6)] };
    }
    const v = M.noi([0], h), k = sha256d(v).subarray(0, 4), dc = base58(M.noi(v, k));
    them("Thêm loại và tổng kiểm", hex(M.noi(v, k)), "Byte 00 ở đầu chỉ loại địa chỉ, 4 byte cuối là tổng kiểm lấy từ SHA-256 hai lần.");
    them("Base58", dc, "Viết bằng bảng 58 ký tự, không có 0, O, I, l.");
    return { buoc: b, diaChi: dc, phan: ["1", dc.slice(1), ""] };
  }
  if (kieu === "fabric") {
    const Q = P256.nhan(d), v = M.noi([4], b32(Q[0]), b32(Q[1])), s = hex(M.sha256(v));
    them("Khóa công khai", hex(v), "Điểm trên đường cong P-256, ghi đủ hai tọa độ.");
    them("SHA-256", s, "Giá trị SKI, dùng để tìm khóa trong kho khóa của nút. Fabric không có địa chỉ suy từ khóa: định danh gửi trong giao dịch là chứng thư X.509 do tổ chức cấp.");
    return { buoc: b, diaChi: s, phan: ["", s, ""] };
  }
  const { a, A } = M.tachKhoa(bm);
  them("Tách khóa bằng SHA-512", hex(b32(a)), "Nửa đầu của mã băm được chỉnh vài bit thành số nguyên a. Nửa sau dùng để sinh nonce khi ký.");
  them("Khóa công khai", hex(A), "Điểm A = aB trên edwards25519, dạng nén 32 byte.");
  if (kieu === "sol") {
    const dc = base58(A);
    them("Base58", dc, "Viết thẳng khóa công khai, không băm và không có tổng kiểm.");
    return { buoc: b, diaChi: dc, phan: ["", dc, ""] };
  }
  if (kieu === "xlm") {
    const v = M.noi([48], A), c = crc16(v), w = M.noi(v, [c & 255, c >> 8]), dc = base32(w);
    them("Thêm loại và CRC16", hex(w), "Byte 30 ở đầu khiến địa chỉ bắt đầu bằng chữ G. Hai byte cuối là tổng kiểm.");
    them("Base32", dc, "Viết bằng bảng 32 ký tự, dài 56 ký tự.");
    return { buoc: b, diaChi: dc, phan: ["G", dc.slice(1, -3), dc.slice(-3)] };
  }
  const h = M.sha256(M.noi(M.chu("dia chi:"), A)), dc = hex(h.subarray(0, 20));
  them("SHA-256 có nhãn", hex(h), "Băm chuỗi “dia chi:” nối với khóa công khai.");
  them("Lấy 20 byte đầu", dc, "Viết ở hệ 16, không có tổng kiểm.");
  return { buoc: b, diaChi: dc, phan: ["", dc, ""] };
}
// trả về [chấp nhận, lý do]
function kiemDiaChi(kieu, s) {
  const co = (d, t) => [d, d ? `${t} khớp.` : `${t} không khớp nên ví báo lỗi trước khi gửi.`];
  if (kieu === "p2wpkh" || kieu === "p2tr") return co(s.startsWith("bc1") && s.length === (kieu === "p2tr" ? 62 : 42) && bech32Dung(s), "Tổng kiểm 6 ký tự");
  if (kieu === "p2pkh") { const b = giai58(s); return co(!!b && b.length === 25 && M.hex(sha256d(b.subarray(0, 21)).subarray(0, 4)) === M.hex(b.subarray(21)), "Tổng kiểm 4 byte"); }
  if (kieu === "xlm") return co(strkeyDung(s), "CRC16");
  if (kieu === "eth") {
    if (!/^0x[0-9a-fA-F]{40}$/.test(s)) return [false, "Địa chỉ phải có 40 chữ số hệ 16 sau 0x."];
    if (s === s.toLowerCase()) return [true, "Địa chỉ viết toàn chữ thường nên không có tổng kiểm để so."];
    return co(eip55(M.tuHex(s.slice(2).toLowerCase())) === s, "Cách viết hoa theo ERC-55");
  }
  if (kieu === "sol") { const b = giai58(s); return b && b.length === 32 ? [true, "Đủ 32 byte. Solana không có tổng kiểm nên địa chỉ gõ sai vẫn có thể được chấp nhận."] : [false, "Dãy không giải mã được thành đúng 32 byte."]; }
  return /^[0-9a-f]{40}$/.test(s) ? [true, "Đúng 40 chữ số hệ 16. Minichain không có tổng kiểm nên không phát hiện được lỗi gõ."] : [false, "Địa chỉ phải có 40 chữ số hệ 16."];
}
const BANG = { p2wpkh: C32, p2tr: C32, p2pkh: C58, eth: "0123456789abcdefABCDEF", sol: C58, xlm: CB, mini: "0123456789abcdef" };
const ra = { TU, KIEU, BANG, keccak256, ripemd160, cumTu, cumDung, hatGiong, hmac512, theoDuong, con, taoDiaChi, kiemDiaChi, b32, K1, P256, nghich, nen };
if (nd) module.exports = ra; else window.Vi = ra;
})();
