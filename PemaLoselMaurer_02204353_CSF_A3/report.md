# CSF302 Assignment 3 – Fixing a Slow Quicksort

**Pema Losel Maurer – 02240353**

**AI tool used:** Claude (Anthropic) was used to help with the code.

## Part A – Implementation

quicksort_basic(a) is the textbook version: Lomuto partition with the last element as pivot, keys <= pivot go left, then two recursive calls.

quicksort_improved(a, cutoff=16) changes four things:

1. **Random pivot** (random.randint(lo, hi)), so no input order is reliably bad.
2. **Hoare-style partition** whose scans stop on keys *equal* to the pivot. Runs of equal amounts (Nu 100, Nu 500) are swapped evenly to both sides instead of all going left.
3. **Insertion sort** for any part of size ≤ cutoff.
4. **Recurse on the smaller part, loop on the larger.** The smaller part has at most n/2 elements, so recursion depth ≤ log₂ n (about 17 for n = 100,000).

A random pivot alone is not enough for the bank data: Lomuto still sends every key equal to the pivot to one side, so a run of equal amounts still splits k−1 : 0.

---

## Part B – Testing

test_sorts.py (pytest) has 31 tests, all passing:

- 600 random lists per sort (length 0–200, values from −1000 to 1000), each compared with sorted(); it also checks the sort is in place.
- quicksort_improved with cutoffs 1, 2, 4, 8, 16, 32, 64 and 1000 (100 random lists each).
- Edge cases for both sorts: empty, one element, two elements, all equal, already sorted, reverse sorted, negative numbers, bank amounts with duplicates.
- quicksort_improved on 50,000 sorted, reverse, all-equal and 0–9 values: no RecursionError.
- quicksort_basic on sorted input of length 2000 raises RecursionError (documents the bug).

---

## Part C – Analysis

### C.1 Timing results

Python 3.10, default recursion limit 1000. Each time is the median of 3 runs (5 for n = 100,000) on a fresh copy of the same input.

CRASH means RecursionError.

**Table 1. Time (ms) by input type and n**

| Input | Sort | 1k | 2k | 4k | 8k | 16k | 32k | 64k |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Random | basic | 0.71 | 1.39 | 3.33 | 6.58 | 14.8 | 31.5 | 67.1 |
| Random | improved | 0.58 | 1.28 | 2.66 | 5.75 | 13.0 | 28.1 | 58.3 |
| Random | sorted() | 0.05 | 0.13 | 0.28 | 0.72 | 1.35 | 3.14 | 7.39 |
| Sorted | basic | CRASH | CRASH | CRASH | CRASH | CRASH | CRASH | CRASH |
| Sorted | improved | 0.34 | 0.82 | 1.58 | 3.76 | 7.74 | 17.3 | 37.6 |
| Sorted | sorted() | 0.004 | 0.007 | 0.015 | 0.027 | 0.060 | 0.14 | 0.31 |
| Duplicates 0–9 | basic | 3.26 | 12.0 | 47.4 | 194.9 | CRASH | CRASH | CRASH |
| Duplicates 0–9 | improved | 0.43 | 0.93 | 2.05 | 4.33 | 9.71 | 19.6 | 42.0 |
| Duplicates 0–9 | sorted() | 0.04 | 0.09 | 0.21 | 0.38 | 0.73 | 1.67 | 3.03 |

- **Random:** both grow a little over 2× per doubling (Θ(n log n)); improved is 10–20% faster.
- **Sorted:** basic crashes from n = 1,000.
- **Duplicates:** basic grows about 4× per doubling (quadratic), then crashes from n = 16,000.

![Figure 1. Table 1 on log-log axes](fig1_times.png)

**Figure 1.** Table 1 on log–log axes.

### C.2 Why basic quicksort is slow

On sorted input the last element is the maximum, so Lomuto puts all other n−1 keys on the left and none on the right. Partitioning costs n−1 comparisons, giving

  **T(n) = T(n−1) + Θ(n),  T(1) = Θ(1).**

Unrolling (telescoping) the recurrence:

  T(n) = c(n + (n−1) + … + 2) + Θ(1) = c(n(n+1)/2 − 1) + Θ(1) = **Θ(n²)**.

The recursion depth is also Θ(n), so Python's 1,000-frame limit is hit at n ≈ 1,000.

With duplicates, keys <= pivot all go left, so each block of k equal keys follows T(k) = T(k−1) + Θ(k). With values 0–9, blocks have about n/10 keys, so the depth passes 1,000 at n = 16,000.

**Check.** With the recursion limit raised, basic on sorted input took 29, 112, 458, 1,882 and 7,495 ms for n = 1k–16k: about 4× per doubling, matching c·n² (Figure 2, right).

### C.3 Choosing the cutoff

**Chosen cutoff: 16**, the fastest, 35% faster than cutoff 1. Each value is the median of 15 runs.

**Table 2. quicksort_improved, n = 100,000 random**

| Cutoff | 1 | 4 | 8 | 16 | 32 | 64 |
|---|---:|---:|---:|---:|---:|---:|
| Time (ms) | 147.3 | 112.8 | 101.3 | **95.7** | 101.8 | 123.9 |

Cutoffs 8–32 are within about 6% of each other; above 32 the quadratic cost of insertion sort takes over (Figure 2, left).

![Figure 2. Cutoff sweep and quadratic check](fig2_cutoff_quadratic.png)

**Figure 2.** Left: cutoff sweep. Right: basic on sorted input against a c·n² fit.

### C.4 Comparison with sorted()

sorted() is faster on every input (n = 100,000, median of 5 runs).

**Table 3. Best version against sorted(), n = 100,000**

| Input | improved (ms) | sorted() (ms) | Time ratio | Comparisons, improved | Comparisons, sorted() | Comparison ratio |
|---|---:|---:|---:|---:|---:|---:|
| Random | 98.1 | 11.6 | 8.5× | 2,098,089 | 1,531,896 | 1.4× |
| Sorted | 57.3 | 0.48 | 119× | 1,919,513 | 99,999 | 19.2× |
| Duplicates 0–9 | 68.9 | 4.84 | 14× | 1,470,264 | 714,915 | 2.1× |

The comparison ratio shows the algorithm's share of the gap; the rest is the language (Part D, Q3).

---

## Part D – Critical Reflection

**1. Why did basic quicksort fail on sorted data, and which assumption broke?**
The average-case Θ(n log n) analysis assumes every input order is equally likely, so the last element is a random pivot that usually lands near the middle. The bank's data breaks that assumption: it arrives already sorted and full of repeated amounts. On sorted data the last element is always the maximum, so every split is n−1 : 0 and T(n) = T(n−1) + Θ(n) = Θ(n²). The depth is n, so Python's 1,000-frame limit stopped it at n = 1,000. On duplicates, sending equal keys to one side gave the same recurrence inside each block of equal values: time rose about 4× per doubling and it crashed at n = 16,000. Random data hid the problem completely: there basic was within about 20% of improved.

**2. Why does Θ(n²) insertion sort make quicksort faster?**
The Θ(n²) bound only matters for large n. On a part of 16 elements insertion sort does at most 120 comparisons in one tight loop, with no function calls. Quicksort would keep partitioning it down to single elements, roughly one partition step per element, each with a function call, a random.randint() call and loop set-up; in Python a call costs far more than a comparison. Also, after partitioning the small parts are close to sorted, where insertion sort is nearly linear. My results show both sides of this trade-off: cutoff 16 took 96 ms against 147 ms for cutoff 1, but cutoff 64 rose again to 124 ms as the quadratic term grew.

**3. Why is sorted() still faster, and how much is algorithm versus language?**
I separated the two by counting comparisons. On random data my quicksort made only 1.4× more comparisons than sorted() (Timsort), but was 8.5× slower, so about 6× of the gap is the language: my loop runs as interpreted bytecode, while Timsort runs in C and compares ints directly. On sorted data the picture flips. Timsort finds one natural run and stops after n − 1 = 99,999 comparisons; quicksort still made 1.9 million, 19× more. Of the 119× time gap, the algorithm explains about 19× and the language about 6×. So on random data the gap is mostly language, but on the bank's sorted data it is mostly algorithm: an adaptive sort that detects existing order beats even a well-tuned quicksort.
