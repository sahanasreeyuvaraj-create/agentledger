from agentledger.blockchain import Blockchain
from agentledger.transaction import Transaction


def test_genesis_block_created():
    bc = Blockchain()
    assert len(bc.chain) == 1
    genesis = bc.chain[0]
    assert genesis.index == 0
    assert genesis.previous_hash == "0"
    assert genesis.hash == genesis.recompute_hash()


def test_add_block_links_previous_hash():
    bc = Blockchain()
    b1 = bc.add_block([{"tx_id": "1", "agent_id": "A", "payee": "M", "amount": "10"}])
    b2 = bc.add_block([{"tx_id": "2", "agent_id": "A", "payee": "M", "amount": "5"}])

    assert b1.previous_hash == bc.chain[0].hash
    assert b2.previous_hash == b1.hash
    ok, reason = bc.is_valid_chain()
    assert ok, reason


def test_valid_chain_with_transactions():
    bc = Blockchain()
    tx = Transaction(agent_id="agent-1", payee="merchant-1", amount="25.50")
    bc.add_block([tx])
    ok, reason = bc.is_valid_chain()
    assert ok, reason


def test_tampered_transaction_breaks_validation():
    bc = Blockchain()
    tx = Transaction(agent_id="agent-1", payee="merchant-1", amount="25.50")
    bc.add_block([tx])

    # Tamper with amount after block was mined
    bc.chain[1].transactions[0]["amount"] = "9999.99"

    ok, reason = bc.is_valid_chain()
    assert not ok
    assert "mismatch" in reason.lower()


def test_tampered_previous_hash_breaks_validation():
    bc = Blockchain()
    bc.add_block([{"tx_id": "1", "amount": "1"}])
    bc.add_block([{"tx_id": "2", "amount": "2"}])

    # Break the link by changing previous_hash but leaving stored hash unchanged.
    # Because previous_hash is part of the hashed content, this is detected as a
    # hash mismatch (content no longer matches stored hash) — which is correct.
    bc.chain[2].previous_hash = "deadbeef"

    ok, reason = bc.is_valid_chain()
    assert not ok
    assert "mismatch" in reason.lower()
