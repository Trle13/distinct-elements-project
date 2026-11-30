# WP4 — Comparison baselines

Python 3.10+, standard library only. Place these files in a new `distinct-element-counting-code/wp4_baselines/` folder to avoid overwriting existing code. Run from that folder:

```bash
python -m unittest -v test_baselines
python benchmark_baselines.py --m 100000 --distinct 10000 --b 10 --k 1024 --trials 10 > results.csv
```

API: `ExactCounter()`, `HyperLogLog(b=10, seed=0)`, `KMV(k=1024, seed=0)`; each exposes `update(value)`, `estimate()`, and `stored_count` (property). Integer stream inputs. The HLL count is allocated registers; KMV and exact count retained keys. These are not comparable byte counts. The benchmark separately measures Python traced peak allocations, excluding input generation; it is not RSS or full deep object size. Timing excludes initialization and query (query recorded separately). Seeds vary across trials; BLAKE2b is a deterministic 64-bit practical hash, not a proof of independent continuous hashing. Hash time is not constant for arbitrary-length integers. HLL uses small-range correction but omits large-range correction; avoid near-saturation workloads. KMV returns exact hash cardinality only when fewer than k retained values exist. Smoke tests are not statistical proof. The CSV is a local smoke run, not the team's official experiment.

References: Flajolet et al. (2007), HyperLogLog: the analysis of a near-optimal cardinality estimation algorithm; Beyer et al. (2007), On synopses for distinct-value estimation under multiset operations, DOI 10.1145/1247480.1247504.

Integration: repository README indicates an existing exact counter. Reuse that counter if required; these files are standalone and have not been tested against the team's experiment harness. Off-the-shelf comparison required for final scope is not included. Confirm parameters and adapter API with experiment owner before merging.
