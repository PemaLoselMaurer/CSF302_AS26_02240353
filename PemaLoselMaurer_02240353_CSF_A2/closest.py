"""CSF302 Assignment 2 - Closest Camera Traps.

Part A: closest_pair_brute and closest_pair (divide and conquer).
Part C: running  py closest.py  times both functions for n = 1,000 .. 64,000,
        prints the timing table, saves timing_loglog.png and finds the
        crossover point.

Every function takes a list of n >= 2 points (x, y) and returns (d, i, j):
the smallest distance d and the indices i < j of the two points.
"""

import math
import random
import statistics
import time


def _check(points):
    if len(points) < 2:
        raise ValueError("need at least 2 points")


def _dist2(p, q):
    """Squared distance (no square root, so comparisons stay exact for ints)."""
    dx = p[0] - q[0]
    dy = p[1] - q[1]
    return dx * dx + dy * dy


# A.1 ------------------------------------------------------------------------

def _brute(points, time_limit=None):
    """Compare every pair. If time_limit (seconds) is given and passed,
    raise TimeoutError (used only by the Part C timing)."""
    _check(points)
    n = len(points)
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    best, bi, bj = math.inf, 0, 1
    start = time.perf_counter()
    for i in range(n - 1):
        xi, yi = xs[i], ys[i]
        for j in range(i + 1, n):
            dx = xi - xs[j]
            dy = yi - ys[j]
            d2 = dx * dx + dy * dy
            if d2 < best:
                best, bi, bj = d2, i, j
        if time_limit is not None and time.perf_counter() - start > time_limit:
            raise TimeoutError
    return math.sqrt(best), bi, bj


def closest_pair_brute(points):
    """Theta(n^2): check all n(n-1)/2 pairs."""
    return _brute(points)


# A.2 ------------------------------------------------------------------------

def closest_pair(points):
    """Divide and conquer, Theta(n log n).

    The points are sorted by x once. Each call splits its x-sorted list at
    the middle, solves both halves, and returns its points sorted by y by
    merging the two halves (as in merge sort), so no call needs to sort.
    The strip holds the points within delta of the dividing line, in y order;
    each strip point is compared only with the next points whose y-distance
    is below delta (at most 7 of them).
    """
    _check(points)
    by_x = sorted(range(len(points)), key=lambda k: (points[k][0], points[k][1]))

    def solve(ids):
        # returns (best squared distance, i, j, ids sorted by y)
        m = len(ids)
        if m <= 3:                                   # base case: brute force
            best, bi, bj = math.inf, -1, -1
            for a in range(m):
                for b in range(a + 1, m):
                    d2 = _dist2(points[ids[a]], points[ids[b]])
                    if d2 < best:
                        best, bi, bj = d2, ids[a], ids[b]
            return best, bi, bj, sorted(ids, key=lambda k: points[k][1])

        mid = m // 2
        mid_x = points[ids[mid]][0]                  # dividing line
        dl, il, jl, left = solve(ids[:mid])
        dr, ir, jr, right = solve(ids[mid:])
        best, bi, bj = (dl, il, jl) if dl <= dr else (dr, ir, jr)

        # merge the two y-sorted halves
        merged = []
        a = b = 0
        while a < len(left) and b < len(right):
            if points[left[a]][1] <= points[right[b]][1]:
                merged.append(left[a])
                a += 1
            else:
                merged.append(right[b])
                b += 1
        merged.extend(left[a:])
        merged.extend(right[b:])

        # strip of width 2*delta around the dividing line, already in y order
        strip = [k for k in merged if (points[k][0] - mid_x) ** 2 < best]
        for s in range(len(strip)):
            p = points[strip[s]]
            for t in range(s + 1, len(strip)):
                q = points[strip[t]]
                dy = q[1] - p[1]
                if dy * dy >= best:                  # too far up: stop
                    break
                d2 = _dist2(p, q)
                if d2 < best:
                    best, bi, bj = d2, strip[s], strip[t]
        return best, bi, bj, merged

    best, i, j, _ = solve(by_x)
    return math.sqrt(best), min(i, j), max(i, j)


# Part C ---------------------------------------------------------------------

SIZES = [1000, 2000, 4000, 8000, 16000, 32000, 64000]
LIMIT = 60.0          # stop brute force after 60 seconds
REPEATS = 3


def random_points(n, rng):
    """n camera traps on a 1,000,000 x 1,000,000 map grid."""
    return [(rng.randint(0, 10**6), rng.randint(0, 10**6)) for _ in range(n)]


def _median_time(fn, points, repeats=REPEATS):
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn(points)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def benchmark(sizes=SIZES, seed=302, state=None):
    """Time both functions. Points are generated outside the timed region.
    Divide and conquer: median of 3 runs. Brute force: median of 3 runs while a
    run takes under 5 s, otherwise a single run; once a run passes 60 s the
    brute force is stopped and not run for larger n."""
    state = state if state is not None else {"rows": {}, "brute_on": True}
    for n in sizes:
        pts = random_points(n, random.Random(seed + n))
        t_dc = _median_time(closest_pair, pts)
        t_bf = None
        if state["brute_on"]:
            try:
                t0 = time.perf_counter()
                res = _brute(pts, LIMIT)
                t_bf = time.perf_counter() - t0
                if t_bf < 5:
                    t_bf = _median_time(closest_pair_brute, pts)
                assert math.isclose(res[0], closest_pair(pts)[0])
            except TimeoutError:
                state["brute_on"] = False
        state["rows"][n] = (t_bf, t_dc)
        shown = f"{t_bf:.4f}" if t_bf is not None else "stopped"
        print(f"  n = {n:>6}: brute {shown:>9} s, divide and conquer {t_dc:.4f} s",
              flush=True)
    return state


def print_table(state):
    rows = state["rows"]
    print("\nTable 1. Running time in seconds")
    print(f"| {'n':>6} | {'brute force (s)':>15} | {'divide & conquer (s)':>20} |"
          f" {'brute / D&C':>11} |")
    print(f"|{'-' * 8}|{'-' * 17}|{'-' * 22}|{'-' * 13}|")
    stopped = False
    for n in sorted(rows):
        t_bf, t_dc = rows[n]
        if t_bf is None:
            bf = "> 60 (stopped)" if not stopped else "not run"
            stopped = True
            ratio = "-"
        else:
            bf = f"{t_bf:.4f}"
            ratio = f"{t_bf / t_dc:.0f}x"
        print(f"| {n:>6} | {bf:>15} | {t_dc:>20.4f} | {ratio:>11} |")


def plot(state, filename="timing_loglog.png"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = state["rows"]
    ns = sorted(rows)
    bf = [(n, rows[n][0]) for n in ns if rows[n][0] is not None]
    plt.figure(figsize=(7, 4.5))
    plt.loglog([n for n, _ in bf], [t for _, t in bf], "o-", label="brute force")
    plt.loglog(ns, [rows[n][1] for n in ns], "s-", label="divide and conquer")
    # reference slopes through the first point of each curve
    n0 = ns[0]
    plt.loglog(ns, [bf[0][1] * (n / n0) ** 2 for n in ns], ":", color="grey",
               label="slope 2 (n^2)")
    plt.loglog(ns, [rows[n0][1] * (n * math.log2(n)) / (n0 * math.log2(n0)) for n in ns],
               "--", color="grey", label="n log n")
    plt.axhline(LIMIT, color="red", lw=0.8, label="60 s limit")
    plt.xlabel("number of points n")
    plt.ylabel("time (s)")
    plt.title("Figure 1. Closest pair: running time (log-log)")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    print(f"Saved {filename}")


def _per_call(fn, pts, min_time=0.02, repeats=5):
    """Time of one call, for very small n (loop until min_time, median of 5)."""
    loops = 1
    while True:
        t0 = time.perf_counter()
        for _ in range(loops):
            fn(pts)
        if time.perf_counter() - t0 >= min_time:
            break
        loops *= 2
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        for _ in range(loops):
            fn(pts)
        times.append((time.perf_counter() - t0) / loops)
    return statistics.median(times)


def crossover(n_max=200, seed=302):
    """Smallest n where divide and conquer is faster than brute force and
    stays faster for every larger n up to n_max."""
    rng = random.Random(seed)
    faster = {}
    for n in range(2, n_max + 1):
        pts = random_points(n, rng)
        faster[n] = (_per_call(closest_pair, pts), _per_call(closest_pair_brute, pts))
    first = next(n for n in faster if faster[n][0] < faster[n][1])
    stays = next(n for n in faster
                 if all(faster[m][0] < faster[m][1] for m in range(n, n_max + 1)))
    print(f"\nCrossover (n = 2..{n_max}, random points):")
    shown = [2, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 150, n_max, first, stays]
    for n in sorted(set(m for m in shown if m <= n_max)):
        d, b = faster[n]
        print(f"  n = {n:>4}: brute {b * 1e6:9.1f} us, D&C {d * 1e6:9.1f} us"
              f"  {'D&C faster' if d < b else 'brute faster'}")
    print(f"  first n where D&C is faster          : {first}")
    print(f"  smallest n from which D&C stays faster: {stays}")
    return first, stays, faster


if __name__ == "__main__":
    print("Part C timing (this takes a few minutes)")
    st = benchmark()
    print_table(st)
    plot(st)
    crossover()
