// Phần dùng chung của các trang thí nghiệm: thanh điều hướng, thẻ, lưới bit, đồng hồ.
"use strict";
(() => {
const TRANG = [["bam", "Mã băm"], ["merkle", "Cây Merkle"], ["chu-ky", "Chữ ký số"], ["vi", "Địa chỉ ví"], ["kien-truc", "Kiến trúc nút"], ["chuoi", "Tự dựng chuỗi"], ["mang", "Mạng ba nút"], ["dong-thuan", "Đồng thuận"], ["san", "Sàn tự động"]];
const nay = document.body.dataset.trang, vt = TRANG.findIndex(x => x[0] === nay);
const el = (ten, html, lop) => { const e = document.createElement(ten); e.innerHTML = html; if (lop) e.className = lop; return e; };
document.body.prepend(el("div", `<div><a class="ten" href="index.html">Thí nghiệm Blockchain</a><nav aria-label="Các thí nghiệm">${TRANG.map(([i, t]) => `<a href="${i}.html"${i === nay ? ' aria-current="page"' : ""}>${t}</a>`).join("")}</nav></div>`, "thanh"));

document.addEventListener("DOMContentLoaded", () => {
  const m = document.querySelector("main"), truoc = TRANG[vt - 1], sau = TRANG[vt + 1];
  if (vt >= 0) m.append(el("div", (truoc ? `<a href="${truoc[0]}.html">← ${truoc[1]}</a>` : "") + (sau ? `<a class="sau" href="${sau[0]}.html">${sau[1]} →</a>` : ""), "chuyen"));
  document.body.append(el("footer", `<div><p>Trang đi kèm <strong>Giáo trình Công nghệ Blockchain</strong> của TS. Đặng Minh Tuấn. Mọi giá trị được tính trong trình duyệt, trang không gửi dữ liệu đi đâu. Tiền và khóa trên trang chỉ để học, không dùng cho tài sản thật. <a href="https://github.com/DangTuanVK/giao-trinh-blockchain-code">Mã nguồn</a></p></div>`));
  const c = document.querySelector(".thanh [aria-current]");
  if (c) c.parentNode.scrollLeft = c.offsetLeft - c.parentNode.offsetLeft - 16;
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
