# =============================================================================
# CSF302 Lab 7 - Q4: Randomized Algorithms
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. randomized quickselect (k-th smallest) vs "sort then index",
   n = 10^4 .. 10^6
2. Miller-Rabin vs trial division (up to sqrt n) on 20 random 12-digit
   numbers; both must agree
3. Miller-Rabin with 1 round on the Carmichael number 561, 1000 times:
   how often does it say "prime"?
The sort baseline is my Lab 1 merge sort; Python's sorted() is shown only as
a reference / answer check.
"""

import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(353)
REPEATS_353 = 3


# ---------------------------------------------------------------------------
# 1. quickselect
# ---------------------------------------------------------------------------
def quickselect_353(a_353, k_353, rng_353=random):
    """k-th smallest, k = 0-based. Expected Theta(n)."""
    if not 0 <= k_353 < len(a_353):
        raise IndexError("k out of range")
    arr_353 = a_353
    while True:
        if len(arr_353) == 1:
            return arr_353[0]
        pivot_353 = arr_353[rng_353.randrange(len(arr_353))]
        lows_353 = [x_353 for x_353 in arr_353 if x_353 < pivot_353]
        if k_353 < len(lows_353):
            arr_353 = lows_353
            continue
        n_eq_353 = sum(1 for x_353 in arr_353 if x_353 == pivot_353)
        if k_353 < len(lows_353) + n_eq_353:
            return pivot_353
        k_353 -= len(lows_353) + n_eq_353
        arr_353 = [x_353 for x_353 in arr_353 if x_353 > pivot_353]


def merge_sort_353(arr_353):                     # Lab 1 merge sort
    if len(arr_353) <= 1:
        return arr_353.copy()
    mid_353 = len(arr_353) // 2
    left_353 = merge_sort_353(arr_353[:mid_353])
    right_353 = merge_sort_353(arr_353[mid_353:])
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


def sort_select_353(a_353, k_353):
    return merge_sort_353(a_353)[k_353]


def builtin_select_353(a_353, k_353):            # reference only
    return sorted(a_353)[k_353]


def median_time_353(fn_353, *args_353):
    ts_353 = []
    for _ in range(REPEATS_353):
        t0_353 = time.perf_counter()
        r_353 = fn_353(*args_353)
        ts_353.append(time.perf_counter() - t0_353)
    ts_353.sort()
    return r_353, ts_353[len(ts_353) // 2]


def quickselect_part_353():
    print("Q4.1 Randomized quickselect vs sort-then-index")
    ok_353 = True
    for _ in range(500):
        n_353 = random.randint(1, 200)
        a_353 = [random.randint(-50, 50) for _ in range(n_353)]
        k_353 = random.randrange(n_353)
        ok_353 &= quickselect_353(a_353, k_353) == sorted(a_353)[k_353]
    print(f"  correct on 500 small random arrays (with duplicates): {ok_353}")
    print(f"  k = n // 2 (median), median of {REPEATS_353} runs, seconds")
    print(f"{'n':>9} {'quickselect':>12} {'merge sort+idx':>15} {'speed-up':>9} "
          f"{'sorted()+idx (ref)':>19} {'qs/n ns':>8} {'ms/(n lg n) ns':>15}  same answer")
    import math
    sizes_353 = [10_000, 30_000, 100_000, 300_000, 1_000_000]
    rows_353 = []
    for n_353 in sizes_353:
        a_353 = [random.randint(0, 10**9) for _ in range(n_353)]
        k_353 = n_353 // 2
        q_353, tq_353 = median_time_353(quickselect_353, a_353, k_353)
        s_353, ts_353 = median_time_353(sort_select_353, a_353, k_353)
        b_353, tb_353 = median_time_353(builtin_select_353, a_353, k_353)
        rows_353.append((n_353, tq_353, ts_353, tb_353))
        print(f"{n_353:>9} {tq_353:>12.4f} {ts_353:>15.4f} {ts_353 / tq_353:>8.1f}x "
              f"{tb_353:>19.4f} {tq_353 / n_353 * 1e9:>8.1f} "
              f"{ts_353 / (n_353 * math.log2(n_353)) * 1e9:>15.1f}  {q_353 == s_353 == b_353}",
              flush=True)
    plt.figure(figsize=(7, 5))
    plt.loglog([r_353[0] for r_353 in rows_353], [r_353[1] for r_353 in rows_353],
               "o-", label="randomized quickselect  O(n) expected")
    plt.loglog([r_353[0] for r_353 in rows_353], [r_353[2] for r_353 in rows_353],
               "s-", label="merge sort + index  O(n log n)")
    plt.loglog([r_353[0] for r_353 in rows_353], [r_353[3] for r_353 in rows_353],
               "^--", label="built-in sorted() + index (reference)")
    plt.xlabel("n")
    plt.ylabel("time (s)")
    plt.title("Lab 7 Q4: selecting the median (353)")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("quickselect_353.png", dpi=120)
    print("Saved plot: quickselect_353.png\n")


# ---------------------------------------------------------------------------
# 2. Miller-Rabin and trial division
# ---------------------------------------------------------------------------
def mod_pow_353(a_353, b_353, m_353):            # Lab 4 bitwise square-and-multiply
    a_353 %= m_353
    result_353 = 1 % m_353
    while b_353:
        if b_353 & 1:
            result_353 = result_353 * a_353 % m_353
        a_353 = a_353 * a_353 % m_353
        b_353 >>= 1
    return result_353


def miller_rabin_353(n_353, rounds_353=20, rng_353=random):
    """False = definitely composite, True = probably prime."""
    if n_353 < 2:
        return False
    for p_353 in (2, 3, 5, 7):
        if n_353 % p_353 == 0:
            return n_353 == p_353
    d_353, s_353 = n_353 - 1, 0
    while d_353 % 2 == 0:                        # n - 1 = d * 2^s, d odd
        d_353 //= 2
        s_353 += 1
    for _ in range(rounds_353):
        a_353 = rng_353.randint(2, n_353 - 2)
        x_353 = mod_pow_353(a_353, d_353, n_353)
        if x_353 == 1 or x_353 == n_353 - 1:
            continue
        for _ in range(s_353 - 1):
            x_353 = x_353 * x_353 % n_353
            if x_353 == n_353 - 1:
                break
        else:
            return False                         # a is a witness: composite
    return True


def mr_one_base_353(n_353, a_353):
    """single Miller-Rabin round with a fixed base (no small-prime shortcut)"""
    d_353, s_353 = n_353 - 1, 0
    while d_353 % 2 == 0:
        d_353 //= 2
        s_353 += 1
    x_353 = mod_pow_353(a_353, d_353, n_353)
    if x_353 == 1 or x_353 == n_353 - 1:
        return True
    for _ in range(s_353 - 1):
        x_353 = x_353 * x_353 % n_353
        if x_353 == n_353 - 1:
            return True
    return False


def trial_division_353(n_353):
    if n_353 < 2:
        return False, None
    if n_353 % 2 == 0:
        return n_353 == 2, 2
    i_353 = 3
    while i_353 * i_353 <= n_353:
        if n_353 % i_353 == 0:
            return False, i_353
        i_353 += 2
    return True, None


def primality_part_353():
    print("Q4.2 Miller-Rabin (20 rounds) vs trial division on 20 random 12-digit numbers")
    print("     (10 uniformly random + 10 random primes, so both answers occur)")
    nums_353 = [random.randint(10**11, 10**12 - 1) for _ in range(10)]
    while len(nums_353) < 20:                   # random start, walk to next prime
        c_353 = random.randint(10**11, 10**12 - 1) | 1
        while not trial_division_353(c_353)[0]:
            c_353 += 2
        if c_353 < 10**12:
            nums_353.append(c_353)
    print(f"  {'n':>13} {'trial div':>10} {'factor':>8} {'time (s)':>10} "
          f"{'Miller-Rabin':>13} {'time (s)':>10} {'agree':>6}")
    tot_td_353 = tot_mr_353 = 0
    agree_353 = True
    for n_353 in nums_353:
        t0_353 = time.perf_counter()
        td_353, f_353 = trial_division_353(n_353)
        t1_353 = time.perf_counter()
        mr_353 = miller_rabin_353(n_353)
        t2_353 = time.perf_counter()
        tot_td_353 += t1_353 - t0_353
        tot_mr_353 += t2_353 - t1_353
        agree_353 &= td_353 == mr_353
        print(f"  {n_353:>13} {('prime' if td_353 else 'composite'):>10} "
              f"{(str(f_353) if f_353 else '-'):>8} {t1_353 - t0_353:>10.6f} "
              f"{('prime' if mr_353 else 'composite'):>13} {t2_353 - t1_353:>10.6f} "
              f"{str(td_353 == mr_353):>6}")
    print(f"  total time: trial division {tot_td_353:.4f} s, Miller-Rabin {tot_mr_353:.4f} s")
    print(f"  all 20 answers agree: {agree_353}")
    extra_353 = all(miller_rabin_353(n_353) == trial_division_353(n_353)[0]
                    for n_353 in range(1, 20000))
    print(f"  extra check n = 1..19999: Miller-Rabin == trial division: {extra_353}\n")


def carmichael_part_353():
    n_353 = 561                                  # 3 * 11 * 17
    trials_353 = 1000
    rng_353 = random.Random(353)
    print(f"Q4.3 Miller-Rabin, 1 round, on Carmichael number {n_353} = 3 * 11 * 17, "
          f"{trials_353} runs")
    says_prime_353 = 0
    for _ in range(trials_353):
        a_353 = rng_353.randint(2, n_353 - 2)
        says_prime_353 += mr_one_base_353(n_353, a_353)
    print(f"  answered 'prime' {says_prime_353} times out of {trials_353} "
          f"({100 * says_prime_353 / trials_353:.1f} %)")
    liars_353 = [a_353 for a_353 in range(2, n_353 - 1) if mr_one_base_353(n_353, a_353)]
    print(f"  exact count: {len(liars_353)} of the {n_353 - 3} bases in [2, {n_353 - 2}] "
          f"are strong liars {liars_353}")
    print(f"  -> theoretical error rate {100 * len(liars_353) / (n_353 - 3):.2f} % per round")
    fermat_353 = sum(1 for a_353 in range(2, n_353 - 1)
                     if mod_pow_353(a_353, n_353 - 1, n_353) == 1)
    print(f"  for comparison, the Fermat test a^(n-1) = 1 is fooled by {fermat_353} of "
          f"those bases ({100 * fermat_353 / (n_353 - 3):.1f} %)\n")


def main_353():
    quickselect_part_353()
    primality_part_353()
    carmichael_part_353()


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Timings measured on my laptop (Intel Core i7-12700H, Python 3.10, Linux),
# median of 3 runs.
# Q4.1 Selecting the median (median of 3 runs, seconds):
#          n  quickselect  merge sort+idx  speed-up  sorted()+idx (reference)
#      10000       0.0010          0.0139     14.5x        0.0008
#     100000       0.0132          0.2015     15.3x        0.0113
#    1000000       0.1707          2.3324     13.7x        0.1624
#   Quickselect only recurses into ONE side of each partition, so the
#   expected work is n + n/2 + n/4 + ... < 2n (constant ~ 3.4n comparisons
#   for a random pivot) -> Theta(n) expected. Its time per element stays
#   ~90-175 ns from n = 10^4 to 10^6, so it grows close to linearly (x10 in
#   n gives ~x13 in time; the extra is cache effects as the lists get big). Merge sort is Theta(n log n): its time / (n log2 n) stays
#   ~104-121 ns, so it grows slightly faster than linear. Quickselect is
#   12-17x faster at every n; in theory the gap grows like log n, but over
#   this range log2 n only goes from 13 to 20, so the change is hidden by
#   timing noise.
#   Python's built-in sorted() runs in C and so is in the same range as my
#   Python quickselect, but that is a constant-factor (C vs Python) effect,
#   not a better growth rate.
#
# Q4.2 Miller-Rabin (20 rounds) and trial division agree on all 20 12-digit
#   numbers (and on every n < 20000). For composites with a small factor both
#   are instant. For primes, trial division must try every odd number up to
#   sqrt(n) ~ 10^6 (~5 * 10^5 divisions, 9-26 ms), while Miller-Rabin does
#   20 rounds of one modular exponentiation (O(log n) multiplications each):
#   0.11-0.15 ms, i.e. ~80-190x faster. Trial division is O(sqrt n) =
#   exponential in the number of digits; Miller-Rabin is O(k log^3 n) and
#   stays fast for 100s of digits. Total: 0.19 s vs 0.0013 s.
#   A "composite" answer from Miller-Rabin is always correct (a witness was
#   found); a "prime" answer is wrong with probability <= 4^-k (4^-20 here).
#
# Q4.3 561 = 3 * 11 * 17 is a Carmichael number: a^560 = 1 (mod 561) for every
#   a coprime to 561, so the plain Fermat test is fooled by 318 of the 558
#   bases (57 %). Miller-Rabin also checks the square roots of 1 along the
#   chain a^35, a^70, ..., a^560, and only 8 bases are strong liars
#   (50, 101, 103, 256, 305, 458, 460, 511): 1.43 % per round.
#   In 1000 single-round runs it answered "prime" 21 times (2.1 %). The
#   expected count is 1000 * 8/558 = 14.3 with a standard deviation of about
#   3.8, so 21 is within normal random variation. Both values are far below
#   the worst-case bound of 25 % per round, and with k independent rounds the
#   error falls to (8/558)^k (about 2 * 10^-4 for k = 2).
#   (The single-round test calls mr_one_base_353 directly; the full
#   miller_rabin_353 would reject 561 immediately because it first checks
#   divisibility by 3.)
# =============================================================================
