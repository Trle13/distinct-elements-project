# Baseline estimator contract

The experiment harness has one estimator seam: every estimator is an adapter
that implements `estimators.base.Estimator` and is registered under a stable
name. The harness must not contain estimator-specific branches.

## Required interface

```python
class MyEstimator(Estimator):
    name = "my-estimator"

    def __init__(self, seed: int = 0, m: int = 1, **est_params): ...
    def add(self, item) -> None: ...
    def estimate(self) -> float: ...
    def memory_bytes(self) -> int: ...
    def stats(self) -> dict: ...
```

- `name` is unique, stable across runs, and is the key used in
  `experiments.registry.ESTIMATORS`.
- `seed` controls all estimator randomness. The same seed, parameters, and
  stream must produce the same result. Do not use Python's process-randomized
  `hash()` for persistent string hashing; use a stable seeded hash instead.
- `m` is the declared full stream length. The harness verifies it against the
  generated stream because CVM and other estimators may configure themselves
  from it.
- `est_params` contains algorithm-specific configuration. It must be JSON
  serializable because the harness records it in every raw row.
- `add(item)` consumes one hashable stream item. It must not perform file,
  network, or reporting side effects.
- `estimate()` returns the current numeric estimate, including during replay.
  It returns `float("nan")` after an explicit estimator failure.
- `stats()` returns JSON-serializable scalar diagnostics and must contain a
  `failed` boolean or `0`/`1`. Optional fields such as `stored`, `halvings`, or
  `registers` belong here.

## Common memory model

`memory_bytes()` reports the logical algorithmic capacity allocated for the
estimator state, not Python object size, allocator overhead, input storage, or
process RSS. It must return a non-negative number.

- CVM: configured threshold slots multiplied by the logical identifier width.
- HyperLogLog: allocated register storage, rounded up to whole bytes.
- KMV: retained-hash capacity multiplied by the hash width.
- Other bounded sketches: the corresponding allocated sketch state.

An experiment may set `memory_budget_bytes`. The harness rejects a run whose
reported allocation exceeds that budget. Baselines used for an equal-memory
comparison must therefore expose a fixed or explicitly bounded capacity.
`ExactSet` is an accuracy oracle with input-dependent storage and is not an
eligible participant in an equal-memory claim.

## Registering a baseline

1. Add the estimator module under `estimators/` and implement the interface
   above.
2. Import the class in `experiments/registry.py` and add its stable name to
   `ESTIMATORS`.
3. Add experiment configurations using the registered name and explicit
   `est_params`.
4. For equal-memory experiments, set `memory_budget_bytes` and choose the
   estimator parameters so `memory_bytes()` stays within it.
5. Add a small deterministic harness test before scheduling large runs.

Example configuration:

```python
{
    "experiment": "E3",
    "estimator": "kmv",
    "est_params": {"k": 1024, "hash_bits": 64},
    "memory_budget_bytes": 8192,
    "stream": "zipf",
    "stream_params": {"s": 1.1, "n_values": 1_000_000},
    "m": 100_000,
    "stream_seed": 0,
    "n_seeds": 2_000,
}
```

Every raw result includes the common estimator fields, the serialized
`est_params`, the configured memory budget, and the full `stats_json` object.
New estimator-specific diagnostics therefore do not require changing the CSV
schema.
