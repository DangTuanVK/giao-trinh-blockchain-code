// SPDX-License-Identifier: MIT
pragma solidity ^0.9.0;

/// Token ERC-20 tối giản, dùng để học.
contract Token {
    string public constant name = "Token Giao Trinh";
    string public constant symbol = "TGT";
    uint8 public constant decimals = 0;

    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    event Transfer(address indexed from, address indexed to,
                   uint256 value);
    event Approval(address indexed owner, address indexed spender,
                   uint256 value);

    error ThieuSoDu(uint256 co, uint256 can);
    error ThieuHanMuc(uint256 co, uint256 can);

    constructor(uint256 cung) {
        totalSupply = cung;
        balanceOf[msg.sender] = cung;
        emit Transfer(address(0), msg.sender, cung);
    }

    function transfer(address to, uint256 v) external returns (bool) {
        _chuyen(msg.sender, to, v);
        return true;
    }

    function approve(address spender, uint256 v) external returns (bool) {
        allowance[msg.sender][spender] = v;
        emit Approval(msg.sender, spender, v);
        return true;
    }

    function transferFrom(address from, address to, uint256 v)
        external returns (bool)
    {
        uint256 h = allowance[from][msg.sender];
        if (h < v) revert ThieuHanMuc(h, v);
        allowance[from][msg.sender] = h - v;
        _chuyen(from, to, v);
        return true;
    }

    function _chuyen(address from, address to, uint256 v) private {
        uint256 co = balanceOf[from];
        if (co < v) revert ThieuSoDu(co, v);
        balanceOf[from] = co - v;
        balanceOf[to] += v;
        emit Transfer(from, to, v);
    }
}
