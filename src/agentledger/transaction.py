"""Transaction model for AI-agent payments.

This is a minimal transaction model for the hackathon prototype. It captures
the fields needed to demonstrate payment verification, auditability, and
spending controls.

Design decisions:
- Amounts are stored as Decimal (not float) to avoid floating-point errors.
- Canonical JSON is used for tx hashing to ensure deterministic integrity checks.
- The tx_hash commits to the transaction content; any field change is detectable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, Optional
from uuid import uuid4

from .block import _canonical_json, sha256_hex


def utc_now_iso() -> str:
    """Return current UTC time as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _normalize_amount(amount: Any) -> str:
    """Normalize amount to a canonical decimal string.

    Using string representation in the hash/serialization avoids float ambiguity.
    """
    try:
        dec = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError(f"Invalid amount: {amount!r}") from exc
    if dec <= 0:
        raise ValueError("Amount must be greater than zero")
    # Normalize to remove exponent formatting like 1E+1 while preserving value.
    normalized = dec.normalize()
    # Avoid scientific notation for integers/decimals in a simple way.
    if normalized == normalized.to_integral():
        return str(normalized.quantize(Decimal(1)))
    return format(normalized, "f").rstrip("0").rstrip(".")


@dataclass
class Transaction:
    """A payment transaction initiated by an AI agent."""

    agent_id: str
    payee: str
    amount: Decimal
    timestamp: str = field(default_factory=utc_now_iso)
    tx_id: str = field(default_factory=lambda: str(uuid4()))
    metadata: Dict[str, Any] = field(default_factory=dict)
    tx_hash: str = ""

    def __post_init__(self) -> None:
        if not str(self.agent_id).strip():
            raise ValueError("agent_id is required")
        if not str(self.payee).strip():
            raise ValueError("payee is required")
        # Normalize/validate amount and keep as Decimal.
        amount_str = _normalize_amount(self.amount)
        self.amount = Decimal(amount_str)
        if not self.tx_hash:
            self.tx_hash = self.compute_hash()

    def content_dict(self) -> Dict[str, Any]:
        """Transaction content committed by tx_hash (excludes tx_hash)."""
        return {
            "tx_id": self.tx_id,
            "agent_id": self.agent_id,
            "payee": self.payee,
            "amount": _normalize_amount(self.amount),
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }

    def compute_hash(self) -> str:
        """Compute SHA-256 hash of canonical transaction content."""
        return sha256_hex(_canonical_json(self.content_dict()))

    def to_dict(self) -> Dict[str, Any]:
        """Serialize transaction including tx_hash."""
        data = self.content_dict()
        data["tx_hash"] = self.tx_hash
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Transaction":
        """Deserialize transaction (does not auto-recompute hash)."""
        return cls(
            tx_id=str(data["tx_id"]),
            agent_id=str(data["agent_id"]),
            payee=str(data["payee"]),
            amount=Decimal(str(data["amount"])),
            timestamp=str(data["timestamp"]),
            metadata=dict(data.get("metadata", {})),
            tx_hash=str(data.get("tx_hash", "")),
        )

    def is_hash_valid(self) -> bool:
        """Check that stored tx_hash matches recomputed hash."""
        return self.tx_hash == self.compute_hash()
