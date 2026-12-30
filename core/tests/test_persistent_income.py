"""A household with persistent income (persistent_income.py): its chains, what one step back of the period keeps, and the computed
solutions with their bounds.

The arguments of schemas/theory-check.md, "A household with persistent income", are tried on households and rules drawn at random,
with one step computed here by bisection. The solutions are held to an endogenous grid method written for these tests alone, and
the AR(1)'s to a chain with many states."""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.stats import binom, norm

from test_trellis_theory import Straight, a_rule
from wg1core import persistent_income
from wg1core.buffer_stock import Unread
from wg1core.persistent_income import (Autoregressive, Household, Rules, falls, rouwenhorst, settled, solve, solved, stationary, step,
                                       tauchen)

AIYAGARI = {"discount": 0.96, "mu": 3.0, "R": 1.04, "wage": 1.18, "rho": 0.6, "sigma": 0.2}


def on_a_chain(chain, a_min=0.0, **other):
    of = {**AIYAGARI, **other}
    z, moves = chain
    return Household(of["discount"], of["mu"], of["R"], a_min, of["wage"] * np.exp(z - of["sigma"] ** 2 / 2), moves)


def a_household(rng, most=0.99, least_R=0.98):
    """A household with return impatience, drawn at random, whose limit is zero or below."""
    while True:
        rho, sigma, n = rng.uniform(0, 0.95), rng.uniform(0.05, 0.5), int(rng.integers(2, 8))
        chain = tauchen(rho, sigma, n, rng.uniform(1.5, 4)) if rng.random() < 0.5 else rouwenhorst(rho, sigma, n)
        R = rng.uniform(least_R, 1.06)
        lowest = 1.18 * math.exp(chain[0][0] - sigma**2 / 2)
        a_min = -rng.uniform(0, 0.9) * min(2.0, lowest / (R - 1)) if R > 1.001 and rng.random() < 0.5 else 0.0
        h = on_a_chain(chain, a_min, discount=rng.uniform(0.9, 0.99), mu=rng.uniform(1.2, 6), R=R, sigma=sigma)
        if h.thorn_R < most:
            return h


def moved(h, rules, m):
    """What one step makes of a rule for each state at the resources m: the lower of what may be spent and what the Euler equation asks
    for, by bisection."""
    out = []
    for moves in h.moves:
        low, high = np.zeros(len(m)), m - h.a_min
        for _ in range(80):
            c = (low + high) / 2
            ahead = sum(p * rule(h.R * (m - c) + y) ** -h.mu for p, rule, y in zip(moves, rules, h.income) if p > 0)
            enough = (h.discount * h.R * ahead) ** (-1 / h.mu) >= c
            low, high = np.where(enough, c, low), np.where(enough, high, c)
        out.append((low + high) / 2)
    return np.array(out)


# Income ------------------------------------------------------------------------------------------------------------------

def test_tauchen_s_chain_is_the_one_its_definition_gives():
    rho, sigma, (z, moves) = 0.6, 0.2, tauchen(0.6, 0.2, 7, 3.0)
    assert z == pytest.approx([-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6])
    for i in range(7):
        ends = [-math.inf, *(z[1:] - 0.1), math.inf]
        share = [norm.cdf(high, rho * z[i], sigma * 0.8) - norm.cdf(low, rho * z[i], sigma * 0.8) for low, high in zip(ends, ends[1:])]
        assert moves[i] == pytest.approx(share, abs=1e-14)
    far = tauchen(0.9, 0.2, 9, 6.0)[1]                             # from one end to the other: a chance far below rounding in one
    assert far[0, -1] == pytest.approx(far[-1, 0], rel=1e-12) and 0 < far[0, -1] < 1e-60


@pytest.mark.parametrize("n", [2, 3, 7])
def test_rouwenhorst_s_chain_has_the_ar1_s_mean_and_variance_in_every_state(n):
    rho, sigma, (z, moves) = 0.9, 0.3, rouwenhorst(0.9, 0.3, n)
    assert moves.sum(1) == pytest.approx(np.ones(n)) and moves @ z == pytest.approx(rho * z)
    assert moves @ z**2 - (moves @ z) ** 2 == pytest.approx(np.full(n, sigma**2 * (1 - rho**2)))
    assert stationary(moves) == pytest.approx(binom.pmf(np.arange(n), n - 1, 0.5))


def test_a_chain_s_higher_states_make_higher_states_likelier_unless_it_turns_round():
    for rho in (0.0, 0.5, 0.95):
        assert falls(tauchen(rho, 0.3, 6, 3.0)[1]) < 1e-14 and falls(rouwenhorst(rho, 0.3, 6)[1]) < 1e-14
    assert falls(tauchen(-0.5, 0.3, 6, 3.0)[1]) > 0.1 and falls(np.ones((1, 1))) == 0


def test_human_wealth_is_the_income_to_come_at_today_s_worth():
    h = on_a_chain(tauchen(0.6, 0.2, 5, 3.0))
    ahead, worth, R = h.income, np.zeros(5), 1.0
    for _ in range(1200):
        ahead, R = h.moves @ ahead, R * h.R
        worth = worth + ahead / R
    assert h.human_wealth() == pytest.approx(worth, rel=1e-12)


def test_a_limit_the_lowest_income_cannot_keep_to_is_refused():
    chain = tauchen(0.6, 0.2, 7, 3.0)
    lowest = 1.18 * math.exp(-0.62)
    assert on_a_chain(chain, a_min=-0.999 * lowest / 0.04).a_min < -15
    with pytest.raises(Unread, match="could not keep to"):
        on_a_chain(chain, a_min=-1.001 * lowest / 0.04)
    with pytest.raises(Unread, match="not above zero"):
        on_a_chain(chain, discount=0.0)


# One step back of the period ---------------------------------------------------------------------------------------------

def test_a_step_gives_the_consumption_the_euler_equation_asks_for():
    """Against the equation written out for one state and one level of assets at a time, and its slope against a difference."""
    rng = np.random.default_rng(4)
    for _ in range(6):
        h = a_household(rng)
        a = h.a_min + np.append(0.0, np.geomspace(1e-3, 50, 25))
        rules = settled(h, a, 1e-3)
        at = h.a_min + np.geomspace(1e-2, 80, 9)
        c, change = step(h, rules, at)
        for i, moves in enumerate(h.moves):
            for k, assets in enumerate(at):
                ahead = sum(p * float(rules.of(j, np.array([h.R * assets + y]))[0]) ** -h.mu for j, (p, y) in enumerate(zip(moves, h.income)))
                assert c[i, k] == pytest.approx((h.discount * h.R * ahead) ** (-1 / h.mu), rel=1e-12)
        d = 1e-6 * (at - h.a_min)
        assert (step(h, rules, at + d)[0] - step(h, rules, at - d)[0]) / (2 * d) == pytest.approx(change, rel=1e-5)


def rules_of(h, rng, least, concave=False, ordered=False):
    """A rule for each state, drawn at random; where they are `ordered`, a higher state's is nowhere below a lower one's."""
    rules = [a_rule(h, rng, least, concave) for _ in h.income]
    if ordered:
        x = np.unique(np.concatenate([rule.x for rule in rules]))
        y = np.maximum.accumulate([rule(x) for rule in rules])     # an increasing envelope, whose slopes are the rules' own
        rules = [Straight(x, row, max(rule.slopes[-1] for rule in rules)) for row in y]
    return rules


def test_one_step_keeps_what_the_check_asks_for():
    """The least slope, the greatest, concavity, the bound of perfect foresight, and the order of the states, over random households
    and rules, limits below zero and returns below one among them."""
    rng, grid, seen = np.random.default_rng(29), np.geomspace(1e-3, 200, 120), set()
    for _ in range(30):
        h = a_household(rng)
        m = h.a_min + grid
        slopes = np.diff(moved(h, rules_of(h, rng, h.mpc_min), m)) / np.diff(m)
        assert slopes.min() >= h.mpc_min - 1e-9 and slopes.max() <= 1 + 1e-9
        slopes = np.diff(moved(h, rules_of(h, rng, h.mpc_min, concave=True), m)) / np.diff(m)
        assert np.diff(slopes).max() <= 1e-9
        made = moved(h, rules_of(h, rng, h.mpc_min, ordered=True), m)
        assert falls(h.moves) < 1e-12 and np.diff(made, axis=0).min() >= -1e-9
        if h.fhw < 1:
            kappa, more = rng.uniform(h.mpc_min, 1), rng.uniform(0, 3, len(h.income)) - h.a_min
            ahead = h.moves @ (h.income + more) / h.R
            after = 1 / (1 + h.thorn_R / kappa)
            made = moved(h, [Straight([-w, 1.0], [0.0, kappa * (1 + w)], kappa) for w in more], m)
            assert np.all(made <= after * (m + ahead[:, None]) * (1 + 1e-9))
        seen |= {("limit below zero", h.a_min < 0), ("return below one", h.R < 1)}
    assert len(seen) == 4


def test_one_step_brings_rules_nearer_by_the_return_patience_factor():
    """The most by which any state's rule is above another set of rules', where the first have slopes of at least the limiting MPC, and
    the most by which it is below, over random households and pairs of sets of rules."""
    rng, largest = np.random.default_rng(8), 0.0
    for _ in range(50):
        h = a_household(rng)
        steep, other = rules_of(h, rng, h.mpc_min), rules_of(h, rng, 0.02 * h.mpc_min)
        m = h.a_min + np.geomspace(1e-5, 1e4, 120)
        before = np.concatenate([c(at := np.unique(np.concatenate([m, c.x[1:], d.x[1:], [1e9]]))) / d(at) for c, d in zip(steep, other)])
        after = moved(h, steep, m) / moved(h, other, m)
        for apart, still in ((before.max() - 1, after.max() - 1), (1 - before.min(), 1 - after.min())):
            largest = max(largest, still / apart / h.thorn_R if apart > 0 else 0)
    assert 0.4 < largest <= 1 + 1e-7


# The solutions -----------------------------------------------------------------------------------------------------------

def egm(h, count=3000, top=200.0):
    """The endogenous grid method on a chain, with straight lines between its points and past the last: each state's rule."""
    a = h.a_min + np.append(0.0, np.geomspace(1e-5, top, count))
    rules = [Straight([h.a_min, h.a_min + 1], [0.0, 0.5], 0.5) for _ in h.income]
    for _ in range(3000):
        value = np.array([rule(h.R * a + y) for rule, y in zip(rules, h.income)]) ** -h.mu
        c = (h.discount * h.R * h.moves @ value) ** (-1 / h.mu)
        off = max(np.abs(rule(a + row) / row - 1).max() for rule, row in zip(rules, c))
        rules = [Straight(np.append(h.a_min, a + row), np.append(0.0, row), (row[-1] - row[-2]) / (a[-1] + row[-1] - a[-2] - row[-2])) for row in c]
        if off < 1e-11:
            return rules
    raise AssertionError("the method did not settle")


@pytest.mark.parametrize("which", ["Aiyagari's", "a limit below zero", "a return below one", "patient, with little risk"])
def test_the_solution_is_that_of_an_endogenous_grid_method(which):
    h = {"Aiyagari's": lambda: on_a_chain(tauchen(0.6, 0.2, 7, 3.0)),
         "a limit below zero": lambda: on_a_chain(tauchen(0.6, 0.2, 7, 3.0), a_min=-4.0),
         "a return below one": lambda: on_a_chain(rouwenhorst(0.9, 0.4, 5), discount=0.93, R=0.99, sigma=0.4),
         "patient, with little risk": lambda: on_a_chain(tauchen(0.3, 0.1, 5, 2.0), discount=0.985, R=1.012, mu=1.5, sigma=0.1)}[which]()
    _, rules, within = solve(h, 1e-5)
    assert within <= 1e-5
    m = h.a_min + np.geomspace(0.05, 100, 700)
    for i, theirs in enumerate(egm(h)):                            # straight lines through 3,000 points of a concave rule are below it
        off = theirs(m) / rules.of(i, m) - 1
        assert -3e-5 < off.min() and off.max() < within


def test_where_no_bound_is_found_there_is_no_solution():
    """Return impatience that nearly fails: a step brings rules nearer by a ten-thousandth, and few points are allowed."""
    nearly = on_a_chain(rouwenhorst(0.9, 0.4, 5), R=0.99, mu=5.0, sigma=0.4)
    assert 0.9998 < nearly.thorn_R < 1 and solve(nearly, 1e-6, most=200)[1:] == (None, math.inf)


def test_the_solution_does_not_need_the_acceleration():
    """A household for which starts put together from the last few steps go astray, and plain steps do not."""
    h = on_a_chain(tauchen(0.3, 0.1, 5, 2.0), discount=0.985, R=1.012, mu=1.5, sigma=0.1)
    a = np.append(0.0, np.geomspace(1e-6, 1e7, 120))
    rules = settled(h, a, 1e-11)
    c, _ = step(h, rules, a)
    assert np.abs(c / rules.y - 1).max() < 1e-11


def test_a_rough_solution_is_within_its_own_bound():
    """Bounds of a tenth to a thousandth, over random households, each held to a solution known a hundred times better."""
    rng, nearest = np.random.default_rng(12), math.inf
    for k in range(9):
        h = a_household(rng, most=0.985)
        goal = 10.0 ** -(1 + k % 3)
        _, rough, bound = solve(h, goal)
        _, fine, known = solve(h, goal / 100)
        assert bound <= goal and known <= goal / 100
        m = h.a_min + np.geomspace(1e-4, 1e6, 1500)
        off = max(np.abs(rough.of(i, m) / fine.of(i, m) - 1).max() for i in range(len(h.income)))
        assert off < bound + 2 * known
        nearest = min(nearest, bound / off)
    assert nearest < 300                                           # and the bound is not so wide that it says nothing


def test_the_constraint_binds_for_the_lowest_income_and_the_least_assets():
    """Under absolute impatience, and where a higher state makes higher states likelier; and a patient household can save there."""
    rng, held = np.random.default_rng(21), 0
    while held < 12:
        h = a_household(rng, most=0.985)
        if h.thorn >= 1:
            continue
        rules = solve(h, 1e-4)[1]
        assert rules.x[0, 0] >= h.R * h.a_min + h.income[0]
        held += 1
    patient = on_a_chain(tauchen(0.6, 0.01, 7, 3.0), discount=0.99, R=1.05, sigma=0.01)
    assert patient.thorn > 1 > patient.thorn_R and solve(patient, 1e-4)[1].x[0, 0] < patient.income[0]


# The AR(1) itself --------------------------------------------------------------------------------------------------------

def test_the_sum_over_the_ar1_s_states_is_the_integral():
    """The expectation of a rule whose constraint starts and ceases to bind at some income for each level of assets, against a sum
    more than a thousand times finer. Its error falls more than eightfold with half the spacing, wherever that income is among the
    states."""
    kappa, b, errors, exact = 0.3, 0.91, [], None

    def rule(m, z):
        return np.minimum(m, kappa * m + b * np.exp(0.8 * z))
    at, z, d = np.linspace(0.01, 1.5, 60), np.array([-0.5, -0.03, 0.21, 0.6]), 1e-3
    for spacings in (80, 160, 320):
        h = Autoregressive(*AIYAGARI.values(), spacings)
        if exact is None:
            e = np.linspace(-9, 9, 200_001)
            weight, wage = np.exp(-e**2 / 2) / np.exp(-e**2 / 2).sum(), AIYAGARI["wage"]

            def asked(assets, now):
                then = h.rho * now + h.draw * e
                return (h.discount * h.R * weight @ rule(h.R * assets + wage * np.exp(then - 0.02), then) ** -h.mu) ** (-1 / h.mu)
            exact = np.array([[asked(assets, now) for assets in at] for now in z])
            slopes = np.array([[(asked(assets + d, now) - asked(assets - d, now)) / (2 * d) for assets in at[::10]] for now in z])
        a = np.append(0.0, np.geomspace(1e-6, 1e6, 60))
        c = (kappa * a + b * np.exp(0.8 * h.z)[:, None]) / (1 - kappa)                 # the rule itself, corner and line
        made, change = step(h, Rules(h, a, c, np.full(c.shape, kappa / (1 - kappa))), at, h.moves_from(z))
        errors.append(np.abs(made / exact - 1).max())
    ahead = h.R * at + wage * np.exp(h.z - 0.02)[:, None]
    binds = (ahead < b / (1 - kappa) * np.exp(0.8 * h.z)[:, None]) & (np.abs(h.z) < 0.6)[:, None]
    assert binds.any() and not binds.all(0).any()                  # it does and it does not, at incomes that are likely
    assert errors[0] < 1e-5 and errors[1] < errors[0] / 8 and errors[2] < errors[1] / 8
    assert change[:, ::10] == pytest.approx(slopes, abs=2e-3)


@pytest.mark.parametrize("rho", [0.0, 0.6, 0.9])
def test_the_ar1_s_solution_is_the_limit_of_chains_with_more_states(rho):
    of = {**AIYAGARI, "rho": rho}
    h, rules, within = solve(Autoregressive(*of.values()), 3e-5)
    assert within <= 3e-5 and h.quadrature
    m, off = np.geomspace(0.3, 60, 300), []
    for states in (41, 81, 161):
        z, moves = tauchen(rho, 0.2, states, 5.0)
        chain = on_a_chain((z, moves), **{k: v for k, v in of.items() if k != "rho"})
        its_own = solve(chain, 1e-5)[1]
        own = Rules(h, rules.a, *step(h, rules, rules.a, h.moves_from(z)))
        some = np.flatnonzero(np.abs(z) < 0.5)
        off.append(max(np.abs(its_own.of(i, m) / own.of(i, m) - 1).max() for i in some))
    assert off[2] < off[1] < off[0] and off[2] < 6e-4


def test_a_rough_solution_of_the_ar1_is_within_its_own_bound():
    for of in ({}, {"rho": 0.9, "sigma": 0.4, "mu": 5.0}):
        given = {**AIYAGARI, **of}
        rough_h, rough, bound = solve(Autoregressive(*given.values()), 1e-2)
        fine_h, fine, known = solve(Autoregressive(*given.values()), 1e-4)
        z, m = np.linspace(-2, 2, 9) * given["sigma"], np.geomspace(0.01, 1e4, 900)
        both = [Rules(h, r.a, *step(h, r, r.a, h.moves_from(z))) for h, r in ((rough_h, rough), (fine_h, fine))]
        off = max(np.abs(both[0].of(i, m) / both[1].of(i, m) - 1).max() for i in range(len(z)))
        assert bound <= 1e-2 and known <= 1e-4 and off < bound + 2 * known


def test_each_problem_is_solved_once_and_none_is_taken_for_another(monkeypatch):
    """Whatever a household's solution depends on tells its problem from the others: every one of these differs from the first in one thing."""
    asked = []
    monkeypatch.setattr(persistent_income, "SOLVED", {})
    monkeypatch.setattr(persistent_income, "solve", lambda h, goal: asked.append(goal) or (h, None, goal))
    z, moves = tauchen(0.6, 0.2, 3, 3.0)

    def problems():
        yield from ((on_a_chain((z, moves), a_min, **other), goal) for a_min, other, goal in (
            (0.0, {}, 1e-6), (0.0, {}, 1e-5), (-0.1, {}, 1e-6), (0.0, {"discount": 0.95}, 1e-6), (0.0, {"mu": 2.0}, 1e-6),
            (0.0, {"R": 1.03}, 1e-6), (0.0, {"wage": 1.0}, 1e-6)))
        yield on_a_chain((z, moves[::-1])), 1e-6
        for changed in ({}, {"rho": 0.7}, {"sigma": 0.3}):
            yield Autoregressive(*{**AIYAGARI, **changed}.values()), 1e-6

    given = [solved(h, goal) for h, goal in problems()]
    assert len(asked) == len(given) == 11
    assert [solved(h, goal)[0] for h, goal in problems()] == [h for h, *_ in given] and len(asked) == 11
