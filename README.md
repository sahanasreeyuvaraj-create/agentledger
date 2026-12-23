# AgentLedger

**AgentLedger** is a research-backed, blockchain-from-scratch prototype in Python for **secure AI-agent payment verification, transaction integrity, and spending controls**.

It was built as one focused project for the hackathon theme *“Bank for AI Agents”*: instead of building a full crypto network, it demonstrates the **ledger integrity core** that can support auditable agent payments, plus a simple **policy engine** that enforces spending rules before transactions are recorded.

> **Scope note (defensible):** This project demonstrates tamper-evident ledger integrity and basic spending controls in a local/single-node prototype. It does **not** claim to provide a production payment network, distributed consensus, real identity/KYC, or full protection against compromised endpoints/keys.

---

## Why this project

AI agents can initiate payments autonomously, which creates risks:
- unauthorized or over-budget spending,
- tampered transaction records,
- weak auditability of what an agent was allowed to do.

Blockchain fundamentals help with the **integrity and audit trail** side: hash-linked blocks make transaction history tamper-evident. A separate policy layer is needed for **spending controls**.

## Research basis (verified sources)

This project is informed by the following sources (no fabricated citations):

1. **S. Nakamoto (2008)** — *Bitcoin: A Peer-to-Peer Electronic Cash System*.  
   https://bitcoin.org/bitcoin.pdf  
   Contribution: hash-linked chain of blocks + decentralized verification concept for tamper-resistant transaction history.

2. **S. Haber & W. S. Stornetta (1991)** — *How to Time-Stamp a Digital Document*, *Journal of Cryptology*.  
   https://doi.org/10.1007/BF00196791  
   Contribution: hash-linked timestamping to make document histories tamper-evident (a core blockchain precursor).

3. **D. Bayer, S. Haber, W. S. Stornetta (1993)** — *Improving the Efficiency and Reliability of Digital Time-Stamping*.  
   (Cited in Bitcoin whitepaper ref. [4]: https://bitcoin.org/bitcoin.pdf)  
   Contribution: Merkle-tree batching for efficient integrity verification.

4. **R. C. Merkle (1987/1988)** — *A Digital Signature Based on a Conventional Encryption Function* (CRYPTO ’87).  
   https://doi.org/10.1007/3-540-48184-2_32  
   Contribution: Merkle trees for efficient authentication of large data sets.

5. **D. Yaga, P. Mell, N. Roby, K. Scarfone (2018)** — *Blockchain Technology Overview* (NISTIR 8202), NIST.  
   https://csrc.nist.gov/publications/detail/nistir/8202/final (PDF: https://nvlpubs.nist.gov/nistpubs/ir/2018/NIST.IR.8202.pdf)  
   Contribution: practical blockchain taxonomy/mechanics, limitations, and misconceptions.

6. **X. Li, P. Jiang, T. Chen, X. Luo, Q. Wen (2020)** — *A survey on the security of blockchain systems*, *Future Generation Computer Systems*.  
   https://doi.org/10.1016/j.future.2017.08.020 (arXiv: https://arxiv.org/abs/1802.06993v3)  
   Contribution: shows blockchain security is multi-layered; hash chains alone do not solve all threats.

7. **Preprint (2025)** — *Secure Autonomous Agent Payments: Verifying Authenticity and Intent in a Trustless Environment*. arXiv:2511.15712.  
   https://arxiv.org/abs/2511.15712  
   Contribution (context): motivates agent-payment needs like intent verification, policy controls, and auditability. Treated as a preprint (not peer-reviewed journal evidence).

See [`docs/research.md`](docs/research.md) for the detailed Phase 1 research summary.

---

## What it implements

### Blockchain core (from scratch)
- **Block structure**: `index`, `timestamp`, `transactions`, `previous_hash`, `nonce`, `hash`
- **SHA-256 hashing** of canonical JSON block content
- **Linking** via `previous_hash`
- **Genesis block** creation
- **Chain validation** (hash integrity + link integrity + transaction hash integrity)
- **Tamper detection** (modified transaction/hash/link is detected)

### AI-agent payment layer
- **Transaction model**: `tx_id`, `agent_id`, `payee`, `amount` (Decimal), `timestamp`, `metadata`, `tx_hash`
- **Policy engine (spending controls)**:
  - per-transaction max (`max_per_tx`)
  - total budget cap (`max_total`)
  - optional payee allowlist
  - active/inactive agent flag
- Policy is enforced **before** a transaction is accepted into pending pool.

---

## Architecture

```text
Agent/Client -> PolicyEngine (spending rules) -> Pending Tx Pool -> Block -> Blockchain
                     |                                              |
                     +----------- rejects invalid spend -------------+
                                                                    v
                                                          is_valid_chain() / tamper checks
```

More details: [`docs/architecture.md`](docs/architecture.md).

## Project structure

```text
.
├── src/agentledger/
│   ├── __init__.py
│   ├── block.py          # Block model + canonical SHA-256 hashing
│   ├── transaction.py     # AI-agent payment transaction model
│   ├── blockchain.py      # Genesis, linking, validation, pending txs
│   └── policy.py          # Spending controls / policy engine
├── tests/
│   ├── test_block.py
│   ├── test_blockchain.py
│   └── test_policy.py
├── examples/
│   └── demo.py
├── docs/
│   ├── research.md
│   ├── architecture.md
│   └── roadmap.md
├── README.md
├── requirements.txt
├── pyproject.toml
└── .gitignore
```

---

## Setup

### Option A: Python (if installed)
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Option B: uv (works without a global Python setup)
```bash
uv run --python 3.12 --with pytest python -m pytest -q
```

## Run tests

```bash
# Python
set PYTHONPATH=src && pytest -q    # Windows cmd
$env:PYTHONPATH='src'; pytest -q   # PowerShell

# or uv
$env:PYTHONPATH='src'; uv run --python 3.12 --with pytest python -m pytest -q
```

## Run demo

```bash
# Python
$env:PYTHONPATH='src'; python examples/demo.py

# or uv
$env:PYTHONPATH='src'; uv run --python 3.12 python examples/demo.py
```

The demo shows:
1. valid agent payments being accepted and recorded,
2. policy rejections (over per-tx limit / over budget / disallowed payee),
3. tamper detection when a stored transaction amount is modified after mining.

---

## Example (conceptual)

```python
from agentledger import Blockchain, PolicyEngine, AgentPolicy, Transaction

engine = PolicyEngine()
engine.register_policy(AgentPolicy(agent_id="agent-1", max_per_tx=100, max_total=250,
                                   allowed_payees={"merchant-A"}))

bc = Blockchain(policy_engine=engine)
bc.add_transaction(Transaction(agent_id="agent-1", payee="merchant-A", amount="40"))
bc.mine_pending()

print(bc.is_valid_chain())  # (True, 'Chain is valid')

# Tamper (simulated attack)
bc.chain[1].transactions[0]["amount"] = "9999"
print(bc.is_valid_chain())  # (False, 'Block 1 ... hash mismatch')
```

## Limitations (important for defense)

- **Not distributed:** single-node local ledger; no P2P network or consensus.
- **No real cryptographic identity:** no public/private key signatures or KYC; `agent_id` is a model field.
- **Policy is application-layer:** enforced by the local validator, not by decentralized consensus.
- **No smart contracts / production hardening:** prototype for learning and demonstration.
- **Blockchain is not a silver bullet:** NISTIR 8202 and Li et al. highlight limits (scalability, privacy, governance, broader attack surface).

## What this proves

- SHA-256 + canonical serialization makes block contents integrity-verifiable.
- Hash linking makes ledger history tamper-evident.
- A policy layer can enforce basic AI-agent spending controls before ledger acceptance.
- Tampering with recorded payment data is detectable by validation.

## License

Add a license of your choice before publishing (MIT is a common choice for hackathon projects).
