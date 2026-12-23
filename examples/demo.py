"""End-to-end demo for AgentLedger.

Demonstrates:
1) Valid AI-agent payments accepted under spending policy
2) Policy rejections (per-tx limit, budget, allowlist)
3) Tamper detection after a block is mined
"""

from __future__ import annotations

import os
import sys

# Allow running directly from the repo without installation.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from agentledger import AgentPolicy, Blockchain, PolicyEngine, PolicyViolation, Transaction


def print_header(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def show_chain(bc: Blockchain) -> None:
    for block in bc.chain:
        print(f"Block {block.index} | hash={block.hash[:16]}... | prev={block.previous_hash[:16]}... | txs={len(block.transactions)}")
        for tx in block.transactions:
            print(f"  - {tx['agent_id']} -> {tx['payee']} amount={tx['amount']} tx={tx['tx_id'][:8]}...")


def main() -> None:
    print_header("AgentLedger Demo: Bank for AI Agents (Blockchain from Scratch)")

    # 1) Setup policy engine (spending controls)
    engine = PolicyEngine()
    engine.register_policy(
        AgentPolicy(
            agent_id="agent-alice",
            max_per_tx=100,
            max_total=250,
            allowed_payees={"merchant-coffee", "merchant-books"},
        )
    )

    bc = Blockchain(policy_engine=engine)

    # 2) Accept valid transactions
    print_header("1) Accept valid transactions")
    tx1 = Transaction(agent_id="agent-alice", payee="merchant-coffee", amount="30", metadata={"purpose": "office coffee"})
    tx2 = Transaction(agent_id="agent-alice", payee="merchant-books", amount="70", metadata={"purpose": "research book"})
    bc.add_transaction(tx1)
    bc.add_transaction(tx2)
    mined = bc.mine_pending()
    print(f"Mined block: {mined.index if mined else 'none'}")
    show_chain(bc)
    print("Chain valid:", bc.is_valid_chain())

    # 3) Policy rejections
    print_header("2) Policy rejections (spending controls)")
    # Add one more accepted tx so cumulative spend = 30 + 70 + 90 = 190,
    # leaving only 60 of the 250 total budget (so a 90 tx exceeds budget).
    bc.add_transaction(
        Transaction(agent_id="agent-alice", payee="merchant-coffee", amount="90", metadata={"purpose": "lunch"})
    )
    bc.mine_pending()

    test_cases = [
        Transaction(agent_id="agent-alice", payee="merchant-coffee", amount="150", metadata={"purpose": "too large"}),
        Transaction(agent_id="agent-alice", payee="merchant-unknown", amount="10", metadata={"purpose": "bad payee"}),
        Transaction(agent_id="agent-alice", payee="merchant-books", amount="90", metadata={"purpose": "exceeds budget"}),
    ]
    for tx in test_cases:
        try:
            bc.add_transaction(tx)
            print(f"ACCEPTED (unexpected): {tx.metadata['purpose']}")
        except PolicyViolation as exc:
            print(f"REJECTED: {tx.metadata['purpose']} -> {exc}")

    # 4) Tamper detection
    print_header("3) Tamper detection")
    print("Before tamper, chain valid:", bc.is_valid_chain())
    # Simulate an attacker changing a recorded amount after mining
    bc.chain[1].transactions[0]["amount"] = "9999"
    print("Tampered block 1, tx 0 amount to 9999")
    print("After tamper, chain valid:", bc.is_valid_chain())
    print("\nNote: The hash mismatch proves the recorded payment data was altered.")


if __name__ == "__main__":
    main()
