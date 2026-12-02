"""Run a small local timing and allocation benchmark for the baseline estimators."""

import argparse
import csv
import random
import sys
import time
import tracemalloc

from estimators.exact import ExactSet
from estimators.hyperloglog import HyperLogLog
from estimators.kmv import KMV


def stored_count(estimator) -> int:
    """Return the implementation's current retained-state count for diagnostics."""
    stats = estimator.stats()
    return stats.get("stored", stats.get("registers", 0))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--m", type=int, default=100_000)
    parser.add_argument("--distinct", type=int, default=10_000)
    parser.add_argument("--b", type=int, default=10)
    parser.add_argument("--k", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--trials", type=int, default=3)
    args = parser.parse_args()
    if not 1 <= args.distinct <= args.m or args.trials < 1:
        parser.error("require 1 <= distinct <= m and trials >= 1")

    writer = csv.writer(sys.stdout)
    writer.writerow(["trial", "seed", "algorithm", "m", "F0", "b", "k", "estimate", "relative_error", "update_seconds", "query_seconds", "peak_traced_bytes", "stored_count"])
    for trial in range(args.trials):
        seed = args.seed + trial
        rng = random.Random(seed)
        stream = list(range(args.distinct))
        stream.extend(rng.randrange(args.distinct) for _ in range(args.m - args.distinct))
        rng.shuffle(stream)
        truth = len(set(stream))
        factories = [("exact", ExactSet), ("hll", lambda: HyperLogLog(b=args.b, seed=seed)), ("kmv", lambda: KMV(k=args.k, seed=seed))]
        for name, factory in factories:
            estimator = factory()
            started = time.perf_counter()
            for value in stream:
                estimator.add(value)
            update_seconds = time.perf_counter() - started
            started = time.perf_counter()
            estimate = estimator.estimate()
            query_seconds = time.perf_counter() - started

            tracemalloc.start()
            measured = factory()
            for value in stream:
                measured.add(value)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            writer.writerow([trial, seed, name, args.m, truth, args.b, args.k, estimate, abs(estimate - truth) / truth, update_seconds, query_seconds, peak, stored_count(estimator)])


if __name__ == "__main__":
    main()
