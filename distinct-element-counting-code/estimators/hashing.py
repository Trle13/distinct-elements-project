"""Stable hashing shared by the hash-based distinct-count estimators."""

import hashlib


def hash64(value: int, seed: int = 0) -> int:
    """Return a deterministic 64-bit BLAKE2b digest of a seed-prefixed item."""
    payload = f"{seed}:{value}".encode()
    return int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")
