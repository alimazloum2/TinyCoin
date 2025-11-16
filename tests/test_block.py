"""Tests for Block class.

These tests verify that blocks:
- Calculate hashes correctly
- Link to previous blocks properly
- Mine with proof of work
- Serialize/deserialize correctly
- Validate correctly
"""

import pytest
from tinycoin.blockchain.block import Block
from tinycoin.blockchain.transaction import Transaction


class TestBlock:
    """Test suite for Block class."""

    def test_block_creation(self):
        """Test creating a basic block."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        block = Block(
            index=1,
            transactions=[tx],
            previous_hash="0" * 64,
            timestamp=1000.0
        )

        assert block.index == 1
        assert len(block.transactions) == 1
        assert block.previous_hash == "0" * 64
        assert block.timestamp == 1000.0
        assert block.nonce == 0

    def test_block_hash_calculation(self):
        """Test that hash calculation is deterministic."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)

        block1 = Block(
            index=1,
            transactions=[tx],
            previous_hash="abc123",
            timestamp=2000.0
        )

        block2 = Block(
            index=1,
            transactions=[tx],
            previous_hash="abc123",
            timestamp=2000.0
        )

        # Same data should produce same hash
        assert block1.calculate_hash() == block2.calculate_hash()

    def test_hash_changes_with_data(self):
        """Test that different data produces different hashes."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)

        block1 = Block(index=1, transactions=[tx], previous_hash="abc", timestamp=1000.0)
        block2 = Block(index=2, transactions=[tx], previous_hash="abc", timestamp=1000.0)
        block3 = Block(index=1, transactions=[tx], previous_hash="def", timestamp=1000.0)

        # Different indices
        assert block1.hash != block2.hash

        # Different previous_hash
        assert block1.hash != block3.hash

    def test_hash_changes_with_nonce(self):
        """Test that changing nonce changes hash."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)
        block = Block(index=1, transactions=[tx], previous_hash="abc", timestamp=1000.0)

        original_hash = block.hash

        block.nonce = 1
        block.hash = block.calculate_hash()

        # Different nonce should produce different hash
        assert block.hash != original_hash

    def test_genesis_block_creation(self):
        """Test creating the genesis block."""
        genesis = Block.create_genesis_block()

        assert genesis.index == 0
        assert genesis.previous_hash == "0"
        assert genesis.timestamp == 0
        assert len(genesis.transactions) == 0
        assert genesis.nonce == 0

    def test_mining_with_low_difficulty(self):
        """Test mining a block with low difficulty."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        block = Block(index=1, transactions=[tx], previous_hash="abc123")

        # Mine with difficulty 1 (very easy)
        block.mine_block(difficulty=1)

        # Hash should start with at least 1 zero
        assert block.hash.startswith('0')
        # Nonce should be >= 0 (sometimes we get lucky on first try!)
        assert block.nonce >= 0

    def test_is_valid_hash(self):
        """Test hash validation against difficulty."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        block = Block(index=1, transactions=[tx], previous_hash="abc123")

        # Mine with difficulty 2
        block.mine_block(difficulty=2)

        # Should be valid for difficulty 2
        assert block.is_valid_hash(difficulty=2)

        # Should also be valid for difficulty 1 (easier)
        assert block.is_valid_hash(difficulty=1)

        # Might not be valid for difficulty 3 (harder)
        # This is probabilistic, but unlikely to have 3+ zeros

    def test_mining_increases_nonce(self):
        """Test that mining increments nonce until valid hash found."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        block = Block(index=1, transactions=[tx], previous_hash="abc123")

        initial_nonce = block.nonce
        block.mine_block(difficulty=2)

        # Nonce should have increased
        assert block.nonce > initial_nonce

    def test_block_with_multiple_transactions(self):
        """Test block with multiple transactions."""
        tx1 = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)
        tx2 = Transaction(sender="Bob", recipient="Charlie", amount=5.0, timestamp=1001.0)
        tx3 = Transaction(sender="Charlie", recipient="Alice", amount=3.0, timestamp=1002.0)

        block = Block(
            index=1,
            transactions=[tx1, tx2, tx3],
            previous_hash="abc123"
        )

        assert len(block.transactions) == 3
        assert block.transactions[0] == tx1
        assert block.transactions[1] == tx2
        assert block.transactions[2] == tx3

    def test_empty_block(self):
        """Test block with no transactions."""
        block = Block(index=1, transactions=[], previous_hash="abc123")

        assert len(block.transactions) == 0
        # Should still have a valid hash
        assert len(block.hash) == 64

    def test_to_dict(self):
        """Test conversion to dictionary."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)
        block = Block(
            index=1,
            transactions=[tx],
            previous_hash="abc123",
            timestamp=2000.0,
            nonce=42
        )

        block_dict = block.to_dict()

        assert block_dict['index'] == 1
        assert len(block_dict['transactions']) == 1
        assert block_dict['previous_hash'] == "abc123"
        assert block_dict['timestamp'] == 2000.0
        assert block_dict['nonce'] == 42
        assert 'hash' in block_dict

    def test_from_dict(self):
        """Test creating block from dictionary."""
        tx_dict = {
            'sender': 'Alice',
            'recipient': 'Bob',
            'amount': 10.0,
            'timestamp': 1000.0
        }

        block_dict = {
            'index': 1,
            'transactions': [tx_dict],
            'previous_hash': 'abc123',
            'timestamp': 2000.0,
            'nonce': 42,
            'hash': 'def456'
        }

        block = Block.from_dict(block_dict)

        assert block.index == 1
        assert len(block.transactions) == 1
        assert block.previous_hash == "abc123"
        assert block.timestamp == 2000.0
        assert block.nonce == 42
        assert block.hash == "def456"

    def test_round_trip_serialization(self):
        """Test that to_dict -> from_dict preserves data."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)
        original = Block(
            index=1,
            transactions=[tx],
            previous_hash="abc123",
            timestamp=2000.0,
            nonce=42
        )

        block_dict = original.to_dict()
        restored = Block.from_dict(block_dict)

        assert original.index == restored.index
        assert len(original.transactions) == len(restored.transactions)
        assert original.previous_hash == restored.previous_hash
        assert original.timestamp == restored.timestamp
        assert original.nonce == restored.nonce
        assert original.hash == restored.hash

    def test_block_equality(self):
        """Test block equality based on hash."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)

        block1 = Block(
            index=1,
            transactions=[tx],
            previous_hash="abc",
            timestamp=2000.0
        )

        block2 = Block(
            index=1,
            transactions=[tx],
            previous_hash="abc",
            timestamp=2000.0
        )

        # Same data = equal
        assert block1 == block2

        block3 = Block(
            index=2,
            transactions=[tx],
            previous_hash="abc",
            timestamp=2000.0
        )

        # Different data = not equal
        assert block1 != block3

    def test_block_repr(self):
        """Test string representation."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        block = Block(index=5, transactions=[tx], previous_hash="abc123", nonce=42)

        repr_str = repr(block)

        assert "index=5" in repr_str
        assert "nonce=42" in repr_str
        assert "transactions=1" in repr_str

    def test_hash_length(self):
        """Test that hash is correct length (64 hex chars for SHA256)."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        block = Block(index=1, transactions=[tx], previous_hash="abc123")

        # SHA256 produces 64 hexadecimal characters
        assert len(block.hash) == 64
        assert all(c in '0123456789abcdef' for c in block.hash)

    def test_transaction_order_affects_hash(self):
        """Test that transaction order matters for hash."""
        tx1 = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)
        tx2 = Transaction(sender="Bob", recipient="Charlie", amount=5.0, timestamp=1001.0)

        block1 = Block(index=1, transactions=[tx1, tx2], previous_hash="abc", timestamp=2000.0)
        block2 = Block(index=1, transactions=[tx2, tx1], previous_hash="abc", timestamp=2000.0)

        # Different order should produce different hash
        assert block1.hash != block2.hash

    def test_coinbase_transaction_in_block(self):
        """Test block with coinbase transaction."""
        coinbase = Transaction(sender=None, recipient="Miner", amount=50.0)
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)

        block = Block(
            index=1,
            transactions=[coinbase, tx],
            previous_hash="abc123"
        )

        assert len(block.transactions) == 2
        assert block.transactions[0].is_coinbase()
        assert not block.transactions[1].is_coinbase()
