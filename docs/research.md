# Phase 1 — Research Findings

## Scope and method
This is a literature-informed engineering review (not a full systematic review). Only sources that were directly retrievable/verifiable via web search are included. **No papers or citations were invented.** Claims that go beyond a source are labeled as inferences.

## Verified sources

| Source | Type | Why it matters | Link |
|---|---|---|---|
| S. Nakamoto, “Bitcoin: A Peer-to-Peer Electronic Cash System” (2008) | Foundational whitepaper | Hash-linked chain + decentralized ordering/verification concept for tamper-resistant transaction history. | https://bitcoin.org/bitcoin.pdf |
| S. Haber & W. S. Stornetta, “How to Time-Stamp a Digital Document” (1991), *Journal of Cryptology* | Peer-reviewed paper | Hash-linked timestamping makes document histories tamper-evident; direct blockchain precursor. | https://doi.org/10.1007/BF00196791 |
| D. Bayer, S. Haber, W. S. Stornetta, “Improving the Efficiency and Reliability of Digital Time-Stamping” (1992/1993) | Academic paper | Uses Merkle trees to batch records efficiently. | Cited in Bitcoin ref [4]: https://bitcoin.org/bitcoin.pdf |
| R. C. Merkle, “A Digital Signature Based on a Conventional Encryption Function” (CRYPTO ’87) | Peer-reviewed paper | Merkle tree hashing for efficient integrity/authentication of many records. | https://doi.org/10.1007/3-540-48184-2_32 |
| D. Yaga et al., “Blockchain Technology Overview” (NISTIR 8202, 2018) | NIST report | Clear blockchain mechanics, taxonomy, limitations, misconceptions. | https://nvlpubs.nist.gov/nistpubs/ir/2018/NIST.IR.8202.pdf |
| X. Li et al., “A survey on the security of blockchain systems” (2020), *Future Generation Computer Systems* | Peer-reviewed survey | Blockchain security risks/attacks/defenses across layers. | https://doi.org/10.1016/j.future.2017.08.020 |
| “Secure Autonomous Agent Payments: Verifying Authenticity and Intent in a Trustless Environment” (2025) | arXiv preprint | Agent-payment intent/authenticity, policy controls, auditability (treated as preprint). | https://arxiv.org/abs/2511.15712 |

## Key findings

### 1) Tamper-evident history via hash linking
- **Haber & Stornetta (1991)** proposed linking records with cryptographic hashes so backdating/tampering becomes detectable.
- **Nakamoto (2008)** used a hash-linked block chain for transaction ordering/history and combined it with proof-of-work for decentralized double-spend resistance.
- **NISTIR 8202** explains the practical mechanism: each block includes the previous block hash; changing data changes hashes and breaks validation.

**Project implication:** A from-scratch Python blockchain can credibly demonstrate integrity and tamper detection with SHA-256, previous-hash linking, and chain validation.

### 2) Efficient integrity verification (Merkle trees)
- **Merkle (1987)** introduced hash trees for efficient authentication of many records.
- **Bayer/Haber/Stornetta (1992/1993)** applied tree structures to timestamping efficiency.

**Project implication:** Our minimal prototype hashes full block content; Merkle trees are a documented extension for scaling transaction verification.

### 3) Blockchain security is broader than a hash chain
- **Li et al. (2020)** show real attacks/vulnerabilities across layers (consensus, network, data, smart contracts).
- **NISTIR 8202** warns against overclaiming: blockchains have limits (scalability, privacy, governance, suitability).

**Project implication:** We only claim data-structure-level integrity/tamper evidence, not full system security.

### 4) AI-agent payments need identity, intent, and policy controls
- **arXiv 2511.15712 (preprint)** frames agent payments as requiring authenticity/intent verification and policy enforcement (e.g., limits/allowlists), with auditable records.

**Project implication:** We pair the tamper-evident ledger with a simple policy engine (spending controls) to model a “Bank for AI Agents” control layer.

## Limitations / gaps
- Tamper-evident logs do not equal authorization or fraud prevention.
- Agent identity/intent verification needs stronger cryptographic identity and policy infrastructure than this prototype.
- Real deployments need privacy, key management, governance, and monitoring (NISTIR 8202; Li et al.).

## How this maps to AgentLedger

| Need | Blockchain/control concept | AgentLedger implementation |
|---|---|---|
| Transaction audit trail | Hash-linked append-only ledger | `Blockchain` + `Block.previous_hash` |
| Transaction integrity | SHA-256 over canonical data | `compute_hash()`, `tx_hash` |
| Tamper detection | Recompute hashes / verify links | `is_valid_chain()` |
| Spending controls | Policy validation before acceptance | `PolicyEngine.validate()` + `max_per_tx`/`max_total`/allowlist |
