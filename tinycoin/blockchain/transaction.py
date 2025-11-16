"""Transaction module for TinyCoin blockchain.

This module implements the Transaction class, which represents a transfer of value
from one address to another. Transactions are the fundamental building blocks of
the blockchain's state changes.
"""

import hashlib
import json
import time
from typing import Optional


class Transaction:
    """Represents a single transaction in the TinyCoin blockchain.

    A transaction transfers value from a sender to a recipient. In blockchain systems,
    transactions are:
    - Immutable: Once created and signed, they cannot be modified
    - Verifiable: Anyone can verify the signature matches the sender's public key
    - Atomic: Either the entire transaction is valid or it's rejected

    Special case - Coinbase transactions:
    - Created when a block is mined (block reward)
    - Have no sender (sender=None)
    - Don't require signatures
    - Create new coins in the system

    Attributes:
        sender: Address (public key hash) of the sender, or None for coinbase
        recipient: Address (public key hash) of the recipient
        amount: Number of coins to transfer (must be positive)
        timestamp: Unix timestamp when transaction was created
        signature: ECDSA signature proving sender authorized this (None for coinbase)
    """

    def __init__(
        self,
        sender: Optional[str],
        recipient: str,
        amount: float,
        timestamp: Optional[float] = None,
        signature: Optional[str] = None,
        public_key: Optional[str] = None
    ):
        """Initialize a new transaction.

        Args:
            sender: Sender's address (public key hash), or None for coinbase
            recipient: Recipient's address (public key hash)
            amount: Amount to transfer (must be positive)
            timestamp: Transaction creation time (defaults to current time)
            signature: ECDSA signature (initially None, added when signing)
            public_key: Sender's public key (hex), used to verify signature

        Raises:
            ValueError: If amount is not positive
        """
        if amount <= 0:
            raise ValueError("Transaction amount must be positive")

        self.sender = sender
        self.recipient = recipient
        self.amount = amount
        self.timestamp = timestamp or time.time()
        self.signature = signature
        self.public_key = public_key

    def calculate_hash(self) -> str:
        """Calculate the SHA256 hash of this transaction's data.

        The hash includes all transaction data EXCEPT the signature. This is crucial
        because:
        1. The signature is created FROM the hash
        2. Including signature in hash would create circular dependency
        3. Anyone can verify signature by recalculating this same hash

        Why SHA256?
        - Deterministic: Same input always produces same output
        - One-way: Can't reverse hash to get original data
        - Collision-resistant: Virtually impossible to find two inputs with same hash
        - Fast to compute, impossible to brute-force

        Returns:
            str: Hexadecimal hash string (64 characters)
        """
        # Create transaction data dictionary (excludes signature)
        transaction_data = {
            'sender': self.sender,
            'recipient': self.recipient,
            'amount': self.amount,
            'timestamp': self.timestamp
        }

        # Convert to JSON string with sorted keys for consistent hashing
        # sorted keys ensures same data always produces same hash
        transaction_string = json.dumps(transaction_data, sort_keys=True)

        # SHA256 hash: convert string to bytes, hash it, return hex representation
        return hashlib.sha256(transaction_string.encode()).hexdigest()

    def is_coinbase(self) -> bool:
        """Check if this is a coinbase transaction (mining reward).

        Coinbase transactions are special:
        - They create new coins (not transferred from existing address)
        - They have no sender
        - They don't require signatures
        - Exactly one appears as the first transaction in each block

        Returns:
            bool: True if this is a coinbase transaction
        """
        return self.sender is None

    def verify_signature(self) -> bool:
        """Verify that the transaction signature is valid.

        This checks:
        1. Transaction has a signature
        2. Transaction has a public key
        3. Signature was created by the private key corresponding to public_key
        4. Transaction hasn't been modified since signing

        For coinbase transactions, always returns True (no signature needed).

        Why this matters:
        - Proves the sender authorized this transaction
        - Prevents forgery: can't create valid signature without private key
        - Prevents tampering: changing any data invalidates signature

        Returns:
            bool: True if signature is valid or is coinbase transaction

        Example:
            >>> from tinycoin.wallet.wallet import Wallet
            >>> wallet = Wallet.create()
            >>> tx = wallet.create_transaction("Bob", 10.0)
            >>> tx.verify_signature()  # True
        """
        # Coinbase transactions don't need signatures
        if self.is_coinbase():
            return True

        # Must have signature and public key
        if not self.signature or not self.public_key:
            return False

        try:
            # Import here to avoid circular dependency
            from ..wallet.keypair import Keypair

            # Get transaction hash (what was signed)
            tx_hash = self.calculate_hash()

            # Verify signature with public key
            return Keypair.verify_with_public_key(
                tx_hash,
                self.signature,
                self.public_key
            )
        except Exception as e:
            # Any error means invalid signature
            return False

    def to_dict(self) -> dict:
        """Convert transaction to dictionary format.

        Useful for:
        - JSON serialization (sending over network, saving to file)
        - Debugging and logging
        - API responses

        Returns:
            dict: Transaction data including all fields
        """
        return {
            'sender': self.sender,
            'recipient': self.recipient,
            'amount': self.amount,
            'timestamp': self.timestamp,
            'signature': self.signature,
            'public_key': self.public_key,
            'hash': self.calculate_hash()
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Transaction':
        """Create a Transaction object from dictionary data.

        This is the inverse of to_dict(), allowing reconstruction of
        transaction objects from stored or transmitted data.

        Args:
            data: Dictionary containing transaction fields

        Returns:
            Transaction: New transaction object with data from dict
        """
        return cls(
            sender=data.get('sender'),
            recipient=data['recipient'],
            amount=data['amount'],
            timestamp=data.get('timestamp'),
            signature=data.get('signature'),
            public_key=data.get('public_key')
        )

    def __repr__(self) -> str:
        """String representation for debugging."""
        if self.is_coinbase():
            return f"Transaction(COINBASE -> {self.recipient}: {self.amount} TC)"
        return f"Transaction({self.sender} -> {self.recipient}: {self.amount} TC)"

    def __eq__(self, other) -> bool:
        """Check equality based on transaction hash.

        Two transactions are equal if they have the same hash, meaning
        identical sender, recipient, amount, and timestamp.
        """
        if not isinstance(other, Transaction):
            return False
        return self.calculate_hash() == other.calculate_hash()
