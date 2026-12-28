// So bản JavaScript với kết quả của Python: node truc-quan/kiem.js (chạy từ code/)
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const { hex, chu, noi, soByte, sha256, sha512, Khoa, GiaoDich, Chuoi, Mang, Nut } = require("./minichain.js");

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

// chín hàm băm: so với thư viện của Node, ch02/ham_bam.py và véc-tơ thử của BLAKE3
{
  const BN = require("./bam-nhieu.js"), hb = doc("ch02/ket-qua/ham_bam.txt"), { keccak256 } = require("./vi.js");
  const node = { sha256: "sha256", sha3: "sha3-256", sha512: "sha512", ripemd: "ripemd160", sha1: "sha1", md5: "md5" };
  for (const n of [0, 1, 55, 56, 64, 111, 112, 135, 136, 137, 300]) {
    const m = Uint8Array.from({ length: n }, (_, i) => i * 7 + n);
    for (const [t, ten] of Object.entries(node)) can(hex(BN.bam(t, m)) === crypto.createHash(ten).update(m).digest("hex"), t + " " + n);
    can(hex(BN.bam("keccak", m)) === hex(keccak256(m)), "Keccak " + n);
  }
  for (const [t, d] of [["sha256d", "4f8b42c2"], ["keccak", "4e03657a"]]) can(hb.includes("abc  -> " + hex(BN.bam(t, chu("abc")))) && hex(BN.bam(t, chu("abc"))).startsWith(d), t);
  // tệp test_vectors.json của BLAKE3: đầu vào là 0, 1, …, 250, 0, …
  for (const [n, d] of [[0, "af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262"], [1, "2d3adedff11b61f14c886e35afa036736dcd87a74d27b5c1510225d0f592e213"], [1024, "42214739f095a406f3fc83deb889744ac00df831c10daa55189b5d121c855af7"]])
    can(hex(BN.bam("blake3", Uint8Array.from({ length: n }, (_, i) => i % 251))) === d, "BLAKE3 " + n);
  for (const [t, x] of Object.entries(BN.DS)) {
    const v = BN.vet(t, chu("abc")), hai = t === "sha256d" ? 2 : 1;
    can(v.length === x.vong + hai + 1 && v[v.length - 1].length * 32 === x.ra, "vết " + t + " " + v.length);
  }
  const [a, b] = BN.VA_CHAM.map(x => Uint8Array.from(Buffer.from(x, "hex")));
  can(a.length === 128 && khacBit(a, b) === 6 && hex(BN.bam("md5", a)) === hex(BN.bam("md5", b)) && hex(sha256(a)) !== hex(sha256(b)), "va chạm MD5");
}
// sáu lược đồ chữ ký: so với kết quả Python và phép kiểm của Node
{
  const K = require("./ky-nhieu.js"), V = require("./vi.js"), mm = require("./mat-ma.js"), kq = doc("ch03/ket-qua/ecdsa_that.txt"), nho = doc("ch03/ket-qua/ecdsa_nho.txt");
  const b32 = V.b32, dn = x => BigInt("0x" + x);
  const ck1 = K.ecdsaKy(V.P256, dn("C9AFA9D845BA75166B5C215767B1D6934E50C3DB36E89B127B8A622B120F6721"), sha256(chu("sample")));
  const s1 = dn(hex(ck1.subarray(32)));
  can(kq.includes("r = " + hex(ck1.subarray(0, 32))) && kq.includes("s = " + hex(b32(V.P256.n - s1))), "RFC 6979");
  const ck2 = K.ecdsaKy(V.K1, dn("46".repeat(32)), Uint8Array.from(Buffer.from("daf5a779ae972f972197303d7b574746c7ef83eadac0f2791ad23db92e4c8e53", "hex")));
  can(kq.includes("r = " + hex(ck2.subarray(0, 32))) && kq.includes("s = " + hex(ck2.subarray(32))), "EIP-155");
  can(hex(K.schnorrKy(3n, new Uint8Array(32))) === "e907831f80848d1069a5371b402410364bdf1c5f8307b0084c55f1ce2dca821525f66a4a85ea8b71e482a74f382d2ce5ebeee8fdb2172f477df4900d310536c0", "BIP-340");
  const m = chu("An trả Bình 70"), m2 = chu("An trả Bình 71"), der = { btc: "3036301006072a8648ce3d020106052b8104000a032200", p256: "3039301306072a8648ce3d020106082a8648ce3d030107032200", ed25519: "302a300506032b6570032100" };
  for (const [t, L] of Object.entries(K.DS)) {
    const [k1, k2] = ["An", "Bình"].map(x => L.khoa(sha256(chu("giao trinh:" + x)))), ck = L.ky(k1, m);
    const ok = (pk, mm2, c) => { const [a, b] = L.tinh(pk, mm2, c); return !!b && hex(a) === hex(b); };
    can(ok(k1.pk, m, ck) && !ok(k1.pk, m2, ck) && !ok(k2.pk, m, ck), "kiểm " + t);
    for (let i = 3; i < ck.length * 8; i += t === "lamport" ? 997 : 37) { const x = ck.slice(); x[i >> 3] ^= 1 << i % 8; can(!ok(k1.pk, m, x), `lật bit ${i} ${t}`); }
    if (der[t]) {
      const key = crypto.createPublicKey({ key: Buffer.from(der[t] + hex(k1.pk), "hex"), format: "der", type: "spki" });
      can(crypto.verify(t === "ed25519" ? null : "sha256", t === "btc" ? sha256(m) : m, { key, dsaEncoding: "ieee-p1363" }, ck), "Node kiểm " + t);
    }
  }
  const lk = K.DS.lamport.khoa(chu("hat giong cua An"));
  can(K.DS.lamport.ky(lk, m).length === 8192 && lk.pk.length === 16384, "cỡ Lamport");
  const e = mm.kyEcNho(7, 10, 17), v = mm.kiemEcNho(e.Q, 17, e.r, e.s), e2 = mm.kyEcNho(7, 10, 5), tk = mm.timKhoaEc(17, e.s, 5, e2.s, e.r);
  can(nho.includes(`R=(${e.R.join(", ")})  chữ ký r=${e.r} s=${e.s} `) && nho.includes(`w=${v.w} u1=${v.u1} u2=${v.u2}  u1G=(${v.A.join(", ")}) u2Q=(${v.B.join(", ")}) tổng=(${v.X.join(", ")}) -> True`)
    && !mm.kiemEcNho(e.Q, 18, e.r, e.s).dung && mm.kiemEcNho(e.Q, 17, e.r, 31 - e.s).dung && nho.includes(`là (${e2.r}, ${e2.s}); suy ra (k, d) = (${tk.k}, ${tk.d})`), "ECDSA thu nhỏ");
}
console.log("chín hàm băm và sáu lược đồ chữ ký: khớp thư viện, véc-tơ thử và Chương 2, 3");

// đuổi kịp, máy ảo và tái nhập: so với phuluc/thi_nghiem.py, Chương 8, 10 và 11
{
  const D = require("./duoi-kip.js"), tn = doc("phuluc/ket-qua/thi_nghiem.txt"), dk = doc("ch08/ket-qua/duoi_kip.txt");
  for (const [q, z] of [[.1, 1], [.1, 6], [.3, 6], [.3, 12], [.4, 24]]) can(tn.includes(`  ${q} ${String(z).padStart(2)} ${D.chinhXac(q, z).toFixed(6)} ${D.nakamoto(q, z).toFixed(6)}`), `đuổi kịp ${q} ${z}`);
  for (const [q, z] of [[.05, 4], [.1, 6], [.2, 13], [.3, 32], [.4, 133], [.45, 539]]) can(D.canCho(q) === z && dk.includes(`${String(z).padStart(3)} (chính xác)`), "cần chờ " + q);
  for (const [q, z] of [[.1, 6], [.3, 6], [.3, 12]]) can(dk.includes(D.hoaVon(q, z).toFixed(1)), "hòa vốn " + q);
  let hat = 8; const rng = () => (hat = Math.imul(hat, 1664525) + 1013904223 >>> 0) / 2 ** 32;
  for (const [q, z] of [[.1, 1], [.3, 6]]) { let n = 0; for (let i = 0; i < 40000; i++) n += D.motLan(q, z, rng); can(Math.abs(n / 40000 - D.chinhXac(q, z)) < .008, `mô phỏng ${q} ${z}: ${n / 40000}`); }

  const E = require("./may-ao.js"), HD = require("./hop-dong.js"), bd = JSON.parse(doc("hopdong/bien-dich.json"));
  const { hopNgu, loiGoi } = E, H = "b2".repeat(20), so32 = v => soByte(BigInt(v), 32);
  can(HD.nguon === doc("hopdong/Quy.sol") && Object.entries(HD.ma).every(([t, m]) => m === bd[t].ma), "hop-dong.js cũ, chạy lại hopdong/xuat_js.py");
  // chạy tay tổng 1..n: từng dòng vết của Chương 10
  const A = "a1".repeat(20), nguonTong = doc("ch10/tung_buoc.py").match(/hop_ngu\("""([^]*?)"""/)[1], tb = doc("ch10/ket-qua/tung_buoc.txt"), m = new E.MayAo();
  m.lay(H).ma = hopNgu(nguonTong).ma; let i = 0;
  m.theoVet = (k, pc, t) => { if (++i <= 17 || t === "SSTORE" || t === "STOP") can(tb.includes(`${String(i).padStart(4)} ${String(pc).padStart(4)} ${t.padEnd(13)} ${String(k.gas).padStart(6)} ${k.nganXep.join(" ")}\n`), "vết bước " + i); };
  const goiTong = (n, gas = 1000000) => m.giaoDich(A, H, so32(n), 0n, gas);
  can(tb.includes(`${m.lay(H).ma.length} byte mã: ${hex(m.lay(H).ma)}`) && goiTong(3, 100000).gas === 43428 && i === 55, "tổng n = 3"); m.theoVet = null;
  for (const n of [4, 10, 100, 1000]) can(tb.includes(`${String(n).padStart(4)} ${String(goiTong(n).gas).padStart(8)}\n`), "tổng n = " + n);
  const het = goiTong(1000000, 200000); can(!het.ok && het.gas === 200000 && m.lay(H).kho.get(0n) === 500500n && het.loi === "hết gas", "hết gas");
  // các chương trình nhỏ và giá ghi 1024 byte
  const pyMa = [...doc("phuluc/thi_nghiem.py").matchAll(/^    "([\w ]+)": (?:"([^"]+)"|"""([^]*?)""")/gm)];
  can(pyMa.length === 5, "đọc thi_nghiem.py");
  for (const [, t, a1, a2] of pyMa) {
    const v = new E.MayAo(); v.lay(H).ma = hopNgu(a1 || a2).ma;
    for (let j = 0; j < (t === "dem" ? 2 : 1); j++) { const b = v.giaoDich(A, H, undefined, 0n, 100000); can(tn.includes(`  ${t.padEnd(8)} ${(b.ok ? "True" : "False").padEnd(5)} ${String(b.gas).padStart(6)} {${[...v.lay(H).kho].map(x => x.join(": ")).join(", ")}}`), "chương trình " + t); }
  }
  for (const [t, , ma, dl] of require("./gia-ghi.js").GHI) { const v = new E.MayAo(); v.lay(H).ma = hopNgu(ma).ma; const g = v.giaoDich(A, H, dl, 0n, 5000000).gas - 21000; can(new RegExp(`^${t} +${g}$`, "m").test(doc("ch10/ket-qua/ghi_du_lieu.txt")), "giá ghi " + t + " " + g); }
  // chuyển token do solc biên dịch: phủ nhiều lệnh khác
  const v = new E.MayAo(), B2 = "b2".repeat(20), t = v.giaoDich(A, null, noi(Uint8Array.from(Buffer.from(bd.Token.ma, "hex")), so32(100)), 0n, 10000000), gt = doc("ch10/ket-qua/gas_token.txt");
  can(gt.includes(`triển khai: ${t.gas} gas, ${v.lay(t.diaChi).ma.length} byte`), "triển khai token " + t.gas);
  for (const [den, x] of [[B2, 30], [B2, 30], [B2, 40], ["c3".repeat(20), 1]]) { const b = v.giaoDich(A, t.diaChi, loiGoi("transfer(address,uint256)", den, x), 0n, 5000000); can(gt.includes(`ok=${(b.ok ? "True" : "False").padEnd(5)} gas ${String(b.gas).padStart(6)} `), "chuyển token " + x + " " + b.gas); }
  // tái nhập trên mã byte thật
  const TN = require("./tai-nhap.js");
  for (const q of ["QuyLoi", "QuyDung", "QuyKhoaLoi"]) for (const lan of [0, 1, 9, 10, 11]) {
    const r = TN.tanCong(q, lan); can(tn.includes(`  ${q.padEnd(10)} ${String(lan).padStart(2)} ${(r.ok ? "True" : "False").padEnd(5)} ${String(r.quy).padStart(4)} ${String(r.ke).padStart(4)} ${r.gas}\n`), `${q} ${lan}: ${r.ok} ${r.quy} ${r.ke} ${r.gas}`);
    for (const e of r.su) can(!e.ma || HD.nguon.split("\n")[e.dong - 1].includes(e.ma), `dòng ${e.dong} không chứa ${e.ma}`);
  }
  const c = TN.tanCongCheo("QuyKhoaLoi"); can(tn.includes(`True   ${c.quy}  ${c.dongPham} ${c.gas} ${c.gas2}`), "chéo hàm " + JSON.stringify([c.quy, c.dongPham, c.gas, c.gas2]));
  for (const e of c.su) can(!e.ma || HD.nguon.split("\n")[e.dong - 1].includes(e.ma), `chéo: dòng ${e.dong} không chứa ${e.ma}`);
}
console.log("đuổi kịp, máy ảo, tái nhập: khớp kết quả Chương 8, 10 và 11");

// cây Merkle, đồng thuận ba pha và sàn tự động: so với kết quả của Chương 2, 7 và 12
const Mk = require("./merkle.js"), DT = require("./dong-thuan.js"), San = require("./san.js");
{
  const kq = doc("ch02/ket-qua/cay_nho.txt"), gd = [0, 1, 2, 3, 4].map(i => chu("tx" + i)), cay = Mk.cay(gd);
  const ngan = b => hex(b).slice(0, 8), g16 = (d, q) => hex(Mk.goc(Mk.cay(d, Mk.QUY_TAC[q]))).slice(0, 16);
  cay.forEach((u, k) => can(kq.includes(`tầng ${k}: ${u.map(ngan).join(" ")}\n`), "tầng " + k));
  for (const i of [2, 4]) {
    const c = Mk.bangChung(cay, i), dung = d => hex(Mk.kiem(chu(d), c).pop()) === hex(Mk.goc(cay));
    can(kq.includes(`tx${i}: [${c.map(x => `('${x.phia}', '${ngan(x.bam)}')`).join(", ")}] True`), "bằng chứng tx" + i);
    can(dung("tx" + i) && !dung("tx9"), "kiểm tx" + i);
  }
  const la = gd.slice(0, 4).map(d => sha256(d)), hai = [Buffer.concat([la[0], la[1]]), Buffer.concat([la[2], la[3]])];
  for (const [d, q, nhan] of [[gd.slice(0, 4), "tho", "4 giao dịch:    "], [hai, "tho", "64 byte: "], [gd.slice(0, 4), "sach", "tiền tố: "],
    [hai, "sach", " khác "], [gd.slice(0, 3), "bitcoin", "(a,b,c)   "], [[...gd.slice(0, 3), gd[2]], "bitcoin", "(a,b,c,c) "],
    [gd.slice(0, 3), "sach", " 3 lá "], [[...gd.slice(0, 3), gd[2]], "sach", " 4 lá "]]) can(kq.includes(nhan + g16(d, q)), nhan);
}
{
  const pb = doc("ch07/ket-qua/pbft.txt"), bo = c => `{${Object.entries(c).map(([i, x]) => `${i}: (${x[0]}, ${x[1]}, '${x[2]}')`).join(", ")}}`;
  for (const n of [4, 7, 10, 13]) can(pb.includes(`n = ${n}: chốt (150, 0, 'a'), ${DT.chay(Array(n).fill("dung")).so} thông điệp`), "ba pha n = " + n);
  can(pb.includes("hai giá trị: " + bo(DT.chay(["haidx", "dung", "dung", "dung"]).chot)), "hai đề xuất");
  can(pb.includes("sau khi đổi lượt: " + bo(DT.chay(Array(4).fill("dung"), { dut: true }).chot)), "đứt mạng");
  const ng = doc("ch07/ket-qua/nguong.txt").split("nút hỏng hai mặt");
  ["im", "haimat"].forEach((kieu, k) => { for (const n of [4, 7, 10, 13]) {
    const o = [0, 1, 2, 3, 4, 5].filter(h => h < n).map(h => DT.tomTat(DT.thu(n, h, kieu).chot)).join(" | ");
    can(ng[k].includes(`n = ${String(n).padStart(2)}, f = ${Math.floor((n - 1) / 3)}: ${o}\n`), `ngưỡng ${kieu} n = ${n}: ${o}`);
  } });
}
{
  const sa = doc("ch12/ket-qua/san.txt"), kp = doc("ch12/ket-qua/kep.txt"), tt = doc("ch12/ket-qua/ton_that.txt");
  can(sa.includes(`B nhận ${San.raSan(1e4, 4e4, 1000)} y`) && sa.includes(`không phí: ${San.raSan(1e4, 4e4, 1000, 0)}`), "sàn");
  for (const d of [1, 5, 10, 30, 50]) {
    const r = San.kep(1e6, 4e6, 8e4, d / 1000), dong = kp.split("\n").find(x => x.trim().startsWith((d / 10).toFixed(1) + "%"));
    can(dong.match(/\d+(?= |$)/g).join() === [r.t, r.duKien, r.nhan, (r.duKien - r.nhan) * 4, r.lai].join(), "kẹp " + d + ": " + dong);
  }
  for (const r of [0.25, 0.5, 0.8, 1.25, 2, 4, 10]) can(new RegExp(`^ +${r} .* ${(100 * San.tonThat(r)).toFixed(2)}%$`, "m").test(tt), "tổn thất " + r);
}
console.log("cây Merkle, đồng thuận, sàn: khớp kết quả Chương 2, 7 và 12");

// ba ví giao dịch qua lại: so với phuluc/ba_vi.py, sau đó thử các giao dịch gian lận và chạy ngẫu nhiên
{
  const { MangVi, traCuu } = require("./ba-vi.js"), bv = doc("phuluc/ket-qua/ba_vi.txt").trim().split("\n");
  const T = ["An", "Bình", "Chi"], v = T.map(t => new Khoa(t)), M = new MangVi(v, [100, 20, 0]), N = M.nut[0], ds = [];
  ds.push("khối gốc " + N.chuoi.goc.slice(0, 12));
  const gui = (i, j, t, p) => can(M.gui(i, M.ky(i, j, t, p)) === "", `gửi ${i} ${j} ${t}`);
  const dao = i => { const k = M.dao(i); ds.push(`khối ${k.tieuDe.chieuCao} ${k.ma().slice(0, 12)} do ${T[i]} đào, ${k.giaoDich.length} giao dịch, số dư [${v.map(x => N.chuoi.tt.tk.get(x.diaChi)[0]).join(", ")}]`); };
  gui(0, 1, 30, 1); gui(0, 2, 10, 2); dao(0); gui(2, 1, 4, 1); gui(1, 0, 25, 1); gui(1, 2, 5, 2); dao(1); gui(0, 2, 7, 1); dao(2);
  const ten = d => T[v.findIndex(x => x.diaChi === d)], tc = traCuu(N.chuoi, M.so), dau = x => (x > 0 ? "+" : "") + x;
  ds.push("lịch sử của Chi:", ...tc.bien.get(v[2].diaChi).slice(1).map(b => b.g
    ? `  khối ${b.h} ${b.g.ma().slice(0, 12)} ${ten(b.g.gui)} -> ${ten(b.g.den)}: ${dau(b.v)}` : `  khối ${b.h} phí nhận được: ${dau(b.v)}`));
  can(ds.join("\n") === bv.join("\n"), "ba ví:\n" + ds.join("\n"));
  const cu = [...tc.gd.values()][0].g, gia = Object.assign(Object.create(Object.getPrototypeOf(cu)), M.ky(1, 2, 5, 1));
  gia.chuKy = M.ky(2, 1, 5, 1).chuKy;
  can(M.gui(0, cu).startsWith("số thứ tự 0 đã dùng"), "phát lại"); can(M.gui(1, gia) === "sai chữ ký", "giả chữ ký");
  can(M.gui(1, M.ky(1, 0, 1000, 1)).includes("không đủ 1001"), "quá số dư");
  let r = 7; const rng = () => (r = r * 48271 % 2147483647) / 2147483647;
  for (let b = 0; b < 8; b++) {
    for (let i = 0; i < 3; i++) { const x = M.ngauNhien(rng); if (x) can(M.gui(x[0], M.ky(...x)) === "", "ngẫu nhiên"); }
    M.dao(b % 3);
    can(new Set(M.nut.map(n => n.chuoi.dinh)).size === 1 && M.dangCho().length === 0, "ba nút cùng đỉnh");
    const c = traCuu(N.chuoi, M.so).khoi.pop(), du = Object.values(c.du);
    can(du.reduce((a, x) => a + x) === 120 && v.every(x => N.chuoi.tt.tk.get(x.diaChi)[0] === c.du[x.diaChi]), "bảo toàn số tiền");
  }
}
console.log("ba ví: khớp phuluc/ba_vi.py, 8 khối ngẫu nhiên giữ đúng tổng 120");

// kênh thanh toán, bỏ phiếu kín, ba pha của Fabric, bằng chứng cổ phần: Chương 14, 15, 13 và 9
{
  const T = require("./kenh.js"), kt = doc("ch14/ket-qua/kenh_thanh_toan.txt"), ht = doc("ch14/ket-qua/htlc.txt"), dt = doc("ch14/ket-qua/dinh_tuyen.txt");
  const mo = () => { const k = new T.Kenh(); for (const [i, x] of [[0, 25], [1, 5], [0, 30]]) k.tra(i, x); return k; }, du = d => `{'An': ${d[0]}, 'Bình': ${d[1]}}`, co = x => x ? "True" : "False";
  let k = mo(); can(kt.includes(`(An, Bình): [${k.tt.map(x => `(${x.join(", ")})`).join(", ")}]`), "trạng thái kênh");
  k.dongHopTac(); can(kt.includes(`đóng hợp tác        : ${du(k.du)} | giao dịch trên chuỗi: ${k.soGd}`), "đóng hợp tác");
  k = mo(); k.phat(0); can(kt.includes(`đóng đơn phương     : ${du(k.du)} | phạt được: ${co(k.trungPhat())}\n  An rút ngay       : ${co(k.rut())}`), "đóng đơn phương");
  k.cao += 144; can(kt.includes(`sau 144 khối      : ${co(k.rut())} ${du(k.du)} | ${k.soGd} giao dịch`), "rút sau 144 khối");
  k = mo(); k.phat(0, 0); can(kt.includes(`bản cũ   : ${du(k.du)}\n  Bình phạt         : ${co(k.trungPhat())} ${du(k.du)}`), "phạt bản cũ");
  k = mo(); k.phat(0, 0); k.cao += 144; can(kt.includes(`không theo dõi : ${co(k.rut())} ${du(k.du)}`), "không theo dõi");
  k = mo(); for (let i = 0; i < 1000; i++) k.nay[0] ? k.tra(0, 1) : k.tra(1, 80); k.dongHopTac(); can(kt.includes(`${k.tt.length - 1} lần trả        : ${k.soGd} giao dịch`), "1003 lần trả");
  for (const [nh, han, m, t] of [["thành công               ", 140, 50, 51], ["Chi không nhận           ", 140, null, 0], ["Chi mở sát hạn, cách 40  ", 140, 99, 105], ["Chi mở sát hạn, cùng hạn ", 100, 99, 105]]) {
    const d = T.htlc({ BC: 100, AB: han }, m, t).du; can(ht.includes(`${nh}: {'An': ${d[0]}, 'Bình': ${d[1]}, 'Chi': ${d[2]}}`), "HTLC " + nh);
  }
  const ba = [1e6, 1e6, 1e6]; for (const a of [10000, 100000, 300000, 500000, 800000]) can(dt.includes(`${String(a).padStart(7)}   ${T.tuyen(ba, a).toFixed(3).padStart(8)}`), "tuyến " + a);
  for (const m of [1, 2, 3, 4, 6, 8]) { const p = T.tuyen(ba, Math.floor(6e5 / m)); can(dt.includes(`${m}   ${(p ** m).toFixed(3).padStart(15)}   ${T.itNhat(m + 2, m, p).toFixed(3).padStart(24)}`), "chia phần " + m); }

  const F = require("./fabric.js"), bp = doc("ch13/ket-qua/ba_pha.txt"), cs = doc("ch13/ket-qua/chinh_sach.txt"), O = ["Org1", "Org2", "Org3"], kh = Object.fromEntries(O.map(t => [t, new Khoa(t)]));
  const P = O.map(t => new F.Peer(t, [2, O], kh)), lay = (...i) => i.map(x => P[x]), khoi = ds => { const m = P.map(p => p.xacNhan(ds).join("', '")); can(m[0] === m[1] && m[1] === m[2] && bp.includes(`khối ${P[0].cao} ['${m[0]}']`), "khối Fabric " + P[0].cao + " " + m[0]); };
  const inTt = () => can(bp.includes(`{${[...P[0].tt].sort((a, b) => a[0] < b[0] ? -1 : 1).map(([k, [v, pb]]) => `'${k}': (${v}, (${pb.join(", ")}))`).join(", ")}}`), "trạng thái Fabric");
  khoi([["An", 100], ["Bình", 20], ["Chi", 0]].map(x => F.lapGiaoDich(lay(0, 1), F.nap, ...x))); inTt();
  khoi([F.lapGiaoDich(lay(0, 1), F.chuyen, "An", "Bình", 30), F.lapGiaoDich(lay(1, 2), F.chuyen, "An", "Chi", 80)]); inTt();
  const loi = f => { try { f(); } catch (e) { return e.message; } return ""; };
  can(bp.includes("thực thi: " + loi(() => F.lapGiaoDich(lay(1, 2), F.chuyen, "An", "Chi", 80))), "không đủ số dư");
  khoi([F.lapGiaoDich(lay(0), F.chuyen, "An", "Chi", 10)]);
  const g = F.lapGiaoDich(lay(0, 1), F.chuyen, "An", "Chi", 10); g.ghi.Chi = 1000; khoi([g]);
  can(bp.includes("ứng dụng dừng: " + loi(() => F.lapGiaoDich(lay(0, 1), (mp, k) => mp.dat(k, mp.nut), "x"))), "không tất định"); inTt();
  const [o1, o2, o3, o4, o5] = ["Org1", "Org2", "Org3", "Org4", "Org5"];
  for (const [t, c] of [["OR(1, 2, 3)", F.hoac(o1, o2, o3)], ["AND(1, 2, 3)", F.va(o1, o2, o3)], ["OutOf(2, 1, 2, 3)", [2, [o1, o2, o3]]], ["AND(1, OR(2, 3))", F.va(o1, F.hoac(o2, o3))], ["OutOf(3, 1..5)", [3, [o1, o2, o3, o4, o5]]]]) {
    const [a, b] = F.nguong(c); can(cs.includes(`${t.padEnd(18)}  ${F.tapToiThieu(c).map(x => x.map(y => y.slice(-1)).join("")).join(" ").padEnd(32)}  ${String(a).padStart(13)}  ${String(b).padStart(4)}`), "chính sách " + t);
  }
  for (const K of [1, 10, 100, 1000]) for (const B of [10, 100]) can(new RegExp(`^ +${K} +${B} .* ${(100 * F.tiLe(K, B)).toFixed(1)}%$`, "m").test(doc("ch13/ket-qua/khoa_nong.txt")), `khóa nóng ${K} ${B}`);
  can(F.hopLe([1, 1, 2, 1, 2, 3]).map(Number).join("") === "101001", "MVCC");

  const S = require("./pos.js"), bn = doc("ch09/ket-qua/bon_nut.txt"), gh = doc("ch09/ket-qua/ghost.txt"), ct = doc("ch09/ket-qua/chon_de_xuat.txt"), tp = doc("ch09/ket-qua/thuong_phat.txt");
  const m = new S.BonNut(); for (let i = 1; i <= 15; i++) {
    if (i === 6) m.chia = true;
    if (i === 11) { m.chia = false; m.noiLai(); }
    m.tiep(); const dong = `slot ${String(i).padStart(2)}, đề xuất ${m.deXuat(i)}:  ` + S.TEN.map(t => { const c = m.nut[t].chuoi; return `${t} ${c.cao()}/${c.dinh.slice(0, 3)} chốt ${c.cao(c.chot)}`; }).join("  ");
    can(bn.includes(dong.replace(":  ", ": ")), dong);
  }
  const dem = {}, hat = chu("hat giong"); for (let i = 0; i < 100000; i++) { const d = S.nguoiDeXuat(hat, i, S.CO_PHAN); dem[d] = (dem[d] || 0) + 1; }
  for (const t in S.CO_PHAN) can(ct.includes(`${t}: cổ phần ${S.CO_PHAN[t]}%, đề xuất ${dem[t]},`), "đề xuất " + t);
  const ph = { A: "N1", B: "N2", C: "L3", D: "N1", E: "L1" }; can(gh.includes(`| GHOST: ${S.ghost(ph).join(" -> ")}\n`) && gh.includes(`trọng số: {${Object.entries(S.trongSo(ph)).sort((a, b) => a[0] < b[0] ? -1 : 1).map(x => `'${x[0]}': ${x[1]}`).join(", ")}}`), "GHOST");
  ph.A = "L3"; can(gh.includes(`A chuyển sang L3: ${S.ghost(ph).join(" -> ")}\n`), "GHOST 2");
  can(S.loiPhieu([0, 3], [0, 3]) === "phiếu kép" && S.loiPhieu([0, 3], [1, 2]) === "phiếu bao" && S.loiPhieu([1, 2], [0, 3]) === "phiếu bao" && !S.loiPhieu([0, 3], [3, 4]), "vi phạm phiếu");
  for (const p of [.0001, .01, .1, .2, 1 / 3]) can(tp.includes(`${(100 * p).toFixed(2)}%: ${(100 * S.phatTuongQuan(p)).toFixed(2)}%`), "phạt tương quan " + p);

  const V = require("./bo-phieu.js"), vk = doc("phuluc/ket-qua/bo_phieu_kin.txt"), ng = X => hex(V.nen(X)).slice(0, 16), khoa = [0, 1, 2].map(i => V.so("giu/" + i)), Qi = khoa.map(s => V.nhan(s)), Q = Qi.reduce((a, b) => V.E.cong(a, b), null);
  const bo = (v, t) => V.bo(Q, v, t, x => V.so(t + "/" + x)), ten = ["An", "Bình", "Chi", "Dung", "Em"], pu = ten.map((t, i) => bo([1, 0, 1, 1, 0][i], t));
  can(vk.includes("khóa chung Q: " + ng(Q)), "khóa chung");
  for (const p of pu) can(V.kiemPhieu(Q, p) && vk.includes(`${p.ten.padEnd(5)} D ${ng(p.D)} C ${ng(p.C)} hợp lệ: True`), "lá phiếu " + p.ten);
  const [D, C] = V.tong(pu), pm = khoa.map((s, i) => V.phanMo(s, D, V.so("giu" + i + "/mo")));
  can(pm.every((x, i) => V.kiemMo(Qi[i], D, x)) && !V.kiemMo(Qi[0], D, pm[1]), "phần giải mã");
  for (const n of [1, 2, 3]) can(vk.includes(`${n} người giữ khóa mở được: ${V.mo(C, pm.slice(0, n).map(x => x[0]), 25) ?? "None"}\n`), "mở với " + n);
  const gian = bo(5, "Dung"), tg = V.tong([...pu.slice(0, 3), gian, pu[4]]); can(!V.kiemPhieu(Q, gian) && vk.includes(`tổng: ${V.mo(tg[1], khoa.map(s => V.nhan(s, tg[0])), 25)}\n`) && !V.kiemPhieu(Q, { ...pu[0], ten: "Bình" }), "lá phiếu gian");
  const bm = Object.fromEntries([...ten, "Giang"].map(t => [t, sha256(chu(t))])), ds = ten.map(t => V.the(bm[t])), c1 = new V.Cuoc("Ngân sách 2027", ds), c2 = new V.Cuoc("Bầu lớp trưởng", ds);
  for (const [c, t, i, v] of [[c1, "An", 0, 1], [c1, "Bình", 1, 0], [c1, "An", 0, 0], [c1, "Giang", 0, 1], [c2, "An", 0, 1]]) { const nf = V.nullifier(bm[t], c.ten); can(vk.includes(`${c.ten.padEnd(14)} ${t.padEnd(5)} ${v} ${hex(nf).slice(0, 16)} ${c.bo(nf, v, { a: bm[t], duong: V.duong(ds, i) })}\n`), "nullifier " + t); }
  const pk = doc("ch15/ket-qua/phieu_kin.txt"), rho = x => sha256(chu(x)), q = new V.Quy(); [["An", 100], ["Bình", 20], ["Chi", 100], ["Dung", 5]].forEach(([t, v], i) => q.them(V.phieu(v, V.khoa(bm[t]), rho("rho" + i))));
  const ra2 = [[30, V.khoa(bm["Bình"]), rho("r1")], [70, V.khoa(bm.An), rho("r2")]], h8 = x => hex(x).slice(0, 8), [ck, w] = q.lap(0, 100, bm.An, rho("rho0"), ra2);
  can(pk.includes(`gốc ${h8(ck.goc)} | nullifier ${h8(ck.null)} | phiếu mới ['${ck.ra.map(h8).join("', '")}']`), "phiếu kín");
  for (const [nh, x] of [["30 + 70 ", [ck, w]], ["chi lại cùng phiếu          ", 0], ["5 -> 50      ", [3, 5, bm.Dung, rho("rho3"), [[50, V.khoa(bm.Dung), rho("r3")]]]], ["phiếu của Chi     ", [2, 100, bm.Dung, rho("rho2"), [[100, V.khoa(bm.Dung), rho("r4")]]]]])
    can(pk.includes(`${nh}: ${q.chi(...(x === 0 ? q.lap(0, 100, bm.An, rho("rho0"), ra2) : x.length === 2 ? x : q.lap(...x)))}\n`), "quỹ: " + nh);
  can(q.phieu.length === 6 && q.daDung.size === 1, "cỡ quỹ");
}
console.log("kênh, bỏ phiếu kín, Fabric, cổ phần: khớp kết quả Chương 9, 13, 14, 15");

// mọi liên kết nội bộ phải trỏ tới tệp và thẻ có thật; mã id không trùng trong một trang
const html = Object.fromEntries(fs.readdirSync(__dirname).filter(f => f.endsWith(".html")).map(f => [f, doc("truc-quan/" + f)]));
for (const [f, s] of Object.entries(html)) {
  for (const [, l] of s.matchAll(/(?:href|src)="([^"$]+)"/g)) {
    if (/^https?:/.test(l)) continue;
    const [tep, the] = l.split("#");
    can(fs.existsSync(path.join(__dirname, tep)) && (!the || html[tep || f].includes(`id="${the}"`)), f + " -> " + l);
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
