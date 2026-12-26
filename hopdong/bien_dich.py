"""Biên dịch mọi tệp .sol của thư mục này bằng solc 0.9.0 (tùy chọn).

Kết quả bien-dich.json đã có sẵn trong kho; chỉ cần chạy lại khi sửa .sol:
    SOLC=/đường/dẫn/solc python3 hopdong/bien_dich.py
"""
import glob
import json
import os
import subprocess

THU_MUC = os.path.dirname(os.path.abspath(__file__))


def khai(x) -> str:
    return x["name"] + "(" + ",".join(i["type"] for i in x["inputs"]) + ")"


tep = sorted(os.path.basename(f) for f in glob.glob(THU_MUC + "/*.sol"))
p = subprocess.run([os.environ.get("SOLC", "solc"), "--optimize",
                    "--evm-version", "osaka", "--metadata-hash", "none",
                    "--combined-json", "abi,bin,bin-runtime"] + tep,
                   cwd=THU_MUC, stdout=subprocess.PIPE, check=True)
ra = {}
for ten, d in sorted(json.loads(p.stdout)["contracts"].items()):
    if not d["bin"]:
        continue
    abi = d["abi"]
    ra[ten.split(":")[1]] = {
        "tep": ten.split(":")[0], "ma": d["bin"],
        "tao": [i["type"] for x in abi if x["type"] == "constructor"
                for i in x["inputs"]],
        "ham": {khai(x): [o["type"] for o in x["outputs"]]
                for x in abi if x["type"] == "function"},
        "loi": [khai(x) for x in abi if x["type"] == "error"],
        "su_kien": [khai(x) for x in abi if x["type"] == "event"]}
with open(THU_MUC + "/bien-dich.json", "w", encoding="utf-8") as f:
    json.dump(ra, f, indent=1, ensure_ascii=False)
    f.write("\n")
print(len(tep), "tệp,", len(ra), "hợp đồng")
