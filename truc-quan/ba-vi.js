// Ba ví, mỗi ví một nút: gửi giao dịch, đào khối và tra cứu chuỗi (phuluc/ba_vi.py).
"use strict";
var BaVi = (() => {
const lib = typeof module !== "undefined" ? require("./minichain.js") : { Mang, Nut, Chuoi, GiaoDich, kiemEd, noi, chu };
const { GiaoDich: Gd } = lib, MIEN_KY = lib.chu("minichain/giao-dich:");
const TEN_NUT = ["A", "B", "C"];

class MangVi {
  constructor(khoa, soDu) {
    this.khoa = khoa; this.so = Object.fromEntries(khoa.map((k, i) => [k.diaChi, soDu[i]]));
    this.m = new lib.Mang(50);
    this.nut = TEN_NUT.map(t => new lib.Nut(this.m, t, new lib.Chuoi(this.so), TEN_NUT.filter(x => x !== t)));
    for (const n of this.nut) {             // nút của minichain chỉ lan khối, ở đây lan cả giao dịch
      const cu = n.nhan.bind(n);
      n.nhan = (tu, loai, dl) => loai === "gd" ? this.nhanGd(n, tu, dl) : cu(tu, loai, dl);
    }
  }
  dangCho(n = this.nut[0]) {
    return [...n.vungCho.gd.values()].filter(g => g.so >= (n.chuoi.tt.tk.get(g.gui) || [0, 0])[1]);
  }
  xet(n, g) {                               // chuỗi rỗng khi giao dịch được nhận vào vùng chờ
    if (!lib.kiemEd(g.khoa, lib.noi(MIEN_KY, g.than()), g.chuKy)) return "sai chữ ký";
    const [soDu, so] = n.chuoi.tt.tk.get(g.gui) || [0, 0], cho = this.dangCho(n).filter(x => x.gui === g.gui);
    if (g.so < so + cho.length) return `số thứ tự ${g.so} đã dùng, cần ${so + cho.length}`;
    if (g.so > so + cho.length) return `số thứ tự ${g.so} quá lớn, cần ${so + cho.length}`;
    const no = cho.reduce((s, x) => s + x.tien + x.phi, 0);
    return no + g.tien + g.phi > soDu ? `số dư ${soDu}${no ? `, đã hẹn chi ${no}` : ""}, không đủ ${g.tien + g.phi}` : "";
  }
  nhanGd(n, tu, g) {
    const ly = this.xet(n, g);
    if (ly) return ly;
    n.vungCho.them(g);
    for (const b of n.ke) if (b !== tu) this.m.gui(n.ten, b, "gd", g);
    return "";
  }
  soKe(i) { return ((this.nut[i].chuoi.tt.tk.get(this.khoa[i].diaChi) || [0, 0])[1]) + this.dangCho(this.nut[i]).filter(g => g.gui === this.khoa[i].diaChi).length; }
  ky(i, j, tien, phi) { return Gd.ky(this.khoa[i], this.soKe(i), this.khoa[j].diaChi, tien, phi); }
  gui(i, g) {                               // gửi qua nút i, chờ giao dịch lan tới mọi nút
    const ly = this.nhanGd(this.nut[i], null, g);
    this.m.chay(this.m.t + 100);
    return ly;
  }
  dao(i) {                                  // chủ của nút i nhận phí
    const n = this.nut[i];
    this.m.chay(Math.max(this.m.t, n.chuoi.tieuDe(n.chuoi.dinh).thoiGian + 1000));
    const k = n.tao(this.khoa[i].diaChi);
    this.m.chay(this.m.t + 300);
    return k;
  }
  ngauNhien(rng = Math.random) {            // một giao dịch hợp lệ bất kỳ, null khi không ai đủ tiền
    const du = this.khoa.map((k, i) => {
      const cho = this.dangCho(this.nut[i]).filter(g => g.gui === k.diaChi);
      return (this.nut[i].chuoi.tt.tk.get(k.diaChi) || [0])[0] - cho.reduce((s, g) => s + g.tien + g.phi, 0);
    });
    const co = [0, 1, 2].filter(i => du[i] >= 2);
    if (!co.length) return null;
    const i = co[Math.floor(rng() * co.length)], j = (i + 1 + Math.floor(rng() * 2)) % 3, phi = du[i] > 6 ? 1 + Math.floor(rng() * 3) : 1;
    return [i, j, 1 + Math.floor(rng() * Math.min(30, (du[i] - phi) / 2)), phi];
  }
}

// duyệt chuỗi từ khối gốc: số dư sau mỗi khối, vị trí của giao dịch, biến động của từng địa chỉ
function traCuu(chuoi, so) {
  const khoi = [], gd = new Map(), bien = new Map(), du = { ...so };
  const them = (d, o) => { if (!bien.has(d)) bien.set(d, []); du[d] = (du[d] || 0) + o.v; bien.get(d).push({ ...o, du: du[d] }); };
  for (const [d, v] of Object.entries(so)) { du[d] = 0; them(d, { h: 0, loai: "goc", v }); }
  for (const ma of chuoi.duong()) {
    const k = chuoi.khoi.get(ma), h = k.tieuDe.chieuCao;
    k.giaoDich.forEach((g, i) => {
      gd.set(g.ma(), { g, h, i });
      them(g.gui, { h, loai: "chi", g, v: -g.tien - g.phi });
      them(g.den, { h, loai: "nhan", g, v: g.tien });
    });
    const phi = k.giaoDich.reduce((s, g) => s + g.phi, 0);
    if (phi) them(k.tieuDe.nguoiTao, { h, loai: "phi", v: phi });
    khoi.push({ ma, k, h, phi, du: { ...du } });
  }
  return { khoi, gd, bien };
}
return { MangVi, traCuu, TEN_NUT };
})();
if (typeof module !== "undefined") module.exports = BaVi;
