"""Spending control / policy validation for AI-agent payments.

This is the application-layer "Bank for AI Agents" control plane.
It enforces simple rules BEFORE a transaction is added to the blockchain.

Important boundary:
- The blockchain provides tamper-evident integrity/auditability.
- The policy engine provides authorization/spending constraints.
- This prototype does NOT provide real identity, cryptographic signatures, or
  distributed enforcement. Those would be required in production.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Dict, Iterable, List, Optional, Set, Tuple

from .transaction import Transaction


@dataclass
class AgentPolicy:
    """Spending policy for a single agent."""

    agent_id: str
    max_per_tx: Decimal
    max_total: Decimal
    allowed_payees: Optional[Set[str]] = None  # None means any payee allowed
    active: bool = True

    def __post_init__(self) -> None:
        self.max_per_tx = Decimal(str(self.max_per_tx))
        self.max_total = Decimal(str(self.max_total))
        if self.max_per_tx <= 0:
            raise ValueError("max_per_tx must be > 0")
        if self.max_total <= 0:
            raise ValueError("max_total must be > 0")


class PolicyEngine:
    """Validates transactions against per-agent spending policies."""

    def __init__(self, policies: Optional[Dict[str, AgentPolicy]] = None):
        self.policies: Dict[str, AgentPolicy] = policies or {}

    def register_policy(self, policy: AgentPolicy) -> None:
        self.policies[policy.agent_id] = policy

    def get_policy(self, agent_id: str) -> Optional[AgentPolicy]:
        return self.policies.get(agent_id)

    def total_spent(self, agent_id: str, transactions: Iterable[Transaction | dict]) -> Decimal:
        """Compute total amount spent by an agent from a transaction history."""
        total = Decimal("0")
        for tx in transactions:
            if isinstance(tx, Transaction):
                tx_agent = tx.agent_id
                tx_amount = tx.amount
            else:
                tx_agent = str(tx.get("agent_id"))
                tx_amount = Decimal(str(tx.get("amount", "0")))
            if tx_agent == agent_id:
                total += tx_amount
        return total

    def validate(
        self,
        tx: Transaction,
        history: Optional[Iterable[Transaction | dict]] = None,
    ) -> Tuple[bool, str]:
        """Validate a transaction against policy and historical spending.

        Returns (True, "ok") when allowed, otherwise (False, reason).
        """
        policy = self.get_policy(tx.agent_id)
        if policy is None:
            return False, f"No policy registered for agent '{tx.agent_id}'"
        if not policy.active:
            return False, f"Agent '{tx.agent_id}' is not active"

        if tx.amount > policy.max_per_tx:
            return (
                False,
                f"Transaction amount {tx.amount} exceeds per-tx limit {policy.max_per_tx}",
            )

        if policy.allowed_payees is not None and tx.payee not in policy.allowed_payees:
            return False, f"Payee '{tx.payee}' is not in allowlist for agent '{tx.agent_id}'"

        spent = self.total_spent(tx.agent_id, history or [])
        projected = spent + tx.amount
        if projected > policy.max_total:
            return (
                False,
                f"Transaction would exceed total budget ({spent} + {tx.amount} > {policy.max_total})",
            )

        return True, "ok"
