# =============================================================================
# CSF302 Lab 5 - Q3: Counting Inversions
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. brute-force inversion counter (every pair i < j)
2. merge-sort based inversion counter
3. verify both agree on random arrays up to n = 2000
4. time both for n = 1000 .. 1 000 000; stop brute force once a run > 60 s
5. Kendall tau distance between two users' rankings of 10 movies (keyboard)
"""

import math
import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(353)
REPEATS_353 = 3
LIMIT_353 = 60.0          # seconds


class TooSlow353(Exception):
    pass


# ---------------------------------------------------------------------------
# 1. brute force O(n^2); aborts if a single run passes the time limit
# ---------------------------------------------------------------------------
def inversions_brute_353(a_353, limit_353=None):
    n_353 = len(a_353)
    count_353 = 0
    t0_353 = time.perf_counter()
    for i_353 in range(n_353):
        ai_353 = a_353[i_353]
        for j_353 in range(i_353 + 1, n_353):
            if ai_353 > a_353[j_353]:
                count_353 += 1
        if limit_353 is not None and time.perf_counter() - t0_353 > limit_353:
            raise TooSlow353()
    return count_353


# ---------------------------------------------------------------------------
# 2. merge sort based O(n log n)
#    When an element of the right half is taken before the remaining
#    len(left) - i elements of the left half, it forms one inversion with each.
# ---------------------------------------------------------------------------
def sort_and_count_353(a_353):
    n_353 = len(a_353)
    if n_353 <= 1:
        return list(a_353), 0
    mid_353 = n_353 // 2
    left_353, inv_l_353 = sort_and_count_353(a_353[:mid_353])
    right_353, inv_r_353 = sort_and_count_353(a_353[mid_353:])
    merged_353 = []
    i_353 = j_353 = 0
    split_353 = 0
    nl_353, nr_353 = len(left_353), len(right_353)
    while i_353 < nl_353 and j_353 < nr_353:
        if left_353[i_353] <= right_353[j_353]:
            merged_353.append(left_353[i_353])
            i_353 += 1
        else:
            merged_353.append(right_353[j_353])
            j_353 += 1
            split_353 += nl_353 - i_353
    merged_353.extend(left_353[i_353:])
    merged_353.extend(right_353[j_353:])
    return merged_353, inv_l_353 + inv_r_353 + split_353


def inversions_merge_353(a_353):
    return sort_and_count_353(a_353)[1]


# ---------------------------------------------------------------------------
# 3. verification
# ---------------------------------------------------------------------------
def verify_353():
    print("Q3.3 Verification: brute force vs merge-sort counter")
    print(f"{'n':>6} {'brute':>10} {'merge':>10} {'max n(n-1)/2':>13}  equal")
    ok_353 = True
    for n_353 in [0, 1, 2, 5, 10, 50, 100, 500, 1000, 2000]:
        a_353 = [random.randint(0, 10**6) for _ in range(n_353)]
        b_353 = inversions_brute_353(a_353)
        m_353 = inversions_merge_353(a_353)
        ok_353 &= b_353 == m_353
        print(f"{n_353:>6} {b_353:>10} {m_353:>10} {n_353 * (n_353 - 1) // 2:>13}  {b_353 == m_353}")
    extra_353 = 0
    for _ in range(300):
        n_353 = random.randint(0, 2000)
        a_353 = [random.randint(0, random.choice([5, 10**6])) for _ in range(n_353)]
        ok_353 &= inversions_brute_353(a_353) == inversions_merge_353(a_353)
        extra_353 += 1
    # known cases
    ok_353 &= inversions_merge_353(list(range(2000, 0, -1))) == 2000 * 1999 // 2
    ok_353 &= inversions_merge_353(list(range(2000))) == 0
    print(f"All above + {extra_353} random arrays (n <= 2000, incl. duplicates) "
          f"+ sorted/reversed agree: {ok_353}\n")


# ---------------------------------------------------------------------------
# 4. timing
# ---------------------------------------------------------------------------
def timing_353():
    sizes_353 = [1000, 2000, 5000, 10_000, 20_000, 50_000,
                 100_000, 200_000, 500_000, 1_000_000]
    print(f"Q3.4 Timing (median of {REPEATS_353} runs; brute force dropped after "
          f"a run > {LIMIT_353:.0f} s)")
    print(f"{'n':>9} {'brute (s)':>11} {'merge (s)':>11} {'inversions':>14} "
          f"{'brute/n^2 ns':>13} {'merge/(n lg n) ns':>18}")
    brute_on_353 = True
    rows_353 = []
    for n_353 in sizes_353:
        a_353 = [random.randint(0, 10**9) for _ in range(n_353)]
        tb_353 = None
        if brute_on_353:
            ts_353 = []
            try:
                for _ in range(REPEATS_353):
                    t0_353 = time.perf_counter()
                    inversions_brute_353(a_353, LIMIT_353)
                    ts_353.append(time.perf_counter() - t0_353)
                ts_353.sort()
                tb_353 = ts_353[len(ts_353) // 2]
            except TooSlow353:
                brute_on_353 = False
        ts_353 = []
        for _ in range(REPEATS_353):
            t0_353 = time.perf_counter()
            inv_353 = inversions_merge_353(a_353)
            ts_353.append(time.perf_counter() - t0_353)
        ts_353.sort()
        tm_353 = ts_353[len(ts_353) // 2]
        rows_353.append((n_353, tb_353, tm_353))
        bs_353 = f"{tb_353:>11.4f}" if tb_353 is not None else f"{'> 60 s':>11}" \
            if not brute_on_353 and (len(rows_353) < 2 or rows_353[-2][1] is not None) \
            else f"{'skipped':>11}"
        bn_353 = f"{tb_353 / n_353**2 * 1e9:>13.1f}" if tb_353 is not None else f"{'-':>13}"
        print(f"{n_353:>9} {bs_353} {tm_353:>11.4f} {inv_353:>14} {bn_353} "
              f"{tm_353 / (n_353 * math.log2(n_353)) * 1e9:>18.1f}", flush=True)

    plt.figure(figsize=(7, 5))
    xb_353 = [r_353[0] for r_353 in rows_353 if r_353[1] is not None]
    yb_353 = [r_353[1] for r_353 in rows_353 if r_353[1] is not None]
    plt.loglog(xb_353, yb_353, "o-", label="brute force O(n^2)")
    plt.loglog([r_353[0] for r_353 in rows_353], [r_353[2] for r_353 in rows_353],
               "s-", label="merge-sort count O(n log n)")
    plt.axhline(LIMIT_353, color="grey", ls=":", label="60 s limit")
    plt.xlabel("n")
    plt.ylabel("time (s)")
    plt.title("Lab 5 Q3: counting inversions (353)")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("inversions_timing_353.png", dpi=120)
    print("Saved plot: inversions_timing_353.png\n")


# ---------------------------------------------------------------------------
# 5. Kendall tau distance from keyboard input
# ---------------------------------------------------------------------------
MOVIES_353 = ["Inception", "Parasite", "Interstellar", "Spirited Away",
              "The Dark Knight", "Coco", "Whiplash", "Up", "Joker", "Titanic"]


def read_ranking_353(who_353):
    while True:
        line_353 = input(f"{who_353} ranking (10 movie numbers, best first, "
                         f"space separated): ")
        try:
            r_353 = [int(t_353) for t_353 in line_353.split()]
        except ValueError:
            print("  please type numbers only")
            continue
        if sorted(r_353) != list(range(1, 11)):
            print("  must be a permutation of 1..10 (each number once)")
            continue
        return r_353


def kendall_tau_353(rank_a_353, rank_b_353):
    # position of each movie in user A's list
    pos_a_353 = {m_353: i_353 for i_353, m_353 in enumerate(rank_a_353)}
    # user B's list rewritten as A-positions; each inversion = discordant pair
    seq_353 = [pos_a_353[m_353] for m_353 in rank_b_353]
    return inversions_merge_353(seq_353), inversions_brute_353(seq_353)


def kendall_353():
    print("Q3.5 Kendall tau distance between two users' movie rankings")
    for i_353, m_353 in enumerate(MOVIES_353, 1):
        print(f"  {i_353:>2}. {m_353}")
    a_353 = read_ranking_353("User 1")
    b_353 = read_ranking_353("User 2")
    print("  User 1:", " > ".join(MOVIES_353[m_353 - 1] for m_353 in a_353))
    print("  User 2:", " > ".join(MOVIES_353[m_353 - 1] for m_353 in b_353))
    d_353, check_353 = kendall_tau_353(a_353, b_353)
    pairs_353 = 10 * 9 // 2
    print(f"  Kendall tau distance = {d_353} discordant pairs out of {pairs_353} "
          f"(brute-force check: {check_353})")
    print(f"  normalised distance  = {d_353 / pairs_353:.3f}   "
          f"(0 = identical, 1 = exact reverse)")
    print(f"  Kendall tau coefficient = 1 - 2*d/45 = {1 - 2 * d_353 / pairs_353:.3f}\n")


def main_353():
    verify_353()
    timing_353()
    kendall_353()


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Q3.3 Both counters agree on every test array (n = 0..2000, 300 random
# arrays including many duplicates, plus sorted = 0 and reversed = n(n-1)/2).
#
# Timings measured on my laptop (Intel Core i7-12700H, Python 3.10, Linux),
# median of 3 runs.
# Q3.4 Timing (median of 3 runs, seconds):
#          n   brute (s)   merge (s)     inversions  brute/n^2 ns  merge/(n lg n) ns
#       1000      0.0144      0.0011         255810          14.4              105.8
#      10000      1.3851      0.0141       24763568          13.9              106.0
#      20000      5.5967      0.0307      100176606          14.0              107.6
#      50000     36.2674      0.0878      624725859          14.5              112.5
#     100000      > 60 s      0.1684     2496513255             -              101.4
#    1000000     skipped      2.1862   249992139953             -              109.7
#   (all rows in Lab5_Q3_output.txt)
#
# Brute force checks all n(n-1)/2 pairs -> Theta(n^2). time / n^2 stays
# constant at ~14 ns per pair, and doubling n multiplies the time by ~4
# (1.39 s -> 5.60 s for 10k -> 20k). At n = 100 000 it would need ~140 s, so
# the first run passed the 60 s limit and the brute force was stopped there.
#
# The merge-sort counter is Theta(n log n): time / (n log2 n) stays roughly
# constant (101-113 ns), so the growth is n log n as expected.
# It counts 1 000 000 elements (~2.5 * 10^11 inversions) in 2.2 s,
# which the brute force could never do.
# Key idea: when an element is taken from the right half during the merge it
# is smaller than ALL remaining elements of the left half, so it adds
# len(left) - i inversions in one step instead of checking pairs one by one.
# A random array has about n(n-1)/4 inversions, which matches the counts
# (e.g. 2.5 * 10^9 for n = 10^5).
#
# Q3.5 Kendall tau distance = number of pairs of movies that the two users
# order differently. Writing user 2's list as positions in user 1's list
# turns it into an inversion count. Example run:
#   User 1: 1 2 3 4 5 6 7 8 9 10     User 2: 3 1 2 5 4 7 6 10 9 8
#   distance = 7 of 45 pairs (normalised 0.156, tau coefficient 0.689)
#   brute-force check also gives 7.
# =============================================================================
