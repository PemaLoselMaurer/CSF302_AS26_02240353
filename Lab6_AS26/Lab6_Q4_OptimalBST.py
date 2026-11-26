# =============================================================================
# CSF302 Lab 6 - Q4 (optional): Optimal Binary Search Tree
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
Keys k1..k5, p = 0.15 0.10 0.05 0.10 0.20 (successful searches)
dummy keys d0..d5, q = 0.05 0.10 0.05 0.05 0.05 0.10 (unsuccessful searches)
Compute the minimum expected search cost (should be 2.75) and print the tree.
"""


P_353 = [0, 0.15, 0.10, 0.05, 0.10, 0.20]        # p[1..n]
Q_353 = [0.05, 0.10, 0.05, 0.05, 0.05, 0.10]     # q[0..n]


# ---------------------------------------------------------------------------
# CLRS OPTIMAL-BST
#   e[i][j] = expected cost of an optimal tree on k_i..k_j
#   w[i][j] = sum of p_i..p_j + q_{i-1}..q_j
#   e[i][j] = min_{i<=r<=j} e[i][r-1] + e[r+1][j] + w[i][j]
# ---------------------------------------------------------------------------
def optimal_bst_353(p_353, q_353, n_353):
    e_353 = [[0.0] * (n_353 + 1) for _ in range(n_353 + 2)]
    w_353 = [[0.0] * (n_353 + 1) for _ in range(n_353 + 2)]
    root_353 = [[0] * (n_353 + 1) for _ in range(n_353 + 1)]
    for i_353 in range(1, n_353 + 2):
        e_353[i_353][i_353 - 1] = q_353[i_353 - 1]
        w_353[i_353][i_353 - 1] = q_353[i_353 - 1]
    for length_353 in range(1, n_353 + 1):
        for i_353 in range(1, n_353 - length_353 + 2):
            j_353 = i_353 + length_353 - 1
            e_353[i_353][j_353] = float("inf")
            w_353[i_353][j_353] = w_353[i_353][j_353 - 1] + p_353[j_353] + q_353[j_353]
            for r_353 in range(i_353, j_353 + 1):
                t_353 = e_353[i_353][r_353 - 1] + e_353[r_353 + 1][j_353] + w_353[i_353][j_353]
                if t_353 < e_353[i_353][j_353] - 1e-12:
                    e_353[i_353][j_353] = t_353
                    root_353[i_353][j_353] = r_353
    return e_353, w_353, root_353


def print_structure_353(root_353, i_353, j_353, parent_353=None, side_353=None):
    """CLRS CONSTRUCT-OPTIMAL-BST style text output."""
    if parent_353 is None:
        print(f"  k{root_353[i_353][j_353]} is the root")
    r_353 = root_353[i_353][j_353]
    # left subtree k_i..k_{r-1} or dummy d_{r-1}
    if r_353 - 1 >= i_353:
        print(f"  k{root_353[i_353][r_353 - 1]} is the left child of k{r_353}")
        print_structure_353(root_353, i_353, r_353 - 1, r_353, "left")
    else:
        print(f"  d{r_353 - 1} is the left child of k{r_353}")
    if r_353 + 1 <= j_353:
        print(f"  k{root_353[r_353 + 1][j_353]} is the right child of k{r_353}")
        print_structure_353(root_353, r_353 + 1, j_353, r_353, "right")
    else:
        print(f"  d{r_353} is the right child of k{r_353}")


def draw_353(root_353, i_353, j_353, prefix_353="", is_left_353=None):
    """Sideways ASCII drawing: right subtree on top, left subtree below."""
    lines_353 = []

    def go_353(i2_353, j2_353, depth_353, label_353):
        if i2_353 > j2_353:
            lines_353.append("      " * depth_353 + f"{label_353}d{j2_353}")
            return
        r_353 = root_353[i2_353][j2_353]
        go_353(r_353 + 1, j2_353, depth_353 + 1, "/ ")
        lines_353.append("      " * depth_353 + f"{label_353}k{r_353}")
        go_353(i2_353, r_353 - 1, depth_353 + 1, "\\ ")

    go_353(i_353, j_353, 0, "")
    for ln_353 in lines_353:
        print("    " + ln_353)


# ---------------------------------------------------------------------------
# check: expected cost of a given tree = sum (depth+1) * probability
# ---------------------------------------------------------------------------
def cost_of_tree_353(root_353, i_353, j_353, depth_353=0):
    if i_353 > j_353:
        return (depth_353 + 1) * Q_353[j_353]
    r_353 = root_353[i_353][j_353]
    return ((depth_353 + 1) * P_353[r_353]
            + cost_of_tree_353(root_353, i_353, r_353 - 1, depth_353 + 1)
            + cost_of_tree_353(root_353, r_353 + 1, j_353, depth_353 + 1))


def brute_min_cost_353(i_353, j_353, depth_353=0):
    """Try every root at every level (exponential) - check for small n."""
    if i_353 > j_353:
        return (depth_353 + 1) * Q_353[j_353]
    return min((depth_353 + 1) * P_353[r_353]
               + brute_min_cost_353(i_353, r_353 - 1, depth_353 + 1)
               + brute_min_cost_353(r_353 + 1, j_353, depth_353 + 1)
               for r_353 in range(i_353, j_353 + 1))


def main_353():
    n_353 = 5
    e_353, w_353, root_353 = optimal_bst_353(P_353, Q_353, n_353)
    print("Optimal BST for k1..k5")
    print(f"  p = {P_353[1:]}\n  q = {Q_353}")
    print("\ne[i][j] (expected cost), rows i = 1..6, columns j = 0..5")
    for i_353 in range(1, n_353 + 2):
        print("  " + " ".join(f"{e_353[i_353][j_353]:5.2f}" if j_353 >= i_353 - 1 else "     "
                              for j_353 in range(0, n_353 + 1)))
    print("\nroot[i][j], rows i = 1..5, columns j = 1..5")
    for i_353 in range(1, n_353 + 1):
        print("  " + " ".join(f"{root_353[i_353][j_353]:3d}" if j_353 >= i_353 else "   "
                              for j_353 in range(1, n_353 + 1)))
    print(f"\nMinimum expected search cost e[1][5] = {e_353[1][n_353]:.2f}  (expected 2.75)")
    print(f"Recomputed from the tree as sum(depth+1)*prob = "
          f"{cost_of_tree_353(root_353, 1, n_353):.2f}")
    print(f"Brute force over every possible tree         = "
          f"{brute_min_cost_353(1, n_353):.2f}")
    print("\nStructure of the optimal tree:")
    print_structure_353(root_353, 1, n_353)
    print("\nSideways drawing (root on the left, right subtree above):")
    draw_353(root_353, 1, n_353)


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Result: e[1][5] = 2.75, matching the expected value. The same 2.75 is
# obtained by (a) recomputing sum (depth+1) * probability over the tree that
# root[][] describes and (b) a brute-force search over every possible tree.
#
# Optimal tree:            k2
#                        /    \
#                      k1      k5
#                     /  \    /  \
#                   d0   d1  k4   d5
#                           /  \
#                          k3   d4
#                         /  \
#                        d2   d3
#
# Note the root is k2 and not k5, even though k5 has the highest p (0.20):
# the DP balances ALL probabilities (keys and the gaps between them), and
# putting k2 at the root keeps the heavy left part (p1 = 0.15, q1 = 0.10)
# shallow while k5 is still only one level down.
#
# Complexity: there are Theta(n^2) subproblems (i, j) and each tries up to
# n roots, so the DP is Theta(n^3) time and Theta(n^2) space. The brute force
# examines every BST shape (Catalan number C(n): 42 for n = 5), which grows
# like 4^n / n^1.5, so it is only usable for tiny n.
# =============================================================================
