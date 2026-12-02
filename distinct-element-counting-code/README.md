# Project 9 — extensible WP3 experiment pipeline

This directory is the active experiment pipeline for
[*Distinct Elements in Streams: An Algorithm for the (Text) Book*](https://arxiv.org/abs/2301.10191),
using the corrected arXiv v2 algorithm. It is based on
[`Trle13/project9-wp3`](https://github.com/Trle13/project9-wp3) commit
`d8722af180499f0a6f99624043965213a5d4962c`.

The pipeline keeps estimator implementations behind a small shared interface,
holds each input stream fixed while varying only estimator randomness, and
writes one resumable CSV row per run. See [BASELINE_CONTRACT.md](BASELINE_CONTRACT.md)
before adding HLL, KMV, or another baseline.

## Setup

Python 3.10 or newer is required. The combined repository owns one virtual
environment at `../.venv`; see the [root README](../README.md) for the complete
setup. From the repository root, run:

```bash
make setup
make test
```

Activate `../.venv` before running the module commands below directly from this
directory. Generated `results/`, `figures/`, local datasets, virtual
environments, and caches are ignored by Git.

## Experiment coverage

| Experiment | Configurations | Purpose |
|---|---:|---|
| E1 | 18 | CVM accuracy over three streams, three epsilon values, and two delta values |
| E2 | 27 | Threshold sensitivity over three streams and nine scale factors |
| E5 | 8 | Four orderings of the same multiset at two threshold scales |

The synthetic stream module also provides a heavy-repeat workload used by the
tests. `streams.real` is the loader seam for E4. The estimator registry includes
exact, HyperLogLog (HLL), and K-Minimum Values (KMV) baselines; their common
logical-memory contract is documented in [BASELINE_CONTRACT.md](BASELINE_CONTRACT.md).

Each configuration fixes `stream_seed` and varies estimator seeds `0` through
`n_seeds - 1`. Re-running a command skips `(config_id, seed)` pairs already in
its CSV.

## Run experiments

Run all currently configured experiments:

```bash
python -m experiments.run_all
```

Run one or more experiments:

```bash
python -m experiments.run_all E1
python -m experiments.run_all E2 E5
```

E1, E2, and E5 together contain 53 configurations and 106,000 estimator
runs. The upstream run took roughly 15 minutes on two CPU cores; actual time
depends on the machine and worker count.

Raw measurements are written to `results/e1.csv`, `results/e2.csv`, and
`results/e5.csv`. Explicit estimator failures remain in the CSV with an empty
numeric estimate.

## Analyze local results

```bash
python -m experiments.analyze
```

For every available raw CSV, this writes a descriptive Markdown summary under
`results/` and a figure under `figures/`. The analyzer reports observed errors
and configured targets; interpretation belongs in the later centralized
report.

## Baseline smoke benchmark

Run the local benchmark against the same estimator classes used by the harness:

```bash
python -m experiments.benchmark_baselines --m 100000 --distinct 10000 --b 10 --k 1024 --trials 10 > results/baseline_benchmark.csv
```

The CSV reports update and query timings plus Python traced peak allocation.
It excludes stream generation from the allocation measurement and is a local
smoke benchmark, not an official experiment artifact.

## Live replay

```bash
python -m streams.replay --rate 200000 --seconds 15
```

The replay feeds a synthetic Zipf stream at the requested rate and prints the
current CVM and exact estimates. It is a demonstration, not an authoritative
benchmark.

## Layout

```text
estimators/   shared interface; CVM, exact, HLL, and KMV estimators
experiments/  registry, configurations, resumable harness, analysis, benchmarks
streams/      synthetic streams, real-log loader, replay demo
tests/        estimator, sketch, stream, contract, and harness tests
```

The previous local implementation is preserved at
`../../archived-distinct-element-counting-code/` for reference only.
