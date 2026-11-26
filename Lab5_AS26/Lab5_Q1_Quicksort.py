# =============================================================================
# CSF302 Lab 5 - Q1: Quicksort Variants
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. Lomuto partition (pivot = last element)
2. Hoare partition (pivot = first element, as in CLRS)
3. Randomised quicksort (random pivot, Lomuto partition)
4. Three-way quicksort (Dutch national flag, random pivot)
5. Comparisons + time on random / sorted / reverse / many-duplicates (0..9)
6. n = 1000, 2000, 4000, 8000, 16000
7. Recurse on the smaller side, loop on the larger side (stack depth O(log n))
8. Tables + analysis
Every sort returns the number of key comparisons it made.
"""

import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEED_353 = 353
REPEATS_353 = 3
SIZES_353 = [1000, 2000, 4000, 8000, 16000]
rng_353 = random.Random(SEED_353)


# ---------------------------------------------------------------------------
# 1. Lomuto
# ---------------------------------------------------------------------------
def lomuto_partition_353(a_353, lo_353, hi_353):
    pivot_353 = a_353[hi_353]
    i_353 = lo_353 - 1
    for j_353 in range(lo_353, hi_353):
        if a_353[j_353] <= pivot_353:
            i_353 += 1
            a_353[i_353], a_353[j_353] = a_353[j_353], a_353[i_353]
    a_353[i_353 + 1], a_353[hi_353] = a_353[hi_353], a_353[i_353 + 1]
    return i_353 + 1, hi_353 - lo_353          # pivot index, comparisons made


def quicksort_lomuto_353(a_353):
    comps_353 = 0

    def sort_353(lo_353, hi_353):
        nonlocal comps_353
        while lo_353 < hi_353:
            p_353, c_353 = lomuto_partition_353(a_353, lo_353, hi_353)
            comps_353 += c_353
            if p_353 - lo_353 < hi_353 - p_353:          # left side smaller
                sort_353(lo_353, p_353 - 1)
                lo_353 = p_353 + 1
            else:
                sort_353(p_353 + 1, hi_353)
                hi_353 = p_353 - 1

    sort_353(0, len(a_353) - 1)
    return comps_353


# ---------------------------------------------------------------------------
# 2. Hoare
# ---------------------------------------------------------------------------
def quicksort_hoare_353(a_353):
    comps_353 = 0

    def partition_353(lo_353, hi_353):
        nonlocal comps_353
        pivot_353 = a_353[lo_353]
        i_353 = lo_353 - 1
        j_353 = hi_353 + 1
        while True:
            j_353 -= 1
            comps_353 += 1
            while a_353[j_353] > pivot_353:
                j_353 -= 1
                comps_353 += 1
            i_353 += 1
            comps_353 += 1
            while a_353[i_353] < pivot_353:
                i_353 += 1
                comps_353 += 1
            if i_353 < j_353:
                a_353[i_353], a_353[j_353] = a_353[j_353], a_353[i_353]
            else:
                return j_353

    def sort_353(lo_353, hi_353):
        while lo_353 < hi_353:
            p_353 = partition_353(lo_353, hi_353)    # [lo..p] and [p+1..hi]
            if p_353 - lo_353 < hi_353 - p_353:
                sort_353(lo_353, p_353)
                lo_353 = p_353 + 1
            else:
                sort_353(p_353 + 1, hi_353)
                hi_353 = p_353

    sort_353(0, len(a_353) - 1)
    return comps_353


# ---------------------------------------------------------------------------
# 3. Randomised (random pivot moved to the end, then Lomuto)
# ---------------------------------------------------------------------------
def quicksort_random_353(a_353, r_353=None):
    r_353 = r_353 or random.Random(SEED_353)
    comps_353 = 0

    def sort_353(lo_353, hi_353):
        nonlocal comps_353
        while lo_353 < hi_353:
            k_353 = r_353.randint(lo_353, hi_353)
            a_353[k_353], a_353[hi_353] = a_353[hi_353], a_353[k_353]
            p_353, c_353 = lomuto_partition_353(a_353, lo_353, hi_353)
            comps_353 += c_353
            if p_353 - lo_353 < hi_353 - p_353:
                sort_353(lo_353, p_353 - 1)
                lo_353 = p_353 + 1
            else:
                sort_353(p_353 + 1, hi_353)
                hi_353 = p_353 - 1

    sort_353(0, len(a_353) - 1)
    return comps_353


# ---------------------------------------------------------------------------
# 4. Three-way (Dutch national flag): < pivot | == pivot | > pivot
# ---------------------------------------------------------------------------
def quicksort_3way_353(a_353, r_353=None):
    r_353 = r_353 or random.Random(SEED_353)
    comps_353 = 0

    def sort_353(lo_353, hi_353):
        nonlocal comps_353
        while lo_353 < hi_353:
            pivot_353 = a_353[r_353.randint(lo_353, hi_353)]
            lt_353, i_353, gt_353 = lo_353, lo_353, hi_353
            while i_353 <= gt_353:
                x_353 = a_353[i_353]
                comps_353 += 1
                if x_353 < pivot_353:
                    a_353[lt_353], a_353[i_353] = x_353, a_353[lt_353]
                    lt_353 += 1
                    i_353 += 1
                else:
                    comps_353 += 1
                    if x_353 > pivot_353:
                        a_353[gt_353], a_353[i_353] = x_353, a_353[gt_353]
                        gt_353 -= 1
                    else:
                        i_353 += 1
            # a[lo..lt-1] < pivot, a[lt..gt] == pivot, a[gt+1..hi] > pivot
            if lt_353 - lo_353 < hi_353 - gt_353:
                sort_353(lo_353, lt_353 - 1)
                lo_353 = gt_353 + 1
            else:
                sort_353(gt_353 + 1, hi_353)
                hi_353 = lt_353 - 1

    sort_353(0, len(a_353) - 1)
    return comps_353


VARIANTS_353 = {
    "Lomuto": quicksort_lomuto_353,
    "Hoare": quicksort_hoare_353,
    "Random": quicksort_random_353,
    "3-way": quicksort_3way_353,
}


# ---------------------------------------------------------------------------
# input generators
# ---------------------------------------------------------------------------
def make_input_353(kind_353, n_353):
    if kind_353 == "random":
        return [rng_353.randint(0, 10**9) for _ in range(n_353)]
    if kind_353 == "sorted":
        return list(range(n_353))
    if kind_353 == "reverse":
        return list(range(n_353, 0, -1))
    if kind_353 == "dupes":
        return [rng_353.randint(0, 9) for _ in range(n_353)]
    raise ValueError(kind_353)


KINDS_353 = ["random", "sorted", "reverse", "dupes"]


def correctness_353():
    print("Correctness check against sorted() on small inputs")
    ok_353 = True
    r_353 = random.Random(1)
    for _ in range(500):
        n_353 = r_353.randint(0, 60)
        base_353 = [r_353.randint(-5, 5) if r_353.random() < 0.5 else
                    r_353.randint(-1000, 1000) for _ in range(n_353)]
        for name_353, fn_353 in VARIANTS_353.items():
            arr_353 = base_353[:]
            fn_353(arr_353)
            ok_353 &= arr_353 == sorted(base_353)
    for kind_353 in KINDS_353:
        base_353 = make_input_353(kind_353, 3000)
        for fn_353 in VARIANTS_353.values():
            arr_353 = base_353[:]
            fn_353(arr_353)
            ok_353 &= arr_353 == sorted(base_353)
    print(f"  all 4 variants correct on 500 random small arrays + 4 large inputs: {ok_353}\n")


def benchmark_353():
    comps_353 = {}
    times_353 = {}
    for kind_353 in KINDS_353:
        for n_353 in SIZES_353:
            base_353 = make_input_353(kind_353, n_353)       # outside timing
            for name_353, fn_353 in VARIANTS_353.items():
                ts_353, cs_353 = [], []
                for rep_353 in range(REPEATS_353):
                    arr_353 = base_353[:]
                    t0_353 = time.perf_counter()
                    c_353 = fn_353(arr_353)
                    ts_353.append(time.perf_counter() - t0_353)
                    cs_353.append(c_353)
                ts_353.sort()
                times_353[(kind_353, n_353, name_353)] = ts_353[len(ts_353) // 2]
                comps_353[(kind_353, n_353, name_353)] = sum(cs_353) / len(cs_353)
            print(f"  done {kind_353:>7} n={n_353}", flush=True)
    return comps_353, times_353


def print_tables_353(comps_353, times_353):
    names_353 = list(VARIANTS_353)
    for kind_353 in KINDS_353:
        print(f"\nInput: {kind_353.upper()}")
        print(f"{'n':>6} | " + " ".join(f"{nm_353 + ' cmp':>13}" for nm_353 in names_353)
              + " | " + " ".join(f"{nm_353 + ' s':>10}" for nm_353 in names_353))
        for n_353 in SIZES_353:
            print(f"{n_353:>6} | " + " ".join(
                f"{comps_353[(kind_353, n_353, nm_353)]:>13.0f}" for nm_353 in names_353)
                + " | " + " ".join(
                f"{times_353[(kind_353, n_353, nm_353)]:>10.4f}" for nm_353 in names_353))
    print("\nComparisons / (n log2 n) at n = 16000  (~1.4 is good, large = quadratic)")
    import math
    n_353 = SIZES_353[-1]
    print(f"{'input':>8} " + " ".join(f"{nm_353:>9}" for nm_353 in names_353))
    for kind_353 in KINDS_353:
        print(f"{kind_353:>8} " + " ".join(
            f"{comps_353[(kind_353, n_353, nm_353)] / (n_353 * math.log2(n_353)):>9.2f}"
            for nm_353 in names_353))


def plot_353(comps_353, times_353):
    fig_353, axes_353 = plt.subplots(2, 4, figsize=(18, 8))
    for col_353, kind_353 in enumerate(KINDS_353):
        for nm_353 in VARIANTS_353:
            axes_353[0][col_353].loglog(SIZES_353, [comps_353[(kind_353, n_353, nm_353)]
                                                    for n_353 in SIZES_353], "o-", label=nm_353)
            axes_353[1][col_353].loglog(SIZES_353, [times_353[(kind_353, n_353, nm_353)]
                                                    for n_353 in SIZES_353], "o-", label=nm_353)
        axes_353[0][col_353].set_title(f"{kind_353}: comparisons")
        axes_353[1][col_353].set_title(f"{kind_353}: time (s)")
        for r_353 in range(2):
            axes_353[r_353][col_353].set_xlabel("n")
            axes_353[r_353][col_353].grid(True, which="both", alpha=0.3)
            axes_353[r_353][col_353].legend(fontsize=8)
    fig_353.suptitle("Lab 5 Q1: quicksort variants (log-log) - 353")
    fig_353.tight_layout()
    fig_353.savefig("quicksort_variants_353.png", dpi=110)
    print("\nSaved plot: quicksort_variants_353.png")


def main_353():
    correctness_353()
    print(f"Benchmark: median time of {REPEATS_353} runs, mean comparisons")
    comps_353, times_353 = benchmark_353()
    print_tables_353(comps_353, times_353)
    plot_353(comps_353, times_353)


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Timings measured on my laptop (Intel Core i7-12700H, Python 3.10, Linux),
# median of 3 runs.
# Results (median time of 3 runs, mean comparisons). Full tables are in
# Lab5_Q1_output.txt; n = 16 000 row:
#
#   input     Lomuto cmp   Hoare cmp   Random cmp   3-way cmp | Lomuto s Hoare s Random s 3-way s
#   random        268 972     349 876      261 688     398 973 |  0.0150  0.0193  0.0216  0.0309
#   sorted    127 992 000 128 023 998      275 267     434 789 |  7.5122  4.5405  0.0178  0.0288
#   reverse   127 992 000 128 031 998      264 357     409 074 |  5.1547  4.5695  0.0186  0.0281
#   dupes      12 860 388     264 387   12 850 770      77 982 |  0.7709  0.0158  0.7617  0.0041
#
#   comparisons / (n log2 n) at n = 16 000:
#   input     Lomuto  Hoare  Random  3-way
#   random      1.20   1.57    1.17   1.79
#   sorted    572.79 572.94    1.23   1.95
#   reverse   572.79 572.97    1.18   1.83
#   dupes      57.55   1.18   57.51   0.35
#
# Which variant degrades to Theta(n^2), and why
#
# * Lomuto (last-element pivot) on SORTED and REVERSE input: the pivot is
#   always the max (sorted) or the min (reverse), so one side of every
#   partition is empty and the other has n-1 elements. The comparisons are
#   (n-1)+(n-2)+...+1 = n(n-1)/2 exactly: 499 500 for n = 1000 and
#   127 992 000 for n = 16 000. Doubling n multiplies comparisons by 4 and
#   time by ~4 (1.89 s -> 7.51 s), i.e. quadratic.
#
# * Hoare (first-element pivot) on SORTED and REVERSE input: same problem -
#   the first element is the min (sorted) or max (reverse), so the split is
#   1 : n-1 every time. ~n^2/2 comparisons (128 023 998 at n = 16 000).
#
# * Lomuto AND Randomised on MANY DUPLICATES (keys 0..9): Lomuto sends every
#   key equal to the pivot to the left side, so a block of m equal keys is
#   split m-1 : 0 again and again -> Theta(m^2) per block. With 10 values each
#   block has m = n/10 keys, so the cost is about 10 * (n/10)^2 / 2 = n^2/20:
#   12.8 million comparisons at n = 16 000 (n^2/20 = 12.8 M). A random pivot
#   does not help because the problem is the equal keys, not the pivot choice.
#   Comparisons x4 per doubling of n -> quadratic.
#
# * Hoare is fine on duplicates: both scans stop on keys EQUAL to the pivot,
#   so equal keys are swapped to both sides and the split stays balanced
#   (1.18 n log2 n comparisons).
#
# * Randomised quicksort is Theta(n log n) expected on random, sorted and
#   reverse input (~1.2 n log2 n comparisons, close to the theoretical
#   2 n ln n = 1.39 n log2 n), because no fixed input can force bad pivots.
#
# * Three-way quicksort (random pivot) never degrades. On duplicates it is
#   the best of all: once a value is chosen as pivot, every copy of it is
#   placed in the middle band and never touched again, so with only 10
#   distinct keys it finishes in about 10 partition levels -> Theta(n)
#   (0.35 n log2 n comparisons, 0.004 s). On distinct keys it makes ~1.5x the
#   comparisons of Lomuto because each element may be compared twice (< and >).
#
# On random input all four are Theta(n log n): comparisons / (n log2 n) stays
# constant (1.2-1.8) as n grows and the times roughly double per doubling.
# Recursing on the smaller side and looping on the larger keeps the stack
# depth O(log n), so even the n^2/2 cases at n = 16 000 ran without hitting
# Python's recursion limit.
# =============================================================================
