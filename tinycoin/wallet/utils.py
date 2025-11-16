"""Utility functions for TinyCoin wallets.

This module provides helper functions for address encoding, validation,
and other wallet-related operations.
"""

import hashlib
from typing import Optional


def hash256(data: bytes) -> bytes:
    """Double SHA256 hash (used in Bitcoin).

    Bitcoin uses double-SHA256 for extra security:
    - Single SHA256 might have theoretical weaknesses
    - Double hashing provides additional security margin
    - Standard in Bitcoin protocol

    Args:
        data: Data to hash

    Returns:
        bytes: Double SHA256 hash (32 bytes)

    Example:
        >>> data = b"Hello, blockchain!"
        >>> h = hash256(data)
        >>> len(h)  # 32 bytes
        32
    """
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def hash160(data: bytes) -> bytes:
    """RIPEMD160(SHA256(data)) - Bitcoin address hash.

    Bitcoin uses this combination for addresses:
    1. SHA256 for initial hash
    2. RIPEMD160 to shorten (20 bytes instead of 32)

    Why RIPEMD160?
    - Shorter addresses (easier to share)
    - Different algorithm (defense in depth)
    - Standard in Bitcoin

    Note: Python's hashlib includes RIPEMD160 for educational purposes,
    but it's being phased out. For production, use a dedicated crypto library.

    Args:
        data: Data to hash

    Returns:
        bytes: RIPEMD160(SHA256(data)) hash (20 bytes)
    """
    sha256_hash = hashlib.sha256(data).digest()

    # Try RIPEMD160 if available, fallback to SHA256 for compatibility
    try:
        ripemd160 = hashlib.new('ripemd160')
        ripemd160.update(sha256_hash)
        return ripemd160.digest()
    except ValueError:
        # RIPEMD160 not available in this Python build
        # Fall back to SHA256 truncated to 20 bytes (educational only!)
        return hashlib.sha256(sha256_hash).digest()[:20]


# Base58 alphabet (Bitcoin standard)
# Note: Excludes 0, O, I, l to avoid confusion
BASE58_ALPHABET = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'


def base58_encode(data: bytes) -> str:
    """Encode bytes to Base58 (Bitcoin-style).

    Base58 is like Base64 but:
    - Excludes similar-looking characters (0/O, I/l)
    - No special characters (+ or /)
    - More human-friendly for addresses

    Why Base58?
    - Avoids copy-paste errors (no confusing characters)
    - Shorter than hex encoding
    - Standard in Bitcoin addresses

    Args:
        data: Bytes to encode

    Returns:
        str: Base58-encoded string

    Example:
        >>> data = b"Hello"
        >>> encoded = base58_encode(data)
        >>> print(encoded)  # Base58 string
    """
    # Convert bytes to integer
    num = int.from_bytes(data, byteorder='big')

    # Convert to base58
    encoded = ''
    while num > 0:
        num, remainder = divmod(num, 58)
        encoded = BASE58_ALPHABET[remainder] + encoded

    # Preserve leading zeros as '1' characters
    for byte in data:
        if byte == 0:
            encoded = '1' + encoded
        else:
            break

    return encoded or '1'


def base58_decode(encoded: str) -> bytes:
    """Decode Base58 string to bytes.

    Args:
        encoded: Base58-encoded string

    Returns:
        bytes: Decoded bytes

    Raises:
        ValueError: If string contains invalid Base58 characters
    """
    # Convert base58 to integer
    num = 0
    for char in encoded:
        if char not in BASE58_ALPHABET:
            raise ValueError(f"Invalid Base58 character: {char}")
        num = num * 58 + BASE58_ALPHABET.index(char)

    # Convert integer to bytes
    # Calculate required byte length
    byte_length = (num.bit_length() + 7) // 8
    decoded = num.to_bytes(byte_length, byteorder='big')

    # Add leading zeros (represented as '1' in base58)
    num_leading_ones = len(encoded) - len(encoded.lstrip('1'))
    decoded = b'\x00' * num_leading_ones + decoded

    return decoded


def base58check_encode(version: int, payload: bytes) -> str:
    """Encode data with Base58Check (Bitcoin address format).

    Base58Check adds:
    1. Version byte (identifies address type)
    2. Checksum (detects typos)

    Format: [version][payload][checksum]
    Checksum = first 4 bytes of hash256(version + payload)

    Why checksums?
    - Detects typos in addresses
    - Prevents sending to wrong address
    - ~99.99% of typos caught

    Args:
        version: Version byte (0 for Bitcoin main, 111 for testnet)
        payload: Data to encode (usually 20-byte hash)

    Returns:
        str: Base58Check-encoded address

    Example:
        >>> # Bitcoin-style address
        >>> payload = hash160(public_key)
        >>> address = base58check_encode(0, payload)
        >>> print(address)  # Starts with '1' for Bitcoin mainnet
    """
    # Combine version and payload
    versioned_payload = bytes([version]) + payload

    # Calculate checksum (first 4 bytes of double SHA256)
    checksum = hash256(versioned_payload)[:4]

    # Encode with Base58
    return base58_encode(versioned_payload + checksum)


def base58check_decode(encoded: str) -> tuple[int, bytes]:
    """Decode Base58Check-encoded address.

    Args:
        encoded: Base58Check-encoded address

    Returns:
        tuple: (version, payload)

    Raises:
        ValueError: If checksum is invalid

    Example:
        >>> address = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"  # Genesis block
        >>> version, payload = base58check_decode(address)
        >>> print(version)  # 0 (Bitcoin mainnet)
    """
    # Decode from Base58
    decoded = base58_decode(encoded)

    # Split into components
    version = decoded[0]
    payload = decoded[1:-4]
    checksum = decoded[-4:]

    # Verify checksum
    versioned_payload = bytes([version]) + payload
    expected_checksum = hash256(versioned_payload)[:4]

    if checksum != expected_checksum:
        raise ValueError("Invalid checksum")

    return version, payload


def validate_address(address: str) -> bool:
    """Validate a TinyCoin/Bitcoin-style address.

    Checks:
    1. Valid Base58 characters
    2. Correct checksum
    3. Reasonable length

    Args:
        address: Address to validate

    Returns:
        bool: True if address is valid

    Example:
        >>> validate_address("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa")
        True
        >>> validate_address("invalid_address")
        False
    """
    try:
        # Try to decode
        version, payload = base58check_decode(address)

        # Check payload length (should be 20 bytes for standard address)
        if len(payload) != 20:
            return False

        return True
    except:
        return False


def public_key_to_address(public_key_bytes: bytes, version: int = 0) -> str:
    """Convert public key to Bitcoin-style address.

    Process:
    1. Hash public key with SHA256
    2. Hash again with RIPEMD160 (produces 20 bytes)
    3. Add version byte
    4. Add checksum
    5. Encode with Base58

    Args:
        public_key_bytes: Public key (compressed, 33 bytes)
        version: Address version (0=mainnet, 111=testnet)

    Returns:
        str: Base58Check-encoded address

    Example:
        >>> from tinycoin.wallet.keypair import Keypair
        >>> kp = Keypair.generate()
        >>> addr = public_key_to_address(kp.get_public_key_bytes())
        >>> print(addr[:1])  # Should start with '1' for mainnet
        '1'
    """
    # Hash the public key
    hashed = hash160(public_key_bytes)

    # Encode with Base58Check
    return base58check_encode(version, hashed)


def generate_random_address() -> str:
    """Generate a random valid address (for testing).

    Creates a random 20-byte payload and encodes it as an address.
    Not connected to any private key (FOR TESTING ONLY).

    Returns:
        str: Random valid address

    Example:
        >>> addr = generate_random_address()
        >>> validate_address(addr)
        True
    """
    import os
    random_payload = os.urandom(20)
    return base58check_encode(0, random_payload)
