"""Blockchain module for TinyCoin.

This module implements the Blockchain class, which manages the chain of blocks
and provides the core functionality for adding blocks, validating the chain,
and tracking balances.
"""

import json
from typing import List, Optional, Dict
import time

from .block import Block
from .transaction import Transaction
from .pow import ProofOfWork


class Blockchain:
    """Immutable ledger of transactions grouped into blocks.

    The Blockchain is the core data structure that:
    1. Maintains ordered list of blocks (the "chain")
    2. Validates new blocks before adding them
    3. Tracks pending transactions (mempool)
    4. Calculates account balances
    5. Ensures chain integrity

    Design principles:
    - Immutability: Each block contains hash of previous block
      -> Changing old block breaks all subsequent links
      -> Adversary must redo ALL proof of work (computationally infeasible)
    - Decentralization: No central authority; consensus rules decide validity
    - Transparency: Anyone can verify entire chain history
    - Append-only: Blocks can only be added, never removed or modified

    Why this matters:
    - Trust: Don't need to trust any individual; trust the math
    - Censorship resistance: No single point of control
    - Auditability: Complete transaction history is public
    - Security: Requires majority of computing power to attack

    Attributes:
        chain: List of Block objects (index 0 = genesis block)
        pending_transactions: Transactions waiting to be mined (mempool)
        difficulty: Current proof-of-work difficulty
        mining_reward: Coins created per mined block (block reward)
        pow: ProofOfWork instance managing mining
    """

    def __init__(
        self,
        difficulty: int = 4,
        mining_reward: float = 50.0,
        target_block_time: float = 10.0
    ):
        """Initialize a new blockchain.

        Args:
            difficulty: Proof of work difficulty (leading zeros in hash)
            mining_reward: Coins rewarded for mining a block
            target_block_time: Target seconds between blocks (for difficulty adjustment)
        """
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.difficulty = difficulty
        self.mining_reward = mining_reward
        self.pow = ProofOfWork(difficulty, target_block_time)

        # Create genesis block (first block in chain)
        self._create_genesis_block()

    def _create_genesis_block(self) -> None:
        """Create and add the genesis block to the chain.

        The genesis block is special:
        - First block (index 0)
        - No previous block (previous_hash = "0")
        - Usually has no transactions
        - Hardcoded and identical for all nodes
        - Anchor point for entire blockchain

        Why needed:
        - Every block needs previous_hash
        - Genesis block bootstraps the chain
        - Ensures all nodes start with same foundation
        """
        genesis_block = Block.create_genesis_block()
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)

    def get_latest_block(self) -> Block:
        """Get the most recent block in the chain.

        Returns:
            Block: Last block in the chain
        """
        return self.chain[-1]

    def add_transaction(self, transaction: Transaction) -> bool:
        """Add a transaction to the pending transactions pool (mempool).

        The mempool holds transactions waiting to be included in a block.
        Miners select transactions from mempool when creating new blocks.

        Validation checks:
        - Transaction amount is positive
        - Sender has sufficient balance (for non-coinbase transactions)
        - Transaction is not already in mempool

        In Phase 2, we'll add:
        - Signature verification
        - Double-spend prevention

        Args:
            transaction: Transaction to add to mempool

        Returns:
            bool: True if transaction added successfully, False otherwise
        """
        # Coinbase transactions are only created during mining
        if transaction.is_coinbase():
            return False

        # Validate sender has sufficient balance
        sender_balance = self.get_balance(transaction.sender)
        if sender_balance < transaction.amount:
            print(f"Transaction rejected: insufficient balance")
            print(f"  Sender {transaction.sender}: balance={sender_balance}, needed={transaction.amount}")
            return False

        # Check if transaction already in mempool
        for pending_tx in self.pending_transactions:
            if pending_tx.calculate_hash() == transaction.calculate_hash():
                print("Transaction rejected: already in mempool")
                return False

        # Add to mempool
        self.pending_transactions.append(transaction)
        print(f"Transaction added to mempool: {transaction}")
        return True

    def mine_pending_transactions(self, miner_address: str) -> Optional[Block]:
        """Mine a new block containing pending transactions.

        Mining process:
        1. Create coinbase transaction (reward for miner)
        2. Select transactions from mempool
        3. Create new block with these transactions
        4. Find valid nonce (proof of work)
        5. Add block to chain
        6. Clear mined transactions from mempool
        7. Add mining reward to pending transactions for next block

        Why miner gets reward:
        - Incentivizes mining (securing the network)
        - Distributes new coins into circulation
        - Compensates for electricity and hardware costs

        Args:
            miner_address: Address to receive mining reward

        Returns:
            Optional[Block]: The newly mined block, or None if no transactions
        """
        # Create coinbase transaction (mining reward)
        coinbase_tx = Transaction(
            sender=None,  # Coinbase has no sender
            recipient=miner_address,
            amount=self.mining_reward
        )

        # Create list of transactions for this block
        # Coinbase transaction must be first
        block_transactions = [coinbase_tx] + self.pending_transactions

        # Create new block
        new_block = Block(
            index=len(self.chain),
            transactions=block_transactions,
            previous_hash=self.get_latest_block().hash
        )

        # Mine the block (find valid nonce)
        print(f"\nMining new block #{new_block.index}...")
        print(f"  Transactions: {len(block_transactions)}")
        print(f"  Difficulty: {self.difficulty}")
        start_time = time.time()

        new_block.mine_block(self.difficulty)

        elapsed = time.time() - start_time
        print(f"  Mining time: {elapsed:.2f}s\n")

        # Add block to chain
        self.chain.append(new_block)

        # Clear pending transactions (they're now in a block)
        self.pending_transactions = []

        return new_block

    def get_balance(self, address: str) -> float:
        """Calculate the balance for an address.

        Balance calculation:
        1. Start with 0
        2. For each block in chain:
           - For each transaction in block:
             - If address is recipient: add amount
             - If address is sender: subtract amount
        3. Return total

        Note: This is simple but inefficient for large blockchains.
        Real implementations use UTXO model (Bitcoin) or account model (Ethereum).

        In production:
        - Bitcoin: Track unspent transaction outputs (UTXOs)
        - Ethereum: Maintain account state with each block
        - Both avoid recalculating from genesis every time

        Args:
            address: Address to calculate balance for

        Returns:
            float: Current balance (can be negative in theory, but prevented by validation)
        """
        balance = 0.0

        # Iterate through all blocks
        for block in self.chain:
            # Iterate through all transactions in block
            for transaction in block.transactions:
                # Add received amounts
                if transaction.recipient == address:
                    balance += transaction.amount

                # Subtract sent amounts
                if transaction.sender == address:
                    balance -= transaction.amount

        return balance

    def is_valid_chain(self) -> bool:
        """Verify the integrity of the entire blockchain.

        Validation checks:
        1. Genesis block is correct
        2. Each block's hash is valid (matches its contents)
        3. Each block's previous_hash matches previous block's hash
        4. Each block's proof of work is valid (meets difficulty)
        5. All transactions are valid (Phase 2: signature verification)

        Why validation matters:
        - Detect tampering: any modification breaks hashes
        - Verify downloads: ensure received chain is legitimate
        - Consensus: all nodes must agree chain is valid

        Attack scenario this prevents:
        - Adversary modifies old transaction
        - This changes that block's hash
        - Next block's previous_hash no longer matches
        - Chain is invalid -> rejected by network

        Returns:
            bool: True if entire chain is valid, False if any issue found
        """
        # Verify genesis block
        if len(self.chain) == 0:
            return False

        genesis = self.chain[0]
        if genesis.index != 0 or genesis.previous_hash != "0":
            print("Invalid genesis block")
            return False

        # Verify each block in chain
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # Check block's hash is correct
            if current_block.hash != current_block.calculate_hash():
                print(f"Block {i}: hash mismatch")
                return False

            # Check block links to previous block
            if current_block.previous_hash != previous_block.hash:
                print(f"Block {i}: previous_hash doesn't match")
                return False

            # Check proof of work is valid
            if not current_block.is_valid_hash(self.difficulty):
                print(f"Block {i}: invalid proof of work")
                return False

            # Verify all transactions in block
            for tx in current_block.transactions:
                # Skip coinbase transaction (first transaction)
                if tx.is_coinbase():
                    continue

                # Basic validation
                if tx.amount <= 0:
                    print(f"Block {i}: invalid transaction amount")
                    return False

                # Phase 2: Verify transaction signature
                if not tx.verify_signature():
                    print(f"Block {i}: invalid transaction signature")
                    print(f"  Transaction: {tx}")
                    return False

        return True

    def get_pending_transactions(self) -> List[Transaction]:
        """Get list of transactions waiting to be mined.

        Returns:
            List[Transaction]: Pending transactions (mempool)
        """
        return self.pending_transactions.copy()

    def get_chain_length(self) -> int:
        """Get the number of blocks in the chain.

        In consensus (when multiple chains exist):
        - Longest valid chain wins
        - This resolves conflicts when network splits temporarily
        - Prevents double-spending attacks

        Returns:
            int: Number of blocks
        """
        return len(self.chain)

    def to_dict(self) -> dict:
        """Convert blockchain to dictionary format.

        Useful for:
        - JSON serialization (save to file, send over network)
        - API responses
        - Debugging

        Returns:
            dict: Complete blockchain data
        """
        return {
            'chain': [block.to_dict() for block in self.chain],
            'pending_transactions': [tx.to_dict() for tx in self.pending_transactions],
            'difficulty': self.difficulty,
            'mining_reward': self.mining_reward,
            'chain_length': len(self.chain)
        }

    def to_json(self) -> str:
        """Convert blockchain to JSON string.

        Returns:
            str: JSON representation of blockchain
        """
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: dict) -> 'Blockchain':
        """Create Blockchain from dictionary data.

        Args:
            data: Dictionary containing blockchain data

        Returns:
            Blockchain: Reconstructed blockchain
        """
        blockchain = cls(
            difficulty=data['difficulty'],
            mining_reward=data['mining_reward']
        )

        # Clear genesis block (will be replaced with loaded chain)
        blockchain.chain = []

        # Load all blocks
        for block_data in data['chain']:
            block = Block.from_dict(block_data)
            blockchain.chain.append(block)

        # Load pending transactions
        blockchain.pending_transactions = [
            Transaction.from_dict(tx_data)
            for tx_data in data['pending_transactions']
        ]

        return blockchain

    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"Blockchain(length={len(self.chain)}, "
            f"difficulty={self.difficulty}, "
            f"pending={len(self.pending_transactions)})"
        )
