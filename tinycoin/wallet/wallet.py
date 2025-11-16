"""Wallet module for TinyCoin.

This module implements a cryptocurrency wallet that manages:
- Key pairs (private/public keys)
- Address generation
- Transaction signing
- Balance tracking
"""

import json
import os
from typing import Optional, List
from pathlib import Path

from .keypair import Keypair
from ..blockchain.transaction import Transaction


class Wallet:
    """A cryptocurrency wallet for managing keys and creating transactions.

    A wallet is like a digital keychain that:
    1. Stores your private key securely
    2. Derives your public key and address
    3. Signs transactions to prove ownership
    4. Tracks your balance on the blockchain

    Real-world analogy:
    - Private key = House key (keep secret!)
    - Public key = House address (share publicly)
    - Signature = Signed check (proves you authorized payment)

    Security Notes:
    - Private key must NEVER be shared or exposed
    - Anyone with private key can spend your coins
    - Lost private key = lost coins forever (no recovery!)
    - Backup your private key in a secure location

    Attributes:
        keypair: ECDSA keypair for signing/verification
        label: Optional label for this wallet (e.g., "Savings", "Trading")
    """

    def __init__(self, keypair: Keypair = None, label: str = ""):
        """Initialize a wallet.

        Args:
            keypair: Optional existing keypair. If None, generates new one.
            label: Optional descriptive label for this wallet
        """
        self.keypair = keypair or Keypair.generate()
        self.label = label

    @classmethod
    def create(cls, label: str = "") -> 'Wallet':
        """Create a new wallet with a fresh keypair.

        This generates a completely new private key using cryptographically
        secure randomness.

        Args:
            label: Optional label for this wallet

        Returns:
            Wallet: New wallet with random keypair

        Example:
            >>> wallet = Wallet.create(label="My Savings")
            >>> print(wallet.get_address())
        """
        return cls(keypair=Keypair.generate(), label=label)

    @classmethod
    def from_private_key(cls, private_key_hex: str, label: str = "") -> 'Wallet':
        """Create wallet from existing private key.

        Used for:
        - Restoring wallet from backup
        - Importing wallet from another system
        - Loading wallet from file

        Args:
            private_key_hex: Private key as 64-character hex string
            label: Optional label

        Returns:
            Wallet: Wallet with the specified private key

        Example:
            >>> # Backup your key
            >>> key = wallet.get_private_key()
            >>> # Later, restore it
            >>> restored = Wallet.from_private_key(key)
        """
        keypair = Keypair.from_private_key_hex(private_key_hex)
        return cls(keypair=keypair, label=label)

    def get_address(self) -> str:
        """Get this wallet's address.

        The address is derived from the public key and is safe to share.
        Others use this address to send you coins.

        Returns:
            str: TinyCoin address (hex-encoded hash)

        Example:
            >>> wallet = Wallet.create()
            >>> print(f"Send TC to: {wallet.get_address()}")
        """
        return self.keypair.get_address()

    def get_private_key(self) -> str:
        """Get the private key as hex string.

        ⚠️ SECURITY WARNING:
        - Keep this secret!
        - Anyone with this can spend your coins
        - Only export for secure backup
        - Never share, never upload to internet
        - Store encrypted if saving to disk

        Returns:
            str: Private key (64-character hex string)

        Example:
            >>> wallet = Wallet.create()
            >>> key = wallet.get_private_key()
            >>> # Save securely, encrypted!
            >>> # NEVER print or log in production!
        """
        return self.keypair.get_private_key_hex()

    def get_public_key(self) -> str:
        """Get the public key as hex string.

        Public key is safe to share. It's used to:
        - Verify your signatures
        - Derive your address

        Returns:
            str: Public key (66-character hex string, compressed)
        """
        return self.keypair.get_public_key_hex()

    def sign_transaction(self, transaction: Transaction) -> Transaction:
        """Sign a transaction with this wallet's private key.

        This proves:
        1. You own the coins (have the private key)
        2. You authorize this specific transaction
        3. Transaction hasn't been tampered with

        Process:
        1. Calculate transaction hash (unique fingerprint)
        2. Sign hash with private key
        3. Attach signature to transaction

        Args:
            transaction: Transaction to sign

        Returns:
            Transaction: The same transaction with signature added

        Raises:
            ValueError: If trying to sign coinbase or someone else's transaction

        Example:
            >>> wallet = Wallet.create()
            >>> tx = Transaction(wallet.get_address(), "Bob's address", 10.0)
            >>> signed_tx = wallet.sign_transaction(tx)
            >>> # Now transaction can be broadcast to network
        """
        # Validate we're signing our own transaction
        if transaction.is_coinbase():
            raise ValueError("Cannot sign coinbase transactions")

        if transaction.sender != self.get_address():
            raise ValueError(
                f"Cannot sign transaction from different address. "
                f"Transaction sender: {transaction.sender}, "
                f"Wallet address: {self.get_address()}"
            )

        # Get transaction hash (what we're signing)
        tx_hash = transaction.calculate_hash()

        # Sign the hash
        signature = self.keypair.sign(tx_hash)

        # Attach signature to transaction
        transaction.signature = signature

        # Store public key for verification
        transaction.public_key = self.get_public_key()

        return transaction

    def create_transaction(
        self,
        recipient: str,
        amount: float,
        sign: bool = True
    ) -> Transaction:
        """Create a new transaction from this wallet.

        Convenience method that:
        1. Creates transaction with this wallet as sender
        2. Optionally signs it immediately

        Args:
            recipient: Recipient's address
            amount: Amount to send (must be positive)
            sign: Whether to sign automatically (default True)

        Returns:
            Transaction: New transaction (signed if sign=True)

        Example:
            >>> wallet = Wallet.create()
            >>> # Create and sign in one step
            >>> tx = wallet.create_transaction("Bob's address", 25.0)
            >>> # Transaction is ready to broadcast!
        """
        transaction = Transaction(
            sender=self.get_address(),
            recipient=recipient,
            amount=amount
        )

        if sign:
            self.sign_transaction(transaction)

        return transaction

    def get_balance(self, blockchain) -> float:
        """Get this wallet's balance on the blockchain.

        Queries the blockchain for all transactions involving this address.

        Args:
            blockchain: Blockchain instance to query

        Returns:
            float: Current balance in TC

        Example:
            >>> from tinycoin.blockchain.chain import Blockchain
            >>> bc = Blockchain()
            >>> wallet = Wallet.create()
            >>> balance = wallet.get_balance(bc)
            >>> print(f"Balance: {balance} TC")
        """
        return blockchain.get_balance(self.get_address())

    def save_to_file(self, filepath: str, encrypt: bool = False) -> None:
        """Save wallet to file.

        ⚠️ SECURITY WARNING:
        - File contains private key!
        - Protect with strong password
        - Use encryption in production
        - Set restrictive file permissions

        Args:
            filepath: Path to save wallet file
            encrypt: Whether to encrypt (not implemented yet, TODO)

        Example:
            >>> wallet = Wallet.create(label="My Wallet")
            >>> wallet.save_to_file("my_wallet.json")
            >>> # Later...
            >>> loaded = Wallet.load_from_file("my_wallet.json")
        """
        if encrypt:
            # TODO: Implement encryption
            raise NotImplementedError("Encryption not yet implemented")

        wallet_data = {
            'private_key': self.get_private_key(),
            'public_key': self.get_public_key(),
            'address': self.get_address(),
            'label': self.label
        }

        # Create directory if it doesn't exist
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)

        # Save to file
        with open(filepath, 'w') as f:
            json.dump(wallet_data, f, indent=2)

        # Set restrictive permissions (Unix-like systems only)
        try:
            os.chmod(filepath, 0o600)  # Read/write for owner only
        except:
            pass  # Windows doesn't support chmod

    @classmethod
    def load_from_file(cls, filepath: str) -> 'Wallet':
        """Load wallet from file.

        Args:
            filepath: Path to wallet file

        Returns:
            Wallet: Loaded wallet

        Raises:
            FileNotFoundError: If wallet file doesn't exist
            ValueError: If wallet file is invalid

        Example:
            >>> wallet = Wallet.load_from_file("my_wallet.json")
            >>> print(f"Loaded: {wallet.label}")
        """
        with open(filepath, 'r') as f:
            wallet_data = json.load(f)

        return cls.from_private_key(
            wallet_data['private_key'],
            label=wallet_data.get('label', '')
        )

    def to_dict(self) -> dict:
        """Export wallet to dictionary.

        ⚠️ Contains private key! Keep secure!

        Returns:
            dict: Wallet data including private key
        """
        return {
            'private_key': self.get_private_key(),
            'public_key': self.get_public_key(),
            'address': self.get_address(),
            'label': self.label
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Wallet':
        """Create wallet from dictionary.

        Args:
            data: Dictionary containing wallet data

        Returns:
            Wallet: Restored wallet
        """
        return cls.from_private_key(
            data['private_key'],
            label=data.get('label', '')
        )

    def __repr__(self) -> str:
        """String representation (hides private key)."""
        label_str = f" ({self.label})" if self.label else ""
        return f"Wallet{label_str}[{self.get_address()[:16]}...]"

    def __str__(self) -> str:
        """User-friendly string representation."""
        return f"TinyCoin Wallet: {self.get_address()[:16]}..."


class WalletManager:
    """Manages multiple wallets.

    Useful for:
    - Managing multiple addresses (privacy)
    - Separating funds (savings, spending, etc.)
    - HD wallet functionality (future enhancement)

    Attributes:
        wallets: List of managed wallets
    """

    def __init__(self):
        """Initialize wallet manager."""
        self.wallets: List[Wallet] = []

    def create_wallet(self, label: str = "") -> Wallet:
        """Create and add a new wallet.

        Args:
            label: Optional label for the wallet

        Returns:
            Wallet: Newly created wallet

        Example:
            >>> manager = WalletManager()
            >>> savings = manager.create_wallet("Savings")
            >>> spending = manager.create_wallet("Spending")
            >>> print(f"Wallets: {len(manager.wallets)}")  # 2
        """
        wallet = Wallet.create(label=label)
        self.wallets.append(wallet)
        return wallet

    def add_wallet(self, wallet: Wallet) -> None:
        """Add an existing wallet to the manager.

        Args:
            wallet: Wallet to add
        """
        self.wallets.append(wallet)

    def get_wallet(self, address: str) -> Optional[Wallet]:
        """Find wallet by address.

        Args:
            address: Address to search for

        Returns:
            Wallet or None: Wallet with matching address, or None
        """
        for wallet in self.wallets:
            if wallet.get_address() == address:
                return wallet
        return None

    def get_total_balance(self, blockchain) -> float:
        """Get combined balance of all wallets.

        Args:
            blockchain: Blockchain instance

        Returns:
            float: Total balance across all wallets
        """
        return sum(wallet.get_balance(blockchain) for wallet in self.wallets)

    def list_wallets(self) -> List[dict]:
        """Get list of all wallets with their addresses.

        Returns:
            List[dict]: List of wallet info (without private keys)
        """
        return [
            {
                'address': wallet.get_address(),
                'label': wallet.label
            }
            for wallet in self.wallets
        ]

    def __repr__(self) -> str:
        """String representation."""
        return f"WalletManager(wallets={len(self.wallets)})"
