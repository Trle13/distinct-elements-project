"""WP4 distinct-count baselines; Python 3.10+, integer streams."""
import hashlib
import heapq
import math


def hash64(value: int, seed: int = 0) -> int:
    return int.from_bytes(hashlib.blake2b(f'{seed}:{value}'.encode(), digest_size=8).digest(), 'big')


class ExactCounter:
    def __init__(self):
        self.items = set()

    def update(self, value):
        self.items.add(value)

    def estimate(self):
        return len(self.items)

    @property
    def stored_count(self):
        return len(self.items)


class HyperLogLog:
    """64-bit HLL, raw estimate and small-range correction; no large-range correction."""
    def __init__(self, b=10, seed=0):
        if not 4 <= b <= 20:
            raise ValueError('b must be in [4, 20]')
        self.b, self.seed = b, seed
        self.r = 1 << b
        self.registers = bytearray(self.r)

    def update(self, value):
        h = hash64(value, self.seed)
        q = 64 - self.b
        j = h >> q
        w = h & ((1 << q) - 1)
        rank = q - w.bit_length() + 1
        self.registers[j] = max(self.registers[j], rank)

    def estimate(self):
        r = self.r
        alpha = {16: .673, 32: .697, 64: .709}.get(r, .7213 / (1 + 1.079/r))
        raw = alpha * r*r / sum(2.0**(-v) for v in self.registers)
        zeros = self.registers.count(0)
        return r * math.log(r / zeros) if zeros and raw <= 2.5*r else raw

    @property
    def stored_count(self):
        return self.r


class KMV:
    """Bottom-k hash sketch; finite-width approximation to ideal uniform hashes."""
    def __init__(self, k=1024, seed=0):
        if k < 3:
            raise ValueError('k must be >= 3')
        self.k, self.seed = k, seed
        self.heap = []
        self.retained = set()

    def update(self, value):
        h = hash64(value, self.seed)
        if h in self.retained:
            return
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, -h)
            self.retained.add(h)
        elif h < -self.heap[0]:
            old = -heapq.heapreplace(self.heap, -h)
            self.retained.remove(old)
            self.retained.add(h)

    def estimate(self):
        if len(self.heap) < self.k:
            return len(self.heap)
        u = (-self.heap[0] + 1) / (1 << 64)
        return (self.k - 1) / u

    @property
    def stored_count(self):
        return len(self.heap)
