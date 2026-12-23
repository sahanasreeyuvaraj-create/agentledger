"""Block model and hashing utilities.

Design decisions (Phase 3A):
- SHA-256 is used for hashing because it is a standard cryptographic hash with
  strong avalanche properties (small input change => very different hash).
- Block hashing uses canonical JSON serialization (sorted keys, compact separators)
  so the hash is deterministic across runs and platforms.
- The hash is computed over the block's content fields (index, timestamp,
  transactions, previous_hash, nonce) and EXCLUDES the stored `hash` field itself.
  This prevents circularity and makes verification straightforward:
  recompute_hash() must equal block.hash.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Dict, List


def _canonical_json(data: Any) -> str:
    """Return a deterministic JSON string for hashing/signing-like integrity.

    - sort_keys=True ensures dict key order does not affect the hash.
    - separators=(",", ":") removes whitespace variability.
    - ensure_ascii=False keeps unicode stable while remaining JSON-valid.
    """
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_hex(payload: str) -> str:
    """Compute SHA-256 hex digest for a UTF-8 string payload."""
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass
class Block:
    """A single block in the blockchain.

    Attributes:
        index: Position of the block in the chain (genesis = 0).
        timestamp: ISO-8601 UTC timestamp string for when the block was created.
        transactions: List of transaction dictionaries (canonical/JSON-safe).
        previous_hash: Hash of the previous block ("0" for genesis).
        nonce: Integer nonce reserved for extensibility (e.g., PoW demos).
        hash: SHA-256 hash of this block's canonical content.
    """

    index: int
    timestamp: str
    transactions: List[Dict[str, Any]] = field(default_factory=list)
    previous_hash: str = "0"
    nonce: int = 0
    hash: str = ""

    def content_dict(self) -> Dict[str, Any]:
        """Return the block content that is committed by the hash.

        The `hash` field is intentionally excluded.
        """
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
        }

    def compute_hash(self) -> str:
        """Compute the SHA-256 hash of the block's canonical content."""
        return sha256_hex(_canonical_json(self.content_dict()))

    def recompute_hash(self) -> str:
        """Alias for compute_hash() to make validation code readable."""
        return self.compute_hash()

    @classmethod
    def create(
        cls,
        index: int,
        timestamp: str,
        transactions: List[Dict[str, Any]] | None = None,
        previous_hash: str = "0",
        nonce: int = 0,
    ) -> "Block":
        """Create a block and compute its hash."""
        block = cls(
            index=index,
            timestamp=timestamp,
            transactions=transactions or [],
            previous_hash=previous_hash,
            nonce=nonce,
        )
        block.hash = block.compute_hash()
        return block

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the full block including its hash."""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "hash": self.hash,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Block":
        """Deserialize a block from a dict (no implicit re-hashing)."""
        return cls(
            index=int(data["index"]),
            timestamp=str(data["timestamp"]),
            transactions=list(data.get("transactions", [])),
            previous_hash=str(data.get("previous_hash", "0")),
            nonce=int(data.get("nonce", 0)),
            hash=str(data.get("hash", "")),
        )
