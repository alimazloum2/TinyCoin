# TinyCoin 🪙

**Learn How Cryptocurrency Really Works - Through Code**

TinyCoin is a fully functional, educational blockchain implementation in Python that teaches you cryptocurrency fundamentals by building a real working system. Not theory—actual code you can run, modify, and experiment with.

**🎓 Perfect for:** Students, developers, and anyone curious about how Bitcoin, Ethereum, and other cryptocurrencies actually work under the hood.

**⚠️ Educational Use Only:** This is a learning tool, not a production cryptocurrency. Never use with real money!

---

## 🌟 What You'll Learn

By exploring TinyCoin, you'll understand:

- ✅ **How blockchains actually work** (not just theory)
- ✅ **Proof of Work mining** (why it's hard to mine, easy to verify)
- ✅ **Cryptographic signatures** (ECDSA, same as Bitcoin)
- ✅ **Digital wallets** (private keys, public keys, addresses)
- ✅ **Transaction validation** (preventing double-spending)
- ✅ **Consensus mechanisms** (longest chain rule)
- ✅ **Why blockchains are immutable** (tampering detection)

**You'll learn 80% of how Bitcoin works!** 🚀

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/alimazloum2/TinyCoin.git
cd TinyCoin

# 2. (Optional but recommended) Create virtual environment
python -m venv venv

# Windows
.\venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the example!
python examples/wallet_example.py
```

---

## 💡 Simple Example - Your First Blockchain

```python
from tinycoin.blockchain.chain import Blockchain
from tinycoin.wallet.wallet import Wallet

# Create a blockchain
blockchain = Blockchain(difficulty=2, mining_reward=50.0)

# Create wallets with cryptographic keypairs
alice = Wallet.create(label="Alice")
bob = Wallet.create(label="Bob")

# Alice mines a block and gets rewarded
blockchain.mine_pending_transactions(alice.get_address())
print(f"Alice's balance: {alice.get_balance(blockchain)} TC")  # 50.0 TC

# Alice sends coins to Bob (transaction is cryptographically signed!)
tx = alice.create_transaction(bob.get_address(), 25.0)
blockchain.add_transaction(tx)

# Someone mines the block
blockchain.mine_pending_transactions("Miner")

# Check balances
print(f"Alice: {alice.get_balance(blockchain)} TC")  # 25.0 TC
print(f"Bob: {bob.get_balance(blockchain)} TC")      # 25.0 TC

# Verify everything is secure
print(f"Blockchain valid: {blockchain.is_valid_chain()}")  # True!
```

**That's it!** You just:
1. Created a blockchain ⛓️
2. Generated cryptographic wallets 🔐
3. Mined blocks ⛏️
4. Made secure transactions ✅
5. Validated the entire chain 🔍

---

## 📋 What's Implemented

### ✅ Phase 1: Core Blockchain (COMPLETE)

**The Foundation - How Blockchains Work**

- **Blocks**: Container for transactions, linked with cryptographic hashes
- **Transactions**: Transfer of value with validation
- **Proof of Work**: Mining algorithm (find hash with N leading zeros)
- **Blockchain**: Chain validation, balance tracking, immutability
- **Mempool**: Pending transactions waiting to be mined

**Files:**
- `tinycoin/blockchain/block.py` - Block structure and mining
- `tinycoin/blockchain/transaction.py` - Transaction logic
- `tinycoin/blockchain/chain.py` - Blockchain management
- `tinycoin/blockchain/pow.py` - Proof of Work algorithm

**What you learn:**
- Why changing old transactions breaks the chain
- How Proof of Work prevents spam
- Why mining gets harder over time
- How blocks link together immutably

---

### ✅ Phase 2: Wallets & Cryptographic Signing (COMPLETE)

**Real Security - How Bitcoin Protects Your Money**

- **ECDSA Keypairs**: Same cryptography Bitcoin uses (SECP256k1 curve)
- **Digital Wallets**: Manage private/public keys securely
- **Transaction Signing**: Prove you authorized a payment
- **Signature Verification**: Prevent forgery and tampering
- **Address Generation**: Bitcoin-style addresses from public keys

**Files:**
- `tinycoin/wallet/keypair.py` - ECDSA key generation and signing
- `tinycoin/wallet/wallet.py` - High-level wallet management
- `tinycoin/wallet/utils.py` - Base58Check encoding, address validation

**What you learn:**
- How private keys prove ownership
- Why signatures can't be forged
- How tampering is detected
- How Bitcoin addresses are generated
- Why you must never share private keys

**Security Features:**
- ✅ Transactions require valid ECDSA signatures
- ✅ Blockchain rejects forged signatures
- ✅ Modifying signed transactions invalidates signature
- ✅ Same algorithms as real Bitcoin!

---

### 🔜 Phase 3: REST API (Planned)

**Web Interface - Interact Over HTTP**

Will include:
- REST API endpoints for blockchain interaction
- Transaction submission via HTTP POST
- Balance queries via HTTP GET
- Mining through API calls
- Multi-node support

---

### 🔜 Phase 4: Advanced Features (Planned)

**Production-Grade Features**

Will include:
- Persistent storage (save blockchain to disk)
- P2P networking (connect multiple nodes)
- Transaction fees
- Supply cap (21 million limit like Bitcoin)
- Difficulty adjustment
- HD wallets (hierarchical deterministic)

---

## 🧩 Project Structure

```
TinyCoin/
├── tinycoin/                    # Core blockchain code
│   ├── blockchain/
│   │   ├── block.py            # Block with PoW mining
│   │   ├── transaction.py      # Signed transactions
│   │   ├── chain.py            # Blockchain management
│   │   └── pow.py              # Mining algorithm
│   │
│   ├── wallet/                 # Cryptographic wallets
│   │   ├── keypair.py          # ECDSA keys & signing
│   │   ├── wallet.py           # Wallet management
│   │   └── utils.py            # Bitcoin-style utilities
│   │
│   ├── network/                # (Phase 3 - P2P)
│   └── api/                    # (Phase 3 - REST API)
│
├── tests/                      # Comprehensive test suite
│   ├── test_block.py           # Block tests (18 tests)
│   ├── test_transaction.py     # Transaction tests (16 tests)
│   └── test_blockchain.py      # Blockchain tests (30 tests)
│
├── examples/                   # Educational examples
│   ├── basic_usage.py          # Phase 1 demo
│   └── wallet_example.py       # Phase 2 demo (wallets & signing)
│
├── requirements.txt            # Python dependencies
├── setup.py                    # Package installation
└── README.md                   # This file!
```

---

## 🧪 Running Tests

TinyCoin has **64 comprehensive tests** covering all functionality:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=tinycoin --cov-report=html

# Run specific test file
pytest tests/test_blockchain.py -v

# Expected output:
# ====== 64 passed in 0.55s ======
```

---

## 📚 Educational Examples

### Example 1: Basic Blockchain (Phase 1)

```bash
python examples/basic_usage.py
```

Demonstrates:
- Creating a blockchain
- Mining blocks with Proof of Work
- Adding transactions
- Balance calculation
- Tampering detection
- Chain validation

### Example 2: Cryptographic Wallets (Phase 2)

```bash
python examples/wallet_example.py
```

Demonstrates:
- Generating ECDSA keypairs
- Creating digital wallets
- Signing transactions
- Verifying signatures
- Preventing forgery
- Detecting tampering
- Wallet backup & restore

---

## 🔑 Key Concepts Explained

### What is a Blockchain?

A **blockchain** is a chain of blocks where each block:
1. Contains a list of transactions
2. Has a cryptographic hash of the previous block
3. Includes proof of work (mining)

**Why it's secure:**
- Changing any old block changes its hash
- This breaks the link to the next block
- Adversary must re-mine ALL subsequent blocks
- With sufficient difficulty, this is computationally infeasible

### What is Proof of Work?

**Proof of Work (PoW)** requires finding a hash that meets difficulty:

```
Difficulty 1: Hash starts with 0...     (~16 attempts)
Difficulty 2: Hash starts with 00...    (~256 attempts)
Difficulty 3: Hash starts with 000...   (~4,096 attempts)
Difficulty 4: Hash starts with 0000...  (~65,536 attempts)
```

**Why PoW?**
- **Hard to mine**: Requires computational work (prevents spam)
- **Easy to verify**: Anyone can check hash instantly
- **Secures network**: Rewriting history requires massive computing power

**Bitcoin's difficulty**: ~20 leading zeros = ~10²⁰ attempts!

### What are Digital Signatures?

**ECDSA signatures** prove you authorized a transaction:

1. **Private Key** (secret): Signs transactions
2. **Public Key** (shared): Verifies signatures
3. **Address** (shared): Hash of public key

**Why they're secure:**
- Creating signature requires private key
- Verifying signature only needs public key
- **Impossible to forge** signature without private key
- Modifying signed data invalidates signature

### How Do Wallets Work?

A **wallet** is a keypair manager:

```
Private Key (KEEP SECRET!)
    ↓
Public Key (safe to share)
    ↓
Address (hash of public key)
```

**In TinyCoin:**
```python
wallet = Wallet.create()
wallet.get_private_key()  # ⚠️ NEVER SHARE!
wallet.get_public_key()   # ✓ Safe to share
wallet.get_address()      # ✓ Others send here
```

### Double-Spending Prevention

**Problem:** Can Alice send same coins twice?

**Solution:**
1. Blockchain checks Alice's balance before accepting transaction
2. If insufficient funds → transaction rejected
3. Once in a block → coins are spent
4. Can't spend same coins again

### Tampering Detection

**Scenario:** Adversary tries to change old transaction

```
Block 5: [Alice → Bob: 10 TC]
         Hash: abc123...

Adversary changes to: [Alice → Bob: 1000 TC]

Block 5: [Alice → Bob: 1000 TC]
         Hash: xyz789... (DIFFERENT!)

Block 6: previous_hash = abc123... (MISMATCH!)

Chain becomes INVALID ✗
```

---

## 🆚 TinyCoin vs Real Bitcoin

| Feature | TinyCoin | Bitcoin |
|---------|----------|---------|
| **Language** | Python | C++ |
| **Blockchain** | ✅ Yes | ✅ Yes |
| **Proof of Work** | ✅ Yes (easy) | ✅ Yes (hard) |
| **Cryptography** | ✅ ECDSA | ✅ ECDSA |
| **Signatures** | ✅ Yes | ✅ Yes |
| **Mining Difficulty** | 2-4 (seconds) | ~20 (10 min) |
| **Storage** | In-memory | 500+ GB disk |
| **Network** | Single node | 15,000+ nodes |
| **Transactions/block** | Unlimited | ~2,000-3,000 |
| **Purpose** | Education | Production |

**TinyCoin teaches you 80% of Bitcoin!** The concepts are identical; Bitcoin just adds:
- Persistent storage (LevelDB database)
- P2P networking (15,000+ nodes worldwide)
- UTXO model (vs simple balance tracking)
- Much higher mining difficulty

---

## 💻 Technical Details

### Dependencies

```
ecdsa==0.18.0      # ECDSA signing (same curve as Bitcoin)
flask==3.0.0       # REST API (Phase 3)
pytest==7.4.0      # Testing framework
pytest-cov==4.1.0  # Code coverage
```

### Cryptography Used

**Hashing:** SHA256 (via Python `hashlib`)
- Deterministic: same input → same output
- One-way: can't reverse to find input
- Collision-resistant: virtually impossible to find duplicates

**Signing:** ECDSA with SECP256k1 curve (via `ecdsa` library)
- Same curve Bitcoin uses
- 256-bit private keys
- Signatures prove authorization
- Cannot forge without private key

### Mining Algorithm

```python
def mine_block(difficulty):
    nonce = 0
    while True:
        hash = calculate_hash(nonce)
        if hash.startswith('0' * difficulty):
            return nonce  # Found it!
        nonce += 1
```

**Expected attempts:**
- Difficulty N requires ~16^N attempts
- Difficulty 4 = ~65,536 attempts
- Difficulty 20 (Bitcoin) = ~10²⁰ attempts!

---

## 🎓 Learning Path

### Beginner (Start Here!)

1. **Read the code comments** - Every class has educational explanations
2. **Run the examples** - See it work in action
3. **Read this README** - Understand the concepts
4. **Run the tests** - See what's validated

```bash
python examples/basic_usage.py
python examples/wallet_example.py
pytest tests/ -v
```

### Intermediate

1. **Modify the code** - Change difficulty, add features
2. **Create your own transactions** - Build custom scenarios
3. **Break things** - Try tampering, forging signatures
4. **Add features** - Transaction fees, difficulty adjustment

### Advanced

1. **Add persistent storage** - Save blockchain to disk
2. **Implement UTXO model** - Like real Bitcoin
3. **Build REST API** - HTTP interface
4. **Add P2P networking** - Connect multiple nodes
5. **Study Bitcoin source** - Compare to real implementation

---

## 🔬 Experiment Ideas

Try these to deepen your understanding:

### 1. Test Security

```python
# Can you forge a signature?
wallet = Wallet.create()
tx = wallet.create_transaction("Bob", 10.0)

# Try to change amount
tx.amount = 1000.0
print(tx.verify_signature())  # False - tampering detected!
```

### 2. Mining Difficulty

```python
# How much harder is difficulty 5 vs 4?
bc = Blockchain(difficulty=5)
# Watch it take much longer!
```

### 3. Double-Spending

```python
# Can Alice spend same coins twice?
alice.create_transaction("Bob", 50.0)
alice.create_transaction("Charlie", 50.0)
# Second one rejected - insufficient balance!
```

### 4. Chain Validation

```python
# What if you tamper with old blocks?
blockchain.chain[1].transactions[0].amount = 9999
print(blockchain.is_valid_chain())  # False!
```

---

## 🤝 Contributing

This is an educational project. Contributions welcome!

**Good contributions:**
- 📖 Improve documentation/explanations
- ✅ Add more tests
- 💡 Create educational examples
- 🐛 Fix bugs
- 🎓 Add teaching comments

**Please maintain:**
- Educational focus (clarity > performance)
- Comprehensive documentation
- Type hints
- Test coverage

---

## 📖 Additional Resources

Want to learn more?

**Bitcoin:**
- [Bitcoin Whitepaper](https://bitcoin.org/bitcoin.pdf) - Satoshi's original paper
- [Mastering Bitcoin](https://github.com/bitcoinbook/bitcoinbook) - Free book
- [Bitcoin Developer Guide](https://bitcoin.org/en/developer-guide)

**Cryptography:**
- [Elliptic Curve Cryptography](https://en.wikipedia.org/wiki/Elliptic-curve_cryptography)
- [ECDSA Explained](https://blog.cloudflare.com/ecdsa-the-digital-signature-algorithm-of-a-better-internet/)

**Blockchain:**
- [How Bitcoin Works](https://www.youtube.com/watch?v=bBC-nXj3Ng4) - 3Blue1Brown video
- [Blockchain Demo](https://andersbrownworth.com/blockchain/) - Interactive visualization

---

## ❓ FAQ

**Q: Is this a real cryptocurrency?**
A: No! It's educational. Don't use it for real money.

**Q: Can I mine real coins with this?**
A: No. TinyCoin only exists on your computer.

**Q: Does it connect to the real Bitcoin network?**
A: No. It's completely separate and isolated.

**Q: Is the cryptography secure?**
A: Yes! We use the same ECDSA algorithm as Bitcoin. But don't trust educational code for real money.

**Q: Where is data stored?**
A: In memory (RAM) by default. You can manually save to JSON files.

**Q: How is this different from Bitcoin?**
A: Same concepts, simpler implementation. Bitcoin adds: persistent storage, P2P network, UTXO model, higher difficulty.

**Q: Can I actually use this?**
A: For learning: YES! For production: NO!

---

## 📜 License

MIT License - See [LICENSE](LICENSE) file for details.

Free to use for educational purposes!

---

## 👨‍💻 Author

Built as an educational resource to help developers understand blockchain technology through hands-on coding.

**Questions? Issues? Suggestions?**
Open an issue on [GitHub](https://github.com/alimazloum2/TinyCoin/issues)

---

## 🎯 What You've Accomplished

By completing TinyCoin Phases 1 & 2, you now understand:

✅ How blockchains link blocks together
✅ Why proof of work prevents spam
✅ How mining secures the network
✅ Why blockchains are immutable
✅ How ECDSA signatures work
✅ Why private keys must stay secret
✅ How Bitcoin prevents forgery
✅ How wallets generate addresses
✅ Why double-spending is impossible
✅ How consensus is reached

**You now know how Bitcoin works! 🎉**

---

**Remember:** TinyCoin is a teaching tool. Use it to learn, experiment, and understand how cryptocurrencies work. Never use educational code in production or with real money!

**Happy Learning! 🚀**
