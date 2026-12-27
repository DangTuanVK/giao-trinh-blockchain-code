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

const py = fs.readFileSync(path.join(__dirname, "../phuluc/ket-qua/ba_nut.txt"), "utf8").split("\n");
const lech = ra.filter((s, i) => s !== py[i]);
console.log(lech.length ? "LỆCH:\n" + lech.join("\n") : `${ra.length} dòng khớp bản Python`);
process.exit(lech.length ? 1 : 0);
