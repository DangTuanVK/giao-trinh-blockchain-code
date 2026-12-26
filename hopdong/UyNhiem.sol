// SPDX-License-Identifier: MIT
pragma solidity ^0.9.0;

/// LỖI: biến logic nằm ở ô 0, trùng với biến đầu tiên của hợp đồng logic.
contract UyNhiemLoi {
    address public logic;

    constructor(address l) { logic = l; }

    fallback() external payable { _uyNhiem(logic); }

    function _uyNhiem(address l) internal {
        assembly {
            calldatacopy(0, 0, calldatasize())
            let ok := delegatecall(gas(), l, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            switch ok
            case 0 { revert(0, returndatasize()) }
            default { return(0, returndatasize()) }
        }
    }
}

/// Đúng: địa chỉ logic và quản trị nằm ở ô suy từ mã băm (ERC-1967).
contract UyNhiem {
    bytes32 constant O_LOGIC =
        bytes32(uint256(keccak256("eip1967.proxy.implementation")) - 1);
    bytes32 constant O_QUAN_TRI =
        bytes32(uint256(keccak256("eip1967.proxy.admin")) - 1);

    error KhongPhaiQuanTri();

    constructor(address l) {
        _ghi(O_LOGIC, l);
        _ghi(O_QUAN_TRI, msg.sender);
    }

    function nangCap(address l) external {
        if (msg.sender != _doc(O_QUAN_TRI)) revert KhongPhaiQuanTri();
        _ghi(O_LOGIC, l);
    }

    fallback() external payable {
        address l = _doc(O_LOGIC);
        assembly {
            calldatacopy(0, 0, calldatasize())
            let ok := delegatecall(gas(), l, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            switch ok
            case 0 { revert(0, returndatasize()) }
            default { return(0, returndatasize()) }
        }
    }

    function _doc(bytes32 o) private view returns (address x) {
        assembly { x := sload(o) }
    }

    function _ghi(bytes32 o, address x) private {
        assembly { sstore(o, x) }
    }
}

contract DemV1 {
    uint256 public dem;
    address public chu;

    function khoiTao() external {
        require(chu == address(0), "da khoi tao");
        chu = msg.sender;
    }

    function tang() external { dem += 1; }
}

contract DemV2 {
    uint256 public dem;
    address public chu;
    uint256 public buoc;            // biến mới thêm ở cuối

    function datBuoc(uint256 b) external {
        require(msg.sender == chu, "khong phai chu");
        buoc = b;
    }

    function tang() external { dem += buoc == 0 ? 1 : buoc; }
}

/// LỖI: đổi thứ tự biến so với DemV1.
contract DemV2Loi {
    address public chu;
    uint256 public dem;

    function tang() external { dem += 1; }
}
