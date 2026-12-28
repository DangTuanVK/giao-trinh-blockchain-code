"""Xuất Quy.sol và mã byte đã biên dịch sang truc-quan/hop-dong.js."""
import json
import os

G = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(G, "bien-dich.json"), encoding="utf-8") as f:
    d = json.load(f)
with open(os.path.join(G, "Quy.sol"), encoding="utf-8") as f:
    nguon = f.read()
ma = {t: d[t]["ma"] for t in
      ("QuyLoi", "QuyDung", "QuyKhoaLoi", "TanCong", "TanCongCheo")}
ra = ("// Tệp do hopdong/xuat_js.py sinh ra từ Quy.sol và bien-dich.json, "
      "không sửa tay.\n\"use strict\";\nvar HopDongJs = "
      + json.dumps({"nguon": nguon, "ma": ma}, ensure_ascii=False, indent=0)
      + ";\nif (typeof module !== \"undefined\") module.exports = HopDongJs;\n")
with open(os.path.join(G, "../truc-quan/hop-dong.js"), "w",
          encoding="utf-8") as f:
    f.write(ra)
