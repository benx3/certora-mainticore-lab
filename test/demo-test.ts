import { ethers } from "hardhat";
import { expect } from "chai";

describe("Reentrancy Vulnerability Demo", () => {
  it("VulnerableVault: allows reentrancy attack", async () => {
    const [deployer, victim, attackerEOA] = await ethers.getSigners();

    // Deploy vulnerable vault
    const VulnVault = await ethers.getContractFactory("VulnerableVault");
    const vulnVault = await VulnVault.deploy();
    await vulnVault.waitForDeployment();

    // Victim deposits 5 ETH
    await vulnVault.connect(victim).deposit({ value: ethers.parseEther("5") });
    
    // Deploy attacker
    const Attacker = await ethers.getContractFactory("ReentrancyAttacker");
    const attacker = await Attacker.connect(attackerEOA).deploy(await vulnVault.getAddress());
    await attacker.waitForDeployment();

    const vaultBalBefore = await ethers.provider.getBalance(await vulnVault.getAddress());
    console.log("Vault balance before attack:", ethers.formatEther(vaultBalBefore), "ETH");

    // Attacker deposits 1 ETH and performs 1 reentrant withdrawal
    await attacker.connect(attackerEOA).attack(
      ethers.parseEther("1"), 
      1,  // Only 1 reentrancy to avoid gas issues
      { value: ethers.parseEther("1"), gasLimit: 500000 }
    );

    const vaultBalAfter = await ethers.provider.getBalance(await vulnVault.getAddress());
    console.log("Vault balance after attack:", ethers.formatEther(vaultBalAfter), "ETH");
    console.log("ETH drained:", ethers.formatEther(vaultBalBefore - vaultBalAfter), "ETH");

    // Should drain 2 ETH (1 initial + 1 reentrancy) but only deposited 1 ETH
    expect(vaultBalBefore - vaultBalAfter).to.equal(ethers.parseEther("2"));
  });

  it("SafeVault: prevents reentrancy attack", async () => {
    const [deployer, victim, attackerEOA] = await ethers.getSigners();

    // Deploy safe vault
    const SafeVaultContract = await ethers.getContractFactory("SafeVault");
    const safeVault = await SafeVaultContract.deploy();
    await safeVault.waitForDeployment();

    // Victim deposits 5 ETH
    await safeVault.connect(victim).deposit({ value: ethers.parseEther("5") });
    
    // Deploy attacker pointing to SafeVault
    const Attacker = await ethers.getContractFactory("ReentrancyAttacker");
    const attacker = await Attacker.connect(attackerEOA).deploy(await safeVault.getAddress());
    await attacker.waitForDeployment();

    // Attack should fail due to nonReentrant modifier
    await expect(
      attacker.connect(attackerEOA).attack(
        ethers.parseEther("1"),
        1,
        { value: ethers.parseEther("1"), gasLimit: 500000 }
      )
    ).to.be.revertedWith("reentrant");
  });
});
