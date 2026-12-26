// SPDX-License-Identifier: MIT
pragma solidity ^0.9.0;

interface IToken {
    function transfer(address to, uint256 v) external returns (bool);
    function transferFrom(address a, address b, uint256 v)
        external returns (bool);
    function balanceOf(address x) external view returns (uint256);
}

/// Sàn tích không đổi cho hai token, phí 0,3%, cổ phần thanh khoản nội bộ.
contract San {
    IToken public immutable x;
    IToken public immutable y;
    uint256 public rx;                          // dự trữ đã ghi nhận
    uint256 public ry;
    uint256 public tongCoPhan;
    mapping(address => uint256) public coPhan;

    error QuaIt(uint256 nhan, uint256 can);

    constructor(IToken x_, IToken y_) { x = x_; y = y_; }

    function nap(uint256 dx, uint256 dy) external returns (uint256 s) {
        s = tongCoPhan == 0 ? _can(dx * dy)
            : _nhoNhat(dx * tongCoPhan / rx, dy * tongCoPhan / ry);
        x.transferFrom(msg.sender, address(this), dx);
        y.transferFrom(msg.sender, address(this), dy);
        (rx, ry) = (rx + dx, ry + dy);
        coPhan[msg.sender] += s;
        tongCoPhan += s;
    }

    function rut(uint256 s) external returns (uint256 dx, uint256 dy) {
        (dx, dy) = (s * rx / tongCoPhan, s * ry / tongCoPhan);
        coPhan[msg.sender] -= s;
        tongCoPhan -= s;
        (rx, ry) = (rx - dx, ry - dy);
        x.transfer(msg.sender, dx);
        y.transfer(msg.sender, dy);
    }

    /// Đổi token vào (x nếu xVao) lấy token kia; ít nhất itNhat.
    function doi(bool xVao, uint256 vao, uint256 itNhat)
        external returns (uint256 ra)
    {
        (uint256 a, uint256 b) = xVao ? (rx, ry) : (ry, rx);
        uint256 v = vao * 997;
        ra = b * v / (a * 1000 + v);            // làm tròn xuống
        if (ra < itNhat) revert QuaIt(ra, itNhat);
        (rx, ry) = xVao ? (rx + vao, ry - ra) : (rx - ra, ry + vao);
        (IToken t, IToken u) = xVao ? (x, y) : (y, x);
        t.transferFrom(msg.sender, address(this), vao);
        u.transfer(msg.sender, ra);
    }

    function _can(uint256 v) private pure returns (uint256 r) {
        r = v;
        uint256 t = (v + 1) / 2;
        while (t < r) (r, t) = (t, (v / t + t) / 2);
    }

    function _nhoNhat(uint256 p, uint256 q) private pure returns (uint256)
    {
        return p < q ? p : q;
    }
}
