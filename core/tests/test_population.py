"""The population that a rule leaves as it is (population.py), held to what can be said of it without a program."""

from __future__ import annotations

import numpy as np
import pytest

from wg1core import population
from wg1core.population import Way

CHAIN, INCOME, R = np.array([[0.7, 0.3], [0.2, 0.8]]), np.array([0.5, 1.2]), 1.03
SHARES = np.array([0.4, 0.6])                                                 # of the two states, which this chain leaves as they are


def a_way(before=0.0, chain=CHAIN, income=INCOME, least=0.0):
    """A household with an income by its state and, where `before` is not nothing, more of it by the state of the last period."""
    more = np.array([0.0, before])[:, None, None] if before else np.zeros((1, 1, 1))
    return Way(least, chain, lambda k: R * k + income[:, None] + more, lambda m, c: m - c)


def alone(way, rule, far=200.0):
    """The population of one rule on all of the points, and on half of them."""
    top = population.reach(way, rule, far)
    [both] = population.side_by_side([(way, rule)], [top])
    return both and both[::-1]


@pytest.mark.parametrize("before", [0.0, 0.4])
def test_where_a_share_of_resources_is_kept_the_mean_is_that_of_a_formula(before):
    """With a share s kept, the mean obeys K = s (R K + E[y]), whatever the points are, since what falls between two of them goes to both in
    the shares that keep the mean."""
    s = 0.6
    found, half = alone(a_way(before), lambda j, m: (1 - s) * m)
    true = s * (SHARES @ INCOME + before * SHARES[1]) / (1 - s * R)
    assert found.mean == pytest.approx(true, rel=1e-10) and half.mean == pytest.approx(true, rel=1e-10)
    assert found.share.sum(1) == pytest.approx(SHARES) and found.comes.sum() == pytest.approx(1) and found.untold == 0


def test_where_nothing_is_kept_everybody_has_the_least():
    found, _ = alone(a_way(least=-0.3), lambda j, m: m + 0.3)
    assert found.mean == pytest.approx(-0.3) and found.assets[0] == -0.3


def test_a_household_whose_state_goes_round_is_followed_by_hand():
    """Three states, each followed by the next: a household then comes to one round of assets, which a loop over periods finds. Its rule keeps
    a rising share of its resources, so where a household between two points is put costs something, and less on more points."""
    income = np.array([0.4, 1.0, 1.6])
    way = a_way(chain=np.roll(np.eye(3), 1, axis=1), income=income)

    def rule(j, m):
        return m - 0.5 * m**2 / (1 + m)
    a, last = 0.0, []
    for t in range(3000):
        m = R * a + income[t % 3]
        a = m - rule(t % 3, m)
        last = [*last[-2:], a]
    found, half = alone(way, rule)
    off, more = found.mean - np.mean(last), half.mean - np.mean(last)
    assert 0 < off < more < 1e-7


def test_where_households_save_without_end_there_is_none():
    way = a_way()
    assert population.reach(way, lambda j, m: 0.01 * m, 200.0) is None
    assert population.side_by_side([(way, lambda j, m: 0.01 * m)], [None]) == [None]
    ends, never = population.side_by_side([(way, lambda j, m: 0.4 * m), (way, lambda j, m: 0.01 * m)], [20.0, None])
    assert ends and never is None


def test_rules_side_by_side_stand_on_the_same_points_as_far_as_anybody_comes():
    way, rules = a_way(), [lambda j, m: 0.4 * m, lambda j, m: 0.5 * m]
    tops = [population.reach(way, rule, 200.0) for rule in rules]
    (one, _), (other, _) = (both[::-1] for both in population.side_by_side([(way, rule) for rule in rules], tops))
    assert np.array_equal(one.assets, other.assets) and one.assets[-1] == max(tops) > min(tops)
    most = INCOME[1] * 0.6 / (1 - 0.6 * R)                                    # what a household comes to whose income is always high
    assert most < max(tops) < 1.05 * most


def test_what_a_rule_says_nothing_of_is_counted():
    """Past the last point the household keeps what it keeps there, and the share of those that have so much is known."""
    way = a_way()
    whole, _ = alone(way, lambda j, m: 0.4 * m)
    cut, _ = alone(way, lambda j, m: np.where(m > 2.0, np.nan, 0.4 * m))
    assert whole.untold == 0 < cut.untold and cut.mean < whole.mean and np.max(cut.assets[cut.share.sum(0) > 1e-9]) < 0.6 * 2.0 + 0.01
    none, _ = alone(way, lambda j, m: np.where(m > 1e9, np.nan, 0.4 * m))
    assert none.untold == 0 and none.mean == whole.mean
