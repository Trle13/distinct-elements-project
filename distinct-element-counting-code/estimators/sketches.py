"""Harness adapters for the WP4 HyperLogLog and KMV baselines (wp4_baselines/baselines.py).

The WP4 classes expose update/estimate/stored_count; these adapters give them the
shared Estimator interface and the common logical memory model of BASELINE_CONTRACT.md.
The algorithm seed is the hash seed, so a run is deterministic and its only
randomness is the choice of hash function.
"""
import math
from fractions import Fraction

from wp4_baselines.baselines import KMV as _KMV
from wp4_baselines.baselines import HyperLogLog as _HLL

from .base import Estimator, ITEM_BYTES

HLL_REGISTER_BITS = 6  # a 64-bit hash with b >= 4 needs ranks up to 61: 6 bits per register


def _exact(x: float) -> Fraction:
    """The decimal value as written (0.3 -> 3/10), so float rounding cannot shift a ceiling."""
    return Fraction(repr(x))


def _ceil(x: Fraction) -> int:
    return -(-x.numerator // x.denominator)


def hll_b_for_rse(eps: float) -> int:
    """Smallest b with nominal RSE 1.04/sqrt(2^b) <= eps (report, Section 4)."""
    target = Fraction(104, 100) ** 2 / _exact(eps) ** 2     # need 2^b >= target
    b = 4
    while 2 ** b < target:
        b += 1
    return b


def kmv_k_for_rse(eps: float) -> int:
    """Smallest k with RSE bound 1/sqrt(k-2) <= eps."""
    return _ceil(2 + 1 / _exact(eps) ** 2)


def kmv_k_chebyshev(eps: float, delta: float) -> int:
    """Smallest k for which Chebyshev gives an (eps, delta)-approximation in the ideal model."""
    return _ceil(2 + 1 / (_exact(eps) ** 2 * _exact(delta)))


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
