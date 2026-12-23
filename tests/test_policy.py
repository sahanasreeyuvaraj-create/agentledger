import pytest

from agentledger.blockchain import Blockchain, PolicyViolation
from agentledger.policy import AgentPolicy, PolicyEngine
from agentledger.transaction import Transaction


def make_policy_engine():
    engine = PolicyEngine()
    engine.register_policy(
        AgentPolicy(agent_id="agent-1", max_per_tx=100, max_total=250, allowed_payees={"merchant-A", "merchant-B"})
    )
    return engine


def test_policy_allows_valid_transaction():
    engine = make_policy_engine()
    tx = Transaction(agent_id="agent-1", payee="merchant-A", amount="50")
    ok, reason = engine.validate(tx, history=[])
    assert ok, reason


def test_policy_rejects_over_per_tx_limit():
    engine = make_policy_engine()
    tx = Transaction(agent_id="agent-1", payee="merchant-A", amount="150")
    ok, reason = engine.validate(tx, history=[])
    assert not ok
    assert "per-tx" in reason


def test_policy_rejects_disallowed_payee():
    engine = make_policy_engine()
    tx = Transaction(agent_id="agent-1", payee="merchant-X", amount="10")
    ok, reason = engine.validate(tx, history=[])
    assert not ok
    assert "allowlist" in reason.lower()


def test_policy_rejects_over_total_budget():
    engine = make_policy_engine()
    history = [Transaction(agent_id="agent-1", payee="merchant-A", amount="200")]
    tx = Transaction(agent_id="agent-1", payee="merchant-B", amount="60")
    ok, reason = engine.validate(tx, history=history)
    assert not ok
    assert "budget" in reason.lower()


def test_blockchain_enforces_policy_on_add_transaction():
    bc = Blockchain(policy_engine=make_policy_engine())
    ok_tx = Transaction(agent_id="agent-1", payee="merchant-A", amount="40")
    bc.add_transaction(ok_tx)
    bc.mine_pending()

    bad_tx = Transaction(agent_id="agent-1", payee="merchant-A", amount="500")
    with pytest.raises(PolicyViolation):
        bc.add_transaction(bad_tx)

    # Chain remains valid and only contains the accepted tx
    ok, reason = bc.is_valid_chain()
    assert ok, reason
    assert len(bc.chain) == 2
    assert bc.chain[1].transactions[0]["amount"] == "40"
