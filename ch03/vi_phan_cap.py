"""Từ entropy tới địa chỉ; tự sinh địa chỉ từ khóa công khai mở rộng; rò khóa cha."""
from dia_chi import dia_chi_eth, hash160, taproot
from minichain.duong_cong import SECP256K1 as E, nen
from minichain.ma_hoa import bech32
from minichain.vi import (_hmac, con_cong_khai, con_bi_mat, cum_tu, cum_tu_dung, hat_giong,
                          theo_duong)

e = b"\x7f" * 16                                       # véc-tơ kiểm thử của BIP-39
print("entropy 7f...7f:", cum_tu(e))
sai = cum_tu(e).replace("yellow", "zoo")
print("sửa từ cuối thành zoo, tổng kiểm đúng:", cum_tu_dung(sai))

cum = cum_tu(bytes(16))
print("\nentropy 00...00:", cum)
S = hat_giong(cum)
print("hạt giống:", S.hex()[:32] + "...")
d, _ = theo_duong(S, "m/84'/0'/0'/0/0")
print("m/84'/0'/0'/0/0 :", bech32("bc", 0, hash160(nen(E.nhan(d)))))
d, _ = theo_duong(S, "m/86'/0'/0'/0/0")
print("m/86'/0'/0'/0/0 :", bech32("bc", 1, taproot(E.nhan(d))))
for i in range(2):
    d, _ = theo_duong(S, f"m/44'/60'/0'/0/{i}")
    print(f"m/44'/60'/0'/0/{i}:", dia_chi_eth(E.nhan(d)))
S2 = hat_giong(cum, "Hà Nội")
d, _ = theo_duong(S2, "m/44'/60'/0'/0/0")
print("thêm mật khẩu phụ:", dia_chi_eth(E.nhan(d)))

# Máy chủ bán hàng chỉ giữ khóa công khai mở rộng của nhánh m/44'/60'/0'/0
d_cha, c_cha = theo_duong(S, "m/44'/60'/0'/0")
P_cha = E.nhan(d_cha)
print("\nmáy chủ tự sinh địa chỉ 0, 1:",
      [dia_chi_eth(con_cong_khai(P_cha, c_cha, i)[0])[:10] for i in range(2)])

# Lộ một khóa con thường cùng (P, c) của cha -> tính được khóa bí mật cha
d1, _ = con_bi_mat(d_cha, c_cha, 1)
trai, _ = _hmac(c_cha, nen(P_cha) + (1).to_bytes(4, "big"))
print("tính lại khóa bí mật cha từ khóa con 1:", (d1 - trai) % E.n == d_cha)
