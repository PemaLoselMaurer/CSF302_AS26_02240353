# CSF302 Assignment 4 – Booking the Hall

**Pema Losel Maurer – 02240353**

**AI tool used:** Claude (Anthropic) was used to help with the code.

## Part A – Implementation

- greedy_earliest_finish: sort by finish time; accept a request if it starts no earlier than the last accepted finish.
- greedy_highest_fee: sort by fee, highest first; accept a request if it fits every request accepted so far.
- best_schedule: sort by finish time, find p(j) by binary search, fill OPT(j) = max(OPT(j−1), fee_j + OPT(p(j))), then walk back from OPT(n) to reconstruct the chosen requests.
- brute_force: try all 2ⁿ subsets and keep the best one in which every pair fits.

On the example from the sheet: greedy_earliest_finish → (7500, [0, 3, 4]) and best_schedule → (10000, [1, 4]).

---

## Part B – Testing

py -m pytest -v test_booking.py: 21 tests, all passing.

**Table 1. Tests**

| Requirement | Test |
|---|---|
| B.1 | best_schedule equals brute_force on 500 random inputs of 0–10 requests. |
| B.2 | No requests, one request, all overlapping, none overlapping, and back-to-back requests (one ends at 12, the next starts at 12). |
| B.3 | With all fees equal, greedy_earliest_finish equals brute_force on 500 random inputs. |

---

## Part C – Analysis

### C.1 Counterexample

**Table 2. A 4-request input where both greedy rules earn less than the optimum (times in hours, fees in Nu)**

| Index | Start–finish | Fee |
|---:|---|---:|
| 0 | 8–10 | 1000 |
| 1 | 9–12 | 5000 |
| 2 | 12–15 | 5000 |
| 3 | 9–15 | 8000 |

**Table 3. Results on this input**

| Method | Chosen | Total fee |
|---|---|---:|
| Earliest finish | [0, 2] | 6000 |
| Highest fee | [3] | 8000 |
| Optimum (DP) | [1, 2] | **10000** |

**Earliest finish** ignores fees: it takes request 0 (finishes first), which blocks the more valuable request 1.

**Highest fee** ignores how much time a request uses: it takes request 3 (Nu 8000), which blocks requests 1 and 2 (Nu 10000 together).

### C.2 Why the DP recurrence is correct (optimal substructure)

Sort the requests by finish time, r₁, …, rₙ, and let OPT(j) be the best total using only r₁…rⱼ. Because the finish times are sorted, the requests that end no later than rⱼ starts are exactly r₁…r_p(j). Take an optimal schedule S for r₁…rⱼ. There are only two cases:

1. **rⱼ is not in S.** Then S uses only r₁…rⱼ₋₁, so its value is OPT(j−1).
2. **rⱼ is in S.** The other requests in S must end before rⱼ starts, so they are among r₁…r_p(j), and they must be optimal for r₁…r_p(j) (otherwise swapping in a better set would improve S). So the value is fee_j + OPT(p(j)).

The best schedule is one of these two cases, so

  **OPT(j) = max(OPT(j−1), fee_j + OPT(p(j))),  OPT(0) = 0.**

Each OPT(j) uses only smaller indices, so the table is filled from j = 1 to n.

### C.3 Revenue ratios

1,000 random inputs of 50 requests each (start hour 0–99, length 1–20 hours, fee Nu 1,000–10,000, seed 302). Ratio = greedy revenue ÷ optimal revenue.

**Table 4. Greedy revenue as a fraction of the optimum (1,000 inputs, n = 50)**

| Rule | Average ratio | Worst ratio |
|---|---:|---:|
| Earliest finish | 0.837 | 0.505 |
| Highest fee | 0.865 | 0.518 |

![Figure 1. Distribution of the ratios in Table 4](fig1_ratios.png)

**Figure 1.** Distribution of the ratios in Table 4.

### C.4 Time complexity

**Table 5. Time complexity (n requests)**

| Function | Time | Reason |
|---|---|---|
| greedy_earliest_finish | O(n log n) | sort, then one comparison per request |
| greedy_highest_fee | O(n²) | sort O(n log n), then each request is checked against up to n accepted ones |
| best_schedule | O(n log n) | sort; one binary search per request for p(j); O(n) table fill and reconstruction |
| brute_force | O(2ⁿ · n²) | 2ⁿ subsets, up to n² pair checks each |

---

## Part D – Critical Reflection

**1. Testing and correctness**
Both greedy rules passed some of my tests before I found the counterexample. They pass the no-request, one-request, none-overlapping and back-to-back tests, and highest fee even gives the correct 10000 on the example from the sheet. If I had only tested those cases, I could have believed highest fee was optimal. Tests can show that a method is wrong, but they cannot prove that it is right, because they only cover the inputs I thought of. I trust best_schedule because of the optimal-substructure argument in C.2. Comparing it with brute force on 500 random inputs gives me evidence that the code matches that argument, but it is still only evidence, not a proof.

**2. Should the manager keep the simple rule?**
No. On 1,000 random inputs of 50 requests, earliest finish earned on average only 83.7% of the possible revenue, and in the worst case 50.5%, so half the money was lost. The DP has the same time complexity as the manager's rule, O(n log n), so it costs nothing extra to use. The only reason to keep earliest finish is if the goal changes. It maximises the number of events, so it suits a hall that wants to serve as many groups as possible rather than earn the most.

**3. Why greedy works when all fees are equal**
When every fee is the same, revenue = fee × number of events, so earning the most is the same as accepting the most events. For that goal there is an exchange argument. Take any optimal schedule and replace its first event with the request that finishes earliest. It ends no later, so everything after it still fits, and the count is unchanged. Repeating this gives the greedy schedule. When fees differ, the same swap keeps the count but can lose money. In my counterexample, the best schedule starts with request 1 (Nu 5000), and swapping it for request 0, which finishes earlier but pays Nu 1000, loses Nu 4000. Greedy never looks at fees, so this step no longer holds.
