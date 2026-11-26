# =============================================================================
# CSF302 Lab 6 - Q3: Longest Common Subsequence
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. fill the LCS table bottom-up and print it for X = ABCBDAB, Y = BDCABA
2. reconstruct one LCS
3. space-optimised length only (two rows)
4. DP vs brute force (every subsequence of X), |X| = |Y| = 5..18
5. line-by-line diff of two text files using LCS
Usage: python Lab6_Q3_LCS.py [old_file new_file]
       (defaults to diff_old_353.txt and diff_new_353.txt)
"""

import os
import random
import sys
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(353)
REPEATS_353 = 3
HERE_353 = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 1. table
# ---------------------------------------------------------------------------
def lcs_table_353(x_353, y_353):
    m_353, n_353 = len(x_353), len(y_353)
    c_353 = [[0] * (n_353 + 1) for _ in range(m_353 + 1)]
    for i_353 in range(1, m_353 + 1):
        for j_353 in range(1, n_353 + 1):
            if x_353[i_353 - 1] == y_353[j_353 - 1]:
                c_353[i_353][j_353] = c_353[i_353 - 1][j_353 - 1] + 1
            elif c_353[i_353 - 1][j_353] >= c_353[i_353][j_353 - 1]:
                c_353[i_353][j_353] = c_353[i_353 - 1][j_353]
            else:
                c_353[i_353][j_353] = c_353[i_353][j_353 - 1]
    return c_353


def print_table_353(x_353, y_353, c_353):
    # arrows as in CLRS: \ = diagonal (match), ^ = up, < = left
    print("      " + "   ".join(f"{ch_353}" for ch_353 in " " + y_353))
    for i_353 in range(len(x_353) + 1):
        row_353 = (x_353[i_353 - 1] if i_353 else " ") + " "
        for j_353 in range(len(y_353) + 1):
            arrow_353 = " "
            if i_353 and j_353:
                if x_353[i_353 - 1] == y_353[j_353 - 1]:
                    arrow_353 = "\\"
                elif c_353[i_353 - 1][j_353] >= c_353[i_353][j_353 - 1]:
                    arrow_353 = "^"
                else:
                    arrow_353 = "<"
            row_353 += f" {arrow_353}{c_353[i_353][j_353]} "
        print("  " + row_353)


# ---------------------------------------------------------------------------
# 2. reconstruction
# ---------------------------------------------------------------------------
def lcs_reconstruct_353(x_353, y_353, c_353):
    i_353, j_353 = len(x_353), len(y_353)
    out_353 = []
    while i_353 > 0 and j_353 > 0:
        if x_353[i_353 - 1] == y_353[j_353 - 1]:
            out_353.append(x_353[i_353 - 1])
            i_353 -= 1
            j_353 -= 1
        elif c_353[i_353 - 1][j_353] >= c_353[i_353][j_353 - 1]:
            i_353 -= 1
        else:
            j_353 -= 1
    return out_353[::-1]


# ---------------------------------------------------------------------------
# 3. two-row version: O(min(m, n)) extra space
# ---------------------------------------------------------------------------
def lcs_length_two_rows_353(x_353, y_353):
    if len(y_353) > len(x_353):
        x_353, y_353 = y_353, x_353              # keep the rows short
    prev_353 = [0] * (len(y_353) + 1)
    for i_353 in range(1, len(x_353) + 1):
        cur_353 = [0] * (len(y_353) + 1)
        xi_353 = x_353[i_353 - 1]
        for j_353 in range(1, len(y_353) + 1):
            if xi_353 == y_353[j_353 - 1]:
                cur_353[j_353] = prev_353[j_353 - 1] + 1
            else:
                cur_353[j_353] = max(prev_353[j_353], cur_353[j_353 - 1])
        prev_353 = cur_353
    return prev_353[-1]


# ---------------------------------------------------------------------------
# 4. brute force: try all 2^m subsequences of X
# ---------------------------------------------------------------------------
def is_subsequence_353(s_353, y_353):
    j_353 = 0
    for ch_353 in y_353:
        if j_353 < len(s_353) and s_353[j_353] == ch_353:
            j_353 += 1
    return j_353 == len(s_353)


def lcs_brute_353(x_353, y_353):
    m_353 = len(x_353)
    best_353 = ""
    for mask_353 in range(1 << m_353):
        sub_353 = "".join(x_353[i_353] for i_353 in range(m_353) if mask_353 >> i_353 & 1)
        if len(sub_353) > len(best_353) and is_subsequence_353(sub_353, y_353):
            best_353 = sub_353
    return best_353


def median_time_353(fn_353, *args_353):
    ts_353 = []
    for _ in range(REPEATS_353):
        t0_353 = time.perf_counter()
        r_353 = fn_353(*args_353)
        ts_353.append(time.perf_counter() - t0_353)
    ts_353.sort()
    return r_353, ts_353[len(ts_353) // 2]


def compare_353():
    print(f"Q3.4  DP vs brute force (random strings over A-D, median of {REPEATS_353})")
    print(f"{'len':>4} {'LCS':>4} {'brute':>6} {'2-row':>6} {'DP (s)':>10} "
          f"{'brute (s)':>10} {'subseqs':>8} {'ratio':>8}")
    rows_353 = []
    ok_353 = True
    for L_353 in range(5, 19):
        x_353 = "".join(random.choice("ABCD") for _ in range(L_353))
        y_353 = "".join(random.choice("ABCD") for _ in range(L_353))
        c_353, t_dp_353 = median_time_353(lcs_table_353, x_353, y_353)
        b_353, t_bf_353 = median_time_353(lcs_brute_353, x_353, y_353)
        d_353 = c_353[L_353][L_353]
        two_353 = lcs_length_two_rows_353(x_353, y_353)
        ok_353 &= d_353 == len(b_353) == two_353
        rows_353.append((L_353, t_dp_353, t_bf_353))
        print(f"{L_353:>4} {d_353:>4} {len(b_353):>6} {two_353:>6} {t_dp_353:>10.6f} "
              f"{t_bf_353:>10.4f} {2**L_353:>8} {t_bf_353 / t_dp_353:>7.0f}x", flush=True)
    print(f"DP, two-row and brute force give the same length every time: {ok_353}")

    plt.figure(figsize=(7, 5))
    plt.semilogy([r_353[0] for r_353 in rows_353], [r_353[1] for r_353 in rows_353],
                 "o-", label="DP  Theta(mn)")
    plt.semilogy([r_353[0] for r_353 in rows_353], [r_353[2] for r_353 in rows_353],
                 "s-", label="brute force  Theta(n 2^m)")
    plt.xlabel("string length")
    plt.ylabel("time (s), log scale")
    plt.title("Lab 6 Q3: LCS DP vs brute force (353)")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("lcs_dp_vs_brute_353.png", dpi=120)
    print("Saved plot: lcs_dp_vs_brute_353.png\n")


# ---------------------------------------------------------------------------
# 5. diff
# ---------------------------------------------------------------------------
def diff_353(old_lines_353, new_lines_353):
    c_353 = lcs_table_353(old_lines_353, new_lines_353)
    out_353 = []
    i_353, j_353 = len(old_lines_353), len(new_lines_353)
    while i_353 > 0 or j_353 > 0:
        if i_353 > 0 and j_353 > 0 and old_lines_353[i_353 - 1] == new_lines_353[j_353 - 1]:
            out_353.append("  " + old_lines_353[i_353 - 1])
            i_353 -= 1
            j_353 -= 1
        elif j_353 > 0 and (i_353 == 0 or c_353[i_353][j_353 - 1] >= c_353[i_353 - 1][j_353]):
            out_353.append("+ " + new_lines_353[j_353 - 1])
            j_353 -= 1
        else:
            out_353.append("- " + old_lines_353[i_353 - 1])
            i_353 -= 1
    return out_353[::-1], c_353[len(old_lines_353)][len(new_lines_353)]


def file_diff_353(old_path_353, new_path_353):
    with open(old_path_353, encoding="utf-8") as f_353:
        old_353 = f_353.read().splitlines()
    with open(new_path_353, encoding="utf-8") as f_353:
        new_353 = f_353.read().splitlines()
    print(f"Q3.5  diff {os.path.basename(old_path_353)} -> {os.path.basename(new_path_353)}")
    print("      ('  ' unchanged = in LCS, '- ' removed, '+ ' added)")
    lines_353, common_353 = diff_353(old_353, new_353)
    for ln_353 in lines_353:
        print("   " + ln_353)
    added_353 = sum(l_353.startswith("+ ") for l_353 in lines_353)
    removed_353 = sum(l_353.startswith("- ") for l_353 in lines_353)
    print(f"  {len(old_353)} old lines, {len(new_353)} new lines, "
          f"{common_353} unchanged (LCS), {removed_353} removed, {added_353} added\n")


def main_353():
    x_353, y_353 = "ABCBDAB", "BDCABA"
    print(f"Q3.1  LCS table for X = {x_353}, Y = {y_353}")
    c_353 = lcs_table_353(x_353, y_353)
    print_table_353(x_353, y_353, c_353)
    lcs_353 = "".join(lcs_reconstruct_353(x_353, y_353, c_353))
    print(f"\nQ3.2  LCS length = {c_353[-1][-1]}, one LCS = {lcs_353}")
    print(f"Q3.3  two-row length = {lcs_length_two_rows_353(x_353, y_353)}\n")
    compare_353()
    if len(sys.argv) == 3:
        old_353, new_353 = sys.argv[1], sys.argv[2]
    else:
        old_353 = os.path.join(HERE_353, "diff_old_353.txt")
        new_353 = os.path.join(HERE_353, "diff_new_353.txt")
    file_diff_353(old_353, new_353)


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Q3.1/Q3.2: for X = ABCBDAB, Y = BDCABA the table gives c[7][6] = 4 and the
# traceback (\ = match, ^ = up, < = left) produces the LCS "BCBA". Other
# LCSs of length 4 exist (e.g. BDAB, BCAB); which one is found depends on the
# tie-break (we go up when c[i-1][j] >= c[i][j-1]). The two-row version also
# returns 4.
#
# Timings measured on my laptop (Intel Core i7-12700H, Python 3.10, Linux),
# median of 3 runs.
# Q3.4 DP vs brute force (median of 3):
#   len  LCS     DP (s)  brute (s)  subseqs    ratio
#     5    3   0.000005     0.0000       32       5x
#    10    6   0.000014     0.0012     1024      83x
#    14    7   0.000023     0.0234    16384    1006x
#    16   10   0.000031     0.0760    65536    2430x
#    18   11   0.000038     0.3415   262144    9020x
#
# The DP fills an (m+1) x (n+1) table with O(1) work per cell -> Theta(mn):
# from length 9 to 18 (2x) its time grows ~3.5x (11 -> 38 us), close to the 4x
# expected for m = n (fixed per-call overhead hides part of it).
# The brute force tries all 2^m subsequences of X and checks each against Y
# in O(n) -> Theta(n 2^m). Its time roughly doubles with every extra
# character (0.076 s -> 0.191 s -> 0.342 s for 16 -> 17 -> 18; the ratio varies
# around 2 because the strings are random and the "is it longer than the best so far" test skips the
# subsequence check for short candidates). On the log-scale plot the brute
# force is a straight line (exponential) while the DP is almost flat. Both
# methods and the two-row version agree on every length.
#
# Space: the full table needs Theta(mn) memory, which is required to rebuild
# the subsequence; the two-row version keeps only the previous and current
# row, Theta(min(m, n)) memory, but can only report the length.
#
# Q3.5 diff: treating each LINE as one symbol, the LCS of the two files is the
# set of lines that did not change (8 here). Lines of the old file that are
# not in the LCS are printed with '-', lines of the new file not in the LCS
# with '+'. This is the same idea used by the Unix diff tool.
# =============================================================================
