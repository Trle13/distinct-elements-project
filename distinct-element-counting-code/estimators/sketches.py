"""Harness adapters for the WP4 HyperLogLog and KMV baselines (wp4_baselines/baselines.py).

The WP4 classes expose update/estimate/stored_count; these adapters give them the
shared Estimator interface and the common logical memory model of BASELINE_CONTRACT.md.
The algorithm seed is the hash seed, so a run is deterministic and its only
randomness is the choice of hash function.
"""
import math

from wp4_baselines.baselines import KMV as _KMV
from wp4_baselines.baselines import HyperLogLog as _HLL

from .base import Estimator, ITEM_BYTES

HLL_REGISTER_BITS = 6  # a 64-bit hash with b >= 4 needs ranks up to 61: 6 bits per register


def hll_b_for_rse(eps: float) -> int:
    """Smallest b with nominal RSE 1.04/sqrt(2^b) <= eps (report, Section 4)."""
    return max(4, math.ceil(math.log2(1.04 ** 2 / eps ** 2)))


def kmv_k_for_rse(eps: float) -> int:
    """Smallest k with RSE bound 1/sqrt(k-2) <= eps."""
    return math.ceil(2 + 1 / eps ** 2)


def kmv_k_chebyshev(eps: float, delta: float) -> int:
    """Smallest k for which Chebyshev gives an (eps, delta)-approximation in the ideal model."""
    return math.ceil(2 + 1 / (eps ** 2 * delta))


class HyperLogLog(Estimator):
    name = "hll"

    def __init__(self, seed: int = 0, m: int = 1, b: int = 10, **params):
        self.sketch = _HLL(b=b, seed=seed)
        self.update = self.sketch.update

    def add(self, item) -> None:
        self.update(item)

    def estimate(self) -> float:
        return float(self.sketch.estimate())

    def memory_bytes(self) -> int:
        return math.ceil(self.sketch.r * HLL_REGISTER_BITS / 8)

    def stats(self) -> dict:
        regs = self.sketch.registers
        return {"failed": 0, "registers": self.sketch.r, "b": self.sketch.b,
                "empty_registers": regs.count(0)}


class KMV(Estimator):
    name = "kmv"

    def __init__(self, seed: int = 0, m: int = 1, k: int = 1024, **params):
        self.sketch = _KMV(k=k, seed=seed)
        self.update = self.sketch.update

    def add(self, item) -> None:
        self.update(item)

    def estimate(self) -> float:
        return float(self.sketch.estimate())

    def memory_bytes(self) -> int:
        # k retained 64-bit hashes; the membership set only indexes the heap
        return self.sketch.k * ITEM_BYTES

    def stats(self) -> dict:
        return {"failed": 0, "stored": self.sketch.stored_count, "k": self.sketch.k}
