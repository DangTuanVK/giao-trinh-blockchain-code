// Nhiều lược đồ chữ ký cho trang chu-ky.html, theo minichain/duong_cong.py và ch15/lamport.py. Mã minh họa.
"use strict";
var KyNhieu = (() => {
const nd = typeof module !== "undefined";
const M = nd ? require("./minichain.js") : { sha256, sha512, noi, chu, tuByte, tachKhoa, kyEd, tinhLaiR, hex };
const V = nd ? require("./vi.js") : Vi, { K1, P256, nghich, b32, nen } = V;
const md = (x, m) => (x % m + m) % m;
const mu = (x, e, m) => { let r = 1n; for (x = md(x, m); e; e >>= 1n) { if (e & 1n) r = r * x % m; x = x * x % m; } return r; };
function nangX(E, x, le) {                  // điểm có hoành độ x và tung độ có tính chẵn lẻ cho trước
  const c = md(x ** 3n + E.a * x + E.b, E.p), y = mu(c, (E.p + 1n) / 4n, E.p);
  return y * y % E.p !== c ? null : [x, (y & 1n) === le ? y : E.p - y];
}
const giaiNen = (b, E) => nangX(E, M.tuByte(b.subarray(1)), BigInt(b[0] & 1));

function hmac256(k, m) {
  const a = new Uint8Array(64); a.set(k);
  return M.sha256(M.noi(a.map(x => x ^ 0x5c), M.sha256(M.noi(a.map(x => x ^ 0x36), m))));
}
function soK(n, d, h) {                     // nonce tất định theo RFC 6979
  const x = M.noi(b32(d), b32(M.tuByte(h) % n));
  let K = new Uint8Array(32), v = new Uint8Array(32).fill(1);
  for (const dau of [0, 1]) { K = hmac256(K, M.noi(v, [dau], x)); v = hmac256(K, v); }
  for (;;) {
    v = hmac256(K, v);
    const k = M.tuByte(v);
    if (k >= 1n && k < n) return k;
    K = hmac256(K, M.noi(v, [0])); v = hmac256(K, v);
  }
}
function ecdsaKy(E, d, h) {
  const k = soK(E.n, d, h), r = E.nhan(k)[0] % E.n, s = nghich(k, E.n) * (M.tuByte(h) + r * d) % E.n;
  return M.noi(b32(r), b32(s > E.n / 2n ? E.n - s : s));       // quy tắc s thấp
}
function ecdsaTinh(E, pk, h, ck) {          // hoành độ tính lại, null khi r hoặc s ngoài khoảng
  const r = M.tuByte(ck.subarray(0, 32)), s = M.tuByte(ck.subarray(32)), Q = giaiNen(pk, E);
  if (!r || !s || r >= E.n || s > E.n / 2n || !Q) return null;
  const w = nghich(s, E.n), X = E.cong(E.nhan(M.tuByte(h) * w % E.n), E.nhan(r * w % E.n, Q));
  return X && b32(X[0] % E.n);
}
const bamNhan = (nhan, m) => { const t = M.sha256(M.chu(nhan)); return M.sha256(M.noi(t, t, m)); };
function schnorrKy(d0, m, phu = new Uint8Array(32)) {          // BIP-340
  const n = K1.n, P = K1.nhan(d0), d = P[1] & 1n ? n - d0 : d0, px = b32(P[0]);
  const t = b32(d ^ M.tuByte(bamNhan("BIP0340/aux", phu))), k0 = M.tuByte(bamNhan("BIP0340/nonce", M.noi(t, px, m))) % n;
  const R = K1.nhan(k0), k = R[1] & 1n ? n - k0 : k0, rx = b32(R[0]);
  return M.noi(rx, b32((k + M.tuByte(bamNhan("BIP0340/challenge", M.noi(rx, px, m))) * d) % n));
}
function schnorrTinh(px, m, ck) {
  const n = K1.n, x = M.tuByte(px), P = x < K1.p ? nangX(K1, x, 0n) : null, s = M.tuByte(ck.subarray(32));
  if (!P || s >= n || M.tuByte(ck.subarray(0, 32)) >= K1.p) return null;
  const e = M.tuByte(bamNhan("BIP0340/challenge", M.noi(ck.subarray(0, 32), px, m))) % n, R = K1.cong(K1.nhan(s), K1.nhan(n - e, P));
  // tung độ lẻ bị từ chối ngay cả khi hoành độ trùng
  return R && !(R[1] & 1n && R[0] === M.tuByte(ck.subarray(0, 32))) ? b32(R[0]) : null;
}
// Lamport: vị trí i của mã băm, tính từ bit thấp nhất, chọn một trong hai nửa khóa
const bitH = (h, i) => h[31 - (i >> 3)] >> i % 8 & 1;
function lamportKhoa(hat) {
  const bm = []; for (let i = 0; i < 256; i++) for (const b of [0, 1]) bm.push(M.sha256(M.noi(hat, [i, b])));
  return { bm, pk: M.noi(...bm.map(x => M.sha256(x))) };
}
const lamportKy = (k, m) => { const h = M.sha256(m); return M.noi(...Array.from({ length: 256 }, (_, i) => k.bm[2 * i + bitH(h, i)])); };
function lamportTinh(pk, m, ck) {           // bit thứ i: nửa khóa công khai mà giá trị được mở khớp với
  const h = M.sha256(m), ra = new Uint8Array(32);
  for (let i = 0; i < 256; i++) {
    const x = M.hex(M.sha256(ck.subarray(32 * i, 32 * i + 32))), nua = b => M.hex(pk.subarray(64 * i + 32 * b, 64 * i + 32 * b + 32)) === x;
    if (nua(0) ? 0 : nua(1) ? 1 : 1 - bitH(h, i)) ra[31 - (i >> 3)] |= 1 << i % 8;
  }
  return ra;
}

const sha256d = m => M.sha256(M.sha256(m)), nua = (a, b) => [[a, 0, 32], [b, 32, 64]];
const ec = (E, bam) => ({ khoa: h => { const d = M.tuByte(h) % E.n; return { d, pk: nen(E.nhan(d)) }; },
  ky: (k, m) => ecdsaKy(E, k.d, bam(m)), tinh: (pk, m, ck) => [ck.subarray(0, 32), ecdsaTinh(E, pk, bam(m), ck)], phan: nua("r", "s"),
  nhan: ["r trong chữ ký", "Hoành độ của u₁G + u₂Q"], ngoai: "r hoặc s nằm ngoài khoảng cho phép" });
// khoa(hạt giống) -> { pk, … }; ky(khóa, m) -> chữ ký; tinh(pk, m, ck) -> [giá trị trong chữ ký, giá trị tính lại]
const DS = {
  ed25519: { ten: "Ed25519", noi: "Solana, Stellar, minichain", bam: "SHA-512", toan: "logarit rời rạc trên edwards25519", khoa: h => { const k = M.tachKhoa(h); return { ...k, pk: k.A }; },
    ky: (k, m) => M.kyEd(k, m), tinh: (pk, m, ck) => [ck.subarray(0, 32), M.tinhLaiR(pk, m, ck)], phan: nua("R", "S"), nhan: ["R trong chữ ký", "S·B − h·A tính lại"], ngoai: "S nằm ngoài khoảng cho phép" },
  btc: { ten: "ECDSA secp256k1, băm SHA-256 hai lần", noi: "Bitcoin", bam: "SHA-256 hai lần", toan: "logarit rời rạc trên secp256k1", ...ec(K1, sha256d) },
  eth: { ten: "ECDSA secp256k1, băm Keccak-256", noi: "Ethereum", bam: "Keccak-256", toan: "logarit rời rạc trên secp256k1", ...ec(K1, V.keccak256) },
  bip340: { ten: "Schnorr BIP-340", noi: "Bitcoin Taproot", bam: "SHA-256 có nhãn", toan: "logarit rời rạc trên secp256k1", khoa: h => { const d = M.tuByte(h) % K1.n; return { d, pk: b32(K1.nhan(d)[0]) }; },
    ky: (k, m) => schnorrKy(k.d, m), tinh: (pk, m, ck) => [ck.subarray(0, 32), schnorrTinh(pk, m, ck)], phan: nua("r", "s"), nhan: ["r trong chữ ký", "Hoành độ của sG − eP"], ngoai: "s nằm ngoài khoảng cho phép hoặc điểm tính lại không hợp lệ" },
  p256: { ten: "ECDSA P-256, băm SHA-256", noi: "Fabric", bam: "SHA-256", toan: "logarit rời rạc trên P-256", ...ec(P256, m => M.sha256(m)) },
  lamport: { ten: "Lamport, chỉ dùng hàm băm", noi: "Chưa nền tảng nào trong sách dùng trực tiếp", bam: "SHA-256", toan: "tìm tiền ảnh của hàm băm", luongTu: true, khoa: lamportKhoa, ky: lamportKy, tinh: (pk, m, ck) => [M.sha256(m), lamportTinh(pk, m, ck)],
    phan: [["Giá trị mở thứ 0", 0, 32], ["Giá trị mở thứ 1", 32, 64]], nhan: ["Mã băm của thông điệp", "Bit đọc từ các giá trị được mở"], ngoai: "" },
};
return { DS, ecdsaKy, schnorrKy, soK, hmac256 };
})();
if (typeof module !== "undefined") module.exports = KyNhieu;
