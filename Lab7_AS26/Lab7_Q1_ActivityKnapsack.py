# =============================================================================
# CSF302 Lab 7 - Q1: Activity Selection and Knapsack
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
1. greedy activity selection by earliest finish time; activities are read as
   (start, finish) pairs from the keyboard, the selected set is printed
2. greedy by earliest start and by shortest duration; random testing finds an
   input where each one selects fewer activities than earliest finish
3. fractional knapsack: highest value/weight ratio first
4. same ratio rule on 0/1 knapsack vs DP on random inputs; worst ratio
"""

import random

random.seed(353)


# ---------------------------------------------------------------------------
# 1 + 2. activity selection with three greedy rules
#   an activity [s, f) is compatible with the last chosen one if s >= its f
# ---------------------------------------------------------------------------
def select_earliest_finish_353(acts_353):
    chosen_353 = []
    last_finish_353 = float("-inf")
    for s_353, f_353 in sorted(acts_353, key=lambda a_353: a_353[1]):
        if s_353 >= last_finish_353:
            chosen_353.append((s_353, f_353))
            last_finish_353 = f_353
    return chosen_353


def compatible_353(a_353, chosen_353):
    return all(a_353[0] >= c_353[1] or a_353[1] <= c_353[0] for c_353 in chosen_353)


def select_by_rule_353(acts_353, key_353):
    """generic greedy: scan in key order, take anything that does not overlap"""
    chosen_353 = []
    for a_353 in sorted(acts_353, key=key_353):
        if compatible_353(a_353, chosen_353):
            chosen_353.append(a_353)
    return sorted(chosen_353, key=lambda a_353: a_353[0])


def select_earliest_start_353(acts_353):
    return select_by_rule_353(acts_353, lambda a_353: (a_353[0], a_353[1]))


def select_shortest_353(acts_353):
    return select_by_rule_353(acts_353, lambda a_353: (a_353[1] - a_353[0], a_353[0]))


def read_activities_353():
    print("Q1.1 Enter activities as 'start finish' (one pair per line).")
    print("     Press Enter on an empty line to finish "
          "(empty first line = use the CLRS example).")
    acts_353 = []
    while True:
        try:
            line_353 = input("  activity: ").strip()
        except EOFError:
            break
        if not line_353:
            break
        parts_353 = line_353.replace(",", " ").split()
        if len(parts_353) != 2:
            print("    need exactly two numbers")
            continue
        try:
            s_353, f_353 = float(parts_353[0]), float(parts_353[1])
        except ValueError:
            print("    not a number")
            continue
        if f_353 <= s_353:
            print("    finish must be after start")
            continue
        s_353 = int(s_353) if s_353.is_integer() else s_353
        f_353 = int(f_353) if f_353.is_integer() else f_353
        acts_353.append((s_353, f_353))
    if not acts_353:
        acts_353 = [(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10),
                    (8, 11), (8, 12), (2, 14), (12, 16)]
        print("  (using CLRS example)")
    return acts_353


def brute_max_activities_353(acts_353):
    best_353 = 0
    n_353 = len(acts_353)
    for mask_353 in range(1 << n_353):
        sub_353 = [acts_353[i_353] for i_353 in range(n_353) if mask_353 >> i_353 & 1]
        sub_353.sort()
        if all(sub_353[i_353][1] <= sub_353[i_353 + 1][0] for i_353 in range(len(sub_353) - 1)):
            best_353 = max(best_353, len(sub_353))
    return best_353


def activity_part_353():
    acts_353 = read_activities_353()
    print(f"  input ({len(acts_353)} activities): {acts_353}")
    ef_353 = select_earliest_finish_353(acts_353)
    print(f"  earliest-finish selection ({len(ef_353)}): {ef_353}")
    print(f"  earliest-start  selection ({len(select_earliest_start_353(acts_353))}): "
          f"{select_earliest_start_353(acts_353)}")
    print(f"  shortest-dur.   selection ({len(select_shortest_353(acts_353))}): "
          f"{select_shortest_353(acts_353)}")
    if len(acts_353) <= 18:
        print(f"  brute-force maximum: {brute_max_activities_353(acts_353)}")
    print()


def random_counterexamples_353():
    print("Q1.2 Random testing: inputs where the other rules lose to earliest finish")
    found_353 = {}
    trials_353 = 0
    ef_correct_353 = True
    for n_353 in range(2, 9):                  # small inputs first -> small examples
        for _ in range(3000):
            trials_353 += 1
            acts_353 = []
            for _ in range(n_353):
                s_353 = random.randint(0, 10)
                acts_353.append((s_353, s_353 + random.randint(1, 6)))
            best_353 = len(select_earliest_finish_353(acts_353))
            if n_353 <= 6:
                ef_correct_353 &= best_353 == brute_max_activities_353(acts_353)
            for name_353, fn_353 in [("earliest start", select_earliest_start_353),
                                     ("shortest duration", select_shortest_353)]:
                got_353 = len(fn_353(acts_353))
                if got_353 < best_353 and name_353 not in found_353:
                    found_353[name_353] = (sorted(acts_353), fn_353(acts_353),
                                           select_earliest_finish_353(acts_353))
        if len(found_353) == 2:
            break
    for name_353, (acts_353, bad_353, good_353) in found_353.items():
        print(f"  {name_353} fails on {acts_353}")
        print(f"     {name_353} picks {len(bad_353)}: {bad_353}")
        print(f"     earliest finish picks {len(good_353)}: {good_353}")
    print(f"  ({trials_353} random inputs tried; earliest finish matched brute force "
          f"on every input with n <= 6: {ef_correct_353})\n")


# ---------------------------------------------------------------------------
# 3. fractional knapsack
# ---------------------------------------------------------------------------
def fractional_knapsack_353(items_353, cap_353):
    """items = [(value, weight)]; returns (total value, [(index, fraction)])"""
    order_353 = sorted(range(len(items_353)),
                       key=lambda i_353: items_353[i_353][0] / items_353[i_353][1],
                       reverse=True)
    total_353 = 0.0
    taken_353 = []
    room_353 = cap_353
    for i_353 in order_353:
        if room_353 <= 0:
            break
        v_353, w_353 = items_353[i_353]
        frac_353 = min(1.0, room_353 / w_353)
        total_353 += frac_353 * v_353
        room_353 -= frac_353 * w_353
        taken_353.append((i_353, frac_353))
    return total_353, taken_353


def fractional_part_353():
    items_353 = [(60, 10), (100, 20), (120, 30)]
    cap_353 = 50
    val_353, taken_353 = fractional_knapsack_353(items_353, cap_353)
    print("Q1.3 Fractional knapsack, items (value, weight) =", items_353, "W =", cap_353)
    for i_353, f_353 in taken_353:
        v_353, w_353 = items_353[i_353]
        print(f"     item {i_353 + 1}: ratio {v_353 / w_353:.1f}, take {f_353:.3f} "
              f"-> value {f_353 * v_353:.1f}")
    print(f"  total value = {val_353:.1f}   (CLRS answer: 240)\n")


# ---------------------------------------------------------------------------
# 4. 0/1 knapsack: ratio greedy vs DP
# ---------------------------------------------------------------------------
def greedy_01_353(items_353, cap_353):
    order_353 = sorted(items_353, key=lambda it_353: it_353[0] / it_353[1], reverse=True)
    total_353 = 0
    room_353 = cap_353
    for v_353, w_353 in order_353:
        if w_353 <= room_353:          # whole item or nothing
            total_353 += v_353
            room_353 -= w_353
    return total_353


def dp_01_353(items_353, cap_353):
    best_353 = [0] * (cap_353 + 1)
    for v_353, w_353 in items_353:
        for c_353 in range(cap_353, w_353 - 1, -1):
            if best_353[c_353 - w_353] + v_353 > best_353[c_353]:
                best_353[c_353] = best_353[c_353 - w_353] + v_353
    return best_353[cap_353]


def brute_01_353(items_353, cap_353):
    best_353 = 0
    n_353 = len(items_353)
    for mask_353 in range(1 << n_353):
        w_353 = v_353 = 0
        for i_353 in range(n_353):
            if mask_353 >> i_353 & 1:
                v_353 += items_353[i_353][0]
                w_353 += items_353[i_353][1]
        if w_353 <= cap_353:
            best_353 = max(best_353, v_353)
    return best_353


def knapsack01_part_353():
    print("Q1.4 0/1 knapsack: ratio greedy vs DP on random inputs")
    worst_353 = (1.0, None)
    trials_353 = 5000
    optimal_count_353 = 0
    dp_ok_353 = True
    ratios_353 = []
    for t_353 in range(trials_353):
        n_353 = random.randint(2, 12)
        items_353 = [(random.randint(1, 100), random.randint(1, 50)) for _ in range(n_353)]
        cap_353 = random.randint(10, 120)
        g_353 = greedy_01_353(items_353, cap_353)
        d_353 = dp_01_353(items_353, cap_353)
        if t_353 < 500:
            dp_ok_353 &= d_353 == brute_01_353(items_353, cap_353)
        if d_353 == 0:
            continue
        r_353 = g_353 / d_353
        ratios_353.append(r_353)
        optimal_count_353 += g_353 == d_353
        if r_353 < worst_353[0]:
            worst_353 = (r_353, (items_353, cap_353, g_353, d_353))
    print(f"  DP checked against brute force on 500 inputs: {dp_ok_353}")
    print(f"  {len(ratios_353)} random inputs (2-12 items, values 1-100, weights 1-50)")
    print(f"  greedy optimal in {optimal_count_353} cases "
          f"({100 * optimal_count_353 / len(ratios_353):.1f} %), "
          f"mean greedy/optimal = {sum(ratios_353) / len(ratios_353):.4f}")
    r_353, (items_353, cap_353, g_353, d_353) = worst_353
    print(f"  WORST greedy/optimal ratio found = {r_353:.4f}")
    print(f"     items (value, weight) = {items_353}, W = {cap_353}")
    print(f"     greedy value = {g_353}, DP optimal = {d_353}")
    # the classic bad case: one tiny high-ratio item blocks one big item
    items_353 = [(2, 1), (100, 100)]
    print(f"  constructed bad case {items_353}, W = 100: greedy "
          f"{greedy_01_353(items_353, 100)}, optimal {dp_01_353(items_353, 100)} "
          f"-> ratio {greedy_01_353(items_353, 100) / dp_01_353(items_353, 100):.2f}\n")


def main_353():
    activity_part_353()
    random_counterexamples_353()
    fractional_part_353()
    knapsack01_part_353()


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Q1.1 CLRS input (11 activities): earliest finish selects
#   (1,4) (5,7) (8,11) (12,16) = 4 activities, equal to the brute-force maximum.
#   Sorting is O(n log n) and the scan is O(n), so the greedy is O(n log n).
#
# Q1.2 Random testing found small counterexamples for the other two rules:
#   earliest start   : [(1,7), (3,4), (5,6)] -> picks only (1,7) (1 activity)
#                      earliest finish picks (3,4), (5,6)     (2 activities)
#     an activity that starts first can be very long and block everything.
#   shortest duration: [(6,9), (8,10), (9,11)] -> picks only (8,10) (1 activity)
#                      earliest finish picks (6,9), (9,11)    (2 activities)
#     a short activity can sit across the boundary of two longer compatible
#     ones and block both.
#   Earliest finish matched the brute-force optimum on every random input
#   with n <= 6. This agrees with the exchange argument: the activity that
#   finishes first can always replace the first activity of any optimal
#   solution, leaving the most room for the rest.
#
# Q1.3 Fractional knapsack (CLRS items, W = 50): items 1 and 2 whole, 2/3 of
#   item 3 -> 240, the known optimum. Taking items by highest value/weight is
#   optimal when items can be split, because any unit of capacity is best
#   spent on the highest-ratio material still available. O(n log n).
#
# Q1.4 The same ratio rule on 0/1 knapsack is NOT optimal:
#   over 4890 random inputs it was optimal in 77.1 % of cases, mean
#   greedy/optimal = 0.979, but the worst ratio found was 0.2025:
#     items (value, weight) = (41,48), (79,39), (16,4), W = 39
#     greedy takes (16,4) first (ratio 4.0 > 2.03), then (79,39) no longer
#     fits -> 16, while the optimum takes only (79,39) -> 79.
#   The constructed case (2,1), (100,100), W = 100 gives 2 vs 100 (ratio
#   0.02), and scaling it shows the ratio can be made arbitrarily close to 0:
#   the greedy has no constant approximation guarantee. The DP (O(nW)) is
#   always exact - it agreed with brute force on 500 inputs. Greedy fails
#   because items cannot be split, so a high-ratio small item can waste the
#   capacity that a slightly lower-ratio large item needed.
# =============================================================================
