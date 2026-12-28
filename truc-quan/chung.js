// Phần dùng chung của các trang thí nghiệm: thanh điều hướng, thẻ, lưới bit, đồng hồ.
"use strict";
(() => {
const NHOM = [
  ["Nền tảng", [["bam", "Mã băm"], ["merkle", "Cây Merkle"], ["chu-ky", "Chữ ký số"], ["vi", "Địa chỉ ví"]]],
  ["Mạng và đồng thuận", [["kien-truc", "Kiến trúc nút"], ["chuoi", "Tự dựng chuỗi"], ["mang", "Mạng ba nút"], ["dong-thuan", "Đồng thuận Byzantine"], ["tan-cong-51", "Tấn công 51%"], ["co-phan", "Bằng chứng cổ phần"]]],
  ["Hợp đồng", [["may-ao", "Máy ảo từng lệnh"], ["tai-nhap", "Tấn công tái nhập"], ["san", "Sàn tự động"]]],
  ["Mở rộng", [["fabric", "Giao dịch Fabric"], ["kenh", "Kênh thanh toán"], ["phieu-kin", "Bỏ phiếu kín"]]],
];
const TRANG = NHOM.flatMap(x => x[1]);
const nay = document.body.dataset.trang, vt = TRANG.findIndex(x => x[0] === nay);
const el = (ten, html, lop) => { const e = document.createElement(ten); e.innerHTML = html; if (lop) e.className = lop; return e; };
document.body.prepend(el("div", `<div><a class="ten" href="index.html">Thí nghiệm Blockchain</a><nav aria-label="Các thí nghiệm">${NHOM.map(([t, ds]) => `<details${ds.some(x => x[0] === nay) ? ' class="nay"' : ""}><summary>${t}</summary><div>${ds.map(([i, x]) => `<a href="${i}.html"${i === nay ? ' aria-current="page"' : ""}>${x}</a>`).join("")}</div></details>`).join("")}</nav></div>`, "thanh"));

// mỗi lúc chỉ mở một nhóm; bấm ra ngoài hoặc phím Esc thì đóng
const MENU = [...document.querySelectorAll(".thanh details")];
const dong = tru => MENU.forEach(d => { if (d !== tru) d.open = false; });
MENU.forEach(d => { d.ontoggle = () => { if (d.open) dong(d); }; });
document.addEventListener("click", e => dong(e.target.closest(".thanh details")));
document.addEventListener("keydown", e => { if (e.key === "Escape") { const d = MENU.find(x => x.open); if (d) { dong(); d.firstChild.focus(); } } });

document.addEventListener("DOMContentLoaded", () => {
  const m = document.querySelector("main"), truoc = TRANG[vt - 1], sau = TRANG[vt + 1];
  if (vt >= 0) m.append(el("div", (truoc ? `<a href="${truoc[0]}.html">← ${truoc[1]}</a>` : "") + (sau ? `<a class="sau" href="${sau[0]}.html">${sau[1]} →</a>` : ""), "chuyen"));
  document.body.append(el("footer", `<div><p>Trang đi kèm <strong>Giáo trình Công nghệ Blockchain</strong> của TS. Đặng Minh Tuấn. Mọi giá trị được tính trong trình duyệt, trang không gửi dữ liệu đi đâu. Tiền và khóa trên trang chỉ để học, không dùng cho tài sản thật. <a href="https://github.com/DangTuanVK/giao-trinh-blockchain-code">Mã nguồn</a></p></div>`));
});

const UI = window.UI = {
  $: i => document.getElementById(i),
  giam: matchMedia("(prefers-reduced-motion: reduce)"),
  vn: x => x.toLocaleString("vi-VN", { maximumFractionDigits: 1 }),
  cuon(e) { e.scrollIntoView({ block: "start", behavior: UI.giam.matches ? "auto" : "smooth" }); },
  // mỗi việc một đồng hồ, chạy lại thì hủy lần trước; viec() trả về false là xong
  dongHo: {},
  dung(ten) { clearInterval(UI.dongHo[ten]); delete UI.dongHo[ten]; },
  lap(ten, ms, viec) {
    UI.dung(ten);
    if (UI.giam.matches) { while (viec() !== false); return; }
    UI.dongHo[ten] = setInterval(() => { if (viec() === false) UI.dung(ten); }, ms);
  },
  // lưới bit từ dãy từ 32 bit, cot ô mỗi hàng
  veBit(id, tu, lop = "m", cot = 32) {
    const e = UI.$(id);
    const n = 32 * tu.length;
    if (e.children.length !== n) e.innerHTML = "<i></i>".repeat(n);
    e.style.gridTemplateColumns = `repeat(${cot},1fr)`;
    for (let i = 0; i < n; i++) e.children[i].className = tu[i >> 5] >>> 31 - i % 32 & 1 ? lop : "";
  },
  tuTu: b => Array.from({ length: b.length / 4 }, (_, i) => b[4 * i] << 24 | b[4 * i + 1] << 16 | b[4 * i + 2] << 8 | b[4 * i + 3]),
  xor: (a, b) => a.map((x, i) => x ^ b[i]),
  // câu hỏi dự đoán: chọn đáp án trước, sau đó thí nghiệm chạy và hiện lời giải.
  // ds: [{ hoi, chon, dung, chay(xong), giai() }]; chay gọi xong() khi thí nghiệm kết thúc
  doan(id, ds) {
    const e = UI.$(id); let i = 0, da = null;
    const ve = xong => {
      const c = ds[i];
      e.innerHTML = `<p class="nho">Dự đoán trước khi chạy${ds.length > 1 ? `, câu ${i + 1} trên ${ds.length}` : ""}</p><h3>${c.hoi}</h3><div class="hang">${c.chon.map((x, j) => `<button data-j="${j}" ${da === null ? "" : "disabled"} class="${xong && j === c.dung ? "dung" : da === j ? "chon" : ""}">${x}</button>`).join("")}</div><div role="status">${da === null ? "" : xong ? `<p><b>${da === c.dung ? "Dự đoán đúng." : `Chưa đúng. Đáp án là: ${c.chon[c.dung]}.`}</b> ${typeof c.giai === "function" ? c.giai() : c.giai}</p>` : "<p>Đang chạy thí nghiệm…</p>"}</div>${da === null ? "" : xong ? `<button data-sau>${i < ds.length - 1 ? "Câu tiếp theo" : ds.length > 1 ? "Làm lại từ câu 1" : "Dự đoán lại"}</button>` : "<button data-xem>Xem đáp án ngay</button>"}`;
    };
    e.className = "doan"; ve();
    e.onclick = ev => {
      const n = ev.target.closest("button"); if (!n) return;
      if (n.dataset.j !== undefined) {
        da = Number(n.dataset.j); const luc = i, xong = () => { if (luc === i && da !== null && !e.querySelector("[data-sau]")) ve(true); };
        ve(false); if (ds[i].chay) ds[i].chay(xong); else xong();
        const s = e.querySelector("[data-sau],[data-xem]"); if (s) s.focus({ preventScroll: true });
      } else if (n.dataset.xem !== undefined) ve(true);
      else { i = (i + 1) % ds.length; da = null; ve(); e.querySelector("button").focus({ preventScroll: true }); }
    };
  },
  // section[data-the] trong khung thành các thẻ; #ten-the trên địa chỉ mở thẳng thẻ đó
  taoThe(khung) {
    const ds = [...khung.querySelectorAll(":scope>section[data-the]")];
    const tl = el("div", ds.map(s => `<button role="tab" id="the-${s.id}" aria-controls="${s.id}">${s.dataset.the}</button>`).join(""));
    tl.setAttribute("role", "tablist"); tl.setAttribute("aria-label", "Thí nghiệm trên trang này");
    ds[0].before(tl);
    const nut = [...tl.children];
    ds.forEach(s => { s.setAttribute("role", "tabpanel"); s.setAttribute("aria-labelledby", "the-" + s.id); });
    UI.moThe = id => {
      const k = Math.max(0, ds.findIndex(s => s.id === id));
      ds.forEach((s, i) => { s.hidden = i !== k; nut[i].setAttribute("aria-selected", i === k); nut[i].tabIndex = i === k ? 0 : -1; });
      if (tl.scrollWidth > tl.clientWidth) tl.scrollLeft = nut[k].offsetLeft - tl.offsetLeft - 16;
    };
    const chon = i => { UI.moThe(ds[i].id); history.replaceState(null, "", "#" + ds[i].id); };
    tl.onclick = e => { const i = nut.indexOf(e.target); if (i >= 0) chon(i); };
    tl.onkeydown = e => {
      const buoc = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (buoc) { const i = (nut.indexOf(e.target) + buoc + nut.length) % nut.length; chon(i); nut[i].focus(); }
    };
    addEventListener("hashchange", () => { if (ds.some(s => "#" + s.id === location.hash)) UI.moThe(location.hash.slice(1)); });
    UI.moThe(location.hash.slice(1));
  },
};
})();
