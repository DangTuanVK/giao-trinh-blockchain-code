// SPDX-License-Identifier: MIT
pragma solidity ^0.9.0;

/// Bố trí biến trạng thái trong các ô lưu trữ 32 byte.
contract BoTri {
    uint256 public a = 1;                       // ô 0
    address public chu = msg.sender;            // ô 1, 20 byte thấp
    uint64 public han = 7;                      // ô 1, 8 byte tiếp theo
    bool public mo = true;                      // ô 1, 1 byte
    uint128 public b = 2;                       // ô 2 (ô 1 hết chỗ)
    mapping(address => uint256) public diem;    // ô 3, giá trị ở nơi khác
    uint256[] public day_;                      // ô 4 giữ độ dài

    function ghi(address x, uint256 v) external {
        diem[x] = v;
        day_.push(v);
    }

    /// Đọc từng phần tử vào bộ nhớ: mỗi vòng một SLOAD.
    function tong() external view returns (uint256 s) {
        for (uint256 i = 0; i < day_.length; i++) s += day_[i];
    }

    function tongGoi(uint256[] calldata x)
        external pure returns (uint256 s)
    {
        for (uint256 i = 0; i < x.length; i++) s += x[i];
    }
}
