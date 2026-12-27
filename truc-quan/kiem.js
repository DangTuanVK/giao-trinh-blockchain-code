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
console.log(lech.length ? "LỆCH:\n" + lech.join("\n") : `${ra.length} dòng khớp bản Python`);
process.exit(lech.length ? 1 : 0);
