import unittest
from baselines import ExactCounter, HyperLogLog, KMV, hash64

class BaselineTests(unittest.TestCase):
    def test_empty(self):
        for x in (ExactCounter(), HyperLogLog(), KMV()):
            self.assertEqual(x.estimate(), 0)

    def test_exact(self):
        x = ExactCounter()
        for v in [4, -1, 4, 0, -1]: x.update(v)
        self.assertEqual(x.estimate(), 3)

    def test_duplicates_and_order(self):
        for factory in (ExactCounter, HyperLogLog, lambda: KMV(32)):
            a, b = factory(), factory()
            for v in range(100): a.update(v)
            for v in reversed(range(100)):
                b.update(v); b.update(v)
            self.assertEqual(a.estimate(), b.estimate())

    def test_kmv_invariant(self):
        x = KMV(32, 7)
        for v in range(1000): x.update(v)
        self.assertEqual(x.retained, set(sorted(hash64(v, 7) for v in range(1000))[:32]))
        self.assertEqual(set(-h for h in x.heap), x.retained)

    def test_kmv_small(self):
        x = KMV(32)
        for v in range(12): x.update(v)
        self.assertEqual(x.estimate(), 12)

    def test_hll_registers(self):
        x = HyperLogLog(4)
        x.update(42)
        h = hash64(42); q = 60
        self.assertEqual(x.registers[h >> q], q - (h & ((1 << q)-1)).bit_length()+1)
        self.assertEqual(sum(v > 0 for v in x.registers), 1)

    def test_accuracy_smoke(self):
        for x in (HyperLogLog(12, 42), KMV(2048, 42)):
            for v in range(10000): x.update(v)
            self.assertLess(abs(x.estimate()-10000)/10000, .15)

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError): KMV(2)
        with self.assertRaises(ValueError): HyperLogLog(3)

if __name__ == '__main__': unittest.main()
