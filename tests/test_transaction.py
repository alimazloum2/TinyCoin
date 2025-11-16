"""Tests for Transaction class.

These tests verify that transactions:
- Calculate hashes correctly
- Handle coinbase transactions
- Serialize/deserialize properly
- Validate amounts correctly
"""

import pytest
import time
from tinycoin.blockchain.transaction import Transaction


class TestTransaction:
    """Test suite for Transaction class."""

    def test_transaction_creation(self):
        """Test creating a basic transaction."""
        tx = Transaction(
            sender="Alice",
            recipient="Bob",
            amount=10.0
        )

        assert tx.sender == "Alice"
        assert tx.recipient == "Bob"
        assert tx.amount == 10.0
        assert tx.signature is None
        assert tx.timestamp > 0

    def test_transaction_with_custom_timestamp(self):
        """Test transaction with explicit timestamp."""
        custom_time = 1234567890.0
        tx = Transaction(
            sender="Alice",
            recipient="Bob",
            amount=5.0,
            timestamp=custom_time
        )

        assert tx.timestamp == custom_time

    def test_transaction_invalid_amount(self):
        """Test that negative/zero amounts are rejected."""
        with pytest.raises(ValueError, match="Transaction amount must be positive"):
            Transaction(sender="Alice", recipient="Bob", amount=0)

        with pytest.raises(ValueError, match="Transaction amount must be positive"):
            Transaction(sender="Alice", recipient="Bob", amount=-10)

    def test_calculate_hash(self):
        """Test that hash calculation is deterministic."""
        tx1 = Transaction(
            sender="Alice",
            recipient="Bob",
            amount=10.0,
            timestamp=1000.0
        )

        tx2 = Transaction(
            sender="Alice",
            recipient="Bob",
            amount=10.0,
            timestamp=1000.0
        )

        # Same data should produce same hash
        assert tx1.calculate_hash() == tx2.calculate_hash()

    def test_hash_changes_with_data(self):
        """Test that different data produces different hashes."""
        tx1 = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)
        tx2 = Transaction(sender="Alice", recipient="Bob", amount=20.0, timestamp=1000.0)
        tx3 = Transaction(sender="Alice", recipient="Charlie", amount=10.0, timestamp=1000.0)
        tx4 = Transaction(sender="Bob", recipient="Bob", amount=10.0, timestamp=1000.0)

        # Different amounts
        assert tx1.calculate_hash() != tx2.calculate_hash()

        # Different recipients
        assert tx1.calculate_hash() != tx3.calculate_hash()

        # Different senders
        assert tx1.calculate_hash() != tx4.calculate_hash()

    def test_hash_excludes_signature(self):
        """Test that signature doesn't affect hash calculation."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)

        hash_without_sig = tx.calculate_hash()

        tx.signature = "fake_signature_123"
        hash_with_sig = tx.calculate_hash()

        # Hash should be same regardless of signature
        # This is crucial: we sign the hash, not include signature in hash
        assert hash_without_sig == hash_with_sig

    def test_coinbase_transaction(self):
        """Test coinbase transaction (mining reward)."""
        coinbase = Transaction(
            sender=None,
            recipient="Miner",
            amount=50.0
        )

        assert coinbase.is_coinbase()
        assert coinbase.sender is None

    def test_regular_transaction_not_coinbase(self):
        """Test that regular transactions are not coinbase."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)

        assert not tx.is_coinbase()

    def test_to_dict(self):
        """Test conversion to dictionary."""
        tx = Transaction(
            sender="Alice",
            recipient="Bob",
            amount=10.0,
            timestamp=1000.0,
            signature="sig123"
        )

        tx_dict = tx.to_dict()

        assert tx_dict['sender'] == "Alice"
        assert tx_dict['recipient'] == "Bob"
        assert tx_dict['amount'] == 10.0
        assert tx_dict['timestamp'] == 1000.0
        assert tx_dict['signature'] == "sig123"
        assert 'hash' in tx_dict
        assert tx_dict['hash'] == tx.calculate_hash()

    def test_from_dict(self):
        """Test creating transaction from dictionary."""
        tx_dict = {
            'sender': 'Alice',
            'recipient': 'Bob',
            'amount': 10.0,
            'timestamp': 1000.0,
            'signature': 'sig123'
        }

        tx = Transaction.from_dict(tx_dict)

        assert tx.sender == "Alice"
        assert tx.recipient == "Bob"
        assert tx.amount == 10.0
        assert tx.timestamp == 1000.0
        assert tx.signature == "sig123"

    def test_round_trip_serialization(self):
        """Test that to_dict -> from_dict preserves data."""
        original = Transaction(
            sender="Alice",
            recipient="Bob",
            amount=10.0,
            timestamp=1000.0,
            signature="sig123"
        )

        tx_dict = original.to_dict()
        restored = Transaction.from_dict(tx_dict)

        assert original.sender == restored.sender
        assert original.recipient == restored.recipient
        assert original.amount == restored.amount
        assert original.timestamp == restored.timestamp
        assert original.signature == restored.signature
        assert original.calculate_hash() == restored.calculate_hash()

    def test_coinbase_from_dict(self):
        """Test creating coinbase transaction from dictionary."""
        tx_dict = {
            'sender': None,
            'recipient': 'Miner',
            'amount': 50.0,
            'timestamp': 1000.0
        }

        tx = Transaction.from_dict(tx_dict)

        assert tx.is_coinbase()
        assert tx.sender is None

    def test_transaction_equality(self):
        """Test transaction equality based on hash."""
        tx1 = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)
        tx2 = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)
        tx3 = Transaction(sender="Alice", recipient="Bob", amount=20.0, timestamp=1000.0)

        # Same data = equal
        assert tx1 == tx2

        # Different data = not equal
        assert tx1 != tx3

    def test_transaction_repr(self):
        """Test string representation."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        repr_str = repr(tx)

        assert "Alice" in repr_str
        assert "Bob" in repr_str
        assert "10.0" in repr_str

        # Test coinbase repr
        coinbase = Transaction(sender=None, recipient="Miner", amount=50.0)
        coinbase_repr = repr(coinbase)

        assert "COINBASE" in coinbase_repr
        assert "Miner" in coinbase_repr

    def test_hash_length(self):
        """Test that hash is correct length (64 hex chars for SHA256)."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        tx_hash = tx.calculate_hash()

        # SHA256 produces 64 hexadecimal characters
        assert len(tx_hash) == 64
        assert all(c in '0123456789abcdef' for c in tx_hash)

    def test_floating_point_amounts(self):
        """Test that floating point amounts work correctly."""
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.5)
        assert tx.amount == 10.5

        tx2 = Transaction(sender="Alice", recipient="Bob", amount=0.00000001)
        assert tx2.amount == 0.00000001
