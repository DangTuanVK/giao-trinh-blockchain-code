"""Token ERC-20: dữ liệu gọi, sự kiện, lỗi và hạn mức."""
from minichain.abi import HopDong, chon_ham, loi_goi
from minichain.may_ao import MayAo

TEN = {"a1" * 20: "An", "b2" * 20: "Bình", "c3" * 20: "Chi"}
A, B, C = TEN

m = MayAo()
t = HopDong(m, "Token", A, 120)
t.goi(A, "transfer", B, 20)
d = loi_goi("transfer(address,uint256)", B, 30)
print("dữ liệu gọi của transfer(Bình, 30):")
print(" ", d[:4].hex())
for i in range(4, len(d), 32):
    print("   ", d[i:i+32].hex())


def goi(ai, ten, *tri):
    b = t.goi(ai, ten, *tri)
    kq = "xong" if b.ok else t.giai_loi(b.ra)
    doi = ", ".join(TEN.get(x, str(x)) for x in tri)
    print(f"{TEN[ai]:4} {ten}({doi}) -> {kq}, {b.gas} gas")
    for _, chu_de, du in b.nhat_ky:
        ten_sk = t.su_kien[chu_de[0].to_bytes(32, "big")].split("(")[0]
        x = [TEN[f"{c:040x}"] for c in chu_de[1:]]
        print(f"       sự kiện {ten_sk}({x[0]}, {x[1]}, "
              f"{int.from_bytes(du, 'big')})")


print()
goi(A, "transfer", B, 30)
goi(B, "transfer", C, 80)
goi(A, "approve", C, 25)
goi(C, "transferFrom", A, B, 20)
goi(C, "transferFrom", A, B, 20)
print("số dư:", {TEN[x]: t.xem("balanceOf", x) for x in TEN},
      "| tổng cung", t.xem("totalSupply"))
print("\nbộ chọn hàm:")
for h in ("transfer(address,uint256)", "approve(address,uint256)",
          "transferFrom(address,address,uint256)", "balanceOf(address)"):
    print(" ", chon_ham(h).hex(), h)
