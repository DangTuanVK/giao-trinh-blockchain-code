"""Ngữ cảnh của ba lệnh gọi và ba cách kết thúc một khung."""
from minichain.may_ao import MayAo, hop_ngu

A, G, D = "aa" * 20, "11" * 20, "22" * 20      # người gửi, bên gọi, đích
TEN = {int(A, 16): "người gửi", int(G, 16): "bên gọi", int(D, 16): "đích"}
GHI = hop_ngu("ADDRESS PUSH 0 SSTORE CALLER PUSH 1 SSTORE "
              "CALLVALUE PUSH 2 SSTORE STOP")


def goi(ten: str, tien=0, gas=100_000) -> bytes:
    """Mã gọi D và ghi kết quả (0/1) vào ô 9."""
    v = f"PUSH {tien} " if ten == "CALL" else ""
    return hop_ngu(f"PUSH 0 PUSH 0 PUSH 0 PUSH 0 {v}PUSH {int(D, 16)} "
                   f"PUSH {gas} {ten} PUSH 9 SSTORE STOP")


def chay(ma_g, ma_d, tien=7, gas=200_000):
    m = MayAo()
    m.lay(A).so_du = 100
    m.lay(G).ma, m.lay(D).ma = ma_g, ma_d
    return m, m.giao_dich(A, G, b"", tien, gas)


for ten in ("CALL", "DELEGATECALL", "STATICCALL"):
    m, b = chay(goi(ten, 5), GHI)
    print(ten, "-> kết quả", m.lay(G).kho.get(9, 0))
    for x, d in (("bên gọi", G), ("đích", D)):
        kho = {o: v for o, v in m.lay(d).kho.items() if o != 9 and v}
        if kho:
            print(f"   lưu trữ của {x}: ADDRESS = {TEN[kho[0]]}, "
                  f"CALLER = {TEN[kho[1]]}, CALLVALUE = {kho[2]}")

print("\nđích kết thúc bằng   kết quả  gas cả giao dịch  ô 5 của đích")
for ten, duoi in (("STOP", "STOP"), ("REVERT", "PUSH 0 PUSH 0 REVERT"),
                  ("INVALID", "INVALID")):
    m, b = chay(goi("CALL"), hop_ngu(f"PUSH 1 PUSH 5 SSTORE {duoi}"))
    print(f"{ten:20} {m.lay(G).kho.get(9, 0):7} {b.gas:17} "
          f"{m.lay(D).kho.get(5, 0):13}")

con = 1.0
for i in range(1, 1025):
    con *= 63 / 64
    if i in (1, 10, 100, 340, 1024):
        print(f"sau {i:4} lời gọi lồng nhau: còn tối đa {con:.3%} gas")
