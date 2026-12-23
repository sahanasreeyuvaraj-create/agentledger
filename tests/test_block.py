from agentledger.block import Block


def test_compute_hash_is_deterministic():
    txs = [{"tx_id": "t1", "agent_id": "agent-A", "payee": "merchant-X", "amount": "10"}]
    b1 = Block.create(index=1, timestamp="2026-01-01T00:00:00Z", transactions=txs, previous_hash="abc")
    b2 = Block.create(index=1, timestamp="2026-01-01T00:00:00Z", transactions=txs, previous_hash="abc")
    assert b1.hash == b2.hash
    assert len(b1.hash) == 64  # SHA-256 hex digest


def test_hash_changes_when_transaction_changes():
    txs = [{"tx_id": "t1", "agent_id": "agent-A", "payee": "merchant-X", "amount": "10"}]
    block = Block.create(index=1, timestamp="2026-01-01T00:00:00Z", transactions=txs, previous_hash="abc")

    tampered_txs = [{"tx_id": "t1", "agent_id": "agent-A", "payee": "merchant-X", "amount": "999"}]
    tampered = Block.create(index=1, timestamp="2026-01-01T00:00:00Z", transactions=tampered_txs, previous_hash="abc")

    assert block.hash != tampered.hash


def test_recompute_hash_detects_tampering():
    block = Block.create(index=1, timestamp="2026-01-01T00:00:00Z", transactions=[{"amount": "5"}], previous_hash="abc")
    original_hash = block.hash

    # Tamper after creation (simulate attacker modifying stored data)
    block.transactions[0]["amount"] = "500"

    assert block.hash == original_hash  # stored hash is stale now
    assert block.recompute_hash() != block.hash  # recomputed hash exposes tampering
