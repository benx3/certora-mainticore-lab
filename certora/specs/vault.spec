using SafeVault as V;

invariant NonNegativeBalances(address a) {
    V.balances(a) >= 0
}

rule WithdrawDoesNotUnderflow(address a, uint256 amt) {
    env e;
    require amt > 0;

    uint256 b0 = V.balances(a);
    require b0 >= amt;

    V.withdraw(e, amt) with { sender: a };

    uint256 b1 = V.balances(a);
    assert b1 == b0 - amt;
}

rule DepositIncreasesBalance(address a, uint256 v) {
    env e;
    require v > 0;

    uint256 b0 = V.balances(a);

    V.deposit(e) with { sender: a, value: v };

    uint256 b1 = V.balances(a);
    assert b1 == b0 + v;
}
