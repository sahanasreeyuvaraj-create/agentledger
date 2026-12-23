"""Blockchain implementation (core ledger).

Responsibilities:
- Create a genesis block
- Add blocks linked by previous_hash
- Validate the full chain (hash integrity + link integrity + tx hash integrity)
- Optionally enforce spending policies before accepting transactions

The design separates concerns:
- Blockchain = tamper-evident ledger/integrity
- PolicyEngine = spending authorization rules (application layer)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from .block import Block
from .policy import PolicyEngine
from .transaction import Transaction, utc_now_iso


class ValidationError(ValueError):
    """Raised when the blockchain or a block fails validation."""


class PolicyViolation(ValueError):
    """Raised when a transaction violates spending policy."""


@dataclass
class Blockchain:
    """A simple local blockchain ledger."""

    chain: List[Block] = field(default_factory=list)
    pending_transactions: List[Dict[str, Any]] = field(default_factory=list)
    policy_engine: Optional[PolicyEngine] = None

    def __post_init__(self) -> None:
        if not self.chain:
            self.chain = [self.create_genesis_block()]

    @staticmethod
    def create_genesis_block() -> Block:
        """Create the genesis (first) block.

        The genesis block has no previous block, so previous_hash is "0".
        It contains no transactions.
        """
        return Block.create(
            index=0,
            timestamp=utc_now_iso(),
            transactions=[],
            previous_hash="0",
            nonce=0,
        )

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def _normalize_transactions(
        self, transactions: List[Dict[str, Any]] | List[Transaction]
    ) -> List[Dict[str, Any]]:
        tx_dicts: List[Dict[str, Any]] = []
        for tx in transactions:
            if isinstance(tx, Transaction):
                tx_dicts.append(tx.to_dict())
            elif isinstance(tx, dict):
                tx_dicts.append(tx)
            else:
                raise TypeError(f"Unsupported transaction type: {type(tx)!r}")
        return tx_dicts

    def get_all_transactions(self) -> List[Dict[str, Any]]:
        """Return all transactions from all blocks (excluding none; genesis is empty)."""
        txs: List[Dict[str, Any]] = []
        for block in self.chain:
            txs.extend(block.transactions)
        return txs

    def add_transaction(self, tx: Transaction, enforce_policy: bool = True) -> Dict[str, Any]:
        """Validate and queue a transaction for inclusion in the next block.

        If a PolicyEngine is configured and enforce_policy is True, the transaction
        must pass spending controls before being accepted.
        """
        if not isinstance(tx, Transaction):
            raise TypeError("tx must be a Transaction")

        # Basic integrity check on tx object itself
        if not tx.is_hash_valid():
            raise ValidationError("Transaction hash is invalid")

        if enforce_policy and self.policy_engine is not None:
            history = self.get_all_transactions() + self.pending_transactions
            ok, reason = self.policy_engine.validate(tx, history=history)
            if not ok:
                raise PolicyViolation(reason)

        tx_dict = tx.to_dict()
        self.pending_transactions.append(tx_dict)
        return tx_dict

    def add_block(self, transactions: List[Dict[str, Any]] | List[Transaction]) -> Block:
        """Create and append a new block containing the given transactions.

        Accepts Transaction objects or already-serialized transaction dicts.
        """
        tx_dicts = self._normalize_transactions(transactions)

        block = Block.create(
            index=len(self.chain),
            timestamp=utc_now_iso(),
            transactions=tx_dicts,
            previous_hash=self.last_block.hash,
            nonce=0,
        )
        self.chain.append(block)
        return block

    def mine_pending(self) -> Optional[Block]:
        """Create a block from pending transactions and clear the pending pool.

        Returns None if there are no pending transactions.
        """
        if not self.pending_transactions:
            return None
        block = self.add_block(self.pending_transactions)
        self.pending_transactions = []
        return block

    def is_valid_chain(self) -> Tuple[bool, str]:
        """Validate the blockchain integrity.

        Returns:
            (True, "Chain is valid") if valid.
            (False, "<reason>") if invalid.

        Validation checks:
        - genesis block shape/link
        - each block's stored hash matches recomputed hash
        - each block's previous_hash matches previous block's hash
        - block indices are sequential
        - (optional but useful) each transaction hash is valid when present
        """
        if not self.chain:
            return False, "Chain is empty"

        # Validate genesis
        genesis = self.chain[0]
        if genesis.index != 0:
            return False, "Genesis block index must be 0"
        if genesis.previous_hash != "0":
            return False, "Genesis block previous_hash must be '0'"
        genesis_recomputed = genesis.recompute_hash()
        if genesis.hash != genesis_recomputed:
            return False, "Genesis block hash mismatch"

        # Validate remaining blocks
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            if current.index != previous.index + 1:
                return False, f"Block {i} index is not sequential"

            # Transaction hash integrity (if tx_hash present)
            for t_index, tx in enumerate(current.transactions):
                if isinstance(tx, dict) and "tx_hash" in tx:
                    # Recompute using transaction content fields.
                    try:
                        tx_obj = Transaction.from_dict(tx)
                    except Exception as exc:  # malformed tx
                        return False, f"Block {i} transaction {t_index} is malformed: {exc}"
                    if not tx_obj.is_hash_valid():
                        return False, f"Block {i} transaction {t_index} hash mismatch"

            recomputed = current.recompute_hash()
            if current.hash != recomputed:
                return False, f"Block {i} hash mismatch"

            if current.previous_hash != previous.hash:
                return False, f"Block {i} previous_hash mismatch"

        return True, "Chain is valid"

    def validate_chain(self) -> None:
        """Raise ValidationError if the chain is invalid."""
        ok, reason = self.is_valid_chain()
        if not ok:
            raise ValidationError(reason)

    def to_dict(self) -> Dict[str, Any]:
        return {"chain": [block.to_dict() for block in self.chain]}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Blockchain":
        chain = [Block.from_dict(item) for item in data.get("chain", [])]
        bc = cls(chain=chain)
        # Ensure at least genesis exists; validate structure explicitly via method.
        return bc
