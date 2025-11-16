#!/usr/bin/env python3
"""
Basic TinyCoin Usage Example

This example demonstrates:
1. Creating a blockchain
2. Mining blocks
3. Creating transactions
4. Checking balances
5. Validating the chain
"""

from tinycoin.blockchain.chain import Blockchain
from tinycoin.blockchain.transaction import Transaction


def main():
    print("=" * 60)
    print("TinyCoin - Educational Blockchain Example")
    print("=" * 60)
    print()

    # Create a new blockchain with difficulty 3
    print("Creating blockchain with difficulty 3...")
    blockchain = Blockchain(difficulty=3, mining_reward=50.0)
    print(f"✓ Blockchain created with genesis block")
    print(f"  Chain length: {blockchain.get_chain_length()}")
    print()

    # Mine first block - Alice gets reward
    print("-" * 60)
    print("STEP 1: Alice mines the first block")
    print("-" * 60)
    blockchain.mine_pending_transactions("Alice")
    print(f"✓ Block mined!")
    print(f"  Alice's balance: {blockchain.get_balance('Alice')} TC")
    print(f"  Chain length: {blockchain.get_chain_length()}")
    print()

    # Alice sends coins to Bob
    print("-" * 60)
    print("STEP 2: Alice sends 25 TC to Bob")
    print("-" * 60)
    tx1 = Transaction(sender="Alice", recipient="Bob", amount=25.0)
    result = blockchain.add_transaction(tx1)
    if result:
        print(f"✓ Transaction added to mempool")
        print(f"  Pending transactions: {len(blockchain.get_pending_transactions())}")
    else:
        print(f"✗ Transaction rejected")
    print()

    # Alice sends coins to Charlie
    print("-" * 60)
    print("STEP 3: Alice sends 10 TC to Charlie")
    print("-" * 60)
    tx2 = Transaction(sender="Alice", recipient="Charlie", amount=10.0)
    result = blockchain.add_transaction(tx2)
    if result:
        print(f"✓ Transaction added to mempool")
        print(f"  Pending transactions: {len(blockchain.get_pending_transactions())}")
    else:
        print(f"✗ Transaction rejected")
    print()

    # Dave mines the next block
    print("-" * 60)
    print("STEP 4: Dave mines a block with pending transactions")
    print("-" * 60)
    blockchain.mine_pending_transactions("Dave")
    print(f"✓ Block mined!")
    print()

    # Check all balances
    print("-" * 60)
    print("FINAL BALANCES")
    print("-" * 60)
    print(f"  Alice:   {blockchain.get_balance('Alice'):>6.1f} TC (50 reward - 25 to Bob - 10 to Charlie)")
    print(f"  Bob:     {blockchain.get_balance('Bob'):>6.1f} TC (received from Alice)")
    print(f"  Charlie: {blockchain.get_balance('Charlie'):>6.1f} TC (received from Alice)")
    print(f"  Dave:    {blockchain.get_balance('Dave'):>6.1f} TC (mining reward)")
    print()

    # Verify chain integrity
    print("-" * 60)
    print("CHAIN VALIDATION")
    print("-" * 60)
    is_valid = blockchain.is_valid_chain()
    if is_valid:
        print("✓ Blockchain is VALID")
    else:
        print("✗ Blockchain is INVALID")
    print(f"  Total blocks: {blockchain.get_chain_length()}")
    print()

    # Show chain structure
    print("-" * 60)
    print("BLOCKCHAIN STRUCTURE")
    print("-" * 60)
    for i, block in enumerate(blockchain.chain):
        print(f"Block {i}:")
        print(f"  Hash: {block.hash[:32]}...")
        print(f"  Previous: {block.previous_hash[:32]}...")
        print(f"  Transactions: {len(block.transactions)}")
        print(f"  Nonce: {block.nonce}")
        print()

    # Demonstrate tampering detection
    print("-" * 60)
    print("TAMPERING DETECTION DEMO")
    print("-" * 60)
    print("Attempting to tamper with transaction in block 2...")
    print(f"  Original amount: {blockchain.chain[2].transactions[1].amount}")

    # Tamper with transaction
    original_amount = blockchain.chain[2].transactions[1].amount
    blockchain.chain[2].transactions[1].amount = 1000.0
    print(f"  Tampered amount: {blockchain.chain[2].transactions[1].amount}")

    # Verify chain
    is_valid = blockchain.is_valid_chain()
    print(f"  Chain valid? {is_valid}")
    if not is_valid:
        print("  ✓ Tampering detected! Chain is invalid.")

    # Restore original
    blockchain.chain[2].transactions[1].amount = original_amount
    print(f"  Restored original amount: {original_amount}")
    print(f"  Chain valid? {blockchain.is_valid_chain()}")
    print()

    print("=" * 60)
    print("Example completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
