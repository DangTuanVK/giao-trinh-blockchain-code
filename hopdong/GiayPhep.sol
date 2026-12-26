// SPDX-License-Identifier: MIT
pragma solidity ^0.9.0;

/// LỖI: chữ ký không gắn với hợp đồng, chuỗi và lần dùng.
contract GiayPhepLoi {
    mapping(address => uint256) public soDu;

    function nap(address x) external payable { soDu[x] += msg.value; }

    function chuyen(address tu, address den, uint256 v, uint8 kv,
                    bytes32 r, bytes32 s) external {
        bytes32 e = keccak256(abi.encode(den, v));
        require(ecrecover(e, kv, r, s) == tu, "sai chu ky");
        soDu[tu] -= v;
        soDu[den] += v;
    }
}

/// Đúng: thông điệp có cấu trúc theo EIP-712, có số dùng một lần và hạn.
contract GiayPhep {
    mapping(address => uint256) public soDu;
    mapping(address => uint256) public so;
    bytes32 public immutable mien;
    bytes32 constant KIEU = keccak256(
        "Chuyen(address den,uint256 v,uint256 so,uint256 han)");

    error SaiChuKy();
    error HetHan();

    constructor() {
        mien = keccak256(abi.encode(keccak256(
            "EIP712Domain(uint256 chainId,address verifyingContract)"),
            block.chainid, address(this)));
    }

    function nap(address x) external payable { soDu[x] += msg.value; }

    function chuyen(address tu, address den, uint256 v, uint256 han,
                    uint8 kv, bytes32 r, bytes32 s) external {
        if (block.timestamp > han) revert HetHan();
        bytes32 than = keccak256(abi.encode(KIEU, den, v, so[tu]++, han));
        bytes32 e = keccak256(abi.encodePacked("\x19\x01", mien, than));
        address ai = ecrecover(e, kv, r, s);
        if (ai == address(0) || ai != tu) revert SaiChuKy();
        soDu[tu] -= v;
        soDu[den] += v;
    }
}
