# CSF302 Assignment 2 – Closest Camera Traps

**Pema Losel Maurer – 02240353**

**AI tool used:** Claude (Anthropic) was used to help with the code, the tests and this report.

---

## Part C – Analysis

### C.1 Recurrence and solution

Each recursive call solves two halves of n/2 points (2T(n/2)), then merges by y, builds the strip and checks each strip point against at most 7 neighbours, all in Θ(n):

  **T(n) = 2T(n/2) + Θ(n),  T(n) = Θ(1) for n ≤ 3.**

**Master Method:** a = 2, b = 2, f(n) = Θ(n) = Θ(n^(log₂ 2)), so **case 2** gives T(n) = **Θ(n log n)**. The initial sort by x is also Θ(n log n), so the total is **Θ(n log n)**. Brute force checks n(n−1)/2 pairs: **Θ(n²)**.

### C.2 Timing

Random integer points on a 1,000,000 × 1,000,000 grid; median of 3 runs (brute force runs over 5 s timed once). Intel Core i7-12700H, Python 3.10.

**Table 1. Running time (seconds) of both algorithms**

| n | Brute force (s) | Divide and conquer (s) | Brute / D&C |
|---:|---:|---:|---:|
| 1,000 | 0.0474 | 0.0041 | 11× |
| 2,000 | 0.1885 | 0.0095 | 20× |
| 4,000 | 0.7283 | 0.0212 | 34× |
| 8,000 | 3.0050 | 0.0445 | 67× |
| 16,000 | 11.6780 | 0.1000 | 117× |
| 32,000 | 46.5104 | 0.2252 | 207× |
| 64,000 | > 60 (stopped) | 0.5614 | – |

**Table 2. Growth factor when n doubles**

| n → 2n | Brute force | Divide and conquer |
|---|---:|---:|
| 1,000 → 2,000 | 3.98 | 2.32 |
| 2,000 → 4,000 | 3.86 | 2.23 |
| 4,000 → 8,000 | 4.13 | 2.10 |
| 8,000 → 16,000 | 3.89 | 2.25 |
| 16,000 → 32,000 | 3.98 | 2.25 |
| 32,000 → 64,000 | – | 2.49 |
| **Theory** | **4** (n²) | **≈ 2.1–2.2** (n log n) |

![Figure 1. Log-log graph of running time against n](timing_loglog.png)

**Figure 1.** Running time against n on log-log axes, with n² (dotted) and n log n (dashed) reference lines and the 60 s limit (red).

Brute force has slope ≈ **1.99** (Θ(n²)); divide and conquer has slope ≈ **1.18** and follows the n log n line.

### C.3 Crossover point

Both functions were timed on random inputs for every n from 2 to 200 (median of 5 batches).

**Table 3. Time per call (µs) near the crossover**

| n | 10 | 20 | 30 | 40 | 47 | 50 | 57 | 70 | 100 | 200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Brute force | 5.4 | 18.6 | 40.0 | 74.2 | 97.3 | 110.5 | 141.9 | 210.9 | 424.3 | 1878.8 |
| D&C | 15.1 | 34.9 | 66.6 | 86.6 | 96.5 | 110.5 | 138.8 | 181.5 | 247.2 | 601.6 |

Divide and conquer is first faster at n = 47 and always faster from n = 57, so the **crossover on my machine is n ≈ 50**.

---

## Part D – Critical Reflection

**1. Did the measured growth match the recurrence?**
Yes. Each time n doubled, brute force took 3.86–4.13 times longer, very close to the 4× that Θ(n²) predicts, and its log-log slope was 1.99. Divide and conquer grew by 2.10–2.32 per doubling, while n log n predicts about 2.1–2.2. Its slope of 1.18 is slightly above 1 because of the log n factor, and it lies on the n log n reference line in Figure 1. The last step (32,000 → 64,000) was 2.49, a bit high. I think this is because at that size the many lists created during the merges no longer fit in the CPU cache and Python's garbage collector runs more often. That is a memory cost, not a change in the algorithm's complexity.

**2. Why is brute force faster for small n?**
Θ-notation hides constants. Brute force does one tight inner loop with a few subtractions and multiplications per pair. Divide and conquer first sorts, then makes recursive calls, slices lists, merges by y and builds a strip at every level, and each of those Python steps costs much more than one distance check. For n = 10 brute force needs only 45 distance checks (5.4 µs), while D&C took 15.1 µs. The n² term only outgrows this overhead at about n ≈ 50.

**3. Hardest edge case, and how testing helped**
The hardest case was the closest pair lying across the dividing line, and the related vertical-line case. In both, the answer is not in either half and can only be found in the strip, so the strip has to be in y order and the inner loop has to stop at exactly the right point. With all points on one vertical line, every point is in the strip. I tested a hand-made example where both halves have pairs at least 10 apart but the answer (distance 2) crosses the line, plus 50 random vertical lines. Checking every result against the brute force on 600 random inputs gave me confidence that no pruning step skips a pair it needs. All 610 tests passed.
