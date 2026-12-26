"""Chi phí neo mã băm 32 byte lên bốn chuỗi công khai: từng bản ghi và theo lô.
Giá và phí chụp ngày 26/12/2026; đổi các hằng số để tính lại."""
from math import ceil, log2

GIA = {"Bitcoin": 49216, "Ethereum": 1568.86, "Solana": 59.93, "Stellar": 0.115041}
SAT_VB = 1                              # mempool.space, mọi mức ưu tiên
CO_SO = 77_991_126                      # wei, phí cơ sở khối 26713260

# Bitcoin: một đầu vào P2WPKH, OP_RETURN 32 byte, một đầu ra tiền thừa
VB = ceil((4 * (10 + 41 + 31 + 43) + 110) / 4)
# Ethereum: 21000 cộng giá sàn 40 gas cho mỗi byte dữ liệu khác 0 (EIP-7623)
GAS = 21000 + 40 * 32
PHI = {"Bitcoin": VB * SAT_VB / 1e8, "Ethereum": GAS * CO_SO / 1e18,
       "Solana": 5000 / 1e9, "Stellar": 100 / 1e7}

if __name__ == "__main__":
    print("Bitcoin %d vB, Ethereum %d gas" % (VB, GAS))
    N, LO = 10_000_000, 365 * 24            # bản ghi mỗi năm; neo mỗi giờ
    print("nền tảng   phí một giao dịch      USD     10 triệu lần/năm   neo mỗi giờ/năm")
    for t, p in PHI.items():
        u = p * GIA[t]
        print("%-9s %14.8f coin %10.7f %13s USD %12s USD"
              % (t, p, u, format(u * N, ",.0f"), format(u * LO, ",.4f")))
    moi = N / LO
    print("mỗi lô %.0f bản ghi, bằng chứng tối đa %d mã băm = %d byte"
          % (moi, ceil(log2(moi)), 32 * ceil(log2(moi))))
    print("nếu phí tăng 100 lần, neo mỗi giờ trên Bitcoin: %s USD/năm"
          % format(100 * PHI["Bitcoin"] * GIA["Bitcoin"] * LO, ",.0f"))
