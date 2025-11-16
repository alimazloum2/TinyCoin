#!/usr/bin/env python3
"""
TinyCoin Wallet & Cryptographic Signing Example

This example demonstrates Phase 2 features:
1. Creating cryptographic wallets (ECDSA keypairs)
2. Signing transactions with private keys
3. Verifying signatures with public keys
4. Using wallets with the blockchain
5. Secure transaction authorization
"""

from tinycoin.blockchain.chain import Blockchain
from tinycoin.wallet.wallet import Wallet


def main():
    print("=" * 70)
    print("TinyCoin Phase 2: Wallets & Cryptographic Signing")
    print("=" * 70)
    print()

    # ========================================
    # STEP 1: Create Wallets
    # ========================================
    print("-" * 70)
    print("STEP 1: Creating Cryptographic Wallets")
    print("-" * 70)

    # Each wallet has a unique private/public keypair
    alice_wallet = Wallet.create(label="Alice's Wallet")
    bob_wallet = Wallet.create(label="Bob's Wallet")
    charlie_wallet = Wallet.create(label="Charlie's Wallet")

    print(f"Alice's address:   {alice_wallet.get_address()[:32]}...")
    print(f"Bob's address:     {bob_wallet.get_address()[:32]}...")
    print(f"Charlie's address: {charlie_wallet.get_address()[:32]}...")
    print()

    print("🔐 Security Note:")
    print("  - Each address is derived from a unique public key")
    print("  - Public key is derived from a private key (ECDSA)")
    print("  - Private keys are kept secret (like passwords)")
    print("  - Anyone with private key can spend your coins!")
    print()

    # ========================================
    # STEP 2: Initialize Blockchain
    # ========================================
    print("-" * 70)
    print("STEP 2: Initialize Blockchain")
    print("-" * 70)

    blockchain = Blockchain(difficulty=2, mining_reward=50.0)
    print(f"✓ Blockchain created")
    print(f"  Difficulty: {blockchain.difficulty}")
    print(f"  Mining reward: {blockchain.mining_reward} TC")
    print()

    # ========================================
    # STEP 3: Alice Mines First Block
    # ========================================
    print("-" * 70)
    print("STEP 3: Alice Mines First Block (Gets Reward)")
    print("-" * 70)

    print("Mining...")
    blockchain.mine_pending_transactions(alice_wallet.get_address())

    alice_balance = alice_wallet.get_balance(blockchain)
    print(f"✓ Block mined!")
    print(f"  Alice's balance: {alice_balance} TC (mining reward)")
    print()

    # ========================================
    # STEP 4: Create & Sign Transaction
    # ========================================
    print("-" * 70)
    print("STEP 4: Alice Creates & Signs Transaction to Bob")
    print("-" * 70)

    # Alice creates transaction using her wallet
    # The wallet automatically signs it with her private key
    tx1 = alice_wallet.create_transaction(
        recipient=bob_wallet.get_address(),
        amount=20.0
    )

    print(f"Transaction created:")
    print(f"  From: {tx1.sender[:32]}...")
    print(f"  To:   {tx1.recipient[:32]}...")
    print(f"  Amount: {tx1.amount} TC")
    print(f"  Signature: {tx1.signature[:32]}... (ECDSA signature)")
    print(f"  Public Key: {tx1.public_key[:32]}... (for verification)")
    print()

    # Verify the signature
    is_valid = tx1.verify_signature()
    print(f"✓ Signature valid: {is_valid}")
    print()

    print("🔐 What just happened:")
    print("  1. Alice's wallet calculated transaction hash")
    print("  2. Wallet signed hash with Alice's private key")
    print("  3. Signature proves: 'Alice authorized this transaction'")
    print("  4. Anyone can verify signature using Alice's public key")
    print("  5. Impossible to forge signature without Alice's private key")
    print()

    # ========================================
    # STEP 5: Add Transaction to Blockchain
    # ========================================
    print("-" * 70)
    print("STEP 5: Add Signed Transaction to Blockchain")
    print("-" * 70)

    success = blockchain.add_transaction(tx1)
    print(f"✓ Transaction added to mempool: {success}")
    print(f"  Pending transactions: {len(blockchain.get_pending_transactions())}")
    print()

    # ========================================
    # STEP 6: Create Multiple Transactions
    # ========================================
    print("-" * 70)
    print("STEP 6: Alice Creates More Transactions")
    print("-" * 70)

    tx2 = alice_wallet.create_transaction(charlie_wallet.get_address(), 15.0)
    blockchain.add_transaction(tx2)

    print(f"✓ Alice → Charlie: 15.0 TC (signed)")
    print(f"  Pending transactions: {len(blockchain.get_pending_transactions())}")
    print()

    # ========================================
    # STEP 7: Charlie Mines Block
    # ========================================
    print("-" * 70)
    print("STEP 7: Charlie Mines Block with Pending Transactions")
    print("-" * 70)

    print("Mining...")
    blockchain.mine_pending_transactions(charlie_wallet.get_address())

    print(f"✓ Block mined!")
    print()

    # ========================================
    # STEP 8: Check Balances
    # ========================================
    print("-" * 70)
    print("STEP 8: Final Balances")
    print("-" * 70)

    alice_final = alice_wallet.get_balance(blockchain)
    bob_final = bob_wallet.get_balance(blockchain)
    charlie_final = charlie_wallet.get_balance(blockchain)

    print(f"Alice:   {alice_final:>6.1f} TC  (50 reward - 20 to Bob - 15 to Charlie)")
    print(f"Bob:     {bob_final:>6.1f} TC  (received from Alice)")
    print(f"Charlie: {charlie_final:>6.1f} TC  (15 from Alice + 50 mining reward)")
    print()

    # ========================================
    # STEP 9: Verify Blockchain Integrity
    # ========================================
    print("-" * 70)
    print("STEP 9: Verify Blockchain Integrity (Including Signatures)")
    print("-" * 70)

    is_valid = blockchain.is_valid_chain()
    print(f"✓ Blockchain valid: {is_valid}")
    print(f"  - All hashes verified")
    print(f"  - All blocks properly linked")
    print(f"  - All proof-of-work valid")
    print(f"  - All signatures verified ← NEW IN PHASE 2!")
    print()

    # ========================================
    # STEP 10: Demonstrate Security
    # ========================================
    print("-" * 70)
    print("STEP 10: Security Demonstration")
    print("-" * 70)

    print("Attempt 1: Try to forge Alice's signature...")
    fake_tx = bob_wallet.create_transaction(
        recipient=charlie_wallet.get_address(),
        amount=100.0,
        sign=False  # Don't sign yet
    )

    # Manually change sender to Alice (trying to steal)
    fake_tx.sender = alice_wallet.get_address()
    fake_tx.signature = "fake_signature_12345"
    fake_tx.public_key = alice_wallet.get_public_key()

    can_verify = fake_tx.verify_signature()
    print(f"  Can verify fake signature? {can_verify}")
    print(f"  ✓ Forgery prevented! Invalid signature detected.")
    print()

    print("Attempt 2: Try to modify signed transaction...")
    legit_tx = alice_wallet.create_transaction(bob_wallet.get_address(), 5.0)
    original_amount = legit_tx.amount
    original_sig_valid = legit_tx.verify_signature()

    # Try to change amount after signing
    legit_tx.amount = 1000.0
    modified_sig_valid = legit_tx.verify_signature()

    print(f"  Original transaction (5.0 TC):")
    print(f"    Signature valid? {original_sig_valid}")
    print(f"  Modified transaction (1000.0 TC):")
    print(f"    Signature valid? {modified_sig_valid}")
    print(f"  ✓ Tampering detected! Signature becomes invalid.")
    print()

    # ========================================
    # STEP 11: Wallet Backup & Restore
    # ========================================
    print("-" * 70)
    print("STEP 11: Wallet Backup & Restore")
    print("-" * 70)

    # Get Alice's private key (for backup)
    alice_private_key = alice_wallet.get_private_key()
    print(f"Alice's private key: {alice_private_key[:16]}... (KEEP SECRET!)")
    print()

    # Restore wallet from private key
    restored_wallet = Wallet.from_private_key(alice_private_key, label="Alice Restored")

    print(f"Original address:  {alice_wallet.get_address()[:32]}...")
    print(f"Restored address:  {restored_wallet.get_address()[:32]}...")
    print(f"Addresses match:   {alice_wallet.get_address() == restored_wallet.get_address()}")
    print()

    print("✓ Wallet successfully restored from backup!")
    print("  - Same private key → same public key → same address")
    print("  - Can sign transactions just like original wallet")
    print()

    # ========================================
    # Summary
    # ========================================
    print("=" * 70)
    print("PHASE 2 FEATURES DEMONSTRATED")
    print("=" * 70)
    print("✓ ECDSA cryptographic wallets")
    print("✓ Transaction signing with private keys")
    print("✓ Signature verification with public keys")
    print("✓ Address derivation from public keys")
    print("✓ Blockchain validates signatures")
    print("✓ Forgery prevention (can't fake signatures)")
    print("✓ Tampering detection (modifying tx invalidates signature)")
    print("✓ Wallet backup & restore")
    print()
    print("🎓 Key Concepts Learned:")
    print("  - Private key = Secret, proves ownership")
    print("  - Public key = Shared, verifies signatures")
    print("  - Address = Hash of public key, receives coins")
    print("  - Signature = Proves authorization, prevents forgery")
    print("  - ECDSA = Same algorithm Bitcoin uses!")
    print()
    print("=" * 70)


if __name__ == "__main__":
    main()
