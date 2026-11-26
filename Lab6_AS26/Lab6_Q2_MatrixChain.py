# =============================================================================
# CSF302 Lab 6 - Q2: Matrix Chain Multiplication
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. minimum scalar multiplications, bottom-up DP
2. print the optimal parenthesisation, e.g. ((A1(A2A3))A4)
3. verify with brute-force recursion for chains of up to 8 matrices
Tests: <30,35,15,5,10,20,25> (expect 15125), <5,4,6,2,7>, five random chains.
For every test also report the cost of left-to-right ((A1A2)A3)...
"""

import random
import time

random.seed(353)


# ---------------------------------------------------------------------------
# 1. bottom-up DP: m[i][j] = min cost for Ai..Aj, s[i][j] = best split k
# ---------------------------------------------------------------------------
def matrix_chain_353(p_353):
    n_353 = len(p_353) - 1                         # number of matrices
    m_353 = [[0] * (n_353 + 1) for _ in range(n_353 + 1)]
    s_353 = [[0] * (n_353 + 1) for _ in range(n_353 + 1)]
    for length_353 in range(2, n_353 + 1):
        for i_353 in range(1, n_353 - length_353 + 2):
            j_353 = i_353 + length_353 - 1
            m_353[i_353][j_353] = float("inf")
            for k_353 in range(i_353, j_353):
                q_353 = (m_353[i_353][k_353] + m_353[k_353 + 1][j_353]
                         + p_353[i_353 - 1] * p_353[k_353] * p_353[j_353])
                if q_353 < m_353[i_353][j_353]:
                    m_353[i_353][j_353] = q_353
                    s_353[i_353][j_353] = k_353
    return m_353, s_353


# ---------------------------------------------------------------------------
# 2. parenthesisation from s
# ---------------------------------------------------------------------------
def parens_353(s_353, i_353, j_353):
    if i_353 == j_353:
        return f"A{i_353}"
    k_353 = s_353[i_353][j_353]
    return "(" + parens_353(s_353, i_353, k_353) + parens_353(s_353, k_353 + 1, j_353) + ")"


# ---------------------------------------------------------------------------
# 3. brute force: try every split recursively (no memo) -> Catalan many trees
# ---------------------------------------------------------------------------
def brute_353(p_353, i_353, j_353):
    if i_353 == j_353:
        return 0, f"A{i_353}"
    best_353 = (float("inf"), "")
    for k_353 in range(i_353, j_353):
        cl_353, sl_353 = brute_353(p_353, i_353, k_353)
        cr_353, sr_353 = brute_353(p_353, k_353 + 1, j_353)
        c_353 = cl_353 + cr_353 + p_353[i_353 - 1] * p_353[k_353] * p_353[j_353]
        if c_353 < best_353[0]:
            best_353 = (c_353, "(" + sl_353 + sr_353 + ")")
    return best_353


def left_to_right_353(p_353):
    n_353 = len(p_353) - 1
    cost_353 = 0
    for j_353 in range(2, n_353 + 1):       # (A1..A_{j-1}) is p0 x p_{j-1}
        cost_353 += p_353[0] * p_353[j_353 - 1] * p_353[j_353]
    expr_353 = "A1"
    for j_353 in range(2, n_353 + 1):
        expr_353 = f"({expr_353}A{j_353})"
    return cost_353, expr_353


def run_test_353(name_353, p_353):
    n_353 = len(p_353) - 1
    t0_353 = time.perf_counter()
    m_353, s_353 = matrix_chain_353(p_353)
    t_dp_353 = time.perf_counter() - t0_353
    opt_353 = m_353[1][n_353]
    par_353 = parens_353(s_353, 1, n_353)
    t0_353 = time.perf_counter()
    bc_353, bp_353 = brute_353(p_353, 1, n_353)
    t_bf_353 = time.perf_counter() - t0_353
    lr_353, lre_353 = left_to_right_353(p_353)
    print(f"{name_353}: p = <{', '.join(map(str, p_353))}>  ({n_353} matrices)")
    print(f"  DP optimal cost      : {opt_353}")
    print(f"  optimal parenthesis  : {par_353}")
    print(f"  brute-force cost     : {bc_353}   ({bp_353})   match: {bc_353 == opt_353}")
    print(f"  left-to-right cost   : {lr_353}   {lre_353}")
    print(f"  left-to-right / opt  : {lr_353 / opt_353:.2f}x")
    print(f"  time DP {t_dp_353 * 1e6:.1f} us, brute force {t_bf_353 * 1e6:.1f} us\n")
    return name_353, n_353, opt_353, lr_353, bc_353 == opt_353


def main_353():
    tests_353 = [("Test 1 (CLRS)", [30, 35, 15, 5, 10, 20, 25]),
                 ("Test 2", [5, 4, 6, 2, 7])]
    for t_353 in range(5):
        k_353 = random.randint(3, 8)                       # 3..8 matrices
        tests_353.append((f"Random {t_353 + 1}",
                          [random.randint(2, 60) for _ in range(k_353 + 1)]))
    summary_353 = [run_test_353(nm_353, p_353) for nm_353, p_353 in tests_353]
    print("Summary")
    print(f"{'test':<14} {'#mat':>4} {'optimal':>9} {'left->right':>12} {'ratio':>6} {'brute ok':>9}")
    for nm_353, n_353, o_353, l_353, ok_353 in summary_353:
        print(f"{nm_353:<14} {n_353:>4} {o_353:>9} {l_353:>12} {l_353 / o_353:>6.2f} {str(ok_353):>9}")
    extra_353 = all(
        matrix_chain_353(p_353)[0][1][len(p_353) - 1] == brute_353(p_353, 1, len(p_353) - 1)[0]
        for p_353 in ([random.randint(1, 100) for _ in range(random.randint(2, 9))]
                      for _ in range(200)))
    print(f"\nExtra check: DP == brute force on 200 more random chains of 1..8 matrices: {extra_353}")


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Results (full output in Lab6_Q2_output.txt):
#   test           #mat   optimal  left->right  ratio  brute ok
#   Test 1 (CLRS)     6     15125        40500   2.68      True
#   Test 2            4       158          250   1.58      True
#   Random 1          3     27454        27454   1.00      True
#   Random 2          3     75600        75600   1.00      True
#   Random 3          3     80028       100352   1.25      True
#   Random 4          7     42252       229950   5.44      True
#   Random 5          5     22554        22554   1.00      True
#   Test 1 optimal parenthesisation: ((A1(A2A3))((A4A5)A6)) = 15 125, as expected.
#   Test 2 optimal parenthesisation: ((A1(A2A3))A4) = 158.
#
# The DP agrees with the brute-force search on all 7 tests and on 200 more
# random chains of 1..8 matrices.
#
# Complexity: the DP fills O(n^2) cells, each trying O(n) split points, so it
# is Theta(n^3) time and Theta(n^2) space. The brute force tries every full
# parenthesisation; the number of these is the Catalan number C(n-1)
# (132 for 7 matrices, 429 for 8), i.e. Omega(4^n / n^1.5). Even at 7
# matrices the DP was ~12x faster (14.4 us vs 168.0 us, on my
# laptop: i7-12700H, Python 3.10), and the gap grows
# exponentially with n. For 3-4 matrices the two are equal because there are
# only 2-5 trees to try.
#
# Left-to-right vs optimal: the order of multiplication matters a lot. When
# the dimensions shrink towards the end of the chain (Random 4 ends with
# x 7), multiplying from the right keeps the intermediate results small and
# the optimal order is 5.4x cheaper than left-to-right. When the first
# dimension is the smallest (Random 5 starts with 3 x ...), left-to-right
# keeps every intermediate result with only 3 rows and is already optimal.
# =============================================================================
