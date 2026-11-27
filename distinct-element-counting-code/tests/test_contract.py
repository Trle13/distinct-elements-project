import json

import pytest

from estimators.base import Estimator
from experiments.registry import ESTIMATORS
from experiments.run import run_one


class DummyEstimator(Estimator):
    name = "dummy"

    def __init__(self, seed=0, m=1, capacity_bytes=16, **params):
        self.capacity_bytes = capacity_bytes
        self.items = set()
        self.updates = 0

    def add(self, item):
        self.items.add(item)
        self.updates += 1

    def estimate(self):
        return float(len(self.items))

    def memory_bytes(self):
        return self.capacity_bytes

    def stats(self):
        return {"failed": 0, "updates": self.updates}


def dummy_config(memory_budget_bytes=16):
    return {
        "experiment": "contract",
        "estimator": "dummy",
        "est_params": {"capacity_bytes": 16},
        "memory_budget_bytes": memory_budget_bytes,
        "stream": "all_distinct",
        "stream_params": {},
        "m": 4,
        "stream_seed": 0,
        "n_seeds": 1,
    }


def test_registered_baseline_runs_and_serializes_contract_fields(monkeypatch):
    monkeypatch.setitem(ESTIMATORS, DummyEstimator.name, DummyEstimator)

    result = run_one(dummy_config(), seed=7)

    assert result["estimate"] == 4.0
    assert result["memory_bytes"] == 16
    assert result["memory_budget_bytes"] == 16
    assert json.loads(result["est_params"]) == {"capacity_bytes": 16}
    assert json.loads(result["stats_json"]) == {"failed": 0, "updates": 4}


def test_baseline_exceeding_logical_memory_budget_is_rejected(monkeypatch):
    monkeypatch.setitem(ESTIMATORS, DummyEstimator.name, DummyEstimator)

    with pytest.raises(ValueError, match="exceeding budget 15"):
        run_one(dummy_config(memory_budget_bytes=15), seed=7)
