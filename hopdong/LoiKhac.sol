// SPDX-License-Identifier: MIT
pragma solidity ^0.9.0;

// Các hợp đồng trong tệp này cố ý chứa lỗi để học.

/// LỖI: phép nhân tràn trong khối unchecked, cùng dạng CVE-2018-10299.
contract TranSoLoi {
    mapping(address => uint256) public balanceOf;

    constructor() { balanceOf[msg.sender] = 1000; }

    function guiNhieu(address[] calldata den, uint256 v) external {
        unchecked {
            uint256 tong = den.length * v;
            require(balanceOf[msg.sender] >= tong, "thieu so du");
            balanceOf[msg.sender] -= tong;
            for (uint256 i = 0; i < den.length; i++)
                balanceOf[den[i]] += v;
        }
    }
}

/// LỖI: kiểm quyền bằng tx.origin.
contract ViOriginLoi {
    address public chu = msg.sender;

    function tra(address payable den, uint256 v) external {
        require(tx.origin == chu, "khong phai chu");
        (bool ok, ) = den.call{value: v}("");
        require(ok);
    }

    receive() external payable {}
}

contract TrangLuaDao {
    function nhanQua(ViOriginLoi vi) external {
        vi.tra(payable(address(this)), address(vi).balance);
    }
    receive() external payable {}
}

/// LỖI: một người từ chối nhận tiền khiến mọi người không nhận được.
contract DauGiaLoi {
    address public dan;
    uint256 public gia;

    function datGia() external payable {
        require(msg.value > gia, "gia thap");
        (bool ok, ) = dan.call{value: gia}("");
        require(ok, "hoan tien that bai");
        dan = msg.sender;
        gia = msg.value;
    }
}

/// Sửa: ghi nợ để người thua tự rút.
contract DauGia {
    address public dan;
    uint256 public gia;
    mapping(address => uint256) public choRut;

    function datGia() external payable {
        require(msg.value > gia, "gia thap");
        choRut[dan] += gia;
        dan = msg.sender;
        gia = msg.value;
    }

    function rut() external {
        uint256 v = choRut[msg.sender];
        choRut[msg.sender] = 0;
        (bool ok, ) = msg.sender.call{value: v}("");
        require(ok, "gui that bai");
    }
}

/// Người đặt giá không có hàm nhận tiền.
contract TuChoiNhan {
    function dat(DauGiaLoi d) external payable {
        d.datGia{value: msg.value}();
    }
}
