// Nhiều hàm băm cho trang bam.html, kèm vết trạng thái sau từng vòng. Mã minh họa.
"use strict";
var BamNhieu = (() => {
const nd = typeof module !== "undefined";
const M = nd ? require("./minichain.js") : { sha256, sha512 };
const { ripemd160 } = nd ? require("./vi.js") : Vi;
const quayT = (x, k) => x << k | x >>> 32 - k;
const doc32 = (b, i, le) => le ? b[i] | b[i + 1] << 8 | b[i + 2] << 16 | b[i + 3] << 24 : b[i] << 24 | b[i + 1] << 16 | b[i + 2] << 8 | b[i + 3];
const ghi32 = (h, n, le) => Uint8Array.from({ length: n }, (_, i) => h[i >> 2] >>> (le ? 8 * (i % 4) : 24 - 8 * (i % 4)));
function demMD(m, le) {                     // đệm kiểu Merkle–Damgård, khối 64 byte
  const n = Math.ceil((m.length + 9) / 64) * 64, d = new Uint8Array(n), bit = m.length * 8;
  d.set(m); d[m.length] = 0x80;
  for (let i = 0; i < 4; i++) d[le ? n - 8 + i : n - 1 - i] = bit >>> 8 * i;
  return d;
}

function md5(m, vet) {
  const d = demMD(m, true), h = [0x67452301, 0xefcdab89 | 0, 0x98badcfe | 0, 0x10325476], S = [[7, 12, 17, 22], [5, 9, 14, 20], [4, 11, 16, 23], [6, 10, 15, 21]];
  for (let o = 0; o < d.length; o += 64) {
    let [a, b, c, e] = h;
    if (vet) vet([...h]);
    for (let i = 0; i < 64; i++) {
      const v = i >> 4, f = [b & c | ~b & e, e & b | ~e & c, b ^ c ^ e, c ^ (b | ~e)][v], g = [i, 5 * i + 1, 3 * i + 5, 7 * i][v] % 16;
      const t = b + quayT(a + f + Math.floor(Math.abs(Math.sin(i + 1)) * 2 ** 32) + doc32(d, o + 4 * g, true) | 0, S[v][i % 4]) | 0;
      a = e; e = c; c = b; b = t;
      if (vet) vet([a, b, c, e]);
    }
    [a, b, c, e].forEach((x, i) => { h[i] = h[i] + x | 0; });
  }
  return ghi32(h, 16, true);
}
function sha1(m, vet) {
  const d = demMD(m), h = [0x67452301, 0xefcdab89 | 0, 0x98badcfe | 0, 0x10325476, 0xc3d2e1f0 | 0];
  for (let o = 0; o < d.length; o += 64) {
    const w = Array.from({ length: 16 }, (_, i) => doc32(d, o + 4 * i));
    for (let i = 16; i < 80; i++) w.push(quayT(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1));
    let [a, b, c, e4, e] = h;
    if (vet) vet([...h]);
    for (let i = 0; i < 80; i++) {
      const v = Math.floor(i / 20), f = v === 0 ? b & c | ~b & e4 : v === 2 ? b & c | b & e4 | c & e4 : b ^ c ^ e4;
      const t = quayT(a, 5) + f + e + [0x5a827999, 0x6ed9eba1, 0x8f1bbcdc, 0xca62c1d6][v] + w[i] | 0;
      e = e4; e4 = c; c = quayT(b, 30); b = a; a = t;
      if (vet) vet([a, b, c, e4, e]);
    }
    [a, b, c, e4, e].forEach((x, i) => { h[i] = h[i] + x | 0; });
  }
  return ghi32(h, 20);
}

// --- Keccak-f[1600]: mỗi làn 64 bit chia thành hai nửa 32 bit [thấp, cao] ---
const HANG = (() => {                       // hằng số vòng từ thanh ghi dịch 8 bit
  const r = []; let s = 1;
  for (let i = 0; i < 24; i++) {
    const h = [0, 0];
    for (let j = 0; j < 7; j++) {
      const k = (1 << j) - 1;
      if (s & 1) h[k >> 5] |= 1 << k % 32;
      s = s & 0x80 ? (s << 1 ^ 0x71) & 0xff : s << 1;
    }
    r.push(h);
  }
  return r;
})();
const LAN = []; { let x = 1, y = 0; for (let s = 1; s < 25; s++) { [x, y] = [y, (2 * x + 3 * y) % 5]; LAN.push([x + 5 * y, s * (s + 1) / 2 % 64]); } }
function botBien(m, phanBiet, vet) {        // tốc độ 136 byte, đầu ra 32 byte
  const p = new Uint8Array(Math.floor(m.length / 136 + 1) * 136), a = new Int32Array(50), c = new Int32Array(10);
  p.set(m); p[m.length] ^= phanBiet; p[p.length - 1] ^= 0x80;
  for (let o = 0; o < p.length; o += 136) {
    for (let i = 0; i < 34; i++) a[i] ^= doc32(p, o + 4 * i, true);
    if (vet) vet([...a]);
    for (const rc of HANG) {
      for (let i = 0; i < 10; i++) c[i] = a[i] ^ a[i + 10] ^ a[i + 20] ^ a[i + 30] ^ a[i + 40];
      for (let x = 0; x < 5; x++) {
        const t = 2 * ((x + 4) % 5), s = 2 * ((x + 1) % 5), lo = c[t] ^ (c[s] << 1 | c[s + 1] >>> 31), hi = c[t + 1] ^ (c[s + 1] << 1 | c[s] >>> 31);
        for (let y = 0; y < 50; y += 10) { a[2 * x + y] ^= lo; a[2 * x + 1 + y] ^= hi; }
      }
      let lo = a[2], hi = a[3];
      for (const [j, k] of LAN) {
        const u = a[2 * j], v = a[2 * j + 1], n = k % 32, [p0, p1] = k < 32 ? [lo, hi] : [hi, lo];
        a[2 * j] = n ? p0 << n | p1 >>> 32 - n : p0; a[2 * j + 1] = n ? p1 << n | p0 >>> 32 - n : p1;
        lo = u; hi = v;
      }
      for (let y = 0; y < 50; y += 10) {
        for (let i = 0; i < 10; i++) c[i] = a[y + i];
        for (let i = 0; i < 10; i++) a[y + i] = c[i] ^ ~c[(i + 2) % 10] & c[(i + 4) % 10];
      }
      a[0] ^= rc[0]; a[1] ^= rc[1];
      if (vet) vet([...a]);
    }
  }
  return ghi32(a, 32, true);
}

// --- BLAKE3, thông điệp tối đa một đoạn 1024 byte ---
const IV = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19].map(x => x | 0);
const DOI = [2, 6, 3, 10, 7, 0, 4, 13, 1, 11, 12, 5, 9, 14, 15, 8];
const CHEO = [[0, 4, 8, 12], [1, 5, 9, 13], [2, 6, 10, 14], [3, 7, 11, 15], [0, 5, 10, 15], [1, 6, 11, 12], [2, 7, 8, 13], [3, 4, 9, 14]];
function blake3(m, vet) {
  if (m.length > 1024) throw Error("chỉ hỗ trợ tối đa 1024 byte");
  const so = Math.max(1, Math.ceil(m.length / 64));
  let h = IV.slice();
  for (let b = 0; b < so; b++) {
    const kh = new Uint8Array(64), ph = m.subarray(64 * b, 64 * b + 64); kh.set(ph);
    let w = Array.from({ length: 16 }, (_, i) => doc32(kh, 4 * i, true));
    const v = [...h, ...IV.slice(0, 4), 0, 0, ph.length, (b === 0 ? 1 : 0) | (b === so - 1 ? 2 | 8 : 0)];
    const q = (x, k) => x >>> k | x << 32 - k;
    if (vet) vet([...v]);
    for (let r = 0; r < 7; r++) {
      CHEO.forEach(([a, b2, c, d], i) => {
        v[a] = v[a] + v[b2] + w[2 * i] | 0; v[d] = q(v[d] ^ v[a], 16); v[c] = v[c] + v[d] | 0; v[b2] = q(v[b2] ^ v[c], 12);
        v[a] = v[a] + v[b2] + w[2 * i + 1] | 0; v[d] = q(v[d] ^ v[a], 8); v[c] = v[c] + v[d] | 0; v[b2] = q(v[b2] ^ v[c], 7);
      });
      w = DOI.map(i => w[i]);
      if (vet) vet([...v]);
    }
    h = h.map((_, i) => v[i] ^ v[i + 8]);
  }
  return ghi32(h, 32, true);
}

const doiNua = f => x => f(x.map((_, i) => x[i ^ 1]));      // làn 64 bit viết nửa cao trước
const tach64 = f => x => f(x.flatMap(v => [Number(v >> 32n) | 0, Number(v & 0xffffffffn) | 0]));
// f(m, vet): vet nhận trạng thái (dãy từ 32 bit); toiDa: số byte lớn nhất còn nằm trong một khối
const DS = {
  sha256: { ten: "SHA-256", f: (m, v) => M.sha256(m, v), toiDa: 55, vong: 64, ra: 256, dung: "Solana, Stellar, Fabric; cây Merkle của sách", at: "Chưa có tấn công thực tế" },
  sha256d: { ten: "SHA-256 hai lần", f: (m, v) => M.sha256(M.sha256(m, v), v), toiDa: 55, vong: 128, ra: 256, dung: "Mã khối và mã giao dịch của Bitcoin", at: "Như SHA-256, chặn thêm phép kéo dài độ dài" },
  keccak: { ten: "Keccak-256", f: (m, v) => botBien(m, 1, v && doiNua(v)), toiDa: 135, vong: 24, ra: 256, dung: "Ethereum: mã giao dịch, địa chỉ, trạng thái", at: "Chưa có tấn công thực tế" },
  sha3: { ten: "SHA3-256", f: (m, v) => botBien(m, 6, v && doiNua(v)), toiDa: 135, vong: 24, ra: 256, dung: "Chuẩn FIPS 202; chỉ khác Keccak-256 ở byte đệm", at: "Chưa có tấn công thực tế" },
  blake3: { ten: "BLAKE3", f: blake3, toiDa: 64, vong: 7, ra: 256, dung: "Cam kết trạng thái của Solana", at: "Chưa có tấn công thực tế" },
  sha512: { ten: "SHA-512", f: (m, v) => M.sha512(m, v && tach64(v)), toiDa: 111, vong: 80, ra: 512, dung: "Bên trong Ed25519 và ví phân cấp", at: "Chưa có tấn công thực tế" },
  ripemd: { ten: "RIPEMD-160", f: (m, v) => ripemd160(m, v), toiDa: 55, vong: 80, ra: 160, dung: "Địa chỉ Bitcoin, sau một lớp SHA-256", at: "Va chạm cần khoảng 2⁸⁰ phép băm do đầu ra ngắn" },
  sha1: { ten: "SHA-1", f: sha1, toiDa: 55, vong: 80, ra: 160, dung: "Không dùng cho sổ cái mới", at: "Đã có va chạm từ năm 2017", hong: true },
  md5: { ten: "MD5", f: md5, toiDa: 55, vong: 64, ra: 128, dung: "Không dùng cho sổ cái", at: "Va chạm tạo được trên máy tính cá nhân", hong: true },
};
const tuTu = b => Array.from({ length: b.length / 4 }, (_, i) => doc32(b, 4 * i));
function vet(ten, m) {                      // mọi trạng thái, cuối cùng là mã băm
  const r = [], d = DS[ten].f(m, x => r.push(x));
  return [...r, tuTu(d)];
}
const bam = (ten, m) => DS[ten].f(m);

// hai thông điệp 128 byte khác nhau sáu bit, cùng mã MD5
const VA_CHAM = ["d131dd02c5e6eec4693d9a0698aff95c2fcab58712467eab4004583eb8fb7f8955ad340609f4b30283e488832571415a085125e8f7cdc99fd91dbdf280373c5bd8823e3156348f5bae6dacd436c919c6dd53e2b487da03fd02396306d248cda0e99f33420f577ee8ce54b67080a80d1ec69821bcb6a8839396f9652b6ff72a70",
  "d131dd02c5e6eec4693d9a0698aff95c2fcab50712467eab4004583eb8fb7f8955ad340609f4b30283e4888325f1415a085125e8f7cdc99fd91dbd7280373c5bd8823e3156348f5bae6dacd436c919c6dd53e23487da03fd02396306d248cda0e99f33420f577ee8ce54b67080280d1ec69821bcb6a8839396f965ab6ff72a70"];
return { DS, bam, vet, tuTu, VA_CHAM };
})();
if (typeof module !== "undefined") module.exports = BamNhieu;
