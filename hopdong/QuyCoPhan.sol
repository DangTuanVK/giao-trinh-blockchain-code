// SPDX-License-Identifier: MIT
pragma solidity ^0.9.0;

import {IToken} from "./San.sol";

/// Quỹ góp theo cổ phần kiểu ERC-4626; phanAo = 0 thì có lỗi làm tròn.
contract QuyCoPhan {
    IToken public immutable tien;
    uint256 immutable phanAo;
    uint256 public tongCoPhan;
    mapping(address => uint256) public coPhan;

    constructor(IToken t, uint256 ao) { tien = t; phanAo = ao; }

    function taiSan() public view returns (uint256) {
        return tien.balanceOf(address(this));
    }

    function gui(uint256 v) external returns (uint256 s) {
        uint256 c = tongCoPhan + phanAo;
        s = c == 0 ? v : v * c / (taiSan() + (phanAo > 0 ? 1 : 0));
        coPhan[msg.sender] += s;
        tongCoPhan += s;
        tien.transferFrom(msg.sender, address(this), v);
    }

    function rut(uint256 s) external returns (uint256 v) {
        v = s * (taiSan() + (phanAo > 0 ? 1 : 0)) / (tongCoPhan + phanAo);
        coPhan[msg.sender] -= s;
        tongCoPhan -= s;
        tien.transfer(msg.sender, v);
    }
}
