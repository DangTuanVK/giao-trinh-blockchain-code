// Phần tính toán của trang mã băm và chữ ký số; dùng sha256 của minichain.js.
"use strict";
(() => {
const lib = typeof module !== "undefined" ? require("./minichain.js") : { sha256 };

// Trạng thái a..h của SHA-256: [0] ban đầu, [1..64] sau mỗi vòng, [65] mã băm.
// Chỉ dùng cho thông điệp một khối (tối đa 55 byte).
function vongSha(m) {
  const r = [], d = lib.sha256(m, x => r.push(x));
  r.push(Array.from({ length: 8 }, (_, i) =>
    d[4 * i] << 24 | d[4 * i + 1] << 16 | d[4 * i + 2] << 8 | d[4 * i + 3]));
  return r;
}
const demBit = x => { let n = 0; for (x >>>= 0; x; x &= x - 1) n++; return n; };
const khacBit = (a, b) => a.reduce((s, x, i) => s + demBit(x ^ b[i]), 0);

// Đường cong thu nhỏ của Chương 3: y^2 = x^3 + 7 theo mô-đun 43, bậc 31.
const p = 43, n = 31, G = [2, 12];
const md = (x, m) => (x % m + m) % m;
const nd = (x, m) => { for (let i = 1; i < m; i++) if (md(x * i, m) === 1) return i; };
function cong(a, b) {                       // null là điểm vô cực
  if (!a || !b) return a || b;
  if (a[0] === b[0] && md(a[1] + b[1], p) === 0) return null;
  const l = a[0] === b[0] ? 3 * a[0] * a[0] * nd(2 * a[1], p) : (b[1] - a[1]) * nd(b[0] - a[0], p);
  const x = md(md(l, p) ** 2 - a[0] - b[0], p);
  return [x, md(md(l, p) * (a[0] - x) - a[1], p)];
}
const nhan = (k, q = G) => { let r = null; for (let i = 0; i < k; i++) r = cong(r, q); return r; };

// Chữ ký Schnorr thu nhỏ, cùng quy ước với ch03/schnorr.py
const thachThuc = (R, Q, m) => lib.sha256(Uint8Array.of(R[0], Q[0], m))[31] % n;
function kyNho(d, k, m) {
  const Q = nhan(d), R = nhan(k), e = thachThuc(R, Q, m);
  return { Q, R, e, s: (k + e * d) % n };
}
function kiemNho(Q, m, R, s) {
  const e = thachThuc(R, Q, m), trai = nhan(s), phai = cong(R, nhan(e, Q));
  return { e, trai, phai, dung: String(trai) === String(phai) };
}
// ECDSA thu nhỏ, chưa áp dụng quy tắc s thấp, cùng quy ước với ch03/ecdsa_nho.py; null khi r = 0 hoặc s = 0
function kyEcNho(d, k, z) {
  const Q = nhan(d), R = nhan(k), r = R[0] % n, s = md(nd(k, n) * (z + r * d), n);
  return r && s ? { Q, R, r, s } : null;
}
function kiemEcNho(Q, z, r, s) {
  const w = nd(s, n), u1 = z * w % n, u2 = r * w % n, A = nhan(u1), B = nhan(u2, Q), X = cong(A, B);
  return { w, u1, u2, A, B, X, dung: !!X && X[0] % n === r };
}
function timKhoaEc(z1, s1, z2, s2, r) { const k = md((z1 - z2) * nd(md(s1 - s2, n), n), n); return { k, d: md((s1 * k - z1) * nd(r, n), n) }; }
const timKhoa = (a, b) => md((a.s - b.s) * nd(a.e - b.e, n), n);   // hai chữ ký cùng k

const ra = { vongSha, demBit, khacBit, NHO: { p, n, G, cong, nhan }, kyNho, kiemNho, timKhoa, kyEcNho, kiemEcNho, timKhoaEc };
if (typeof module !== "undefined") module.exports = ra; else window.MatMa = ra;
})();
