"""CSF302 Assignment 4 - Booking the Hall (Part A).

A request is a tuple (start, finish, fee). Two requests fit together if one
finishes no later than the other starts (ending at 12 and starting at 12 fit).

Every function returns (total_fee, chosen): the total fee and the list of
indices of the accepted requests, in ascending order.
"""

from bisect import bisect_right
from itertools import combinations


def fits(a, b):
    """True if requests a and b can both use the hall."""
    return a[1] <= b[0] or b[1] <= a[0]


def _by_finish(requests):
    """Indices sorted by finish time (ties broken by start time)."""
    return sorted(range(len(requests)),
                  key=lambda i: (requests[i][1], requests[i][0]))


# A.1 ------------------------------------------------------------------------

def greedy_earliest_finish(requests):
    """Sort by finish time and accept each request that fits.

    Requests are scanned in finish order, so a request fits with everything
    accepted so far exactly when it starts no earlier than the last accepted
    finish.   Time O(n log n).
    """
    total, chosen = 0, []
    last_finish = float("-inf")
    for i in _by_finish(requests):
        start, finish, fee = requests[i]
        if start >= last_finish:
            chosen.append(i)
            total += fee
            last_finish = finish
    return total, sorted(chosen)


# A.2 ------------------------------------------------------------------------

def greedy_highest_fee(requests):
    """Sort by fee, highest first, and accept each request that fits.

    Each request is checked against every request accepted so far.
    Time O(n log n + n*k), k accepted <= n, so O(n^2).
    """
    order = sorted(range(len(requests)),
                   key=lambda i: (-requests[i][2], requests[i][1]))
    total, chosen = 0, []
    for i in order:
        if all(fits(requests[i], requests[j]) for j in chosen):
            chosen.append(i)
            total += requests[i][2]
    return total, sorted(chosen)


# A.3 ------------------------------------------------------------------------

def best_schedule(requests):
    """Dynamic programming (weighted interval scheduling).

    Sort by finish time: r_1..r_n (1-based).
      p(j)   = last request i < j with finish(r_i) <= start(r_j), 0 if none
      OPT(0) = 0
      OPT(j) = max(OPT(j-1), fee_j + OPT(p(j)))
    The chosen requests are reconstructed by walking back from j = n.
    Time O(n log n): sort + one binary search per request for p(j).
    """
    n = len(requests)
    order = _by_finish(requests)
    finishes = [requests[i][1] for i in order]

    # number of earlier requests finishing by start(r_j) = index of the last one
    p = [0] * (n + 1)
    for j in range(1, n + 1):
        p[j] = bisect_right(finishes, requests[order[j - 1]][0], 0, j - 1)

    opt = [0] * (n + 1)
    for j in range(1, n + 1):
        fee_j = requests[order[j - 1]][2]
        opt[j] = max(opt[j - 1], fee_j + opt[p[j]])

    chosen = []
    j = n
    while j > 0:
        fee_j = requests[order[j - 1]][2]
        if fee_j + opt[p[j]] >= opt[j - 1]:     # r_j is in an optimal schedule
            chosen.append(order[j - 1])
            j = p[j]
        else:
            j -= 1
    return opt[n], sorted(chosen)


# A.4 ------------------------------------------------------------------------

def brute_force(requests):
    """Try every subset (for checking only, n <= 15).   Time O(2^n * n^2)."""
    n = len(requests)
    best_total, best_set = 0, []
    for mask in range(1 << n):
        subset = [i for i in range(n) if mask >> i & 1]
        if all(fits(requests[a], requests[b]) for a, b in combinations(subset, 2)):
            total = sum(requests[i][2] for i in subset)
            if total > best_total:
                best_total, best_set = total, subset
    return best_total, best_set
