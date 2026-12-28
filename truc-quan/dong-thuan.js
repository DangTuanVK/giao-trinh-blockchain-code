// Đồng thuận Byzantine ba pha có đổi lượt, viết lại từ ch07/pbft.py và ch07/nguong.py.
"use strict";
var DongThuan = (() => {
const lib = typeof module !== "undefined" ? require("./minichain.js") : { Mang };
const CHO = 1000;                           // thời gian chờ của một lượt, mili giây

class NutBFT {
  constructor(mang, i, n) {
    const f = Math.floor((n - 1) / 3);
    Object.assign(this, { mang, i, n, f, Q: Math.ceil((n + f + 1) / 2), giaTri: "abcdefghijklm"[i],
      luot: 0, khoa: [-1, null], chot: null, phieu: {}, daGui: new Set() });
    mang.nut[i] = this;
  }
  phat(loai, dl) {                          // gửi một lần cho mọi nút, kể cả chính mình
    const k = loai + dl[0];
    if (this.daGui.has(k)) return;
    this.daGui.add(k);
    for (let j = 0; j < this.n; j++) if (j !== this.i) this.mang.gui(this.i, j, loai, dl);
    this.nhan(this.i, loai, dl);
  }
  batDau() {
    if (this.i === 0) this.phat("đề xuất", [0, this.giaTri, []]);
    this.henGio();
  }
  henGio() {
    const luot = this.luot;
    this.mang.hen(CHO, () => { if (!this.chot && this.luot === luot) this.doi(luot + 1); });
  }
  doi(luot) {
    this.luot = luot;
    this.phat("đổi lượt", [luot, this.khoa]);
    this.henGio();
  }
  nhan(tu, loai, dl) {
    const luot = dl[0];
    if (loai === "đề xuất") {
      if (tu === luot % this.n && luot === this.luot && this.hop(dl)) this.phat("chuẩn bị", [luot, dl[1]]);
      return;
    }
    const o = this.phieu[loai + luot] = this.phieu[loai + luot] || new Map();
    if (!o.has(tu)) o.set(tu, dl[1]);       // mỗi nút tính một phiếu
    const du = [...o.values()].filter(v => v === dl[1]).length >= this.Q;
    if (loai === "chuẩn bị" && du && luot === this.luot) {
      this.khoa = [luot, dl[1]];
      this.phat("cam kết", [luot, dl[1]]);
    } else if (loai === "cam kết" && du) {
      if (!this.chot) this.chot = [this.mang.t, luot, dl[1]];
    } else if (loai === "đổi lượt") {
      if (luot > this.luot && o.size > this.f) this.doi(luot);
      if (luot % this.n === this.i && o.size >= this.Q) {
        const cc = [...o].sort((a, b) => a[0] - b[0]), cao = caoNhat(cc);
        this.phat("đề xuất", [luot, cao[0] >= 0 ? cao[1] : this.giaTri, cc]);
      }
    }
  }
  hop([luot, v, cc]) {                      // đề xuất ở lượt sau phải theo giá trị khóa cao nhất
    if (luot === 0) return true;
    const cao = caoNhat(cc);
    return cc.length >= this.Q && (cao[0] < 0 || cao[1] === v);
  }
}
const caoNhat = cc => cc.reduce((m, [, k]) => k[0] > m[0] ? k : m, [-1, null]);

// vai[i]: "dung", "im" (im lặng), "haimat" (bỏ hai phiếu), "haidx" (gửi hai đề xuất, sau đó im lặng)
function chay(vai, { dut = false, den = 8000, ghi = false } = {}) {
  const n = vai.length, m = new lib.Mang(50), ds = vai.map((_, i) => new NutBFT(m, i, n));
  const dung = ds.filter(x => vai[x.i] === "dung"), nua = Math.ceil(dung.length / 2);
  const tin = [], buoc = [];
  if (dut) m.cat = (a, b) => m.t >= 100 && m.t < 1000 && b !== 1;
  m.khiGui = (a, b, loai, mat, dl) => tin.push({ t: m.t, a, b, loai, mat, dl });
  for (const x of ds) {
    if (vai[x.i] === "dung") { x.batDau(); continue; }
    x.nhan = () => {};
    const gui = (loai, ...them) => dung.forEach((d, k) => m.gui(x.i, d.i, loai, [0, k < nua ? "a" : "b", ...them]));
    if (x.i === 0 && vai[0] !== "im") gui("đề xuất", []);
    if (vai[x.i] === "haimat") { m.hen(50, () => gui("chuẩn bị")); m.hen(100, () => gui("cam kết")); }
  }
  const chup = () => dung.map(x => ({ i: x.i, luot: x.luot, khoa: x.khoa, chot: x.chot,
    ...Object.fromEntries([["cb", "chuẩn bị"], ["ck", "cam kết"], ["dl", "đổi lượt"]].map(([k, l]) => [k, [...(x.phieu[l + x.luot] || new Map()).values()]])) }));
  if (!ghi) m.chay(den);
  else {
    buoc.push({ t: 0, nut: chup() });
    let truoc = JSON.stringify(buoc[0].nut);
    while (m.hang.length && m.hang[0][0] <= den) {
      const t = m.hang[0][0], so = tin.length;
      m.chay(t);
      const nut = chup(), s = JSON.stringify(nut);
      if (s !== truoc || tin.length > so) buoc.push({ t, nut });    // bỏ các lần hết giờ không có tác dụng
      truoc = s;
    }
  }
  return { n, f: ds[0].f, Q: ds[0].Q, tin, buoc, so: tin.length, chot: Object.fromEntries(dung.map(x => [x.i, x.chot])) };
}
function tomTat(chot) {
  const c = Object.values(chot), v = c.filter(Boolean).map(x => x[2]);
  if (!v.length) return "dừng";
  if (new Set(v).size > 1) return "mâu thuẫn";
  return v.length === c.length ? "đủ" : `chốt ${v.length}/${c.length}`;
}
const thu = (n, hong, kieu) => chay(Array.from({ length: n }, (_, i) => i < hong ? kieu : "dung"));
return { chay, thu, tomTat };
})();
if (typeof module !== "undefined") module.exports = DongThuan;
