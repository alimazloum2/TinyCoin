"""Tests for Blockchain class.

These tests verify that the blockchain:
- Initializes with genesis block
- Adds transactions to mempool
- Mines blocks correctly
- Validates chain integrity
- Calculates balances correctly
- Handles serialization
"""

import pytest
from tinycoin.blockchain.chain import Blockchain
from tinycoin.blockchain.transaction import Transaction


class TestBlockchain:
    """Test suite for Blockchain class."""

    def test_blockchain_initialization(self):
        """Test that blockchain initializes with genesis block."""
        bc = Blockchain(difficulty=2, mining_reward=50.0)

        assert len(bc.chain) == 1
        assert bc.chain[0].index == 0
        assert bc.chain[0].previous_hash == "0"
        assert len(bc.pending_transactions) == 0

    def test_genesis_block_properties(self):
        """Test genesis block has correct properties."""
        bc = Blockchain()
        genesis = bc.chain[0]

        assert genesis.index == 0
        assert genesis.previous_hash == "0"
        assert len(genesis.transactions) == 0

    def test_get_latest_block(self):
        """Test getting the latest block."""
        bc = Blockchain(difficulty=1)

        # Initially should be genesis
        assert bc.get_latest_block().index == 0

        # After mining, should be the new block
        bc.mine_pending_transactions("Miner1")
        assert bc.get_latest_block().index == 1

    def test_add_transaction_to_mempool(self):
        """Test adding transaction to pending pool."""
        bc = Blockchain(difficulty=1)

        # Give Alice some coins first
        bc.mine_pending_transactions("Alice")

        # Now Alice can send coins
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        result = bc.add_transaction(tx)

        assert result is True
        assert len(bc.pending_transactions) == 1
        assert bc.pending_transactions[0] == tx

    def test_add_transaction_insufficient_balance(self):
        """Test that transaction with insufficient balance is rejected."""
        bc = Blockchain(difficulty=1)

        # Alice has no coins yet
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        result = bc.add_transaction(tx)

        assert result is False
        assert len(bc.pending_transactions) == 0

    def test_add_coinbase_transaction_rejected(self):
        """Test that manually adding coinbase transaction is rejected."""
        bc = Blockchain()

        coinbase = Transaction(sender=None, recipient="Attacker", amount=1000.0)
        result = bc.add_transaction(coinbase)

        assert result is False
        assert len(bc.pending_transactions) == 0

    def test_add_duplicate_transaction(self):
        """Test that duplicate transactions are rejected."""
        bc = Blockchain(difficulty=1)

        # Give Alice some coins
        bc.mine_pending_transactions("Alice")

        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0, timestamp=1000.0)

        # First addition should succeed
        assert bc.add_transaction(tx) is True
        assert len(bc.pending_transactions) == 1

        # Second addition should fail (duplicate)
        assert bc.add_transaction(tx) is False
        assert len(bc.pending_transactions) == 1

    def test_mine_pending_transactions(self):
        """Test mining a block with pending transactions."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        # Mine first block (just reward)
        bc.mine_pending_transactions("Miner1")

        assert len(bc.chain) == 2  # Genesis + new block
        assert bc.chain[1].index == 1
        assert len(bc.chain[1].transactions) == 1  # Coinbase only
        assert bc.chain[1].transactions[0].is_coinbase()
        assert bc.chain[1].transactions[0].amount == 50.0

    def test_mine_with_transactions(self):
        """Test mining block with actual transactions."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        # Give Alice some coins
        bc.mine_pending_transactions("Alice")

        # Alice sends to Bob
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        bc.add_transaction(tx)

        # Mine block with transaction
        bc.mine_pending_transactions("Miner2")

        assert len(bc.chain) == 3
        # Block should have coinbase + Alice's transaction
        assert len(bc.chain[2].transactions) == 2
        assert bc.chain[2].transactions[0].is_coinbase()
        assert bc.chain[2].transactions[1] == tx

    def test_pending_transactions_cleared_after_mining(self):
        """Test that mempool is cleared after mining."""
        bc = Blockchain(difficulty=1)

        # Give Alice coins
        bc.mine_pending_transactions("Alice")

        # Add transaction
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        bc.add_transaction(tx)

        assert len(bc.pending_transactions) == 1

        # Mine block
        bc.mine_pending_transactions("Miner")

        # Mempool should be empty now
        assert len(bc.pending_transactions) == 0

    def test_get_balance_initial(self):
        """Test balance calculation for address with no transactions."""
        bc = Blockchain()

        balance = bc.get_balance("Alice")
        assert balance == 0.0

    def test_get_balance_after_mining(self):
        """Test balance after receiving mining reward."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        # Mine block, Alice gets reward
        bc.mine_pending_transactions("Alice")

        balance = bc.get_balance("Alice")
        assert balance == 50.0

    def test_get_balance_after_transaction(self):
        """Test balance calculation after sending/receiving."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        # Alice mines and gets 50 coins
        bc.mine_pending_transactions("Alice")

        # Alice sends 10 to Bob
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        bc.add_transaction(tx)
        bc.mine_pending_transactions("Miner")

        # Alice: 50 (reward) - 10 (sent) = 40
        assert bc.get_balance("Alice") == 40.0
        # Bob: 0 + 10 (received) = 10
        assert bc.get_balance("Bob") == 10.0

    def test_get_balance_complex_transactions(self):
        """Test balance with multiple transactions."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        # Alice mines
        bc.mine_pending_transactions("Alice")
        # Bob mines
        bc.mine_pending_transactions("Bob")

        # Alice: 50, Bob: 50

        # Alice -> Charlie: 20
        bc.add_transaction(Transaction(sender="Alice", recipient="Charlie", amount=20.0))
        # Bob -> Charlie: 15
        bc.add_transaction(Transaction(sender="Bob", recipient="Charlie", amount=15.0))
        bc.mine_pending_transactions("Miner")

        # Alice: 50 - 20 = 30
        assert bc.get_balance("Alice") == 30.0
        # Bob: 50 - 15 = 35
        assert bc.get_balance("Bob") == 35.0
        # Charlie: 0 + 20 + 15 = 35
        assert bc.get_balance("Charlie") == 35.0

    def test_is_valid_chain_initial(self):
        """Test that new blockchain is valid."""
        bc = Blockchain(difficulty=1)

        assert bc.is_valid_chain() is True

    def test_is_valid_chain_after_mining(self):
        """Test chain validity after mining blocks."""
        bc = Blockchain(difficulty=1)

        bc.mine_pending_transactions("Miner1")
        bc.mine_pending_transactions("Miner2")
        bc.mine_pending_transactions("Miner3")

        assert bc.is_valid_chain() is True

    def test_invalid_chain_tampered_transaction(self):
        """Test that tampering with transaction invalidates chain."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        # Create valid chain
        bc.mine_pending_transactions("Alice")
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        bc.add_transaction(tx)
        bc.mine_pending_transactions("Miner")

        # Tamper with transaction amount
        bc.chain[2].transactions[1].amount = 1000.0

        # Chain should now be invalid (hash won't match)
        assert bc.is_valid_chain() is False

    def test_invalid_chain_tampered_hash(self):
        """Test that tampering with block hash invalidates chain."""
        bc = Blockchain(difficulty=1)

        bc.mine_pending_transactions("Miner1")
        bc.mine_pending_transactions("Miner2")

        # Tamper with block hash
        bc.chain[1].hash = "0" * 64

        # Chain should be invalid (previous_hash link broken)
        assert bc.is_valid_chain() is False

    def test_invalid_chain_broken_link(self):
        """Test that breaking previous_hash link invalidates chain."""
        bc = Blockchain(difficulty=1)

        bc.mine_pending_transactions("Miner1")
        bc.mine_pending_transactions("Miner2")

        # Break the link
        bc.chain[2].previous_hash = "wrong_hash"

        assert bc.is_valid_chain() is False

    def test_get_pending_transactions(self):
        """Test getting pending transactions."""
        bc = Blockchain(difficulty=1)

        # Give Alice coins
        bc.mine_pending_transactions("Alice")

        tx1 = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        tx2 = Transaction(sender="Alice", recipient="Charlie", amount=5.0)

        bc.add_transaction(tx1)
        bc.add_transaction(tx2)

        pending = bc.get_pending_transactions()

        assert len(pending) == 2
        assert tx1 in pending
        assert tx2 in pending

    def test_get_chain_length(self):
        """Test getting blockchain length."""
        bc = Blockchain(difficulty=1)

        assert bc.get_chain_length() == 1

        bc.mine_pending_transactions("Miner1")
        assert bc.get_chain_length() == 2

        bc.mine_pending_transactions("Miner2")
        assert bc.get_chain_length() == 3

    def test_to_dict(self):
        """Test conversion to dictionary."""
        bc = Blockchain(difficulty=2, mining_reward=25.0)

        bc.mine_pending_transactions("Miner")

        bc_dict = bc.to_dict()

        assert 'chain' in bc_dict
        assert 'pending_transactions' in bc_dict
        assert 'difficulty' in bc_dict
        assert 'mining_reward' in bc_dict
        assert 'chain_length' in bc_dict
        assert bc_dict['difficulty'] == 2
        assert bc_dict['mining_reward'] == 25.0
        assert bc_dict['chain_length'] == 2

    def test_to_json(self):
        """Test conversion to JSON string."""
        bc = Blockchain(difficulty=1)
        bc.mine_pending_transactions("Miner")

        json_str = bc.to_json()

        assert isinstance(json_str, str)
        assert '"difficulty": 1' in json_str
        assert '"chain"' in json_str

    def test_from_dict(self):
        """Test creating blockchain from dictionary."""
        bc = Blockchain(difficulty=2, mining_reward=25.0)
        bc.mine_pending_transactions("Alice")

        # Add pending transaction
        tx = Transaction(sender="Alice", recipient="Bob", amount=10.0)
        bc.add_transaction(tx)

        # Convert to dict and back
        bc_dict = bc.to_dict()
        bc_restored = Blockchain.from_dict(bc_dict)

        assert len(bc_restored.chain) == len(bc.chain)
        assert bc_restored.difficulty == bc.difficulty
        assert bc_restored.mining_reward == bc.mining_reward
        assert len(bc_restored.pending_transactions) == len(bc.pending_transactions)

    def test_round_trip_serialization(self):
        """Test that to_dict -> from_dict preserves blockchain."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        # Build a blockchain
        bc.mine_pending_transactions("Alice")
        bc.add_transaction(Transaction(sender="Alice", recipient="Bob", amount=10.0))
        bc.mine_pending_transactions("Bob")

        # Serialize and deserialize
        bc_dict = bc.to_dict()
        bc_restored = Blockchain.from_dict(bc_dict)

        # Verify restored blockchain
        assert bc_restored.is_valid_chain()
        assert bc_restored.get_balance("Alice") == bc.get_balance("Alice")
        assert bc_restored.get_balance("Bob") == bc.get_balance("Bob")
        assert len(bc_restored.chain) == len(bc.chain)

    def test_blockchain_repr(self):
        """Test string representation."""
        bc = Blockchain(difficulty=2)
        bc.mine_pending_transactions("Miner")

        repr_str = repr(bc)

        assert "Blockchain" in repr_str
        assert "length=2" in repr_str
        assert "difficulty=2" in repr_str

    def test_multiple_miners(self):
        """Test that different miners can mine blocks."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        bc.mine_pending_transactions("Miner1")
        bc.mine_pending_transactions("Miner2")
        bc.mine_pending_transactions("Miner3")

        assert bc.get_balance("Miner1") == 50.0
        assert bc.get_balance("Miner2") == 50.0
        assert bc.get_balance("Miner3") == 50.0

    def test_transaction_validation_prevents_overspending(self):
        """Test that you can't spend more than you have."""
        bc = Blockchain(difficulty=1, mining_reward=50.0)

        # Alice gets 50 coins
        bc.mine_pending_transactions("Alice")

        # Alice tries to send 100 (more than she has)
        tx = Transaction(sender="Alice", recipient="Bob", amount=100.0)
        result = bc.add_transaction(tx)

        assert result is False
        assert len(bc.pending_transactions) == 0

    def test_block_linking(self):
        """Test that blocks are properly linked."""
        bc = Blockchain(difficulty=1)

        bc.mine_pending_transactions("Miner1")
        bc.mine_pending_transactions("Miner2")

        # Check chain linking
        assert bc.chain[1].previous_hash == bc.chain[0].hash
        assert bc.chain[2].previous_hash == bc.chain[1].hash

    def test_mining_creates_valid_proof_of_work(self):
        """Test that mined blocks have valid proof of work."""
        bc = Blockchain(difficulty=3)

        bc.mine_pending_transactions("Miner")

        # Latest block should have valid PoW
        latest = bc.get_latest_block()
        assert latest.is_valid_hash(difficulty=3)
        assert latest.hash.startswith('000')
