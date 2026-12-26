// SPDX-License-Identifier: MIT
pragma solidity ^0.9.0;

import {IToken, San} from "./San.sol";

interface INguonGia {
    /// Giá của một đơn vị x tính theo y, nhân 1e6.
    function gia() external view returns (uint256);
}

/// LỖI: giá tức thời, đổi được trong cùng giao dịch.
contract GiaTucThoiLoi is INguonGia {
    San immutable san;
    constructor(San s) { san = s; }
    function gia() external view returns (uint256) {
        return san.ry() * 1e6 / san.rx();
    }
}

/// Giá do một bên được chỉ định cập nhật, có giới hạn tuổi.
contract GiaCapNhat is INguonGia {
    address immutable nguoi = msg.sender;
    uint256 g;
    uint256 luc;

    error GiaCu();

    function dat(uint256 v) external {
        require(msg.sender == nguoi);
        (g, luc) = (v, block.timestamp);
    }

    function gia() external view returns (uint256) {
        if (g == 0 || block.timestamp - luc > 1 hours) revert GiaCu();
        return g;
    }
}

/// Cho vay y với thế chấp x, tỉ lệ vay tối đa 75%, không tính lãi.
contract ChoVay {
    IToken public immutable x;
    IToken public immutable y;
    INguonGia public immutable nguon;
    mapping(address => uint256) public theChap;
    mapping(address => uint256) public no;

    error VuotHanMuc(uint256 no, uint256 toiDa);

    constructor(IToken x_, IToken y_, INguonGia n) {
        (x, y, nguon) = (x_, y_, n);
    }

    function guiTheChap(uint256 v) external {
        theChap[msg.sender] += v;
        x.transferFrom(msg.sender, address(this), v);
    }

    function hanMuc(address a) public view returns (uint256) {
        return theChap[a] * nguon.gia() / 1e6 * 75 / 100;
    }

    function vay(uint256 v) external {
        no[msg.sender] += v;
        uint256 h = hanMuc(msg.sender);
        if (no[msg.sender] > h) revert VuotHanMuc(no[msg.sender], h);
        y.transfer(msg.sender, v);
    }
}

interface INguoiVay {
    function nhanVay(uint256 v) external;
}

/// Cho vay chớp nhoáng token y: phải trả đủ trước khi hàm kết thúc.
contract VayNhanh {
    IToken public immutable y;

    error ChuaTra(uint256 co, uint256 can);

    constructor(IToken y_) { y = y_; }

    function vay(uint256 v) external {
        uint256 truoc = y.balanceOf(address(this));
        y.transfer(msg.sender, v);
        INguoiVay(msg.sender).nhanVay(v);
        uint256 sau = y.balanceOf(address(this));
        if (sau < truoc) revert ChuaTra(sau, truoc);
    }
}

interface IERC20Du is IToken {
    function approve(address a, uint256 v) external returns (bool);
}

/// Đẩy giá x trên sàn bằng tiền vay chớp nhoáng, vay quá mức, trả nợ.
contract TanCongGia is INguoiVay {
    IERC20Du immutable x;
    IERC20Du immutable y;
    San immutable san;
    ChoVay immutable cho;
    VayNhanh immutable nhanh;
    uint256 theChap;

    constructor(IERC20Du x_, IERC20Du y_, San s, ChoVay c, VayNhanh n) {
        (x, y, san, cho, nhanh) = (x_, y_, s, c, n);
        x.approve(address(s), type(uint256).max);
        y.approve(address(s), type(uint256).max);
        x.approve(address(c), type(uint256).max);
    }

    function batDau(uint256 v, uint256 tc) external {
        theChap = tc;
        nhanh.vay(v);
        y.transfer(msg.sender, y.balanceOf(address(this)));
        x.transfer(msg.sender, x.balanceOf(address(this)));
    }

    function nhanVay(uint256 v) external {
        uint256 muaDuoc = san.doi(false, v, 0);     // 1. đẩy giá x lên
        cho.guiTheChap(theChap);                    // 2. thế chấp ít x
        uint256 co = y.balanceOf(address(cho));
        uint256 h = cho.hanMuc(address(this));
        cho.vay(h < co ? h : co);                   // 3. vay theo giá giả
        san.doi(true, muaDuoc, 0);                  // 4. bán lại x
        y.transfer(address(nhanh), v);              // 5. trả nợ
    }
}
