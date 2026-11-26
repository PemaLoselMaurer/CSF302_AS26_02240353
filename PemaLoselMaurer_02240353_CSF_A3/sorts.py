"""CSF302 Assignment 3 - Fixing a slow quicksort.

Both functions sort the list `a` IN PLACE into ascending order and also
return it (for convenience). Neither uses sorted() or list.sort().
"""

import random


# ---------------------------------------------------------------------------
# Part A.1 - textbook quicksort (Lomuto partition, last element as pivot)
# ---------------------------------------------------------------------------

def _lomuto_partition(a, lo, hi):
    """Partition a[lo..hi] around pivot a[hi].

    Afterwards a[lo..p-1] <= pivot < a[p+1..hi] and the pivot sits at p.
    Returns p.
    """
    pivot = a[hi]
    i = lo - 1                      # end of the "<= pivot" region
    for j in range(lo, hi):
        if a[j] <= pivot:
            i += 1
            a[i], a[j] = a[j], a[i]
    a[i + 1], a[hi] = a[hi], a[i + 1]
    return i + 1


def _quicksort_basic(a, lo, hi):
    if lo < hi:
        p = _lomuto_partition(a, lo, hi)
        _quicksort_basic(a, lo, p - 1)
        _quicksort_basic(a, p + 1, hi)


def quicksort_basic(a):
    """Textbook quicksort: Lomuto partition, last element as pivot.

    Worst case Theta(n^2) time and Theta(n) recursion depth, e.g. on
    already-sorted input, so Python raises RecursionError for large n.
    """
    _quicksort_basic(a, 0, len(a) - 1)
    return a


# ---------------------------------------------------------------------------
# Part A.2 - improved quicksort
# ---------------------------------------------------------------------------

def _insertion_sort(a, lo, hi):
    """Sort a[lo..hi] (inclusive) in place by insertion sort."""
    for i in range(lo + 1, hi + 1):
        key = a[i]
        j = i - 1
        while j >= lo and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key


def _hoare_partition(a, lo, hi, pivot):
    """Hoare-style partition of a[lo..hi] around the VALUE `pivot`
    (which must occur in a[lo..hi]).

    Returns (j, i) with j < i such that
        a[lo..j] <= pivot   and   a[i..hi] >= pivot.
    Both scans stop on keys EQUAL to the pivot, so a long run of equal
    keys (e.g. many Nu 100 top-ups) is swapped evenly to both sides and
    the split stays balanced instead of becoming n-1 : 0.
    """
    i, j = lo, hi
    while i <= j:
        while a[i] < pivot:
            i += 1
        while a[j] > pivot:
            j -= 1
        if i <= j:
            a[i], a[j] = a[j], a[i]
            i += 1
            j -= 1
    return j, i


def quicksort_improved(a, cutoff=16):
    """Improved quicksort.

    * random pivot -> expected O(n log n) whatever the input order
    * Hoare partition, stopping on equal keys -> duplicates split evenly
    * insertion sort for parts of size <= cutoff -> less overhead on tiny parts
    * recurse on the smaller part, loop on the larger -> depth O(log n)
    """
    if cutoff < 1:
        cutoff = 1
    _quicksort_improved(a, 0, len(a) - 1, cutoff, random.randint)
    return a


def _quicksort_improved(a, lo, hi, cutoff, randint):
    while hi - lo + 1 > cutoff:
        pivot = a[randint(lo, hi)]
        j, i = _hoare_partition(a, lo, hi, pivot)
        # Recurse on the smaller side, keep looping on the larger side.
        # The smaller side has at most half the elements, so each
        # recursive call halves the size -> depth <= log2(n).
        if j - lo < hi - i:
            _quicksort_improved(a, lo, j, cutoff, randint)
            lo = i
        else:
            _quicksort_improved(a, i, hi, cutoff, randint)
            hi = j
    _insertion_sort(a, lo, hi)
