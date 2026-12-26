"""Đọc các khối Fabric đã giải mã thành JSON: loại giao dịch, bên chứng
thực, tập đọc ghi, mã xác nhận. Dùng: doc_khoi.py <thư mục> <số khối>."""
import base64
import json
import sys

MA = {0: "VALID", 10: "ENDORSEMENT_POLICY_FAILURE", 11: "MVCC_READ_CONFLICT"}


def truong(b):
    """Tách thông điệp protobuf thành các cặp (số trường, giá trị)."""
    def so(i):
        n = d = 0
        while True:
            n |= (b[i] & 127) << d
            i, d = i + 1, d + 7
            if b[i - 1] < 128:
                return n, i
    i, ra = 0, []
    while i < len(b):
        the, i = so(i)
        v, i = so(i)
        if the & 7 == 2:            # chuỗi byte: v là độ dài
            v, i = b[i:i + v], i + v
        ra.append((the >> 3, v))
    return ra


def msp(b64):
    """Tên MSP là trường 1 của SerializedIdentity."""
    return dict(truong(base64.b64decode(b64)))[1].decode()


def phien_ban(d):
    v = d.get("version")
    if not v:
        return "chưa có"
    return "(%s, %s)" % (v.get("block_num", 0), v.get("tx_num", 0))


def in_tap(ten, rw):
    for r in rw.get("reads") or []:
        if ten == "lohang":
            print("     đọc %s phiên bản %s" % (r["key"], phien_ban(r)))
    for w in rw.get("writes") or []:
        gt = base64.b64decode(w.get("value") or "").decode("utf8", "replace")
        if ten == "lohang":
            print("     ghi %s = %s" % (w["key"], gt))


def in_giao_dich(d):
    for a in d["payload"]["data"]["actions"]:
        h = a["payload"]["action"]
        ben = [msp(e["endorser"]) for e in h["endorsements"]]
        print("     chứng thực:", ", ".join(ben))
        kq = h["proposal_response_payload"]["extension"]["results"]
        for ns in kq["ns_rwset"]:
            in_tap(ns["namespace"], ns["rwset"] or {})
            for c in ns.get("collection_hashed_rwset") or []:
                if c["collection_name"].startswith("_implicit"):
                    continue        # phiếu phê chuẩn của từng tổ chức
                # HashedRWSet: trường 2 là các phép ghi (1: khóa, 3: giá trị)
                for so, w in truong(base64.b64decode(c["hashed_rwset"])):
                    if so == 2:
                        w = dict(truong(w))
                        print("     tập %s: băm khóa %s..., băm giá trị %s..."
                              % (c["collection_name"], w[1].hex()[:16],
                                 w[3].hex()[:16]))


def main(thu_muc, n):
    for k in range(n):
        khoi = json.load(open("%s/k%d.json" % (thu_muc, k), encoding="utf8"))
        co = base64.b64decode(khoi["metadata"]["metadata"][2] or "")
        for i, d in enumerate(khoi["data"]["data"]):
            loai = d["payload"]["header"]["channel_header"]["type"]
            ten = {1: "cấu hình kênh", 3: "giao dịch"}.get(loai, loai)
            ma = MA.get(co[i], co[i]) if i < len(co) else "không có cờ"
            print("khối %d, vị trí %d: %s, %s" % (k, i, ten, ma))
            if loai == 3:
                in_giao_dich(d)


main(sys.argv[1], int(sys.argv[2]))
