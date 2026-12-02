"""The shared estimator interface for all experiment implementations.

Every estimator (CVM, exact set, HyperLogLog, KMV) implements these five
methods, so the experiment harness can run any of them without special cases.
"""
from abc import ABC, abstractmethod
from fractions import Fraction

ITEM_BYTES = 8  # memory model: one stored stream item = one 64-bit identifier


def exact_decimal(x: float) -> Fraction:
    """The decimal value as written (0.3 -> 3/10), so float rounding cannot shift a ceiling."""
    return Fraction(repr(x))


def ceil_fraction(x: Fraction) -> int:
    return -(-x.numerator // x.denominator)


class Estimator(ABC):
    @abstractmethod
    def __init__(self, seed: int = 0, **params): ...

    @abstractmethod
    def add(self, item) -> None:
        """Process one stream item."""

    @abstractmethod
    def estimate(self) -> float:
        """Current estimate of the number of distinct items (NaN if the run failed)."""

    @abstractmethod
    def memory_bytes(self) -> int:
        """Logical algorithmic capacity in bytes, excluding Python overhead."""

    @abstractmethod
    def stats(self) -> dict:
        """JSON-serializable diagnostics containing at least ``failed``."""
