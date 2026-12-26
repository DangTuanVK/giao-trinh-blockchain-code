"""Sửa một giá trị trong cấu hình kênh dạng JSON: han <thời hạn> | tatca."""
import json
import sys

vao, ra, viec, *doi = sys.argv[1:]
c = json.load(open(vao))["data"]["data"][0]["payload"]["data"]["config"]
json.dump(c, open(vao + ".cu", "w"))
nhom = c["channel_group"]["groups"]
if viec == "han":                       # thời hạn cắt khối, nhóm Orderer
    nhom["Orderer"]["values"]["BatchTimeout"]["value"]["timeout"] = doi[0]
else:                                   # chứng thực cần mọi tổ chức
    cs = nhom["Application"]["policies"]["Endorsement"]
    cs["policy"]["value"]["rule"] = "ALL"
json.dump(c, open(ra, "w"))
