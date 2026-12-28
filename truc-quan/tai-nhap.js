// Tấn công tái nhập trên mã byte biên dịch từ hopdong/Quy.sol, theo ch11/tai_nhap.py.
// Mỗi sự kiện gồm độ sâu, dòng mã Solidity và số dư ngay sau sự kiện đó.
"use strict";
var TaiNhap = (() => {
const nd = typeof module !== "undefined";
const { MayAo, loiGoi } = nd ? require("./may-ao.js") : MayAoJs, HD = nd ? require("./hop-dong.js") : HopDongJs;
const X = nd ? require("./minichain.js") : { hex, tuHex, noi, soByte };
const { keccak256 } = nd ? require("./vi.js") : Vi;
const A = "a1".repeat(20), C = "c3".repeat(20), D = "d4".repeat(20);
const DONG = HD.nguon.split("\n");
// dòng đầu tiên chứa chuỗi s, tính từ khai báo hợp đồng
function dong(hd, s, tu = "") {
  let i = DONG.findIndex(x => x.startsWith("contract " + hd + " "));
  if (tu) while (!DONG[i].includes(tu)) i++;
  while (!DONG[i].includes(s)) i++;
  return i + 1;
}
const CHON = Object.fromEntries(["gui()", "rut()", "chuyen(address,uint256)", "soDu(address)", "batDau(uint256)", "batDau()"].map(k => [X.hex(loiGoi(k)), k.replace(/\(.*/, "")]));

function dung(ten) {                        // quỹ giữ 1000 của A
  const m = new MayAo(); for (const x of [A, C, D]) m.lay(x).soDu = 10000n;
  const q = m.giaoDich(A, null, X.tuHex(HD.ma[ten]), 0n, 10000000).diaChi;
  m.giaoDich(A, q, loiGoi("gui()"), 1000n, 5000000);
  return { m, q };
}
function ghiVet(m, ten, tenKe, q, ke, su) {
  const ngan = [], tenHd = d => d === q ? "quỹ" : d === ke ? "bên tấn công" : d === D ? "đồng phạm" : "người gửi", GHI = { [q]: ten, [ke]: tenKe };
  // sổ của quỹ: mapping soDu nằm ở ô 0, khóa tra theo Keccak-256 nên theo dõi lần ghi gần nhất
  const so = new Map([[A, 1000n]]); let goi = null;
  const them = (k, loai, chuSu, s, tu) => su.push({ dongGoi: loai === "vao" && k.goi === q ? dong(ten, "msg.sender.call", "function rut") : 0, sau: k.sau, loai, chu: chuSu, dong: s ? dong(GHI[k.diaChi], s, tu) : 0, ma: s, hd: GHI[k.diaChi], quy: Number(m.lay(q).soDu), ke: Number(m.lay(ke).soDu), so: Number(so.get(ke) || 0n), soPham: Number(so.get(D) || 0n) });
  m.theoKhung = (loai, k, loi) => {
    const f = k.diaChi !== q && k.diaChi !== ke ? "" : k.duLieu.length >= 4 ? CHON[X.hex(k.duLieu.subarray(0, 4))] : "receive";
    if (loai === "vao") {
      k.ham = f; k.anhSo = new Map(so);
      if (f === "soDu") return;
      const t = f === "receive" ? `${tenHd(k.goi)} gửi ${k.tien}, hàm receive của ${tenHd(k.diaChi)} chạy` : f ? `${tenHd(k.goi)} gọi ${f}${k.tien ? `, kèm ${k.tien}` : ""}` : `${tenHd(k.goi)} gửi ${k.tien} cho ${tenHd(k.diaChi)}`;
      them(k, "vao", t, f ? (f === "receive" ? "receive()" : "function " + f) : "");
    } else if (loai === "huy" || loai === "thieu") {
      if (loai === "huy") { so.clear(); k.anhSo.forEach((v, x) => so.set(x, v)); }
      them(k, "huy", loai === "thieu" ? `quỹ không đủ tiền để gửi ${k.tien}, lệnh gửi trả về false` : `${k.ham || "lời gọi"} bị hủy, mọi thay đổi trong lời gọi này được hoàn tác`, "");
    } else if (k.ham && k.ham !== "soDu") them(k, "ra", `${k.ham} kết thúc`, "");
  };
  // ô của soDu[x] = keccak256(x || 0)
  const o = Object.fromEntries([A, C, D, ke].map(x => [String(BigInt("0x" + X.hex(keccak256(X.noi(X.soByte(BigInt("0x" + x), 32), new Uint8Array(32)))))), x]));
  m.theoVet = (k, pc, t) => {
    if (k.diaChi !== q || k.ham === "soDu") return;
    const s = k.nganXep, c = s.length - 1;
    if (t === "SLOAD" && k.ham === "rut") { const x = o[String(s[c])]; if (x) them(k, "doc", `đọc soDu của ${tenHd(x)} = ${so.get(x) || 0n}`, "uint256 v = soDu", "function rut"); }
    if (t === "SSTORE") {
      const x = o[String(s[c])], v = s[c - 1]; if (!x) return;
      so.set(x, v);
      const [ma, tu] = k.ham === "rut" ? ["soDu[msg.sender] = 0", "function rut"] : k.ham === "gui" ? ["function gui", ""] : [x === ke ? "soDu[msg.sender] -= v" : "soDu[den] += v", "function chuyen"];
      them(k, "ghi", `ghi soDu của ${tenHd(x)} = ${v}`, ma, tu);
    }
    if (t === "TLOAD") goi = k;
    if (t === "TSTORE") { const bat = (s[c - 1] & 255n) !== 0n; them(k, "khoa", bat ? "bật khóa dangChay" : "tắt khóa dangChay", bat ? "dangChay = true" : "dangChay = false", "modifier khoa"); }
    if (t === "REVERT" && ten === "QuyKhoaLoi" && k.ham === "rut" && goi === k && !su.some(e => e.k === k)) them(k, "chan", k.sau > 1 ? "khóa đang bật, quỹ hoàn tác với lỗi TaiNhap" : "lệnh gửi thất bại, require hoàn tác", k.sau > 1 ? "revert TaiNhap" : "require(ok", k.sau > 1 ? "modifier khoa" : "function rut");
    else if (t === "REVERT" && k.ham === "rut") them(k, "chan", "lệnh gửi thất bại, require hoàn tác", "require(ok", "function rut");
  };
}
const ket = (m, q, ke, b, su) => ({ ok: b.ok, gas: b.gas, quy: Number(m.lay(q).soDu), ke: Number(m.lay(ke).soDu), su });

function tanCong(ten, lan) {                // bên tấn công gửi 100, gọi lại rut `lan` lần
  const { m, q } = dung(ten), ke = m.giaoDich(C, null, X.noi(X.tuHex(HD.ma.TanCong), X.soByte(BigInt("0x" + q), 32)), 0n, 10000000).diaChi, su = [];
  ghiVet(m, ten, "TanCong", q, ke, su);
  return ket(m, q, ke, m.giaoDich(C, ke, loiGoi("batDau(uint256)", BigInt(lan)), 100n, 5000000), su);
}
function tanCongCheo(ten) {                 // khi nhận tiền thì chuyển số dư cho đồng phạm, sau đó đồng phạm rút
  const { m, q } = dung(ten), ke = m.giaoDich(C, null, X.noi(X.tuHex(HD.ma.TanCongCheo), X.soByte(BigInt("0x" + q), 32), X.soByte(BigInt("0x" + D), 32)), 0n, 10000000).diaChi, su = [];
  ghiVet(m, ten, "TanCongCheo", q, ke, su);
  const b = m.giaoDich(C, ke, loiGoi("batDau()"), 100n, 5000000), r = m.giaoDich(D, q, loiGoi("rut()"), 0n, 5000000);
  return { ...ket(m, q, ke, b, su), ok: b.ok && r.ok, gas2: r.gas, dongPham: Number(m.lay(D).soDu) - 10000 };
}
return { tanCong, tanCongCheo, DONG, dong };
})();
if (typeof module !== "undefined") module.exports = TaiNhap;
