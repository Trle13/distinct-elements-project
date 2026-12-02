"""K-minimum-values estimator implementation for the experiment harness."""

import heapq

from .base import Estimator, ITEM_BYTES, ceil_fraction, exact_decimal
from .hashing import hash64


def kmv_k_for_rse(eps: float) -> int:
    """Return the smallest k with the nominal KMV RSE bound at most ``eps``."""
    return ceil_fraction(2 + 1 / exact_decimal(eps) ** 2)


def kmv_k_chebyshev(eps: float, delta: float) -> int:
    """Return the ideal-model Chebyshev setting for an (eps, delta) target."""
    return ceil_fraction(2 + 1 / (exact_decimal(eps) ** 2 * exact_decimal(delta)))


class KMV(Estimator):
    """Bottom-k sketch using deterministic 64-bit hashes."""

    name = "kmv"

    def __init__(self, seed: int = 0, m: int = 1, k: int = 1024, **params):
        if k < 3:
            raise ValueError("k must be >= 3")
        self.k = k
        self.seed = seed
        self.heap = []
        self.retained = set()

    def add(self, item) -> None:
        hashed = hash64(item, self.seed)
        if hashed in self.retained:
            return
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, -hashed)
            self.retained.add(hashed)
        elif hashed < -self.heap[0]:
            removed = -heapq.heapreplace(self.heap, -hashed)
            self.retained.remove(removed)
            self.retained.add(hashed)

    def estimate(self) -> float:
        if len(self.heap) < self.k:
            return float(len(self.heap))
        threshold = (-self.heap[0] + 1) / (1 << 64)
        return (self.k - 1) / threshold

    def memory_bytes(self) -> int:
        return self.k * ITEM_BYTES

    def stats(self) -> dict:
        return {"failed": 0, "stored": len(self.heap), "k": self.k}
