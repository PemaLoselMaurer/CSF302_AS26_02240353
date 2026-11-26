"""CSF302 Assignment 3 - Part C timing experiments.

python benchmark.py   -> writes results.json (used by plots.py and the report)
Timings are the median of REPS runs, each on a fresh copy of the same input.
The default recursion limit (1000) is left unchanged for the main experiment,
so a RecursionError is recorded as a result ("CRASH"), as the brief asks.
"""

import json
import random
import statistics
import sys
import threading
import time

from sorts import quicksort_basic, quicksort_improved

REPS = 3
SIZES = [1000 * 2 ** k for k in range(7)]          # 1k .. 64k
CUTOFFS = [1, 4, 8, 16, 32, 64]


def make_input(kind, n, rng):
    if kind == "random":
        return [rng.randint(0, 10 ** 6) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "dups":
        return [rng.randint(0, 9) for _ in range(n)]
    raise ValueError(kind)


def time_sort(fn, data, reps=REPS):
    """Median seconds over `reps` runs, or the string 'CRASH'."""
    times = []
    for _ in range(reps):
        a = list(data)
        t0 = time.perf_counter()
        try:
            fn(a)
        except RecursionError:
            return "CRASH"
        times.append(time.perf_counter() - t0)
        if fn is not sorted:            # sorted() returns a new list
            assert all(a[i] <= a[i + 1] for i in range(len(a) - 1))
    return statistics.median(times)



def main():
    rng = random.Random(2026)
    res = {"sizes": SIZES, "main": {}, "cutoff": {}, "vs_sorted": {},
           "basic_sorted_deep": {},
           "python": sys.version.split()[0],
           "recursion_limit": sys.getrecursionlimit()}

    # C.1 - both sorts, three input types, n = 1k..64k
    for kind in ["random", "sorted", "dups"]:
        for name, fn in [("basic", quicksort_basic),
                         ("improved", quicksort_improved),
                         ("sorted()", sorted)]:
            row = {}
            crashed = False
            for n in SIZES:
                data = make_input(kind, n, rng)
                if crashed:            # bigger n cannot do better
                    row[n] = "CRASH"
                    continue
                t = time_sort(fn, data)
                row[n] = t
                crashed = t == "CRASH"
                print(kind, name, n, t, flush=True)
            res["main"].setdefault(kind, {})[name] = row

    # C.3 - cutoff sweep, n = 100,000 random
    # Timings at this size are noisy (+/-10%), so: 3 different random lists,
    # 5 rounds each, cutoffs in shuffled order every round (spreads machine
    # drift evenly), and the median of the 15 runs per cutoff is reported.
    samples = {c: [] for c in CUTOFFS}
    for _ in range(3):
        data = make_input("random", 100_000, rng)
        for _ in range(5):
            order = CUTOFFS[:]
            rng.shuffle(order)
            for c in order:
                a = list(data)
                t0 = time.perf_counter()
                quicksort_improved(a, cutoff=c)
                samples[c].append(time.perf_counter() - t0)
    for c in CUTOFFS:
        res["cutoff"][c] = statistics.median(samples[c])
        print("cutoff", c, res["cutoff"][c], flush=True)
    best = min(res["cutoff"], key=res["cutoff"].get)
    res["best_cutoff"] = best

    # C.4 - best version vs sorted(), n = 100,000, each input type
    for kind in ["random", "sorted", "dups"]:
        d = make_input(kind, 100_000, rng)
        res["vs_sorted"][kind] = {
            "improved": time_sort(lambda a: quicksort_improved(a, cutoff=best), d, reps=5),
            "sorted()": time_sort(sorted, d, reps=5),
        }
        print("vs", kind, res["vs_sorted"][kind], flush=True)

    # Supplement: basic quicksort on sorted input with the recursion limit
    # raised (big thread stack) to show the Theta(n^2) growth it would have.
    def deep():
        sys.setrecursionlimit(100_000)
        for n in [1000, 2000, 4000, 8000, 16000]:
            res["basic_sorted_deep"][n] = time_sort(quicksort_basic, list(range(n)), reps=1)
            print("deep", n, res["basic_sorted_deep"][n], flush=True)
        sys.setrecursionlimit(1000)
    threading.stack_size(512 * 1024 * 1024)
    t = threading.Thread(target=deep)
    t.start()
    t.join()


    with open("results.json", "w") as f:
        json.dump(res, f, indent=2)


if __name__ == "__main__":
    main()
