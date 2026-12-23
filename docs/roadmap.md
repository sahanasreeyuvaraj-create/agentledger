# Development Roadmap (Milestone Plan)

This roadmap is an honest 3-month (Week 1–12) milestone plan for building and documenting the project. It can be used as a presentation plan; it should **not** be represented as backdated git history unless the work was actually done on those dates.

## Month 1 — Research & Core Blockchain (Weeks 1–4)

### Week 1 — Problem framing & literature review
- Define "Bank for AI Agents" scope (payment verification, integrity, spending controls)
- Collect and verify primary/credible sources (Nakamoto, Haber & Stornetta, Merkle, NISTIR 8202, Li et al.)
- Write research notes and limitations

### Week 2 — Architecture & data model design
- Define block/transaction/policy data models
- Choose hashing/serialization approach (SHA-256 + canonical JSON)
- Define validation rules and threat/tamper model

### Week 3 — Block + hashing implementation
- Implement `Block` class and deterministic hash computation
- Add genesis block support
- Unit tests for hash determinism and tamper sensitivity

### Week 4 — Chain linking + validation
- Implement `Blockchain` with previous-hash linking
- Implement `is_valid_chain()` with clear failure reasons
- Tests for valid chain and broken link detection

## Month 2 — Transactions, Policies, and Tests (Weeks 5–8)

### Week 5 — Transaction model
- Implement `Transaction` model for agent payments
- Add transaction hash/integrity checks
- Use `Decimal` for amount safety

### Week 6 — Ledger transaction flow
- Add pending transaction pool and block mining from pending txs
- Validate transaction hashes during chain validation
- Tests for tx tampering inside mined blocks

### Week 7 — Spending controls (Bank layer)
- Implement `PolicyEngine` (per-tx limit, total budget, payee allowlist)
- Enforce policy before tx acceptance
- Tests for policy accept/reject cases

### Week 8 — Hardening & negative testing
- Add malformed/tampered block scenarios
- Improve validation messages
- Run full test suite and fix issues

## Month 3 — Documentation, Demo, and GitHub Packaging (Weeks 9–12)

### Week 9 — Demo and usability
- Build CLI/demo script showing allowed payments, rejected payments, and tamper detection
- Add sample output in README

### Week 10 — Documentation
- Write README (setup, run, architecture, limitations, references)
- Write research and architecture docs
- Add defense notes (what is proven vs not proven)

### Week 11 — Repo packaging
- Clean folder structure, `.gitignore`, `requirements.txt`, `pyproject.toml`
- Ensure reproducible test/demo commands
- Optional: add license

### Week 12 — Final review & presentation prep
- Final test pass
- Prepare technical discussion talking points
- Publish to GitHub with clear README and references
