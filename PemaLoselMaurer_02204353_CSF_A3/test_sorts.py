"""CSF302 Assignment 3 - Part B tests.  Run with:  python -m pytest -v test_sorts.py

sorted() is used ONLY here, as the brute-force reference answer.
"""

import random
import sys

import pytest

from sorts import quicksort_basic, quicksort_improved

SORTS = [quicksort_basic, quicksort_improved]
IDS = ["basic", "improved"]


def check(sort_fn, data):
    """Sort a copy in place and compare with sorted(); also check it is in place."""
    expected = sorted(data)
    a = list(data)
    result = sort_fn(a)
    assert a == expected            # list was sorted in place
    assert result is a              # same list object returned


# --- B.1: brute-force check on at least 500 random lists -------------------

@pytest.mark.parametrize("sort_fn", SORTS, ids=IDS)
def test_500_random_lists(sort_fn):
    rng = random.Random(302)
    for _ in range(600):
        n = rng.randint(0, 200)
        lo = rng.randint(-1000, 0)
        hi = rng.randint(0, 1000)
        check(sort_fn, [rng.randint(lo, hi) for _ in range(n)])


@pytest.mark.parametrize("cutoff", [1, 2, 4, 8, 16, 32, 64, 1000])
def test_improved_all_cutoffs(cutoff):
    rng = random.Random(cutoff)
    for _ in range(100):
        data = [rng.randint(-50, 50) for _ in range(rng.randint(0, 300))]
        expected = sorted(data)
        a = list(data)
        quicksort_improved(a, cutoff=cutoff)
        assert a == expected


# --- B.2: required special cases --------------------------------------------

CASES = {
    "empty": [],
    "one_element": [42],
    "two_elements": [2, 1],
    "all_equal": [7] * 50,
    "already_sorted": list(range(100)),
    "reverse_sorted": list(range(100, 0, -1)),
    "negative_numbers": [-3, -100, 0, -1, 5, -50, -3, 2],
    "bank_amounts_with_duplicates": [500, 100, 100, 1000, 500, 100, 50, 500],
}


@pytest.mark.parametrize("sort_fn", SORTS, ids=IDS)
@pytest.mark.parametrize("name", list(CASES))
def test_special_cases(sort_fn, name):
    check(sort_fn, CASES[name])


# --- Large adversarial inputs: improved version must not crash -------------

@pytest.mark.parametrize("kind", ["sorted", "reverse", "all_equal", "dups_0_9"])
def test_improved_large_no_recursion_error(kind):
    n = 50_000
    data = {
        "sorted": list(range(n)),
        "reverse": list(range(n, 0, -1)),
        "all_equal": [5] * n,
        "dups_0_9": [random.randint(0, 9) for _ in range(n)],
    }[kind]
    check(quicksort_improved, data)


def test_basic_crashes_on_large_sorted_input():
    """Documents the bug: depth n recursion on sorted input."""
    n = sys.getrecursionlimit() * 2
    with pytest.raises(RecursionError):
        quicksort_basic(list(range(n)))
