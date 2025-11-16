# TinyCoin

**An educational blockchain implementation in Python**

TinyCoin is a minimal, thoroughly documented blockchain implementation designed to teach cryptocurrency fundamentals through working code. This is NOT a production cryptocurrency—it's a learning tool to understand how Bitcoin, Ethereum, and other blockchains actually work.

## 🎯 What You'll Learn

- **How blockchains work**: Not theory—actual working code
- **Cryptographic primitives**: SHA256 hashing, ECDSA signatures (Phase 2)
- **Consensus mechanisms**: Proof of Work, longest chain rule
- **Transaction validation**: How to prevent double-spending
- **Mining**: What miners actually do and why it matters

## ⚠️ Educational Use Only

**WARNING**: This is for learning purposes only. Never use this in production or with real money.

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/alimazloum2/TinyCoin.git
cd TinyCoin

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from tinycoin.blockchain.chain import Blockchain
from tinycoin.blockchain.transaction import Transaction

# Create a new blockchain
blockchain = Blockchain(difficulty=3, mining_reward=50.0)

# Mine the first block (Alice gets reward)
blockchain.mine_pending_transactions("Alice")
print(f"Alice's balance: {blockchain.get_balance('Alice')}")  # 50.0

# Alice sends coins to Bob
tx = Transaction(sender="Alice", recipient="Bob", amount=25.0)
blockchain.add_transaction(tx)

# Mine block with transaction (Charlie gets reward)
blockchain.mine_pending_transactions("Charlie")

# Check balances
print(f"Alice's balance: {blockchain.get_balance('Alice')}")  # 25.0
print(f"Bob's balance: {blockchain.get_balance('Bob')}")      # 25.0
print(f"Charlie's balance: {blockchain.get_balance('Charlie')}")  # 50.0

# Verify blockchain integrity
print(f"Chain valid: {blockchain.is_valid_chain()}")  # True
```

## 📋 Implementation Status

### ✅ Phase 1: Core Blockchain (COMPLETE)

**Implemented:**
- `Block` class with hash validation and proof of work
- `Transaction` class with basic validation
- `Blockchain` class managing chain state
- `ProofOfWork` mining algorithm
- Balance calculation
- Chain validation
- Comprehensive test suite (100% core logic coverage)

**Key Features:**
- Adjustable mining difficulty
- Transaction mempool (pending transactions)
- Immutable chain with cryptographic linking
- Genesis block creation
- Full serialization/deserialization support

### 🚧 Phase 2: Wallet & Signing (Planned)

**Will Include:**
- ECDSA key pair generation
- Transaction signing and verification
- Wallet management
- Base58Check address encoding
- Signature validation in blockchain

### 🚧 Phase 3: Node & API (Planned)

**Will Include:**
- REST API endpoints
- Transaction submission
- Mining via HTTP
- Chain queries
- Multiple node support

### 🚧 Phase 4: Documentation & Examples (Planned)

**Will Include:**
- Architecture documentation
- Cryptography explanations
- Consensus mechanism details
- Runnable examples
- Educational guides

## 🧩 Project Structure

```
TinyCoin/
├─ tinycoin/
│   ├─ blockchain/
│   │   ├─ block.py           # Block class with PoW
│   │   ├─ transaction.py     # Transaction implementation
│   │   ├─ chain.py           # Blockchain management
│   │   └─ pow.py             # Proof of Work algorithm
│   ├─ wallet/                # (Phase 2)
│   ├─ network/               # (Phase 3)
│   └─ api/                   # (Phase 3)
├─ tests/
│   ├─ test_transaction.py
│   ├─ test_block.py
│   └─ test_blockchain.py
├─ examples/                  # (Phase 4)
├─ docs/                      # (Phase 4)
└─ requirements.txt
```

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=tinycoin --cov-report=html

# Run specific test file
pytest tests/test_blockchain.py -v
```

## 🔑 Key Concepts Explained

### What is a Block?

A block is a container for transactions that:
- Groups multiple transactions together
- Links to the previous block via cryptographic hash
- Includes proof of work (mining)
- Creates an immutable record

Changing any old block breaks all subsequent blocks, making the blockchain tamper-evident.

### What is Mining?

Mining is the process of:
1. Collecting pending transactions
2. Creating a new block
3. Finding a special number (nonce) that makes the block's hash start with zeros
4. Adding the block to the chain

**Why mine?**
- Prevents spam (requires computational work)
- Secures the network (rewriting history requires massive computing power)
- Distributes new coins (mining reward)

### What is Proof of Work?

Proof of Work requires finding a hash that meets a difficulty requirement:
- Difficulty 1: Hash starts with one `0`
- Difficulty 4: Hash starts with four `0`s
- Difficulty 6: Hash starts with six `0`s (much harder!)

Each additional zero makes mining ~16x harder, but verification is instant.

### How are Balances Calculated?

TinyCoin uses a simple transaction model:
1. Start with balance = 0
2. For each block in the chain:
   - Add received amounts
   - Subtract sent amounts
3. Result is current balance

**Note**: This is educational simplicity. Bitcoin uses UTXOs (unspent transaction outputs) for better efficiency.

### What Prevents Cheating?

**Double-spending**: Can't send more than you have
- Before accepting transaction, blockchain checks sender's balance
- Transaction rejected if insufficient funds

**Tampering**: Can't change old transactions
- Each block's hash depends on its contents
- Changing anything changes the hash
- Next block's `previous_hash` won't match
- Chain becomes invalid

**Fake blocks**: Can't create blocks without mining
- Each block must have valid proof of work
- Finding valid hash requires computational work
- Network only accepts blocks with correct difficulty

## 📚 How to Learn from This Code

### 1. Read the Code Comments

Every class and important function has educational comments explaining:
- **What** it does
- **Why** it exists
- **How** it relates to real cryptocurrencies

### 2. Run the Tests

Tests demonstrate correct behavior and edge cases:
```bash
pytest tests/ -v
```

### 3. Experiment

Try breaking things to understand how they work:

```python
# What happens if you tamper with a transaction?
blockchain.chain[1].transactions[0].amount = 9999
print(blockchain.is_valid_chain())  # False!

# What if you change difficulty?
blockchain.difficulty = 6  # Much harder!
blockchain.mine_pending_transactions("Miner")  # Takes longer

# What if you try double-spending?
# (Already prevented by balance checking)
```

### 4. Modify the Code

Educational challenges:
- Add transaction fees (reduce sender's amount, increase miner's reward)
- Implement difficulty adjustment (maintain target block time)
- Add transaction IDs/tracking
- Optimize balance calculation (cache instead of recalculating)

## 🛠️ Technical Details

### Dependencies

- **Python 3.11+**: Modern Python features and type hints
- **ecdsa**: ECDSA signing (Phase 2)
- **flask**: REST API (Phase 3)
- **pytest**: Testing framework

### Cryptography

- **Hashing**: SHA256 via `hashlib`
  - Deterministic: same input → same output
  - One-way: can't reverse hash to get original
  - Collision-resistant: virtually impossible to find two inputs with same hash

- **Signing** (Phase 2): ECDSA via `ecdsa` library
  - Private key signs transactions
  - Public key verifies signatures
  - Impossible to forge without private key

### Difficulty

Mining difficulty determines security vs speed tradeoff:

| Difficulty | Average Attempts | Estimated Time (1000 H/s) |
|------------|------------------|---------------------------|
| 1          | ~16              | Instant                   |
| 2          | ~256             | <1 second                 |
| 3          | ~4,096           | ~4 seconds                |
| 4          | ~65,536          | ~65 seconds               |
| 5          | ~1,048,576       | ~17 minutes               |
| 6          | ~16,777,216      | ~4.6 hours                |

**Bitcoin's difficulty**: ~20 leading zeros (incredibly hard!)

## 🤝 Contributing

This is an educational project. Contributions welcome:

- **Documentation improvements**: Clarify concepts
- **More tests**: Edge cases, integration tests
- **Examples**: Demonstrate specific concepts
- **Phase 2/3/4 implementation**: Help build features

Please maintain the educational focus—clarity over performance!

## 📖 Additional Resources

- [Bitcoin Whitepaper](https://bitcoin.org/bitcoin.pdf) - Original blockchain concept
- [Mastering Bitcoin](https://github.com/bitcoinbook/bitcoinbook) - Comprehensive guide
- [Ethereum Yellowpaper](https://ethereum.github.io/yellowpaper/paper.pdf) - Advanced concepts

## 📜 License

MIT License - See LICENSE file for details.

## 👨‍💻 Author

Built as an educational resource to help developers understand blockchain technology.

---

**Remember**: This is a teaching tool, not a production cryptocurrency. Use it to learn, experiment, and understand how blockchains work!
