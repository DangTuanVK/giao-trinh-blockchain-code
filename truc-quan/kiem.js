// So bản JavaScript với kết quả của Python: node truc-quan/kiem.js (chạy từ code/)
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const { hex, chu, sha256, sha512, Khoa, GiaoDich, Chuoi, Mang, Nut } = require("./minichain.js");

for (const n of [0, 1, 55, 56, 111, 112, 200]) {
  const m = chu("a".repeat(n));
  for (const [t, f] of [["sha256", sha256], ["sha512", sha512]])
    if (hex(f(m)) !== crypto.createHash(t).update(m).digest("hex")) throw Error(t + " " + n);
}

const [an, binh, chi, tho] = ["An", "Bình", "Chi", "thợ"].map(t => new Khoa(t));
const SO = { [an.diaChi]: 100, [binh.diaChi]: 20, [chi.diaChi]: 0 };
const m = new Mang(), ra = [], in_ = s => ra.push(s);
const nut = [["A", "B"], ["B", "AC"], ["C", "B"]].map(([t, ke]) =>
  new Nut(m, t, new Chuoi(SO), [...ke]));
const [A, B, C] = nut;
const soDu = c => [an, binh, chi, tho].map(k => (c.tt.tk.get(k.diaChi) || [0])[0]);
const inNut = nhan => {
  in_(`t = ${m.t}: ${nhan}`);
  for (const n of nut)
    in_(`  ${n.ten}: cao ${n.chuoi.cao()}, đỉnh ${n.chuoi.dinh.slice(0, 6)}, `
      + `An, Bình, Chi, thợ = [${soDu(n.chuoi).join(", ")}]`);
};
const g1 = GiaoDich.ky(an, 0, binh.diaChi, 30, 1), g2 = GiaoDich.ky(an, 1, chi.diaChi, 5, 1);
const g3 = GiaoDich.ky(binh, 0, chi.diaChi, 10, 2);
in_("vùng chờ của A: " + A.vungCho.them(g1));
m.chay(1000); A.tao(tho.diaChi); m.chay(1900);
inNut("khối 1 đã lan tới mọi nút");
m.cat = (a, b) => a === "A" || b === "A";
in_(`vùng chờ của A: ${A.vungCho.them(g2)} | của B: ${B.vungCho.them(g3)}`);
m.chay(2000); A.tao(tho.diaChi); m.chay(2100); B.tao(tho.diaChi);
m.chay(3000); B.tao(tho.diaChi); m.chay(3500);
inNut("đứt mạng, hai nhánh");
m.cat = () => false;
m.chay(4000); B.tao(tho.diaChi); m.chay(4900);
inNut("nối lại, B vừa tạo khối 4");
in_("nhật ký của A: [" + A.nhatKy.map(([t, k]) => `'${t}: ${k}'`).join(", ") + "]");
m.chay(5000); A.tao(tho.diaChi); m.chay(5900);
inNut("A đưa lại giao dịch bị gỡ vào khối 5");

// trang mã băm và chữ ký số: so với kết quả của Chương 2 và 3
const { vongSha, khacBit, NHO, kyNho, kiemNho, timKhoa } = require("./mat-ma.js");
const { kyEd, kiemEd } = require("./minichain.js");
const doc = f => fs.readFileSync(path.join(__dirname, "..", f), "utf8");
const can = (dung, ten) => { if (!dung) throw Error("lệch: " + ten); };
const tu = v => v.map(x => (x >>> 0).toString(16).padStart(8, "0")).join(" ");
const vong = vongSha(chu("abc")), vs = doc("ch02/ket-qua/vong_sha.txt");
for (const [i, nhan] of [[0, "đầu     "], [1, "sau  0  "], [2, "sau  1  "], [64, "sau 63  "], [65, "đầu ra  "]])
  can(vs.includes(nhan + tu(vong[i])), nhan);
can(doc("ch02/ket-qua/ham_bam.txt").includes("bit ra khác: " + khacBit(
  vongSha(chu("An trả Bình 70"))[65], vongSha(chu("An trả Bình 71"))[65]) + "\n"), "thác lũ");
const dcn = doc("ch03/ket-qua/duong_cong_nho.txt");
for (let i = 1; i < 31; i++) can(dcn.includes(`${i}G=(${NHO.nhan(i).join(", ")})`), i + "G");
can(NHO.nhan(31) === null, "31G");
const c1 = kyNho(7, 10, 17), c2 = kyNho(7, 10, 5);
can(doc("ch03/ket-qua/schnorr.txt").includes(`Q=(${c1.Q.join(", ")}) R=(${c1.R.join(", ")}) e=${c1.e} s=${c1.s};`), "Schnorr");
can(kiemNho(c1.Q, 17, c1.R, c1.s).dung && !kiemNho(c1.Q, 18, c1.R, c1.s).dung, "kiểm Schnorr");
can(timKhoa(c1, c2) === 7, "dùng lại k");
const ck = kyEd(an.hat, chu("a")), xau = ck.slice(); xau[40] ^= 1;
can(kiemEd(an.congKhai, chu("a"), ck) && !kiemEd(an.congKhai, chu("a"), xau)
  && !kiemEd(binh.congKhai, chu("a"), ck), "Ed25519");
console.log("mã băm và chữ ký: khớp kết quả Chương 2 và 3");

// mọi liên kết nội bộ phải trỏ tới tệp và thẻ có thật; mã id không trùng trong một trang
const html = Object.fromEntries(fs.readdirSync(__dirname).filter(f => f.endsWith(".html")).map(f => [f, doc("truc-quan/" + f)]));
for (const [f, s] of Object.entries(html)) {
  for (const [, l] of s.matchAll(/(?:href|src)="([^"$]+)"/g)) {
    if (/^https?:/.test(l)) continue;
    const [tep, the] = l.split("#");
    can(fs.existsSync(path.join(__dirname, tep)) && (!the || html[tep].includes(`id="${the}"`)), f + " -> " + l);
  }
  const id = [...s.matchAll(/ id="([^"$]+)"/g)].map(x => x[1]);
  can(new Set(id).size === id.length, "id trùng trong " + f + ": " + id.filter((x, i) => id.indexOf(x) !== i));
}
console.log("liên kết giữa các trang: đủ");

// trang kiến trúc: tệp, phương thức, số dòng và quan hệ phải có thật trong mã Python
const { PHAN, MO_DUN } = require("./kien-truc.js"), md = doc("phuluc/ket-qua/mo_dun.txt");
for (const p of Object.values(PHAN)) for (const h of p.ham) {
  const [lop, ham] = h.includes(".") ? h.split(".") : ["", h];
  const than = lop ? (doc("minichain/" + p.tep).split(new RegExp(`^class ${lop}\\b`, "m"))[1] || "").split(/\n\S/)[0] : doc("minichain/" + p.tep);
  can(than.includes(`def ${ham}(`), p.tep + " " + h);
}
for (const [t, v] of Object.entries(MO_DUN)) {
  const [, dong, dungMd] = md.match(new RegExp(`^  ${t} +(\\d+) dòng *(.*)$`, "m"));
  can(Number(dong) === v[0] && dungMd === v[2].join(", "), "mô-đun " + t);
}
console.log("kiến trúc: khớp mã Python");

const py = fs.readFileSync(path.join(__dirname, "../phuluc/ket-qua/ba_nut.txt"), "utf8").split("\n");
const lech = ra.filter((s, i) => s !== py[i]);
// trang tạo địa chỉ ví: so với kết quả của Chương 3 và thư viện của Node
async function kiemVi() {
  const V = require("./vi.js"), dc = doc("ch03/ket-qua/dia_chi.txt"), vp = doc("ch03/ket-qua/vi_phan_cap.txt");
  can(V.TU.join(" ") === doc("ch03/tu_bip39.txt").trim().split(/\s+/).join(" "), "danh sách từ");
  const k = new Uint8Array(32).fill(0x46);
  for (const [t, nhan] of [["p2pkh", "Bitcoin P2PKH : "], ["p2wpkh", "Bitcoin P2WPKH: "], ["p2tr", "Bitcoin P2TR  : "],
    ["eth", "Ethereum      : "], ["sol", "Solana        : "], ["xlm", "Stellar       : "], ["fabric", "Fabric, SKI   : "]]) {
    const x = V.taoDiaChi(t, k);
    can(dc.includes(nhan + x.diaChi + "\n") && x.phan.join("") === x.diaChi, t);
    can(t === "fabric" || V.kiemDiaChi(t, x.diaChi)[0], "kiểm " + t);
  }
  can(V.taoDiaChi("mini", sha256(chu("giao trinh:An"))).diaChi === an.diaChi, "minichain");
  const w = V.taoDiaChi("p2wpkh", k).diaChi;
  can(!V.kiemDiaChi("p2wpkh", w.slice(0, 10) + (w[10] === "q" ? "p" : "q") + w.slice(11))[0], "Bech32 sai một ký tự");
  can(vp.includes("7f...7f: " + V.cumTu(new Uint8Array(16).fill(0x7f)).map(x => x.tu).join(" ")), "BIP-39");
  const cum = V.cumTu(new Uint8Array(16)).map(x => x.tu), S = await V.hatGiong(cum.join(" "));
  can(vp.includes("00...00: " + cum.join(" ")) && V.cumDung(cum) && !V.cumDung([...cum.slice(0, 11), "zoo"]), "cụm từ");
  can(hex(S) === crypto.pbkdf2Sync(cum.join(" "), "mnemonic", 2048, 64, "sha512").toString("hex"), "PBKDF2");
  for (const [n, m] of [[20, 5], [200, 300]])
    can(hex(V.hmac512(new Uint8Array(n).fill(7), new Uint8Array(m)))
      === crypto.createHmac("sha512", Buffer.alloc(n, 7)).update(Buffer.alloc(m)).digest("hex"), "HMAC");
  const cuoi = (s, d) => V.b32(V.theoDuong(s, d).pop().d);
  for (const [t, d] of [["p2wpkh", "m/84'/0'/0'/0/0"], ["p2tr", "m/86'/0'/0'/0/0"], ["eth", "m/44'/60'/0'/0/0"], ["eth", "m/44'/60'/0'/0/1"]])
    can(vp.includes(d + (d.length < 16 ? " : " : ": ") + V.taoDiaChi(t, cuoi(S, d)).diaChi), d);
  can(vp.includes("phụ: " + V.taoDiaChi("eth", cuoi(await V.hatGiong(cum.join(" "), "Hà Nội"), "m/44'/60'/0'/0/0")).diaChi), "mật khẩu phụ");
  const co = Object.getOwnPropertyDescriptor(globalThis, "crypto");      // thử nhánh tự tính PBKDF2
  Object.defineProperty(globalThis, "crypto", { value: undefined, configurable: true });
  const S2 = await V.hatGiong(cum.join(" "));
  Object.defineProperty(globalThis, "crypto", co);
  can(hex(S2) === hex(S), "PBKDF2 tự tính");
  console.log("tạo địa chỉ ví: khớp kết quả Chương 3");
}

console.log(lech.length ? "LỆCH:\n" + lech.join("\n") : `${ra.length} dòng khớp bản Python`);
kiemVi().then(() => process.exit(lech.length ? 1 : 0));
