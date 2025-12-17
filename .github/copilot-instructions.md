# Copilot Instructions for formal-sc-lab

## Project Overview
Educational smart contract security lab demonstrating reentrancy vulnerabilities and formal verification tools. Core components:
- **Contracts**: Vulnerable vs. safe vault implementations ([contracts/](../contracts/))
- **Testing**: Hardhat tests reproducing exploits ([test/replay-exploit.ts](../test/replay-exploit.ts))
- **Formal Verification**: Manticore symbolic execution and Certora prover specs

## Architecture & Key Files

### Smart Contracts (Solidity 0.8.20)
- [VulnerableVault.sol](../contracts/VulnerableVault.sol): Deliberately vulnerable to reentrancy (external call before state update)
- [SafeVault.sol](../contracts/SafeVault.sol): Protected with custom `nonReentrant` modifier using locked flag
- [ReentrancyAttacker.sol](../contracts/ReentrancyAttacker.sol): Exploit contract with `receive()` hook for reentrant calls

**Pattern**: State changes MUST occur before external calls. SafeVault uses `locked` boolean guard, not OpenZeppelin's ReentrancyGuard.

### Formal Verification Tools

#### Manticore ([manticore/analyze_vault.py](../manticore/analyze_vault.py))
- Symbolic execution detecting reentrancy paths
- Inlines Solidity source strings (not file imports)
- **Windows caveat**: Run in WSL2 for stable dependency resolution

#### Certora ([certora/](../certora/))
- [vault.spec](../certora/specs/vault.spec): CVL invariants/rules (NonNegativeBalances, WithdrawDoesNotUnderflow, DepositIncreasesBalance)
- [vault.conf](../certora/conf/vault.conf): JSON config pointing to SafeVault
- **Auth**: Requires `CERTORAKEY` environment variable (never commit keys)

## Developer Workflows

### Standard Testing
```powershell
npm install              # First-time setup
npx hardhat test         # Runs reentrancy exploit demo
```

### Manticore Analysis
**Preferred on Windows**: Use WSL2 Ubuntu
```bash
pip install manticore py-solc-x
python3 manticore/analyze_vault.py
```
Auto-downloads solc 0.8.20 on first run.

### Certora Verification
**Setup** (PowerShell):
```powershell
pip install certora-cli
$env:CERTORAKEY="<your-key>"
certoraRun certora/conf/vault.conf
```

For persistent keys, use `.env` file with `Get-Content .env | ForEach-Object { ... }` pattern from [README.md](../README.md#L30-L34).

## Project Conventions

### Solidity Patterns
- **Custom reentrancy guard**: Uses `bool private locked` instead of importing external libraries
- **Interface-based attacks**: `IVault` interface for attacker contract demonstrates real-world exploit patterns
- **Minimal contracts**: No dependencies, self-contained demonstrations

### TypeScript/Hardhat
- Uses Hardhat Toolbox (includes Chai, Ethers, Typechain)
- Test pattern: Deploy contracts → victim deposits → attacker exploits → assert balance drain
- Typechain types generated in [typechain-types/](../typechain-types/)

### Formal Specs (Certora CVL)
- `using <Contract> as V` for contract binding
- `env e` represents transaction context (sender, value, block)
- `with { sender: a, value: v }` for call-site parameters
- Focus on state transition properties (balance arithmetic, underflow prevention)

## Critical Knowledge

### Why Two Vault Versions?
Demonstrates before/after fix:
1. **VulnerableVault**: Classic CEI violation (external call at [L15-16](../contracts/VulnerableVault.sol#L15-L16), state update at [L18](../contracts/VulnerableVault.sol#L18))
2. **SafeVault**: Fixes with modifier pattern (state update at [L20](../contracts/SafeVault.sol#L20) before external call at [L21](../contracts/SafeVault.sol#L21))

### Manticore Inlining Strategy
Python script uses raw string literals for contracts instead of file imports because Manticore's API expects source code strings for `compile_source()`. When modifying contracts, update both [contracts/](../contracts/) files AND [analyze_vault.py](../manticore/analyze_vault.py) inline copies.

### Environment-Specific Gotchas
- **Windows**: Manticore may have C++ build dependency issues → use WSL2
- **Certora**: Key must be in environment variable, not config file
- **Solc**: Hardhat uses 0.8.20 ([hardhat.config.ts](../hardhat.config.ts#L5)), ensure verification tools match

## Adding New Verification Rules
1. Add CVL rule to [vault.spec](../certora/specs/vault.spec)
2. Follow existing pattern: declare `env e`, set preconditions with `require`, call contract method, assert postconditions
3. Run `certoraRun certora/conf/vault.conf` to verify
4. Check [Certora docs](https://docs.certora.com/) for advanced features (parametric rules, ghosts, hooks)
