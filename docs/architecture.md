# Architecture

## Goal
Provide a small, defensible prototype that demonstrates how blockchain fundamentals support **AI-agent payment verification**:
- tamper-evident transaction history (blockchain ledger)
- basic spending controls (policy engine)

## Components

### 1. `block.py` — Block + hashing
**Responsibility:** define block structure and deterministic hashing.

- Block fields: `index`, `timestamp`, `transactions`, `previous_hash`, `nonce`, `hash`
- `content_dict()` excludes `hash` to avoid circular hashing
- `compute_hash()`:
  1. builds canonical content dict
  2. serializes with `json.dumps(..., sort_keys=True, separators=(',',':'))`
  3. hashes UTF-8 bytes with SHA-256

**Why canonical JSON:** guarantees the same block content produces the same hash regardless of dict key order.

### 2. `transaction.py` — Transaction model
**Responsibility:** represent an AI-agent payment request.

- Fields: `tx_id`, `agent_id`, `payee`, `amount`, `timestamp`, `metadata`, `tx_hash`
- `amount` normalized/validated as `Decimal` (> 0)
- `tx_hash` commits to canonical transaction content
- `is_hash_valid()` recomputes and compares hash

**Why Decimal:** avoids floating-point rounding errors for money values.

### 3. `policy.py` — Spending controls (Bank layer)
**Responsibility:** enforce agent spending rules before transaction acceptance.

- `AgentPolicy`: `agent_id`, `max_per_tx`, `max_total`, `allowed_payees`, `active`
- `PolicyEngine.validate(tx, history)` checks:
  - policy exists and agent is active
  - per-transaction limit
  - payee allowlist (optional)
  - cumulative budget (historical spent + new amount)

**Why separate from blockchain:** integrity (ledger) and authorization (policy) are different concerns.

### 4. `blockchain.py` — Ledger and validation
**Responsibility:** maintain chain, accept transactions, validate integrity.

- Creates genesis block (`index=0`, `previous_hash="0"`)
- `add_transaction()`:
  - verifies tx hash
  - runs policy check (if engine configured)
  - appends to pending pool
- `add_block()` / `mine_pending()`:
  - packages pending txs into a block
  - links to `last_block.hash`
  - computes/stores block hash
- `is_valid_chain()` checks:
  - genesis validity
  - sequential indices
  - recomputed block hash == stored hash
  - previous_hash link integrity
  - transaction hash integrity (for tx dicts containing `tx_hash`)

## Data flow

```text
1. Agent creates Transaction(agent_id, payee, amount, ...)
2. PolicyEngine validates against rules + history
3. If allowed -> transaction enters pending_transactions
4. mine_pending() creates Block(transactions, previous_hash=last_block.hash)
5. Block hash = SHA-256(canonical block content)
6. Block appended to chain
7. is_valid_chain() can detect any later tampering
```

## Tamper detection model

| Tamper attempt | Why detected |
|---|---|
| Change tx amount/payee/agent in mined block | tx hash no longer matches; block hash no longer matches |
| Change block.previous_hash | block content changed -> stored block hash mismatch |
| Replace block hash only | recomputed hash from content will differ |
| Break chain link | previous_hash != previous block's actual hash |

## Security boundary (for defense)
This prototype guarantees **tamper evidence** for recorded data. It does not guarantee:
- who controls the agent key (no real signatures/PKI)
- distributed agreement across nodes (no consensus network)
- protection from malicious operators with full local control before mining (policy engine is trusted local component)

This is aligned with NISTIR 8202 and blockchain security surveys: real security depends on system layers beyond the data structure.