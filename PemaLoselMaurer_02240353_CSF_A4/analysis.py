"""CSF302 Assignment 4 - Part C.   Run with:  py analysis.py

Prints the counterexample results (C.1) and the revenue-ratio table (C.3),
and saves fig1_ratios.png.
"""

import random
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from booking import best_schedule, greedy_earliest_finish, greedy_highest_fee

GREEDY = {"Earliest finish": greedy_earliest_finish, "Highest fee": greedy_highest_fee}


# C.1 counterexample: both greedy rules earn less than the optimum
COUNTEREXAMPLE = [(8, 10, 1000), (9, 12, 5000), (12, 15, 5000), (9, 15, 8000)]


def random_requests(rng, n):
    """Start hour 0..99, length 1..20 hours, fee Nu 1,000..10,000."""
    reqs = []
    for _ in range(n):
        s = rng.randint(0, 99)
        reqs.append((s, s + rng.randint(1, 20), rng.randint(1000, 10000)))
    return reqs


def main():
    print("C.1 counterexample:", COUNTEREXAMPLE)
    for name, fn in GREEDY.items():
        print(f"  {name:16s} -> {fn(COUNTEREXAMPLE)}")
    print(f"  {'Optimum (DP)':16s} -> {best_schedule(COUNTEREXAMPLE)}")

    # C.3: 1,000 random inputs of 50 requests
    rng = random.Random(302)
    ratios = {name: [] for name in GREEDY}
    for _ in range(1000):
        reqs = random_requests(rng, 50)
        opt = best_schedule(reqs)[0]
        for name, fn in GREEDY.items():
            ratios[name].append(fn(reqs)[0] / opt)

    print("\nC.3 greedy revenue / optimal revenue (1,000 inputs, n = 50):")
    print(f"  {'Rule':16s} {'Average':>8s} {'Worst':>8s}")
    for name, r in ratios.items():
        print(f"  {name:16s} {statistics.fmean(r):8.3f} {min(r):8.3f}")

    fig, ax = plt.subplots(figsize=(7, 3.4))
    bins = [i / 100 for i in range(40, 101, 2)]
    for name, colour in zip(ratios, ["#1f77b4", "#d62728"]):
        ax.hist(ratios[name], bins=bins, alpha=0.6, color=colour,
                label=f"{name} (average {statistics.fmean(ratios[name]):.3f})")
    ax.set_xlabel("Greedy revenue / optimal revenue")
    ax.set_ylabel("Number of inputs (of 1,000)")
    ax.set_title("Figure 1: Greedy revenue as a fraction of the optimum (n = 50)")
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("fig1_ratios.png", dpi=150)
    print("\nSaved fig1_ratios.png")


if __name__ == "__main__":
    main()
