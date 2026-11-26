"""Draw the report figures from results.json."""

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

with open("results.json") as f:
    R = json.load(f)

sizes = R["sizes"]
TITLES = {"random": "Random", "sorted": "Already sorted", "dups": "Many duplicates (0-9)"}
STYLE = {"basic": ("#d62728", "o"), "improved": ("#1f77b4", "s"), "sorted()": ("#7f7f7f", "^")}

# Figure 1: time vs n, one panel per input type, log-log
fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), sharey=True)
for ax, kind in zip(axes, ["random", "sorted", "dups"]):
    for name, row in R["main"][kind].items():
        colour, marker = STYLE[name]
        xs = [n for n in sizes if row[str(n)] != "CRASH"]
        ys = [row[str(n)] * 1000 for n in xs]
        if xs:
            ax.plot(xs, ys, marker=marker, color=colour, label=name, ms=4)
        crashes = [n for n in sizes if row[str(n)] == "CRASH"]
        if crashes:
            ax.axvline(crashes[0], color=colour, ls=":", lw=1)
            ax.text(crashes[0], 0.0045, f" {name}\n CRASH\n n≥{crashes[0]:,}",
                    color=colour, fontsize=7.5, va="bottom")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xticks(sizes)
    ax.set_xticklabels([f"{n // 1000}k" for n in sizes], fontsize=8)
    ax.set_title(TITLES[kind], fontsize=10)
    ax.set_xlabel("n (list length)")
    ax.grid(True, which="major", alpha=0.3)
axes[0].set_ylabel("time (ms, log scale)")
axes[0].legend(fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig("fig1_times.png", dpi=200)

# Figure 2: cutoff sweep + basic-on-sorted quadratic growth
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.2))
cs = [int(c) for c in R["cutoff"]]
ts = [R["cutoff"][str(c)] * 1000 for c in cs]
best = int(R["best_cutoff"])
a1.plot(cs, ts, marker="o", color="#1f77b4")
a1.plot([best], [R["cutoff"][str(best)] * 1000], marker="o", ms=10, mfc="none", color="#d62728")
a1.annotate(f"best: cutoff = {best}", (best, R["cutoff"][str(best)] * 1000),
            textcoords="offset points", xytext=(-45, 24), fontsize=8, color="#d62728")
a1.set_xscale("log", base=2)
a1.set_xticks(cs)
a1.set_xticklabels(cs)
a1.set_xlabel("cutoff")
a1.set_ylabel("time (ms)")
a1.set_title("quicksort_improved, n = 100,000 random", fontsize=10)
a1.grid(True, alpha=0.3)

deep = {int(k): v for k, v in R["basic_sorted_deep"].items()}
ns = sorted(deep)
a2.plot(ns, [deep[n] for n in ns], marker="o", color="#d62728", label="measured")
c = deep[ns[-1]] / ns[-1] ** 2
a2.plot(ns, [c * n ** 2 for n in ns], ls="--", color="#7f7f7f", label="c·n² fit")
a2.set_xlabel("n")
a2.set_ylabel("time (s)")
a2.set_title("quicksort_basic on sorted input\n(recursion limit raised)", fontsize=10)
a2.legend(fontsize=8)
a2.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig("fig2_cutoff_quadratic.png", dpi=200)
print("ok")
