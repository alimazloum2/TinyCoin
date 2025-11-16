"""Keypair module for TinyCoin wallets.

This module implements ECDSA (Elliptic Curve Digital Signature Algorithm)
key pair generation and management, which is the foundation of cryptocurrency wallets.
"""

import ecdsa
import hashlib
from typing import Tuple


class Keypair:
    """Manages ECDSA key pairs for signing and verifying transactions.

    In cryptocurrencies, a keypair consists of:
    - Private key: Secret number that proves ownership (like a password)
    - Public key: Derived from private key, used to verify signatures (like username)

    Why ECDSA?
    - Secure: Private key cannot be derived from public key
    - Efficient: Smaller keys than RSA for same security level
    - Standard: Used by Bitcoin, Ethereum, and most cryptocurrencies
    - One-way: Easy to create signature, impossible to forge without private key

    Security Properties:
    - Private key = 256 bits of randomness (2^256 possible keys)
    - Given public key, finding private key requires ~2^128 operations (infeasible)
    - Signatures prove: "I have the private key for this public key"
    - Cannot forge signature without private key (even with billions of examples)

    Attributes:
        private_key: ecdsa.SigningKey - Used to sign transactions
        public_key: ecdsa.VerifyingKey - Used to verify signatures and derive address
    """

    def __init__(self, private_key: ecdsa.SigningKey = None):
        """Initialize a keypair.

        Args:
            private_key: Optional existing private key. If None, generates new keypair.
        """
        if private_key is None:
            # Generate new random private key using SECP256k1 curve
            # SECP256k1: Same curve Bitcoin uses
            # - 256-bit keys
            # - Cryptographically secure
            # - Industry standard for cryptocurrencies
            self.private_key = ecdsa.SigningKey.generate(curve=ecdsa.SECP256k1)
        else:
            self.private_key = private_key

        # Public key is mathematically derived from private key
        # This is one-way: private → public is easy, public → private is impossible
        self.public_key = self.private_key.get_verifying_key()

    @classmethod
    def generate(cls) -> 'Keypair':
        """Generate a new random keypair.

        This creates a brand new wallet with a fresh private key.
        The private key is generated using cryptographically secure randomness.

        Returns:
            Keypair: New keypair with random private/public keys

        Example:
            >>> keypair = Keypair.generate()
            >>> print(keypair.get_address())  # Bitcoin-style address
        """
        return cls()

    @classmethod
    def from_private_key_bytes(cls, private_key_bytes: bytes) -> 'Keypair':
        """Create keypair from existing private key bytes.

        Used when restoring a wallet from backup/storage.

        Args:
            private_key_bytes: 32-byte private key

        Returns:
            Keypair: Keypair with the specified private key

        Raises:
            ValueError: If private key bytes are invalid
        """
        try:
            private_key = ecdsa.SigningKey.from_string(
                private_key_bytes,
                curve=ecdsa.SECP256k1
            )
            return cls(private_key)
        except Exception as e:
            raise ValueError(f"Invalid private key bytes: {e}")

    @classmethod
    def from_private_key_hex(cls, private_key_hex: str) -> 'Keypair':
        """Create keypair from hex-encoded private key.

        Convenient for importing keys from backups or other wallets.

        Args:
            private_key_hex: Hexadecimal string of private key (64 chars)

        Returns:
            Keypair: Keypair with the specified private key

        Example:
            >>> hex_key = "a1b2c3d4..."  # 64 hex characters
            >>> keypair = Keypair.from_private_key_hex(hex_key)
        """
        private_key_bytes = bytes.fromhex(private_key_hex)
        return cls.from_private_key_bytes(private_key_bytes)

    def get_private_key_bytes(self) -> bytes:
        """Get private key as raw bytes.

        ⚠️ SECURITY WARNING: Never share or expose this!
        Anyone with your private key can spend your coins.

        Returns:
            bytes: 32-byte private key
        """
        return self.private_key.to_string()

    def get_private_key_hex(self) -> str:
        """Get private key as hexadecimal string.

        ⚠️ SECURITY WARNING: Keep this secret! It's like your password.

        Returns:
            str: 64-character hexadecimal string

        Example:
            >>> keypair = Keypair.generate()
            >>> hex_key = keypair.get_private_key_hex()
            >>> print(len(hex_key))  # 64
        """
        return self.get_private_key_bytes().hex()

    def get_public_key_bytes(self) -> bytes:
        """Get public key as raw bytes.

        Public key is safe to share - it's used to:
        1. Verify signatures you create
        2. Derive your address
        3. Receive payments

        Returns:
            bytes: Compressed public key (33 bytes)
        """
        # Use compressed format (33 bytes instead of 65)
        # Bitcoin uses compressed keys to save space
        return self.public_key.to_string("compressed")

    def get_public_key_hex(self) -> str:
        """Get public key as hexadecimal string.

        Safe to share publicly.

        Returns:
            str: 66-character hexadecimal string (compressed)
        """
        return self.get_public_key_bytes().hex()

    def get_address(self) -> str:
        """Generate a TinyCoin address from the public key.

        Address generation process (similar to Bitcoin):
        1. Take public key
        2. Hash with SHA256
        3. Hash again with RIPEMD160 (we'll use SHA256 for simplicity)
        4. Encode with Base58Check

        For educational simplicity, we use:
        - SHA256 hash of public key
        - Hex encoding (in production, would use Base58Check)

        Why addresses instead of public keys?
        - Shorter (easier to share)
        - Additional security layer
        - Built-in checksum (prevents typos in production systems)

        Returns:
            str: TinyCoin address (hexadecimal hash)

        Example:
            >>> keypair = Keypair.generate()
            >>> address = keypair.get_address()
            >>> print(len(address))  # 64 (SHA256 hash)
        """
        # Get compressed public key
        public_key_bytes = self.get_public_key_bytes()

        # Hash the public key (SHA256)
        # In Bitcoin: SHA256 → RIPEMD160 → Base58Check
        # In TinyCoin: SHA256 → Hex (simpler for education)
        address_hash = hashlib.sha256(public_key_bytes).hexdigest()

        return address_hash

    def sign(self, message: str) -> str:
        """Sign a message with the private key.

        This creates a digital signature proving:
        1. You have the private key
        2. You approve this specific message
        3. The message hasn't been tampered with

        How it works:
        - Hash the message
        - Use private key to create signature
        - Anyone can verify with public key
        - Signature is unique to this message + private key combination

        Args:
            message: Message to sign (usually transaction hash)

        Returns:
            str: Hexadecimal signature

        Example:
            >>> keypair = Keypair.generate()
            >>> signature = keypair.sign("Transaction: Alice -> Bob: 10 TC")
            >>> # Others can verify this signature with your public key
        """
        # Convert message to bytes
        message_bytes = message.encode('utf-8')

        # Sign the message
        # ECDSA signature is deterministic with same message + key
        signature_bytes = self.private_key.sign(message_bytes)

        # Return as hex string
        return signature_bytes.hex()

    def verify(self, message: str, signature: str) -> bool:
        """Verify a signature for a message using this keypair's public key.

        Checks if:
        1. Signature was created by the corresponding private key
        2. Message hasn't been modified
        3. Signature is valid

        Args:
            message: Original message that was signed
            signature: Signature to verify (hex string)

        Returns:
            bool: True if signature is valid, False otherwise

        Example:
            >>> keypair = Keypair.generate()
            >>> msg = "Hello, blockchain!"
            >>> sig = keypair.sign(msg)
            >>> keypair.verify(msg, sig)  # True
            >>> keypair.verify("Different message", sig)  # False
        """
        try:
            message_bytes = message.encode('utf-8')
            signature_bytes = bytes.fromhex(signature)

            # Verify signature
            # Raises exception if invalid
            self.public_key.verify(signature_bytes, message_bytes)
            return True
        except:
            return False

    @staticmethod
    def verify_with_public_key(
        message: str,
        signature: str,
        public_key_hex: str
    ) -> bool:
        """Verify a signature using a public key (static method).

        Useful for verifying transactions without loading entire keypair.

        Args:
            message: Original message
            signature: Signature to verify (hex)
            public_key_hex: Public key to verify against (hex)

        Returns:
            bool: True if signature is valid

        Example:
            >>> # Alice signs a transaction
            >>> alice = Keypair.generate()
            >>> sig = alice.sign("Pay Bob 10 TC")
            >>>
            >>> # Bob verifies without Alice's private key
            >>> is_valid = Keypair.verify_with_public_key(
            ...     "Pay Bob 10 TC",
            ...     sig,
            ...     alice.get_public_key_hex()
            ... )
        """
        try:
            # Reconstruct public key from hex
            public_key_bytes = bytes.fromhex(public_key_hex)
            public_key = ecdsa.VerifyingKey.from_string(
                public_key_bytes,
                curve=ecdsa.SECP256k1
            )

            # Verify signature
            message_bytes = message.encode('utf-8')
            signature_bytes = bytes.fromhex(signature)
            public_key.verify(signature_bytes, message_bytes)
            return True
        except:
            return False

    def to_dict(self) -> dict:
        """Export keypair to dictionary format.

        ⚠️ WARNING: Contains private key! Keep this secure!

        Returns:
            dict: Keypair data including private key (SENSITIVE!)
        """
        return {
            'private_key': self.get_private_key_hex(),
            'public_key': self.get_public_key_hex(),
            'address': self.get_address()
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Keypair':
        """Create keypair from dictionary data.

        Args:
            data: Dictionary containing private_key

        Returns:
            Keypair: Restored keypair
        """
        return cls.from_private_key_hex(data['private_key'])

    def __repr__(self) -> str:
        """String representation (hides private key for security)."""
        return f"Keypair(address={self.get_address()[:16]}...)"

    def __eq__(self, other) -> bool:
        """Check equality based on private key."""
        if not isinstance(other, Keypair):
            return False
        return self.get_private_key_hex() == other.get_private_key_hex()
