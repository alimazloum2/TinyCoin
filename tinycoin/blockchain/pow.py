"""Proof of Work (PoW) module for TinyCoin blockchain.

This module implements the consensus mechanism that secures the blockchain
and regulates block creation. It's the "work" part of cryptocurrency mining.
"""

from typing import Callable, Optional
import time


class ProofOfWork:
    """Manages proof of work mining and difficulty adjustment.

    Proof of Work (PoW) is a consensus mechanism where:
    1. Creating blocks requires computational work (finding valid hash)
    2. Verifying blocks is fast (just check the hash)
    3. Work difficulty adjusts to maintain consistent block time

    Why PoW matters:
    - Security: Attacker needs majority of network's computing power
    - Fairness: More computing power = proportionally more blocks found
    - Spam prevention: Each block has real cost (electricity, hardware)
    - Decentralization: No central authority decides which blocks are valid

    The "difficulty" determines how hard mining is:
    - Higher difficulty = more leading zeros required in hash
    - More zeros = exponentially more attempts needed
    - Network adjusts difficulty to maintain target block time

    Bitcoin example:
    - Target: 10 minutes per block
    - Difficulty adjusts every 2016 blocks (~2 weeks)
    - Current difficulty requires ~20 leading zeros (incredibly hard!)
    """

    def __init__(self, difficulty: int = 4, target_block_time: float = 10.0):
        """Initialize proof of work parameters.

        Args:
            difficulty: Number of leading zeros required in block hash
                       Higher = harder mining, more secure but slower
                       (TinyCoin default=4 for educational purposes, Bitcoin~20)
            target_block_time: Target seconds between blocks
                              Used for difficulty adjustment
        """
        self.difficulty = difficulty
        self.target_block_time = target_block_time

    def mine(
        self,
        calculate_hash: Callable[[int], str],
        initial_nonce: int = 0,
        progress_callback: Optional[Callable[[int], None]] = None
    ) -> tuple[int, str]:
        """Find a nonce that produces a hash meeting difficulty requirement.

        This is the core mining algorithm:
        1. Try nonce = 0, calculate hash
        2. If hash has enough leading zeros, success!
        3. Otherwise increment nonce, try again
        4. Repeat until valid hash found

        Why this is "work":
        - No shortcut: must try random values until one works
        - Unpredictable: can't know which nonce will work
        - Difficulty scales exponentially: each extra zero = 16x harder

        Example (difficulty=3):
        - nonce=0 -> hash="abc123..." (invalid, no leading zeros)
        - nonce=1 -> hash="def456..." (invalid)
        - nonce=2 -> hash="00789a..." (invalid, only 2 zeros)
        - ...
        - nonce=1847 -> hash="000e4b..." (valid! 3 leading zeros)

        Args:
            calculate_hash: Function that takes nonce and returns hash
                           Usually: lambda nonce: block.calculate_hash()
            initial_nonce: Starting nonce value (default 0)
            progress_callback: Optional function called every N attempts
                             Useful for showing mining progress

        Returns:
            tuple[int, str]: (nonce that works, resulting hash)
        """
        nonce = initial_nonce
        required_prefix = '0' * self.difficulty
        attempts = 0
        start_time = time.time()

        while True:
            # Calculate hash with current nonce
            block_hash = calculate_hash(nonce)
            attempts += 1

            # Progress reporting every 10000 attempts
            if progress_callback and attempts % 10000 == 0:
                progress_callback(attempts)

            # Check if hash meets difficulty requirement
            if block_hash.startswith(required_prefix):
                elapsed = time.time() - start_time
                hash_rate = attempts / elapsed if elapsed > 0 else 0
                print(f"Mining successful!")
                print(f"  Attempts: {attempts}")
                print(f"  Time: {elapsed:.2f}s")
                print(f"  Hash rate: {hash_rate:.0f} H/s")
                print(f"  Nonce: {nonce}")
                print(f"  Hash: {block_hash}")
                return nonce, block_hash

            nonce += 1

    def adjust_difficulty(
        self,
        actual_time: float,
        adjustment_factor: float = 2.0
    ) -> int:
        """Adjust mining difficulty based on actual vs target block time.

        In real blockchains, difficulty adjusts periodically to maintain
        consistent block creation rate despite:
        - Miners joining/leaving network
        - Hardware improvements
        - Price changes affecting mining profitability

        Adjustment logic:
        - Blocks too fast -> increase difficulty (more zeros needed)
        - Blocks too slow -> decrease difficulty (fewer zeros needed)

        Why this matters:
        - Predictable block times -> predictable transaction confirmation
        - Security: prevents sudden inflation or blockchain freezing
        - Fairness: maintains consistent mining rewards rate

        Args:
            actual_time: Actual average time per block (seconds)
            adjustment_factor: Maximum multiplier for difficulty change
                              Prevents wild swings (e.g., 2.0 = max 2x change)

        Returns:
            int: New difficulty level
        """
        # Calculate ratio of actual to target time
        ratio = actual_time / self.target_block_time

        # Limit adjustment to prevent extreme changes
        # Clamp ratio between (1/adjustment_factor) and adjustment_factor
        ratio = max(1.0 / adjustment_factor, min(ratio, adjustment_factor))

        # Adjust difficulty inversely to time ratio
        # Blocks too fast (ratio < 1) -> increase difficulty
        # Blocks too slow (ratio > 1) -> decrease difficulty
        if ratio < 1.0:
            # Faster than target: increase difficulty
            # But difficulty can only increase by 1 at a time for stability
            new_difficulty = self.difficulty + 1
        elif ratio > 1.5:
            # Much slower than target: decrease difficulty
            # Only decrease if difficulty > 1 (minimum difficulty)
            new_difficulty = max(1, self.difficulty - 1)
        else:
            # Close to target: keep same difficulty
            new_difficulty = self.difficulty

        if new_difficulty != self.difficulty:
            print(f"Difficulty adjusted: {self.difficulty} -> {new_difficulty}")
            print(f"  Actual time: {actual_time:.2f}s")
            print(f"  Target time: {self.target_block_time:.2f}s")

        return new_difficulty

    def is_valid_proof(self, block_hash: str) -> bool:
        """Verify that a hash meets the difficulty requirement.

        This is much faster than mining:
        - Mining: try millions of nonces (hard)
        - Verification: check one hash (easy)

        This asymmetry is crucial:
        - Miners compete to find valid blocks (expensive)
        - Everyone can quickly verify blocks (cheap)
        - Network reaches consensus efficiently

        Args:
            block_hash: Hash to verify

        Returns:
            bool: True if hash meets difficulty requirement
        """
        required_prefix = '0' * self.difficulty
        return block_hash.startswith(required_prefix)

    def estimate_time(self, hash_rate: float) -> float:
        """Estimate average time to mine a block at given hash rate.

        Useful for:
        - Predicting mining profitability
        - Setting appropriate difficulty
        - Understanding mining dynamics

        Math:
        - Each leading zero multiplies attempts by 16 (hexadecimal)
        - Expected attempts = 16^difficulty
        - Time = attempts / hash_rate

        Args:
            hash_rate: Hashes per second this miner can compute

        Returns:
            float: Expected seconds to mine a block
        """
        # Expected number of attempts for this difficulty
        # Each hex digit (0-f) has 16 possibilities
        # So each leading zero requirement multiplies attempts by 16
        expected_attempts = 16 ** self.difficulty

        # Time = work / rate
        if hash_rate <= 0:
            return float('inf')

        return expected_attempts / hash_rate

    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"ProofOfWork(difficulty={self.difficulty}, "
            f"target_time={self.target_block_time}s)"
        )
