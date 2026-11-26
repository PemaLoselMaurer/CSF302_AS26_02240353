# =============================================================================
# CSF302 Lab 6 - Q1: Rod Cutting
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
Price table p[1..10] = 1 5 8 9 10 17 17 20 24 30, extended with p[i] = 3i
for i > 10.
1. naive recursion   2. top-down memoised   3. bottom-up tabulated
4. n = 1..10: max revenue + the piece lengths
5. n = 5, 10, 15, 20, 25: count calls and measure time
6. table + explanation
"""

import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_PRICES_353 = [0, 1, 5, 8, 9, 10, 17, 17, 20, 24, 30]   # index = length
REPEATS_353 = 3
calls_353 = 0


def price_table_353(n_353):
    p_353 = BASE_PRICES_353[:]
    for i_353 in range(11, n_353 + 1):
        p_353.append(3 * i_353)
    return p_353


# ---------------------------------------------------------------------------
# 1. naive recursion: r(n) = max_{1<=i<=n} p[i] + r(n-i)
# ---------------------------------------------------------------------------
def cut_rod_naive_353(p_353, n_353):
    global calls_353
    calls_353 += 1
    if n_353 == 0:
        return 0
    best_353 = float("-inf")
    for i_353 in range(1, n_353 + 1):
        best_353 = max(best_353, p_353[i_353] + cut_rod_naive_353(p_353, n_353 - i_353))
    return best_353


# ---------------------------------------------------------------------------
# 2. top-down with memo
# ---------------------------------------------------------------------------
def cut_rod_memo_353(p_353, n_353):
    memo_353 = [None] * (n_353 + 1)

    def aux_353(k_353):
        global calls_353
        calls_353 += 1
        if memo_353[k_353] is not None:
            return memo_353[k_353]
        if k_353 == 0:
            best_353 = 0
        else:
            best_353 = float("-inf")
            for i_353 in range(1, k_353 + 1):
                best_353 = max(best_353, p_353[i_353] + aux_353(k_353 - i_353))
        memo_353[k_353] = best_353
        return best_353

    return aux_353(n_353)


# ---------------------------------------------------------------------------
# 3. bottom-up; s[j] = size of the first piece in an optimal cut of length j
# ---------------------------------------------------------------------------
inner_steps_353 = 0


def cut_rod_bottom_up_353(p_353, n_353):
    global inner_steps_353
    r_353 = [0] * (n_353 + 1)
    s_353 = [0] * (n_353 + 1)
    for j_353 in range(1, n_353 + 1):
        best_353 = float("-inf")
        for i_353 in range(1, j_353 + 1):
            inner_steps_353 += 1
            if p_353[i_353] + r_353[j_353 - i_353] > best_353:
                best_353 = p_353[i_353] + r_353[j_353 - i_353]
                s_353[j_353] = i_353
        r_353[j_353] = best_353
    return r_353, s_353


def pieces_353(s_353, n_353):
    out_353 = []
    while n_353 > 0:
        out_353.append(s_353[n_353])
        n_353 -= s_353[n_353]
    return out_353


# ---------------------------------------------------------------------------
# 4. n = 1..10
# ---------------------------------------------------------------------------
def part4_353():
    global calls_353
    p_353 = price_table_353(10)
    r_353, s_353 = cut_rod_bottom_up_353(p_353, 10)
    print("Q1.4  Optimal revenue for n = 1..10 (all three methods)")
    print(f"{'n':>3} {'naive':>6} {'memo':>6} {'bottom-up':>10}  pieces")
    ok_353 = True
    for n_353 in range(1, 11):
        a_353 = cut_rod_naive_353(p_353, n_353)
        b_353 = cut_rod_memo_353(p_353, n_353)
        c_353 = r_353[n_353]
        pcs_353 = pieces_353(s_353, n_353)
        ok_353 &= a_353 == b_353 == c_353 == sum(p_353[x_353] for x_353 in pcs_353)
        print(f"{n_353:>3} {a_353:>6} {b_353:>6} {c_353:>10}  {pcs_353}")
    print(f"All methods agree and the pieces add up to the revenue: {ok_353}\n")


# ---------------------------------------------------------------------------
# 5. call counts and timing
# ---------------------------------------------------------------------------
def measure_353(fn_353, p_353, n_353):
    global calls_353, inner_steps_353
    ts_353 = []
    for _ in range(REPEATS_353):
        calls_353 = 0
        inner_steps_353 = 0
        t0_353 = time.perf_counter()
        res_353 = fn_353(p_353, n_353)
        ts_353.append(time.perf_counter() - t0_353)
    ts_353.sort()
    return res_353, calls_353, inner_steps_353, ts_353[len(ts_353) // 2]


def part5_353():
    ns_353 = [5, 10, 15, 20, 25]
    p_353 = price_table_353(max(ns_353))
    print(f"Q1.5  Calls and time (median of {REPEATS_353} runs), p[i] = 3i for i > 10")
    print(f"{'n':>3} {'revenue':>8} | {'naive calls':>12} {'2^n':>10} {'naive s':>10} | "
          f"{'memo calls':>10} {'memo s':>10} | {'b-up calls':>10} {'b-up loop':>10} {'b-up s':>10}")
    rows_353 = []
    for n_353 in ns_353:
        rn_353, cn_353, _, tn_353 = measure_353(cut_rod_naive_353, p_353, n_353)
        rm_353, cm_353, _, tm_353 = measure_353(cut_rod_memo_353, p_353, n_353)
        (rb_353, _), cb_353, ib_353, tb_353 = measure_353(cut_rod_bottom_up_353, p_353, n_353)
        assert rn_353 == rm_353 == rb_353[n_353]
        rows_353.append((n_353, tn_353, tm_353, tb_353))
        print(f"{n_353:>3} {rm_353:>8} | {cn_353:>12} {2**n_353:>10} {tn_353:>10.6f} | "
              f"{cm_353:>10} {tm_353:>10.6f} | {cb_353:>10} {ib_353:>10} {tb_353:>10.6f}",
              flush=True)
    print("  (bottom-up makes no recursive calls; 'b-up loop' = inner-loop iterations"
          " = n(n+1)/2)")

    plt.figure(figsize=(7, 5))
    plt.semilogy([r_353[0] for r_353 in rows_353], [r_353[1] for r_353 in rows_353],
                 "o-", label="naive  Theta(2^n)")
    plt.semilogy([r_353[0] for r_353 in rows_353], [r_353[2] for r_353 in rows_353],
                 "s-", label="memoised  Theta(n^2)")
    plt.semilogy([r_353[0] for r_353 in rows_353], [r_353[3] for r_353 in rows_353],
                 "^-", label="bottom-up  Theta(n^2)")
    plt.xlabel("rod length n")
    plt.ylabel("time (s), log scale")
    plt.title("Lab 6 Q1: rod cutting (353)")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("rod_cutting_353.png", dpi=120)
    print("Saved plot: rod_cutting_353.png\n")


def main_353():
    part4_353()
    part5_353()


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Q1.4 optimal revenue (CLRS prices), all three methods agree:
#   n : 1  2  3  4      5      6   7      8      9      10
#   r : 1  5  8  10     13     17  18     22     25     30
#   cut [1][2][3][2,2] [2,3]  [6] [1,6]  [2,6]  [3,6]  [10]
#
# Timings measured on my laptop (Intel Core i7-12700H, Python 3.10, Linux),
# median of 3 runs.
# Q1.5/Q1.6 calls and time (median of 3 runs):
#    n  revenue | naive calls   naive s  | memo calls  memo s   | b-up loop  b-up s
#    5       13 |          32   0.000008 |         16  0.000003 |        15  0.000002
#   10       30 |        1024   0.000214 |         56  0.000012 |        55  0.000006
#   15       45 |       32768   0.007302 |        121  0.000020 |       120  0.000011
#   20       60 |     1048576   0.240503 |        211  0.000035 |       210  0.000016
#   25       75 |    33554432   7.367616 |        326  0.000052 |       325  0.000025
#   (for n > 10 every extra piece is worth 3 per unit, so r(n) = 3n here)
#
# Naive: T(n) = 1 + sum_{j=0}^{n-1} T(j) solves to T(n) = 2^n calls, and the
# measured counts are EXACTLY 2^n (33 554 432 for n = 25). Each extra 5 units
# multiplies the time by ~2^5 = 32 (0.0073 -> 0.241 -> 7.37 s): exponential,
# because the same subproblems r(0), r(1), ... are solved again and again.
#
# Memoised: every subproblem 0..n is solved once; the calls are the n+1 first
# visits plus one memo hit per (j, i) pair, n(n+1)/2 + 1 in total
# (326 for n = 25), so Theta(n^2) work - 100 000 times fewer calls than naive
# at n = 25 and ~140 000x faster.
#
# Bottom-up: the same Theta(n^2) work (n(n+1)/2 inner iterations: 325 for
# n = 25) but no recursion at all, so it avoids the function-call overhead
# and is the fastest (~2x faster than memoised at n = 25). It also fills
# s[] so the piece list can be rebuilt in O(n).
#
# The measurements match the theory: exponential for the naive recursion,
# quadratic (and tiny in absolute terms) for both DP versions.
# =============================================================================
