import argparse, csv, random, time, tracemalloc, sys
from baselines import ExactCounter, HyperLogLog, KMV

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--m', type=int, default=100000)
    p.add_argument('--distinct', type=int, default=10000)
    p.add_argument('--b', type=int, default=10)
    p.add_argument('--k', type=int, default=1024)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--trials', type=int, default=3)
    a = p.parse_args()
    if not 1 <= a.distinct <= a.m or a.trials < 1: p.error('require 1 <= distinct <= m and trials >= 1')
    writer = csv.writer(sys.stdout)
    writer.writerow(['trial','seed','algorithm','m','F0','b','k','estimate','relative_error','update_seconds','query_seconds','peak_traced_bytes','stored_count'])
    for t in range(a.trials):
        seed = a.seed+t; rng = random.Random(seed)
        stream = list(range(a.distinct)) + [rng.randrange(a.distinct) for _ in range(a.m-a.distinct)]
        rng.shuffle(stream)
        truth = len(set(stream)); assert truth == a.distinct
        for name, factory in [('exact', ExactCounter), ('hll', lambda: HyperLogLog(a.b,seed)), ('kmv', lambda: KMV(a.k,seed))]:
            x = factory(); start = time.perf_counter()
            for v in stream: x.update(v)
            elapsed = time.perf_counter()-start
            start = time.perf_counter(); est = x.estimate(); query = time.perf_counter()-start
            # Separate memory pass avoids tracemalloc overhead in timing.
            tracemalloc.start()
            y = factory()
            for v in stream: y.update(v)
            _, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
            writer.writerow([t,seed,name,a.m,truth,a.b,a.k,est,abs(est-truth)/truth,elapsed,query,peak,x.stored_count])

if __name__ == '__main__': main()
