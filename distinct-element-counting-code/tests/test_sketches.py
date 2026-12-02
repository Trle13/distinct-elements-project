import pytest

from estimators.exact import ExactSet
from estimators.hashing import hash64
from estimators.hyperloglog import HyperLogLog
from estimators.kmv import KMV


def test_empty_sketches_estimate_zero():
    for estimator in (ExactSet(), HyperLogLog(), KMV()):
        assert estimator.estimate() == 0


def test_exact_set_ignores_duplicates():
    estimator = ExactSet()
    for value in (4, -1, 4, 0, -1):
        estimator.add(value)
    assert estimator.estimate() == 3


def test_sketches_ignore_duplicates_and_order():
    for factory in (ExactSet, HyperLogLog, lambda: KMV(k=32)):
        forward, reverse = factory(), factory()
        for value in range(100):
            forward.add(value)
        for value in reversed(range(100)):
            reverse.add(value)
            reverse.add(value)
        assert forward.estimate() == reverse.estimate()


def test_kmv_retains_the_k_smallest_hashes():
    estimator = KMV(k=32, seed=7)
    for value in range(1000):
        estimator.add(value)
    assert estimator.retained == set(sorted(hash64(value, 7) for value in range(1000))[:32])
    assert set(-value for value in estimator.heap) == estimator.retained


def test_kmv_is_exact_below_its_capacity():
    estimator = KMV(k=32)
    for value in range(12):
        estimator.add(value)
    assert estimator.estimate() == 12


def test_hll_updates_one_register_with_the_expected_rank():
    estimator = HyperLogLog(b=4)
    estimator.add(42)
    hashed = hash64(42)
    remaining_bits = 60
    assert estimator.registers[hashed >> remaining_bits] == remaining_bits - (hashed & ((1 << remaining_bits) - 1)).bit_length() + 1
    assert sum(value > 0 for value in estimator.registers) == 1


def test_sketch_accuracy_smoke():
    for estimator in (HyperLogLog(b=12, seed=42), KMV(k=2048, seed=42)):
        for value in range(10_000):
            estimator.add(value)
        assert abs(estimator.estimate() - 10_000) / 10_000 < 0.15


def test_sketch_parameters_are_validated():
    with pytest.raises(ValueError):
        KMV(k=2)
    with pytest.raises(ValueError):
        HyperLogLog(b=3)
