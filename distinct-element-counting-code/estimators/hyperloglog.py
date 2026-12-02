"""HyperLogLog estimator implementation for the experiment harness."""

import math

from fractions import Fraction

from .base import Estimator, exact_decimal
from .hashing import hash64

HLL_REGISTER_BITS = 6


def hll_b_for_rse(eps: float) -> int:
    """Return the smallest register exponent with nominal RSE at most ``eps``."""
    target = Fraction(104, 100) ** 2 / exact_decimal(eps) ** 2  # need 2^b >= target
    b = 4
    while 2**b < target:
        b += 1
    return b


class HyperLogLog(Estimator):
    """64-bit HyperLogLog with small-range correction.

    Large-range correction is intentionally omitted; experiment configurations
    must avoid near-saturation workloads.
    """

    name = "hll"

    def __init__(self, seed: int = 0, m: int = 1, b: int = 10, **params):
        if not 4 <= b <= 20:
            raise ValueError("b must be in [4, 20]")
        self.b = b
        self.seed = seed
        self.r = 1 << b
        self.registers = bytearray(self.r)

    def add(self, item) -> None:
        hashed = hash64(item, self.seed)
        remaining_bits = 64 - self.b
        register = hashed >> remaining_bits
        suffix = hashed & ((1 << remaining_bits) - 1)
        rank = remaining_bits - suffix.bit_length() + 1
        self.registers[register] = max(self.registers[register], rank)

    def estimate(self) -> float:
        alpha = {16: 0.673, 32: 0.697, 64: 0.709}.get(
            self.r, 0.7213 / (1 + 1.079 / self.r)
        )
        raw = alpha * self.r**2 / sum(2.0**(-value) for value in self.registers)
        empty = self.registers.count(0)
        return self.r * math.log(self.r / empty) if empty and raw <= 2.5 * self.r else raw

    def memory_bytes(self) -> int:
        return math.ceil(self.r * HLL_REGISTER_BITS / 8)

    def stats(self) -> dict:
        return {
            "failed": 0,
            "registers": self.r,
            "b": self.b,
            "empty_registers": self.registers.count(0),
        }
