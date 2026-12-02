"""The WP4 baselines run through the harness unchanged, and the E3 configurations are valid."""
import json

import pytest

from estimators.cvm_reference import CVM
from estimators.sketches import KMV, HyperLogLog
from experiments import configs
from experiments.registry import ESTIMATORS
from experiments.run import config_id, run_one


def cfg(estimator, est_params, stream="uniform", sp=None, m=2000, budget=None):
    c = {"experiment": "test", "estimator": estimator, "est_params": est_params, "stream": stream,
         "stream_params": sp if sp is not None else {"n_values": 1000}, "m": m, "stream_seed": 0,
         "n_seeds": 1}
    if budget is not None:
        c["memory_budget_bytes"] = budget
    return c


def test_baselines_are_registered():
    assert ESTIMATORS["hll"] is HyperLogLog and ESTIMATORS["kmv"] is KMV


@pytest.mark.parametrize("estimator,params", [("hll", {"b": 10}), ("kmv", {"k": 128})])
def test_baseline_run_is_deterministic_and_reasonable(estimator, params):
    a = run_one(cfg(estimator, params, budget=1024), seed=3)
    b = run_one(cfg(estimator, params, budget=1024), seed=3)
    c = run_one(cfg(estimator, params, budget=1024), seed=4)
    for key in ("estimate", "stats_json", "memory_bytes"):
        assert a[key] == b[key]
    assert a["estimate"] != c["estimate"]           # the seed changes the hash function
    assert a["failed"] == 0 and a["rel_error"] < 0.5
    assert json.loads(a["stats_json"])["failed"] == 0


def test_memory_model():
    assert HyperLogLog(b=10).memory_bytes() == 768  # 1,024 six-bit registers
    assert KMV(k=128).memory_bytes() == 1024        # 128 64-bit hashes
    assert CVM(thresh=128).memory_bytes() == 1024


def test_kmv_is_exact_below_k():
    r = run_one(cfg("kmv", {"k": 512}, stream="heavy_repeats", sp={"n_values": 300}), seed=0)
    assert r["halvings"] == "" and float(r["estimate"]) == r["true_count"]


def test_cvm_fixed_threshold_overrides_eps_delta():
    assert CVM(eps=0.2, delta=0.1, m=10 ** 5, thresh=64).thresh == 64
    with pytest.raises(ValueError):
        CVM(thresh=1)


def test_e3_configuration_counts():
    assert len(configs.e3a()) == 90
    assert len(configs.e3b()) == 36
    assert len(configs.e5_baselines()) == 8


@pytest.mark.parametrize("c", configs.e3a() + configs.e5_baselines())
def test_budgeted_configs_fit_their_budget(c):
    est = ESTIMATORS[c["estimator"]](seed=0, m=c["m"], **c["est_params"])
    assert est.memory_bytes() <= c["memory_budget_bytes"]


def test_e3b_settings_match_report_table():
    ks = {(c["est_params"]["eps"], c["est_params"].get("delta"), c["estimator"], c["est_params"]["setting"]):
          c["est_params"].get("b", c["est_params"].get("k")) for c in configs.e3b()}
    assert ks[(0.2, 0.01, "kmv", "chebyshev")] == 2502
    assert ks[(0.5, 0.1, "kmv", "chebyshev")] == 42
    assert ks[(0.3, None, "kmv", "rse")] == 14
    assert ks[(0.2, None, "hll", "rse")] == 5        # r = 32
    assert ks[(0.5, None, "hll", "rse")] == 4        # r = 16


def test_e3b_has_no_duplicate_runs():
    ids = [config_id(c) for c in configs.e3b()]
    assert len(ids) == len(set(ids))
    rse = [c for c in configs.e3b() if c["est_params"]["setting"] == "rse"]
    assert all("delta" not in c["est_params"] for c in rse)


@pytest.mark.parametrize("estimator,params", [("hll", {"b": 10}), ("kmv", {"k": 128})])
def test_baseline_estimate_does_not_depend_on_order(estimator, params):
    estimates = set()
    for order in configs.E5_ORDERS:
        sp = {"base": "zipf", "s": 1.1, "n_values": 10_000, "order": order}
        estimates.add(run_one(cfg(estimator, params, stream="reordered", sp=sp), seed=5)["estimate"])
    assert len(estimates) == 1
