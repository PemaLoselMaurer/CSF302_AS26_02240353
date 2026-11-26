"""CSF302 Assignment 4 - Part B tests.   Run with:  py -m pytest -v test_booking.py"""

import random

import pytest

from booking import (best_schedule, brute_force, greedy_earliest_finish,
                     greedy_highest_fee)

ALL_FUNCS = [greedy_earliest_finish, greedy_highest_fee, best_schedule, brute_force]
IDS = ["greedy_earliest_finish", "greedy_highest_fee", "best_schedule", "brute_force"]


def random_requests(rng, n, equal_fees=False):
    reqs = []
    for _ in range(n):
        start = rng.randint(0, 23)
        finish = start + rng.randint(1, 8)
        fee = 1000 if equal_fees else rng.randint(1, 100) * 100
        reqs.append((start, finish, fee))
    return reqs


def test_example_from_sheet():
    reqs = [(9, 12, 3000), (10, 16, 8000), (13, 17, 4000), (12, 14, 2500), (16, 18, 2000)]
    assert greedy_earliest_finish(reqs) == (7500, [0, 3, 4])
    assert best_schedule(reqs) == (10000, [1, 4])


# B.1: best_schedule against brute_force on >= 500 random inputs of 0..10 requests

def test_best_schedule_matches_brute_force():
    rng = random.Random(302)
    for _ in range(500):
        reqs = random_requests(rng, rng.randint(0, 10))
        assert best_schedule(reqs)[0] == brute_force(reqs)[0], reqs


# B.2: edge cases

@pytest.mark.parametrize("fn", ALL_FUNCS, ids=IDS)
def test_no_requests(fn):
    assert fn([]) == (0, [])


@pytest.mark.parametrize("fn", ALL_FUNCS, ids=IDS)
def test_one_request(fn):
    assert fn([(10, 14, 5000)]) == (5000, [0])


@pytest.mark.parametrize("fn", [best_schedule, brute_force], ids=IDS[2:])
def test_all_overlapping(fn):
    # every request covers 11-12, so only one can be accepted: the highest fee
    reqs = [(8, 12, 1500), (9, 13, 4000), (10, 14, 2500), (11, 15, 3000)]
    assert fn(reqs) == (4000, [1])


@pytest.mark.parametrize("fn", ALL_FUNCS, ids=IDS)
def test_none_overlapping(fn):
    reqs = [(15, 17, 2000), (6, 8, 1000), (10, 12, 3000), (19, 22, 500)]
    assert fn(reqs) == (6500, [0, 1, 2, 3])


@pytest.mark.parametrize("fn", ALL_FUNCS, ids=IDS)
def test_back_to_back(fn):
    # ending at 12 and starting at 12 fit together
    reqs = [(12, 14, 2500), (9, 12, 3000), (14, 18, 4000)]
    assert fn(reqs) == (9500, [0, 1, 2])


# B.3: with all fees equal, greedy_earliest_finish gives the optimal total

def test_equal_fees_greedy_earliest_finish_is_optimal():
    rng = random.Random(1)
    for _ in range(500):
        reqs = random_requests(rng, rng.randint(0, 10), equal_fees=True)
        assert greedy_earliest_finish(reqs)[0] == brute_force(reqs)[0], reqs
