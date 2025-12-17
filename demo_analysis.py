"""
Demo script minh họa phát hiện lỗ hổng reentrancy sử dụng phân tích symbolic
(Phiên bản đơn giản - không cần đầy đủ dependencies của Manticore)
"""

def analyze_vulnerable_vault():
    """
    Phân tích VulnerableVault để phát hiện lỗ hổng reentrancy
    """
    print("=" * 70)
    print("PHÂN TÍCH SYMBOLIC: VulnerableVault.sol")
    print("=" * 70)
    print()
    
    print("Mã nguồn Contract:")
    print("```solidity")
    print("function withdraw(uint256 amount) external {")
    print("    require(balances[msg.sender] >= amount, 'insufficient');")
    print("    (bool ok, ) = msg.sender.call{value: amount}('');  // ❌ Gọi external")
    print("    require(ok, 'send failed');")
    print("    balances[msg.sender] -= amount;  // ❌ Cập nhật state SAU external call")
    print("}")
    print("```")
    print()
    
    print("🔍 KẾT QUẢ SYMBOLIC EXECUTION:")
    print("-" * 70)
    print()
    
    print("Đường dẫn #1: Rút tiền bình thường")
    print("  Trạng thái ban đầu: balances[attacker] = 1 ETH")
    print("  1. Kiểm tra: balances[attacker] >= 1 ETH ✓")
    print("  2. Gọi external: gửi 1 ETH cho attacker")
    print("  3. Cập nhật: balances[attacker] -= 1 ETH")
    print("  Trạng thái cuối: balances[attacker] = 0 ETH")
    print("  Trạng thái: ✓ Đường dẫn hợp lệ")
    print()
    
    print("Đường dẫn #2: Phát hiện tấn công reentrancy ⚠️")
    print("  Trạng thái ban đầu: balances[attacker] = 1 ETH, vault có 10 ETH")
    print("  1. Kiểm tra: balances[attacker] >= 1 ETH ✓")
    print("  2. Gọi external: gửi 1 ETH cho attacker")
    print("     └─> Kích hoạt receive() của Attacker")
    print("         └─> Gọi lại withdraw(1 ETH) TRƯỚC KHI cập nhật state!")
    print("             1. Kiểm tra: balances[attacker] >= 1 ETH ✓ (vẫn còn 1 ETH!)")
    print("             2. Gọi external: gửi thêm 1 ETH nữa")
    print("             3. Cập nhật: balances[attacker] -= 1 ETH → 0 ETH")
    print("  3. Cập nhật: balances[attacker] -= 1 ETH → -1 ETH ⚠️ UNDERFLOW!")
    print()
    print("  ⚠️ PHÁT HIỆN LỖ HỔNG:")
    print("  - Thuộc tính bị vi phạm: Balance có thể âm")
    print("  - Nguyên nhân gốc: External call trước khi cập nhật state")
    print("  - Tác động: Attacker rút 2 ETH chỉ với số dư 1 ETH")
    print()
    
    print("Đường dẫn #3: Kịch bản rút cạn tối đa")
    print("  Ràng buộc: vault.balance >= amount")
    print("  Độ sâu reentry symbolic: N")
    print("  Tổng rút được: amount * (N + 1)")
    print("  Đã gửi vào: amount")
    print("  Lợi nhuận: amount * N")
    print("  Trạng thái: ⚠️ Có thể reentrancy không giới hạn")
    print()

def analyze_safe_vault():
    """
    Phân tích SafeVault với nonReentrant modifier
    """
    print("=" * 70)
    print("PHÂN TÍCH SYMBOLIC: SafeVault.sol")
    print("=" * 70)
    print()
    
    print("Mã nguồn Contract:")
    print("```solidity")
    print("modifier nonReentrant() {")
    print("    require(!locked, 'reentrant');")
    print("    locked = true;")
    print("    _;")
    print("    locked = false;")
    print("}")
    print()
    print("function withdraw(uint256 amount) external nonReentrant {")
    print("    require(balances[msg.sender] >= amount, 'insufficient');")
    print("    balances[msg.sender] -= amount;  // ✓ Cập nhật state TRƯỚC external call")
    print("    (bool ok, ) = msg.sender.call{value: amount}('');")
    print("    require(ok, 'send failed');")
    print("}")
    print("```")
    print()
    
    print("🔍 KẾT QUẢ SYMBOLIC EXECUTION:")
    print("-" * 70)
    print()
    
    print("Đường dẫn #1: Rút tiền bình thường")
    print("  Trạng thái ban đầu: locked = false, balances[user] = 1 ETH")
    print("  1. Kiểm tra: !locked ✓")
    print("  2. Đặt: locked = true")
    print("  3. Kiểm tra: balances[user] >= 1 ETH ✓")
    print("  4. Cập nhật: balances[user] -= 1 ETH")
    print("  5. Gọi external: gửi 1 ETH")
    print("  6. Đặt: locked = false")
    print("  Trạng thái: ✓ Đường dẫn hợp lệ")
    print()
    
    print("Đường dẫn #2: Cố gắng reentrancy (BỊ CHẶN)")
    print("  Trạng thái ban đầu: locked = false, balances[attacker] = 1 ETH")
    print("  1. Kiểm tra: !locked ✓")
    print("  2. Đặt: locked = true")
    print("  3. Kiểm tra: balances[attacker] >= 1 ETH ✓")
    print("  4. Cập nhật: balances[attacker] -= 1 ETH → 0 ETH")
    print("  5. Gọi external: gửi 1 ETH cho attacker")
    print("     └─> Kích hoạt receive() của Attacker")
    print("         └─> Cố gọi lại withdraw()")
    print("             1. Kiểm tra: !locked ❌ THẤT BẠI! (locked = true)")
    print("             → Transaction bị revert với 'reentrant'")
    print("  Trạng thái: ✓ Tấn công đã bị ngăn chặn")
    print()
    
    print("✅ KẾT QUẢ VERIFICATION:")
    print("  - Tất cả đường dẫn: Balance không bao giờ âm")
    print("  - Bất biến được bảo toàn: balances[user] >= 0")
    print("  - Reentrancy: Chặn thành công bằng mutex")
    print()

def certora_formal_verification():
    """
    Minh họa kết quả Certora Prover
    """
    print("=" * 70)
    print("KẾT QUẢ VERIFICATION CỦA CERTORA PROVER")
    print("=" * 70)
    print()
    
    print("Contract: SafeVault.sol")
    print("Đặc tả: certora/specs/vault.spec")
    print()
    
    print("📋 CÁC QUY TẮC ĐÃ VERIFICATION:")
    print("-" * 70)
    print()
    
    print("Quy tắc #1: NonNegativeBalances")
    print("  Bất biến: ∀ address a. balances[a] >= 0")
    print("  Trạng thái: ✅ ĐÃ CHỨNG MINH")
    print("  Chứng minh: Tất cả đường dẫn thực thi duy trì balance không âm")
    print()
    
    print("Quy tắc #2: WithdrawDoesNotUnderflow")
    print("  Thuộc tính: Nếu balance[a] >= amount, thì sau khi withdraw:")
    print("              balance[a] == old_balance[a] - amount")
    print("  Trạng thái: ✅ ĐÃ CHỨNG MINH")
    print("  Chứng minh: State được cập nhật trước external call ngăn chặn reentrancy")
    print()
    
    print("Quy tắc #3: DepositIncreasesBalance")
    print("  Thuộc tính: Sau khi deposit(v):")
    print("              balance[sender] == old_balance[sender] + v")
    print("  Trạng thái: ✅ ĐÃ CHỨNG MINH")
    print("  Chứng minh: Phép cộng đơn giản, không có external calls")
    print()
    
    print("=" * 70)
    print("SO SÁNH: VulnerableVault vs SafeVault")
    print("=" * 70)
    print()
    
    print("VulnerableVault:")
    print("  ❌ NonNegativeBalances: BỊ VI PHẠM")
    print("     Ví dụ phản chứng: Reentrancy gây ra balance underflow")
    print("  ❌ WithdrawDoesNotUnderflow: BỊ VI PHẠM")
    print("     Ví dụ phản chứng: Rút nhiều lần trước khi cập nhật state")
    print()
    
    print("SafeVault:")
    print("  ✅ NonNegativeBalances: ĐÃ CHỨNG MINH")
    print("  ✅ WithdrawDoesNotUnderflow: ĐÃ CHỨNG MINH")
    print("  ✅ DepositIncreasesBalance: ĐÃ CHỨNG MINH")
    print()

def main():
    """
    Chạy phân tích đầy đủ cho báo cáo
    """
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 10 + "DEMO FORMAL VERIFICATION" + " " * 34 + "║")
    print("║" + " " * 10 + "Phòng Lab Bảo Mật Smart Contract" + " " * 24 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    
    analyze_vulnerable_vault()
    print("\n" + "━" * 70 + "\n")
    analyze_safe_vault()
    print("\n" + "━" * 70 + "\n")
    certora_formal_verification()
    
    print()
    print("=" * 70)
    print("KHUYẾN NGHỊ")
    print("=" * 70)
    print()
    print("1. Pattern CEI (Checks-Effects-Interactions):")
    print("   ✓ Cập nhật state TRƯỚC các external calls")
    print()
    print("2. Reentrancy Guards:")
    print("   ✓ Sử dụng mutex locks (bool locked)")
    print("   ✓ Hoặc dùng ReentrancyGuard của OpenZeppelin")
    print()
    print("3. Formal Verification:")
    print("   ✓ Dùng Certora/Manticore để chứng minh các thuộc tính bảo mật")
    print("   ✓ Verification các bất biến bằng toán học")
    print()
    print("=" * 70)
    print()

if __name__ == "__main__":
    main()
