# =============================================================================
# CSF302 Lab 5 - Q2: Counting Sort and Radix Sort
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. stable counting sort for integers in [0, k]
2. LSD radix sort (counting sort per digit), base 10 and base 256
3. compare both radix sorts and counting sort with Lab 1 merge sort
4. n = 100 000 fixed, k = 10, 10^3, 10^5, 10^7 (counting sort)
5. k = 10^9 fixed, n = 10 000 .. 1 000 000 (radix sorts vs merge sort)
6. plots + when do linear sorts win / lose
7. stability check with (key, original index) pairs
"""

import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(353)
REPEATS_353 = 3


# ---------------------------------------------------------------------------
# merge sort from Lab 1 (unchanged)
# ---------------------------------------------------------------------------
def merge_353(left_353, right_353):
    result_353 = []
    i_353 = j_353 = 0
    while i_353 < len(left_353) and j_353 < len(right_353):
        if left_353[i_353] <= right_353[j_353]:
            result_353.append(left_353[i_353])
            i_353 += 1
        else:
            result_353.append(right_353[j_353])
            j_353 += 1
    result_353.extend(left_353[i_353:])
    result_353.extend(right_353[j_353:])
    return result_353


def merge_sort_353(arr_353):
    if len(arr_353) <= 1:
        return arr_353.copy()
    mid_353 = len(arr_353) // 2
    left_353 = merge_sort_353(arr_353[:mid_353])
    right_353 = merge_sort_353(arr_353[mid_353:])
    return merge_353(left_353, right_353)


# ---------------------------------------------------------------------------
# 1. stable counting sort, keys in [0, k]
#    key_353 lets us sort records (e.g. (key, index) pairs) by one field.
# ---------------------------------------------------------------------------
def counting_sort_353(a_353, k_353, key_353=None):
    count_353 = [0] * (k_353 + 1)
    if key_353 is None:
        for x_353 in a_353:
            count_353[x_353] += 1
    else:
        for x_353 in a_353:
            count_353[key_353(x_353)] += 1
    # prefix sums: count[v] = number of keys <= v
    total_353 = 0
    for v_353 in range(k_353 + 1):
        total_353 += count_353[v_353]
        count_353[v_353] = total_353
    out_353 = [None] * len(a_353)
    # walk right-to-left so equal keys keep their order -> stable
    if key_353 is None:
        for x_353 in reversed(a_353):
            count_353[x_353] -= 1
            out_353[count_353[x_353]] = x_353
    else:
        for x_353 in reversed(a_353):
            kx_353 = key_353(x_353)
            count_353[kx_353] -= 1
            out_353[count_353[kx_353]] = x_353
    return out_353


# ---------------------------------------------------------------------------
# 2. LSD radix sort: one stable counting-sort pass per digit
# ---------------------------------------------------------------------------
def radix_sort_353(a_353, base_353=10):
    if not a_353:
        return []
    out_353 = list(a_353)
    max_353 = max(out_353)
    exp_353 = 1
    while max_353 // exp_353 > 0:
        # counting sort on digit (x // exp) % base, digits are in [0, base-1]
        out_353 = counting_sort_353(
            out_353, base_353 - 1,
            key_353=lambda x_353, e_353=exp_353: (x_353 // e_353) % base_353)
        exp_353 *= base_353
    return out_353


def radix10_353(a_353):
    return radix_sort_353(a_353, 10)


def radix256_353(a_353):
    return radix_sort_353(a_353, 256)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def median_time_353(fn_353, data_353):
    ts_353 = []
    for _ in range(REPEATS_353):
        t0_353 = time.perf_counter()
        fn_353(data_353)
        ts_353.append(time.perf_counter() - t0_353)
    ts_353.sort()
    return ts_353[len(ts_353) // 2]


def correctness_353():
    print("Correctness check against sorted()")
    ok_353 = True
    for _ in range(300):
        n_353 = random.randint(0, 300)
        k_353 = random.choice([1, 9, 255, 1000, 10**6, 10**9])
        a_353 = [random.randint(0, k_353) for _ in range(n_353)]
        s_353 = sorted(a_353)
        if k_353 <= 10**6:
            ok_353 &= counting_sort_353(a_353, k_353) == s_353
        ok_353 &= radix10_353(a_353) == s_353
        ok_353 &= radix256_353(a_353) == s_353
        ok_353 &= merge_sort_353(a_353) == s_353
    print(f"  counting, radix-10, radix-256, merge sort all correct: {ok_353}\n")


# ---------------------------------------------------------------------------
# 7. stability
# ---------------------------------------------------------------------------
def stability_353():
    print("Q2.7 Stability check: sort (key, original index) pairs by key only")
    keys_353 = [random.randint(0, 5) for _ in range(15)]
    pairs_353 = [(k_353, i_353) for i_353, k_353 in enumerate(keys_353)]
    out_353 = counting_sort_353(pairs_353, 5, key_353=lambda p_353: p_353[0])
    print("  input :", pairs_353)
    print("  output:", out_353)
    stable_353 = all(out_353[i_353][0] < out_353[i_353 + 1][0] or
                     (out_353[i_353][0] == out_353[i_353 + 1][0] and
                      out_353[i_353][1] < out_353[i_353 + 1][1])
                     for i_353 in range(len(out_353) - 1))
    # bigger test
    big_353 = [(random.randint(0, 50), i_353) for i_353 in range(100000)]
    out_353 = counting_sort_353(big_353, 50, key_353=lambda p_353: p_353[0])
    stable_353 &= out_353 == sorted(big_353)    # sorted by (key, index) == stable
    print(f"  equal keys keep original index order (15 pairs + 100 000 pairs): "
          f"{stable_353}\n")


# ---------------------------------------------------------------------------
# 3 + 4. n fixed = 100 000, vary k
# ---------------------------------------------------------------------------
def vary_k_353():
    n_353 = 100_000
    ks_353 = [10, 10**3, 10**5, 10**7]
    print(f"Q2.3/Q2.4  n = {n_353} fixed, vary k (median of {REPEATS_353}, seconds)")
    print(f"{'k':>10} {'counting':>10} {'radix10':>10} {'radix256':>10} {'merge':>10}")
    res_353 = {name_353: [] for name_353 in ["counting", "radix10", "radix256", "merge"]}
    for k_353 in ks_353:
        a_353 = [random.randint(0, k_353) for _ in range(n_353)]
        tc_353 = median_time_353(lambda d_353: counting_sort_353(d_353, k_353), a_353)
        t10_353 = median_time_353(radix10_353, a_353)
        t256_353 = median_time_353(radix256_353, a_353)
        tm_353 = median_time_353(merge_sort_353, a_353)
        for name_353, t_353 in zip(res_353, [tc_353, t10_353, t256_353, tm_353]):
            res_353[name_353].append(t_353)
        print(f"{k_353:>10} {tc_353:>10.4f} {t10_353:>10.4f} {t256_353:>10.4f} {tm_353:>10.4f}")
    print()
    return ks_353, res_353


# ---------------------------------------------------------------------------
# 5. k fixed = 10^9, vary n
# ---------------------------------------------------------------------------
def vary_n_353():
    k_353 = 10**9
    ns_353 = [10_000, 30_000, 100_000, 300_000, 1_000_000]
    print(f"Q2.5  k = 10^9 fixed, vary n (median of {REPEATS_353}, seconds)")
    print("  (counting sort would need a 10^9-entry count array ~ 8 GB: not run)")
    print(f"{'n':>10} {'radix10':>10} {'radix256':>10} {'merge':>10} "
          f"{'r10/n us':>9} {'r256/n us':>10} {'merge/(n lg n) ns':>18}")
    import math
    res_353 = {name_353: [] for name_353 in ["radix10", "radix256", "merge"]}
    for n_353 in ns_353:
        a_353 = [random.randint(0, k_353) for _ in range(n_353)]
        t10_353 = median_time_353(radix10_353, a_353)
        t256_353 = median_time_353(radix256_353, a_353)
        tm_353 = median_time_353(merge_sort_353, a_353)
        for name_353, t_353 in zip(res_353, [t10_353, t256_353, tm_353]):
            res_353[name_353].append(t_353)
        print(f"{n_353:>10} {t10_353:>10.4f} {t256_353:>10.4f} {tm_353:>10.4f} "
              f"{t10_353 / n_353 * 1e6:>9.3f} {t256_353 / n_353 * 1e6:>10.3f} "
              f"{tm_353 / (n_353 * math.log2(n_353)) * 1e9:>18.1f}", flush=True)
    print()
    return ns_353, res_353


def plot_353(ks_353, rk_353, ns_353, rn_353):
    fig_353, ax_353 = plt.subplots(1, 2, figsize=(13, 5))
    for name_353, ts_353 in rk_353.items():
        ax_353[0].loglog(ks_353, ts_353, "o-", label=name_353)
    ax_353[0].set_xlabel("key range k")
    ax_353[0].set_ylabel("time (s)")
    ax_353[0].set_title("n = 100 000, vary k")
    for name_353, ts_353 in rn_353.items():
        ax_353[1].loglog(ns_353, ts_353, "o-", label=name_353)
    ax_353[1].set_xlabel("n")
    ax_353[1].set_ylabel("time (s)")
    ax_353[1].set_title("k = 10^9, vary n")
    for a_353 in ax_353:
        a_353.grid(True, which="both", alpha=0.3)
        a_353.legend()
    fig_353.suptitle("Lab 5 Q2: linear-time sorts vs merge sort (log-log) - 353")
    fig_353.tight_layout()
    fig_353.savefig("linear_sorts_353.png", dpi=120)
    print("Saved plot: linear_sorts_353.png")


def main_353():
    correctness_353()
    stability_353()
    ks_353, rk_353 = vary_k_353()
    ns_353, rn_353 = vary_n_353()
    plot_353(ks_353, rk_353, ns_353, rn_353)


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Correctness: all four sorts match sorted() on 300 random arrays; the
# stability test sorts (key, index) pairs by key only and the output equals
# sorted() on the full pair, i.e. equal keys kept their original index order
# (also visible in the printed 15-pair example: (2,1),(2,3),(2,7),...).
#
# Timings measured on my laptop (Intel Core i7-12700H, Python 3.10, Linux),
# median of 3 runs.
# n = 100 000 fixed, vary k (median of 3, seconds):
#          k   counting    radix10   radix256      merge
#         10     0.0103     0.0340     0.0175     0.1654
#       1000     0.0098     0.0717     0.0382     0.1835
#     100000     0.0185     0.0965     0.0615     0.1869
#   10000000     0.5796     0.1421     0.0579     0.1822
#
# k = 10^9 fixed, vary n (median of 3, seconds):
#          n    radix10   radix256      merge
#      10000     0.0145     0.0071     0.0141
#      30000     0.0447     0.0201     0.0462
#     100000     0.1690     0.0780     0.1807
#     300000     0.6284     0.2977     0.6171
#    1000000     2.8748     1.2532     2.3896
#
# Theory: counting sort Theta(n + k); radix sort Theta(d (n + b)) with
# d = ceil(log_b(k+1)) digits; merge sort Theta(n log n).
#
# Counting sort: for k <= 10^5 (k <= n) the n term dominates and it is the
# fastest sort by far (0.01-0.02 s, 10-18x faster than merge sort). At
# k = 10^7 = 100 n the Theta(k) work of allocating and prefix-summing a
# 10^7-entry count array dominates: 0.58 s, 3.2x SLOWER than merge sort.
# Time jumps ~31x from k = 10^5 to 10^7, matching the 100x growth in k once
# k >> n. At k = 10^9 it is not usable at all (8 GB count array).
#
# Radix sort: the cost is (number of digit passes) x n. The number of passes
# is the number of digits of the largest key: base 10 needs up to 2, 4, 6, 8
# passes for k = 10, 10^3, 10^5, 10^7 and 9-10 for k = 10^9; base 256 needs
# only 1, 2, 3, 3 and 4. That is why base 256 is always ~2x faster than
# base 10 here, and why radix-10 time grows with k while radix-256 time
# barely moves from k = 10^5 to 10^7 (same 3 passes).
# Base 256 at k = 10^9 needs only 4 passes, so it beats merge sort at every n
# (1.25 s vs 2.39 s at n = 10^6). Base 10 needs ~9 passes, so it is only on
# par with merge sort (a little slower at n = 10^6): log2(n) is 13-20 for these n, which is close to the
# 9 passes x (bigger constant per pass) of radix-10.
#
# Growth with n: radix time per element should be constant, but it rises
# from ~0.7 to ~1.25 microseconds (base 256) between n = 10^4 and 10^6.
# The extra cost is memory: every pass allocates a new n-element output list
# and calls a key lambda per element, and at n = 10^6 these lists no longer
# fit in cache; Python's garbage collector also runs more often. Merge sort
# shows the same effect (its time / (n log2 n) rises from 104 to 120 ns).
# So both curves follow their theoretical slope on the log-log plot, with
# the same memory-hierarchy drift on top.
#
# When the linear sorts WIN: integer keys with a small range (k = O(n)) for
# counting sort, or keys with few digits in a large base for radix sort.
# When they LOSE: k much larger than n (counting sort's Theta(k) term), small
# bases with many digits (radix-10 at k = 10^9 = 10 passes), non-integer
# keys, or when memory for the count array / extra output lists matters.
# Merge sort's cost does not depend on k at all (0.17-0.19 s for every k).
# =============================================================================
