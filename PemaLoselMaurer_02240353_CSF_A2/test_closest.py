"""CSF302 Assignment 2 - Part B tests.   Run with:  py -m pytest test_closest.py"""

import math
import random

import pytest

from closest import closest_pair, closest_pair_brute


def check(points):
    """closest_pair must agree with the brute force, and (d, i, j) must be valid."""
    d, i, j = closest_pair(points)
    bd, bi, bj = closest_pair_brute(points)
    assert math.isclose(d, bd, rel_tol=1e-12, abs_tol=1e-12)
    assert 0 <= i < j < len(points)
    assert math.isclose(math.dist(points[i], points[j]), d, rel_tol=1e-12, abs_tol=1e-12)
    return d, i, j


# B.1  at least 500 random inputs with 2 to 50 points -------------------------

@pytest.mark.parametrize("seed", range(500))
def test_random_integer_points(seed):
    rng = random.Random(seed)
    n = rng.randint(2, 50)
    points = [(rng.randint(-100, 100), rng.randint(-100, 100)) for _ in range(n)]
    check(points)


@pytest.mark.parametrize("seed", range(100))
def test_random_float_points(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(2, 50)
    points = [(rng.uniform(-1e3, 1e3), rng.uniform(-1e3, 1e3)) for _ in range(n)]
    check(points)


# B.2  specific cases ----------------------------------------------------------

def test_example_from_specification():
    points = [(2, 3), (12, 30), (40, 50), (5, 1), (12, 10), (3, 4)]
    d, i, j = check(points)
    assert (i, j) == (0, 5)
    assert math.isclose(d, math.sqrt(2))


def test_exactly_two_points():
    assert closest_pair([(0, 0), (3, 4)]) == (5.0, 0, 1)
    assert closest_pair([(7, 7), (-1, -1)])[1:] == (0, 1)


def test_duplicate_points():
    points = [(5, 5), (1, 9), (8, 2), (1, 9), (20, 20)]
    d, i, j = check(points)
    assert d == 0
    assert (i, j) == (1, 3)


def test_many_duplicates():
    points = [(4, 4)] * 10 + [(0, 0), (9, 9)]
    d, i, j = check(points)
    assert d == 0 and points[i] == points[j]


def test_all_points_on_one_vertical_line():
    ys = [0, 10, 3, 25, 17, 40, 41.5, 60, 33]
    points = [(7, y) for y in ys]
    d, i, j = check(points)
    assert d == 1.5 and {points[i][1], points[j][1]} == {40, 41.5}


def test_vertical_line_random():
    rng = random.Random(7)
    for _ in range(50):
        points = [(3, rng.randint(0, 1000)) for _ in range(rng.randint(2, 50))]
        check(points)


def test_closest_pair_across_the_dividing_line():
    # 8 points: the split is between x = 49 and x = 51. Each half has its own
    # pairs at distance >= 10, but the closest pair is (49, 0)-(51, 0), which
    # straddles the dividing line, so it can only be found in the strip.
    points = [(0, 0), (10, 0), (20, 0), (49, 0), (51, 0), (80, 0), (90, 0), (100, 0)]
    d, i, j = check(points)
    assert d == 2 and (i, j) == (3, 4)


def test_across_dividing_line_with_different_y():
    points = [(0, 0), (0, 30), (30, 0), (49, 50), (52, 54), (70, 0), (100, 0), (100, 30)]
    d, i, j = check(points)
    assert d == 5 and (i, j) == (3, 4)


def test_large_random_against_brute():
    rng = random.Random(302)
    points = [(rng.randint(0, 10**6), rng.randint(0, 10**6)) for _ in range(2000)]
    check(points)


def test_fewer_than_two_points_rejected():
    with pytest.raises(ValueError):
        closest_pair([(1, 1)])
    with pytest.raises(ValueError):
        closest_pair_brute([])
