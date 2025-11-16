"""Block module for TinyCoin blockchain.

This module implements the Block class, which groups transactions together
and links to the previous block, forming the blockchain structure.
"""

import hashlib
import json
import time
from typing import List, Optional

from .transaction import Transaction


class Block:
    """Represents a single block in the TinyCoin blockchain.

    A block is a container for transactions that serves several purposes:
    1. Groups multiple transactions together for efficiency
    2. Links to previous block via cryptographic hash (creates the "chain")
    3. Includes proof of work (nonce) to prevent spam and secure the network
    4. Creates an immutable record: changing any data breaks the hash

    The blockchain's security comes from this structure:
    - Each block contains hash of previous block
    - Changing old block changes its hash
    - This breaks the link to next block
    - Adversary must recalculate proof of work for ALL subsequent blocks
    - With sufficient difficulty, this becomes computationally infeasible

    Attributes:
        index: Position in the blockchain (genesis block = 0)
        timestamp: Unix timestamp when block was created
        transactions: List of transactions included in this block
        previous_hash: SHA256 hash of the previous block (links the chain)
        nonce: Number used once - incremented during mining to find valid hash
        hash: SHA256 hash of this block's contents
    """

    def __init__(
        self,
        index: int,
        transactions: List[Transaction],
        previous_hash: str,
        timestamp: Optional[float] = None,
        nonce: int = 0
    ):
        """Initialize a new block.

        Args:
            index: Block position in chain (0 for genesis block)
            transactions: List of Transaction objects to include
            previous_hash: Hash of the previous block (creates chain link)
            timestamp: Block creation time (defaults to current time)
            nonce: Proof of work value (starts at 0, incremented during mining)
        """
        self.index = index
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        # Hash is calculated based on all above data
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        """Calculate the SHA256 hash of this block's data.

        The hash acts as:
        1. Unique fingerprint of this block
        2. Link in the chain (next block stores this hash)
        3. Proof of work verification (must meet difficulty requirement)

        Any change to block data (transactions, timestamp, nonce, etc.) will
        completely change the hash. This is the foundation of immutability.

        Hash includes:
        - Block metadata: index, timestamp, nonce, previous_hash
        - All transaction data (each transaction's hash)

        Returns:
            str: 64-character hexadecimal hash string
        """
        # Serialize block data to JSON string
        block_data = {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'previous_hash': self.previous_hash,
            'nonce': self.nonce
        }

        # Use sorted keys to ensure consistent hashing
        block_string = json.dumps(block_data, sort_keys=True)

        # SHA256: cryptographic hash function
        # - Deterministic: same input -> same output
        # - Avalanche effect: tiny input change -> completely different output
        # - One-way: can't reverse to get original data
        return hashlib.sha256(block_string.encode()).hexdigest()

    def is_valid_hash(self, difficulty: int) -> bool:
        """Check if block's hash meets the required difficulty.

        Proof of Work concept:
        - To add a block, miner must find hash starting with N zeros
        - N = difficulty (higher = more zeros = harder to find)
        - Miner increments nonce until hash meets requirement
        - Easy to verify, hard to find (like sudoku: hard to solve, easy to check)

        Why this matters:
        - Prevents spam: costs computational work to create blocks
        - Secures network: adversary needs majority of computing power to rewrite history
        - Regulates block creation rate: difficulty adjusts to maintain ~10 min/block (in Bitcoin)

        Args:
            difficulty: Number of leading zeros required in hash

        Returns:
            bool: True if hash has enough leading zeros
        """
        # Check if hash starts with 'difficulty' number of zeros
        # e.g., difficulty=4 requires hash like "0000abc123..."
        required_prefix = '0' * difficulty
        return self.hash.startswith(required_prefix)

    def mine_block(self, difficulty: int) -> None:
        """Find a valid nonce that satisfies the difficulty requirement.

        This is the "mining" process:
        1. Start with nonce = 0
        2. Calculate block hash
        3. If hash meets difficulty, done!
        4. If not, increment nonce and try again
        5. Repeat until valid hash found

        Mining is intentionally hard:
        - Secures the blockchain against attacks
        - Creates competition among miners
        - In real cryptocurrencies, miners are rewarded with new coins

        On average, finding a valid hash requires trying 16^difficulty combinations:
        - difficulty=1: ~16 attempts
        - difficulty=2: ~256 attempts
        - difficulty=4: ~65,536 attempts
        - difficulty=6: ~16,777,216 attempts

        Args:
            difficulty: Number of leading zeros required
        """
        # Keep incrementing nonce until we find valid hash
        while not self.is_valid_hash(difficulty):
            self.nonce += 1
            # Recalculate hash with new nonce
            self.hash = self.calculate_hash()

        print(f"Block mined! Hash: {self.hash}, Nonce: {self.nonce}")

    def to_dict(self) -> dict:
        """Convert block to dictionary format.

        Useful for:
        - JSON serialization (network transmission, file storage)
        - API responses
        - Debugging

        Returns:
            dict: Block data including all fields
        """
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Block':
        """Create a Block object from dictionary data.

        Inverse of to_dict(), allows reconstruction from stored/transmitted data.

        Args:
            data: Dictionary containing block fields

        Returns:
            Block: New block object
        """
        transactions = [Transaction.from_dict(tx) for tx in data['transactions']]
        block = cls(
            index=data['index'],
            transactions=transactions,
            previous_hash=data['previous_hash'],
            timestamp=data['timestamp'],
            nonce=data['nonce']
        )
        # Restore the original hash (don't recalculate)
        block.hash = data['hash']
        return block

    @staticmethod
    def create_genesis_block() -> 'Block':
        """Create the first block in the blockchain (genesis block).

        The genesis block is special:
        - Index 0
        - No previous block (previous_hash = "0")
        - Usually contains single coinbase transaction or no transactions
        - Hardcoded in the blockchain software
        - Same for all nodes (ensures everyone starts with same chain)

        Why needed:
        - Every block needs previous_hash, but first block has no predecessor
        - Genesis block is the anchor point for the entire chain

        Returns:
            Block: The genesis block
        """
        return Block(
            index=0,
            transactions=[],
            previous_hash="0",
            timestamp=0,
            nonce=0
        )

    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"Block(index={self.index}, "
            f"hash={self.hash[:16]}..., "
            f"transactions={len(self.transactions)}, "
            f"nonce={self.nonce})"
        )

    def __eq__(self, other) -> bool:
        """Check equality based on block hash."""
        if not isinstance(other, Block):
            return False
        return self.hash == other.hash
