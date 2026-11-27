import math

import pytest

from estimators.cvm_reference import CVM


class ScriptedRandom:
    """Deterministic random source for otherwise rare Algorithm 1 branches."""

    def __init__(self, values):
        self.values = iter(values)

    def random(self):
        return next(self.values)


def tiny_cvm(random_values, m=2):
    estimator = CVM(
        seed=0,
        eps=0.5,
        delta=0.1,
        m=m,
        thresh_scale=1e-9,
    )
    assert estimator.thresh == 2
    estimator.rng = ScriptedRandom(random_values)
    return estimator


def test_threshold_crossing_halves_sample_and_probability():
    estimator = tiny_cvm([0.75, 0.25])

    estimator.add("first")
    estimator.add("second")

    assert estimator.failed is False
    assert estimator.halvings == 1
    assert estimator.p == 0.5
    assert list(estimator.X) == ["second"]
    assert estimator.estimate() == 2


def test_all_items_surviving_halving_returns_bottom():
    estimator = tiny_cvm([0.25, 0.25])

    estimator.add("first")
    estimator.add("second")

    assert estimator.failed is True
    assert math.isnan(estimator.estimate())


def test_repeat_is_removed_before_resampling_at_reduced_probability():
    estimator = tiny_cvm([0.75, 0.25, 0.75], m=3)

    for item in ("first", "second", "second"):
        estimator.add(item)

    assert estimator.failed is False
    assert estimator.X == {}
    assert estimator.estimate() == 0


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"m": 0, "eps": 0.2, "delta": 0.1}, "m"),
        ({"m": 1, "eps": 0.0, "delta": 0.1}, "eps"),
        ({"m": 1, "eps": 1.0, "delta": 0.1}, "eps"),
        ({"m": 1, "eps": 0.2, "delta": 0.0}, "delta"),
        ({"m": 1, "eps": 0.2, "delta": 1.0}, "delta"),
        ({"m": 1, "eps": 0.2, "delta": 0.1, "thresh_scale": 0}, "thresh_scale"),
        ({"m": 1, "eps": 0.2, "delta": 0.1, "thresh_scale": math.nan}, "thresh_scale"),
    ],
)
def test_invalid_parameters_are_rejected(kwargs, message):
    with pytest.raises(ValueError, match=message):
        CVM(**kwargs)
