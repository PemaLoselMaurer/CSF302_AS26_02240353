"""Supplement for Part D Q3: count comparisons made by quicksort_improved
and by sorted() on the same n = 100,000 inputs (int wrapper that counts)."""
import random, sys
from sorts import quicksort_improved

class C:
    n = 0
    __slots__ = ("v",)
    def __init__(self, v): self.v = v
    def __lt__(self, o): C.n += 1; return self.v < o.v
    def __gt__(self, o): C.n += 1; return self.v > o.v
    def __le__(self, o): C.n += 1; return self.v <= o.v

rng = random.Random(5)
N = 100_000
for kind, data in [("random", [rng.randint(0, 10**6) for _ in range(N)]),
                   ("sorted", list(range(N))),
                   ("dups", [rng.randint(0, 9) for _ in range(N)])]:
    C.n = 0; quicksort_improved([C(x) for x in data], 16); q = C.n
    C.n = 0; sorted([C(x) for x in data]); s = C.n
    print(f"{kind:7s} improved={q:>10,}  sorted()={s:>10,}  ratio={q/s:.1f}")
