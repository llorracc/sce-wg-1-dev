"""A stored solution held to the theory, `wg1core trellis-theory` (trellis_theory.py), and the arithmetic it rests on
(buffer_stock.py).

The arguments of schemas/theory-check.md are tried on models and rules drawn at random. The command is tried on a trellis
folder made here, whose solutions come from an endogenous grid method written for these tests alone: a right solution, and
wrong ones, each of which must fail where its mistake is. The numbers and the entries cited are held to the ontology of
buffer-stock models where this repository holds it beside the package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest
import yaml
from numpy.polynomial.hermite_e import hermegauss
from scipy.interpolate import CubicHermiteSpline, CubicSpline
from scipy.special import ndtr, ndtri

from wg1core import canonical, laws, runner, trellis, trellis_theory
from wg1core.buffer_stock import Distribution, Problem, Rule, Unread, farthest, moves, natural_limit, solve, step

ONTOLOGIES = Path(__file__).parents[2] / "ontologies"
beside_the_ontology = pytest.mark.skipif(not ONTOLOGIES.is_dir(), reason="the package's tests run outside the repository")
SPREAD = 0.1                                                      # of each shock's logarithm, once its tails are cut off at
CUT = 3.0                                                         # this many standard deviations of the normal before that
S = SPREAD / math.sqrt(1 - 2 * CUT * math.exp(-CUT**2 / 2) / math.sqrt(2 * math.pi) / (ndtr(CUT) - ndtr(-CUT)))
LOW, HIGH = -CUT * S, CUT * S
MU = -math.log(math.exp(S * S / 2) * (ndtr(CUT - S) - ndtr(-CUT - S)) / (ndtr(CUT) - ndtr(-CUT)))  # so that the mean is one
LOGNORMAL = {"family": "Truncated", "arguments": [{"family": "LogNormal", "arguments": [MU, S]}, math.exp(MU + LOW), math.exp(MU + HIGH)]}
NO_SPREAD = {"family": "Truncated", "arguments": [{"family": "LogNormal", "arguments": [0.0, 0.0]}, 1.0, math.exp(MU + HIGH)]}
P_ZERO = 0.02
EMPLOYED = {"family": "Truncated", "arguments": [{"family": "LogNormal", "arguments": [MU - math.log(1 - P_ZERO), S]},
                                                 math.exp(MU + LOW) / (1 - P_ZERO), math.exp(MU + HIGH) / (1 - P_ZERO)]}
WITH_ZERO_INCOME = {"family": "Mixture", "arguments": [[P_ZERO, {"family": "PointMass", "arguments": [0.0]}], [1 - P_ZERO, EMPLOYED]]}
VALUES = {"β": 0.96, "ℒ": 1.0, "ϱ": 2.0, "R": 1.04, "𝒢": 1.03}
STAGES = {"restrained": {**VALUES, "a_Art": 0.0}, "natural": {**VALUES, "ξ_u": 0.0, "ψ_min": math.exp(MU + LOW)}}
INCOMES = {"restrained": LOGNORMAL, "natural": WITH_ZERO_INCOME}
LIMITS = {"restrained": "artificial", "natural": "natural"}       # the one limit on borrowing that each one's stage file states


def a_problem(which="restrained", **other):
    v = {**STAGES[which], **other}
    return Problem(*(v[k] for k in ("β", "ℒ", "ϱ", "R", "𝒢")), Distribution(LOGNORMAL), Distribution(INCOMES[which]), v.get("a_Art"))


def bins(tree, n=5):
    """(values, weights): n bins of equal probability of the lognormal part, each at its mean, and the point as it is."""
    if tree["family"] == "Mixture":
        (p, point), (q, part) = tree["arguments"]
        x, w = bins(part, n)
        return np.concatenate([point["arguments"], x]), np.concatenate([[p], q * w])
    (mu, s), low, high = tree["arguments"][0]["arguments"], *tree["arguments"][1:]
    ends = ndtr((np.log([low, high]) - mu) / s)
    z = ndtri(np.linspace(*ends, n + 1))
    return math.exp(mu + s * s / 2) * np.diff(ndtr(z - s)) / np.diff(ndtr(z)), np.full(n, 1 / n)


def uncut(tree, n=7):
    """(values, weights): the Gauss–Hermite nodes of the lognormal part, whose bounds they know nothing of, and the point as it is. Of seven
    nodes two are beyond the three standard deviations at which the bounds are."""
    if tree["family"] == "Mixture":
        (p, point), (q, part) = tree["arguments"]
        x, w = uncut(part, n)
        return np.concatenate([point["arguments"], x]), np.concatenate([[p], q * w])
    (mu, s), (z, w) = tree["arguments"][0]["arguments"], hermegauss(n)
    return np.exp(mu + s * z), w / w.sum()


def every_pair(psi, xi):
    """The pairs of two shocks that are drawn independently, from the (values, weights) of each."""
    (x, u), (y, v) = psi, xi
    return np.repeat(x, len(y)), np.tile(y, len(x)), np.outer(u, v).ravel()


def pairs_of(which, n=5):
    return every_pair(bins(LOGNORMAL, n), bins(INCOMES[which], n))


def egm(p, pairs, count=120, top=30.0, rounds=900, growth=True):
    """The endogenous grid method, from the last period's rule: the rule's points, and the marginal values at the assets a.
    Without `growth` it makes a translator's mistake, and leaves (𝒢ψ)^(−ϱ) out of the marginal value on arrival."""
    psi, xi, w = pairs
    grown = p.G * psi if growth else 1.0
    a = p.a_min + np.concatenate([[0.0] if p.binds else [], np.geomspace(1e-5, top, count)])
    m, c = np.array([p.a_min, top]), np.array([0.0, top - p.a_min])
    ahead = a[:, None] * p.R / (p.G * psi) + xi

    def value():
        follows = np.where(ahead > m[-1], c[-1] + (c[-1] - c[-2]) / (m[-1] - m[-2]) * (ahead - m[-1]), np.interp(ahead, m, c))
        return p.R * ((grown * follows) ** -p.rho) @ w

    for _ in range(rounds):
        ending = value()
        c = np.concatenate([[0.0], (p.discount * ending) ** (-1 / p.rho)])
        m = np.concatenate([[p.a_min], a + c[1:]])
    return {"c[~]": (m, c), "D_{a}V[>]": (a, ending), "D_{k}V[<]": (a, value())}


# The arithmetic ----------------------------------------------------------------------------------------------------------

def test_the_distributions_have_the_moments_their_closed_forms_give():
    closed = laws.LogNormalTruncatedMeanOne({"sd_log": SPREAD, "bot": -CUT, "top": CUT})
    for tree in (LOGNORMAL, {"family": "TruncatedLogNormal", "arguments": [MU, S, *LOGNORMAL["arguments"][1:]]}):
        d = Distribution(tree)
        for k in (-4.0, -2.0, -1.0, 0.5, 2.0):
            assert d.expectation(lambda x, k=k: x**k) == pytest.approx(closed.moment(k), rel=1e-12)
    free = Distribution({"family": "LogNormal", "arguments": [-S * S / 2, S]})
    assert free.expectation(lambda x: x**-3) == pytest.approx(math.exp(6 * S * S), rel=1e-12) and not free.bounded
    mixed = Distribution(WITH_ZERO_INCOME)
    assert mixed.points == [(P_ZERO, 0.0)] and mixed.lowest == 0 and mixed.expectation(np.ones_like) == pytest.approx(1)


@pytest.mark.parametrize("tree", [NO_SPREAD, {"family": "TruncatedLogNormal", "arguments": [0.0, 0.0, 1.0, math.exp(MU + HIGH)]},
                                  {"family": "LogNormal", "arguments": [0.0, 0.0]}])
def test_a_lognormal_without_spread_is_a_point(tree):
    """However it is written. Beside another part it is that part's share of the whole."""
    d = Distribution(tree)
    assert d.points == [(1.0, 1.0)] and d.parts == [] and d.lowest == d.highest == 1 and d.bounded
    assert d.expectation(lambda x: x**-3) == 1 and d.below(np.array([0.999, 1.0, 1.001])).tolist() == [0, 1, 1]
    assert d.amiss(np.ones(3), np.full(3, 1 / 3), "the run's", "ψ") is None
    assert d.amiss(np.array([0.9, 1, 1.1]), np.array([0.25, 0.5, 0.25]), "the run's", "ψ") == (
        0.5, "2 of the run's 3 values of ψ, with probability 0.5 together, lie outside the model's range (1 alone)")
    at = 1 / (1 - P_ZERO)
    beside = Distribution({"family": "Mixture", "arguments": [[P_ZERO, {"family": "PointMass", "arguments": [0.0]}], [
        1 - P_ZERO, {"family": "Truncated", "arguments": [{"family": "LogNormal", "arguments": [-math.log(1 - P_ZERO), 0.0]}, at, at]}]]})
    assert beside.points == [(P_ZERO, 0.0), (1 - P_ZERO, pytest.approx(at, rel=1e-15))]


@beside_the_ontology
def test_that_point_is_what_the_ontology_has_in_the_lognormal_s_place():
    source = yaml.safe_load((ONTOLOGIES / "probability-distributions" / "source.yaml").read_text(encoding="utf-8"))
    place = {"where": "sigma = 0", "family": "point-mass", "chart": "lognormal-zero-spread"}
    held = {row["id"]: row.get("boundaries") for row in source["families"]}
    assert held["PD_0000016"] == [place] and held["PD_0000029"] == [{**place, "when": "l <= exp(mu) and exp(mu) <= u"}]


@pytest.mark.parametrize("tree, says", [
    ({"family": "Uniform", "arguments": [0.5, 1.5]}, "family 'Uniform'"),
    ({"family": "LogNormal", "arguments": [0.0, S]}, "mean one"),
    ({"family": "LogNormal", "arguments": [0.1, 0.0]}, "mean 1.105170918: the model's"),
    ({"family": "Truncated", "arguments": [{"family": "LogNormal", "arguments": [0.0, 0.0]}, 1.01, 1.3]}, "the point 1, and its bounds 1.01 and 1.3 leave"),
    ({"family": "TruncatedLogNormal", "arguments": [0.0, 0.0, 0.5, 0.99]}, "the point 1, and its bounds 0.5 and 0.99 leave")])
def test_a_distribution_the_check_does_not_know(tree, says):
    with pytest.raises(Unread, match=says):
        Distribution(tree)


def test_a_limit_the_check_does_not_know():
    with pytest.raises(Unread, match="above zero"):
        a_problem(a_Art=0.1)
    with pytest.raises(Unread, match="no zero-income event sets"):
        a_problem(a_Art=None)
    assert a_problem(a_Art=-0.5).a_min == -0.5 and a_problem("natural").a_min == 0
    assert [natural_limit(*lowest, 1.01) for lowest in ((0.0, 0.7), (0.0, 1.2), (0.7, 1.2))] == [0, 0, -math.inf]


@beside_the_ontology
@pytest.mark.parametrize("which", STAGES)
def test_the_numbers_are_the_ontology_s_formulas(which):
    spec = importlib.util.spec_from_file_location("formulas", ONTOLOGIES / "probability-distributions" / "formulas.py")
    formulas = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(formulas)
    source = yaml.safe_load((ONTOLOGIES / "buffer-stock-models" / "source.yaml").read_text(encoding="utf-8"))
    p = a_problem(which)
    env = {"beta": p.discount, "L": 1.0, "rho": p.rho, "R": p.R, "G": p.G, "p_worst": p.p_worst, "a_Art": -math.inf,
           "psi_min": p.psi.lowest, "xi_min": p.xi.lowest}
    for m in source["moments"]:
        env[m["symbol"]] = formulas.evaluate(m["formula"], {**env, "E": p.psi.expectation})
    for q in source["quantities"]:
        try:
            env[q["symbol"]] = formulas.evaluate(q["formula"], env)
        except ZeroDivisionError:
            env[q["symbol"]] = math.inf
    ours = {name: name for name in ("thorn", "thorn_R", "thorn_G_mod", "wrp", "fhw", "h", "vaf", "g_beta_R", "mpc_min", "mpc_max")}
    ours["natural"] = "a_Nat_value"
    assert {k: getattr(p, k) for k in ours} == pytest.approx({k: env[theirs] for k, theirs in ours.items()}, rel=1e-12)

    held = {e["id"]: e for part in source.values() if isinstance(part, list) for e in part if isinstance(e, dict) and "id" in e}
    short = {e["name"]: e["short"] for e in source["conditions"]}
    for entry, (name, within, assumed) in trellis_theory.ENTRIES.items():
        assert (held[entry]["name"], held[entry].get("within")) == (name, within)
        assert tuple(short[a] for a in held[entry].get("assumes", [])) == assumed
    for name, (entry, called, _, place) in trellis_theory.CONDITIONS.items():
        assert (held[entry]["short"], held[entry]["holds"]) == (name, f"{place} < 1"), called


def test_an_entry_is_cited_only_for_a_model_it_covers():
    given, entries = {name: {"holds": True} for name in trellis_theory.CONDITIONS}, ["BSM_0000202", "BSM_0000108"]
    assert trellis_theory.covering(entries, {"liquidity-constrained"}, given) == "BSM_0000202"
    assert trellis_theory.covering(entries, {"bst-model"}, given) == "BSM_0000108"
    assert trellis_theory.covering(entries, {"natural-with-point-mass"}, given) is None
    assert trellis_theory.covering(entries, {"bst-model"}, {**given, "RIC": {"holds": False}}) is None


class Straight:
    """A rule that is straight between its points, and past the last goes on with the slope given."""

    corner = -math.inf

    def __init__(self, x, y, last):
        self.x, self.y, self.slopes = np.asarray(x, dtype=float), np.asarray(y, dtype=float), np.append(np.diff(y) / np.diff(x), last)

    def read(self, m):
        i = np.maximum(np.searchsorted(self.x, m, side="right") - 1, 0)
        return self.y[i] + self.slopes[i] * (m - self.x[i]), self.slopes[i], None, None

    def __call__(self, m):
        return self.read(m)[0]


def a_model(rng, most=0.99):
    """A model with return impatience, drawn at random, and pairs of shocks for it."""
    while True:
        other = {"β": rng.uniform(0.85, 0.99), "ϱ": rng.uniform(1.2, 6), "R": rng.uniform(1.0, 1.1), "𝒢": rng.uniform(0.95, 1.08)}
        which = rng.choice(list(STAGES))
        p = a_problem(which, **other)
        if p.thorn_R < most:
            return p.on(*pairs_of(which))


def a_rule(p, rng, least, concave=False):
    """An increasing rule drawn at random that starts from nothing, its slopes between `least` and one."""
    x = np.concatenate([[p.a_min], p.a_min + np.sort(10 ** rng.uniform(-4, 3, 40))])
    slopes = np.concatenate([[1.0], rng.uniform(least, 1, 39)])
    slopes = np.sort(slopes)[::-1] if concave else slopes
    return Straight(x, np.concatenate([[0.0], np.cumsum(slopes * np.diff(x))]), slopes[-1] if concave else max(least, 1e-3))


def moved(p, rule, m):
    """What one step makes of a rule at the resources m: the lower of what may be spent and what the Euler equation asks for."""
    low, high = np.zeros(len(m)), m - p.a_min
    for _ in range(80):
        c = (low + high) / 2
        enough = step(p, rule, np.maximum(m - c, p.a_min), 8)[0] >= c
        low, high = np.where(enough, c, low), np.where(enough, high, c)
    return (low + high) / 2


def test_one_step_from_a_line_without_income_is_a_line():
    p, slope, a = a_problem(), 0.3, np.geomspace(1e-3, 1e3, 20)
    psi, _, w = pairs_of("restrained")
    c, change, _ = step(p.on(psi, 0 * psi, w), Straight([0, 1], [0, slope], slope), a, 8)
    assert c == pytest.approx(slope / p.thorn_R * a, rel=1e-12) and change == pytest.approx(slope / p.thorn_R, rel=1e-12)


def test_one_step_keeps_what_the_check_asks_for():
    """The least slope, the greatest, concavity and the bound of perfect foresight, over random models and rules."""
    rng, grid = np.random.default_rng(20261223), np.geomspace(1e-3, 200, 160)
    for _ in range(25):
        p = a_model(rng)
        m = p.a_min + grid
        slopes = np.diff(moved(p, a_rule(p, rng, p.mpc_min), m)) / np.diff(m)
        assert slopes.min() >= p.mpc_min - 1e-9 and slopes.max() <= 1 + 1e-9
        slopes = np.diff(moved(p, a_rule(p, rng, p.mpc_min, concave=True), m)) / np.diff(m)
        assert np.diff(slopes).max() <= 1e-9
        if p.h < math.inf:
            kappa, h = rng.uniform(p.mpc_min, 1), rng.uniform(1, p.h)
            after, ahead = 1 / (1 + p.thorn_R / kappa), 1 + p.fhw * h
            made = moved(p, Straight([1 - h, 1], [0, kappa * h], kappa), m)
            assert np.all(made <= after * (m - 1 + ahead) * (1 + 1e-9))


def test_one_step_brings_rules_nearer_by_the_return_patience_factor():
    """sup c/d − 1 where c has slopes of at least the limiting MPC, and sup 1 − d/c where d has, over random models and
    pairs of rules."""
    rng, largest = np.random.default_rng(7), 0.0
    for _ in range(60):
        p = a_model(rng)
        steep, other = a_rule(p, rng, p.mpc_min), a_rule(p, rng, 0.02 * p.mpc_min)
        m = p.a_min + np.geomspace(1e-5, 1e4, 140)
        at = np.unique(np.concatenate([m, steep.x[1:], other.x[1:], [1e9]]))
        before, after = steep(at) / other(at), moved(p, steep, m) / moved(p, other, m)
        for apart, still in ((before.max() - 1, after.max() - 1), (1 - before.min(), 1 - after.min())):
            largest = max(largest, still / apart / p.thorn_R if apart > 0 else 0)
    assert 0.5 < largest <= 1 + 1e-7


def test_an_endogenous_grid_step_brings_rules_nearer_by_the_same_factor():
    """Its rule goes through the exact step's points at given assets, in straight lines, and past the last with a given
    slope. The ratio of two such rules is largest and smallest at a point of one of them. Read past the last point along
    its last segment, the rules can move apart, but not up to the last point of the one that is the lower."""
    rng, largest, up_to_there = np.random.default_rng(1), {"given": 0.0, "last segment": 0.0}, 0.0
    for _ in range(150):
        p = a_model(rng)
        steep, other = a_rule(p, rng, p.mpc_min), a_rule(p, rng, 0.02 * p.mpc_min)
        a = p.a_min + np.append([0.0] if p.binds else [], np.sort(10 ** rng.uniform(-3, rng.uniform(0, 2.5), rng.integers(3, 40))))
        ends = np.append(p.a_min + np.geomspace(1e-9, 1e-4, 5), 1e9)

        def apart(c, d, d_lower=math.inf, c_lower=math.inf):
            ratio = c(at := np.unique(np.concatenate([c.x[1:], d.x[1:], ends]))) / d(at)
            return ratio[at <= d_lower].max() - 1, 1 - ratio[at <= c_lower].min()

        for past in largest:
            made = []
            for rule in (steep, other):
                y = step(p, rule, a, 8)[0]
                last = p.mpc_min if past == "given" else (y[-1] - y[-2]) / (a[-1] + y[-1] - a[-2] - y[-2])
                made.append(Straight(np.append(p.a_min, a + y), np.append(0.0, y), last))
            assert made[0].slopes.min() >= p.mpc_min * (1 - 1e-9)
            before = apart(steep, other)
            largest[past] = max([largest[past]] + [now / then / p.thorn_R for then, now in zip(before, apart(*made)) if then > 0])
        up_to_there = max([up_to_there] + [now / then / p.thorn_R for then, now in
                                           zip(before, apart(*made, made[1].x[-1], made[0].x[-1])) if then > 0])
    assert 0.5 < largest["given"] <= 1 + 1e-7 and largest["last segment"] > 1 and 0.5 < up_to_there <= 1 + 1e-7


def test_the_steps_from_the_last_period_s_rule_lead_to_one_rule():
    """The n-th step lowers it by no more than the return patience factor to the power n, over random models, a limit
    below zero among them; and it stays above the limiting MPC's line."""
    rng, below = np.random.default_rng(11), 0
    for i in range(12):
        p = a_model(rng, most=0.97)
        if p.binds and i % 2:
            p.a_min, below = -0.2, below + 1
        m = p.a_min + np.geomspace(1e-4, 1e4, 300)
        rule = Straight([p.a_min, p.a_min + 1], [0, 1], 1.0)
        for n in range(1, 7):
            c = moved(p, rule, m)
            share = c / rule(m) - 1
            assert -share.min() <= p.thorn_R ** n * (1 + 1e-6) and share.max() <= 1e-9
            assert np.all(c >= p.mpc_min * (m - p.a_min) * (1 - 1e-9))
            rule = Straight(np.append(p.a_min, m), np.append(0.0, c), (c[-1] - c[-2]) / (m[-1] - m[-2]))
    assert below


def test_a_rule_that_falls_or_spends_more_than_there_is_is_not_proper():
    p = a_problem("natural")
    a = np.array([0.1, 0.5, 2.0, 10.0])
    c, change, _ = step(p, Straight([0, 1], [0, 0.5], p.mpc_min), a, 24)
    assert Rule(p, a, c, change).is_proper()
    assert not Rule(p, a, np.array([1.0, 1.2, 0.6, 3.0]), change).is_proper()                 # it falls between two points
    assert not Rule(p, a, c, np.append(-0.5, change[1:])).is_proper()                         # and here at one
    assert not Rule(p, np.array([-0.1, 0.5, 2.0, 10.0]), c, change).is_proper()               # a dollar gives more than a dollar


@pytest.mark.parametrize("which", STAGES)
def test_what_a_step_moves_is_no_more_where_no_point_is_taken(which):
    """Between the rule's corner and the step's, and above the last of the assets: over rules that are off, what the step
    moves them by there, at many points, is no more than `moves` says from its few."""
    p, rng = a_problem(which), np.random.default_rng(5)
    for _ in range(12):
        a = p.a_min + np.append([0.0] if p.binds else [], np.geomspace(0.01, 50, 12))
        c, change, _ = step(p, Straight([p.a_min, p.a_min + 1], [0, 0.6], p.mpc_min), a, 24)
        rule = Rule(p, a, np.maximum.accumulate(c * rng.uniform(0.85, 1.15, len(a))), change)
        at = np.append(a, [1e4, 1e6])
        made = step(p, rule, at, 48)[0]
        share, beyond = moves(p, rule, at, made)
        far = np.geomspace(1e6, 1e13, 60)
        assert np.abs(step(p, rule, far, 48)[0] / rule(far + step(p, rule, far, 48)[0]) - 1).max() <= beyond * (1 + 1e-6)
        if p.binds:
            corners = np.sort([rule.x[0], p.a_min + made[0]])
            m = np.linspace(*corners, 50)
            off = moved(p, rule, m) / rule(m) - 1
            assert np.abs(off).max() <= abs(share[0]) * (1 + 1e-6)


@pytest.mark.parametrize("which", STAGES)
def test_the_bound_holds_for_a_rule_that_is_off(which):
    """What one step moves a rule by bounds how far the rule is from the true one, known here to 1e-7."""
    p = a_problem(which)
    true, within = solve(p, 1e-7)
    assert within <= 1e-7
    for size, wave in ((0.01, 1.0), (-0.004, 3.0)):
        x = np.geomspace(true.x[0], 1e4, 2000)
        rule = Straight(np.append(p.a_min, x), np.append(0.0, true(x) * (1 + size * np.sin(wave * np.log(x)) ** 2)), p.mpc_min)
        m = np.geomspace(1.2, 500, 200)
        share = moved(p, rule, m) / rule(m) - 1
        bound = farthest(p, max(-share.min(), 0), max(share.max(), 0))
        assert np.abs(true(m) / rule(m) - 1).max() < bound < math.inf
    assert farthest(p, 0, 1 / p.thorn_R - 1) == math.inf


def test_the_solution_is_found_for_other_models():
    rng, infinite = np.random.default_rng(3), 0
    for _ in range(8):
        p = a_model(rng, most=0.97)
        p.pairs, infinite = None, infinite + (p.h == math.inf)
        rule, within = solve(p, 1e-5)
        slopes = rule.read(np.geomspace(1e-9, 1e9, 20000) + p.a_min)[1]
        assert within <= 1e-5 and slopes.min() >= p.mpc_min * (1 - 1e-6) and slopes.max() <= p.mpc_max * (1 + 1e-6)
    assert infinite                                               # human wealth, in at least one


@pytest.mark.parametrize("beta, rho, R, growth, xi", [
    (0.98, 3.6, 1.008, 1.022, [0.9, 1.0, 1.1]),
    (0.9777332885874239, 3.641496636361045, 1.0081892461092399, 1.0218157952334181,       # in one of its steps the equations have no solution
     [0.9079778741506385, 0.9965650083070048, 1.0954571175423564])])
def test_where_no_solution_is_found_nothing_is_said_of_how_near_it_is(beta, rho, R, growth, xi):
    """Of a patient household, whose income grows by more than it earns on its assets, and whose shocks are few."""
    p = a_problem(**{"β": beta, "ϱ": rho, "R": R, "𝒢": growth}).on(np.ones(3), np.array(xi), np.full(3, 1 / 3))
    assert p.thorn_R < 1 and [solve(p, goal)[1] for goal in (1e-5, 1e-6)] == [math.inf, math.inf]


# The command -------------------------------------------------------------------------------------------------------------

def stage_text(limits):
    lines = [*trellis_theory.EQUATIONS.values(), *trellis_theory.CONSTRAINT[limits].values()]
    return "# a stage\n@stage: x\n" + "".join(f"    {line}    :: [id=x]\n" for line in lines)


def a_run(folder, which="restrained", functions=None, nodes=True, name="first", swapped=False, pairs=None, method=None):
    """A trellis folder with one run, in the forms the package and an executor write. Its settings hold the nodes as pairs, or
    not at all where `nodes` is false, or as the settings that `nodes` is. A function with slopes beside its points is a curve. The
    `method` is the one that the problem names for the household's choice."""
    pairs = pairs or pairs_of(which)
    functions = functions or egm(a_problem(which), pairs)
    (folder / "stages").mkdir(parents=True, exist_ok=True)
    (folder / "stages" / "x.bl").write_text(stage_text(LIMITS[which]), encoding="utf-8")
    run = folder / "solutions" / name
    run.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256((folder / "stages" / "x.bl").read_bytes()).hexdigest()
    psi, xi, w = pairs
    held = [[x, p] if swapped else [p, x] for p, x in zip(psi.tolist(), xi.tolist())]
    settings = {"tolerance": 1e-8, **({"dp": {"nodes": held, "weights": w.tolist()}} if nodes is True else nodes or {})}
    problem = {"form": trellis_theory.PROBLEM_FORMS[1], "parameterization": "p", "digests": {"files": {"stages/x.bl": digest}},
               "periods": [{"stages": {"x": {"parameters": STAGES[which], "distributions": {"ψ": LOGNORMAL, "ξ": INCOMES[which]},
                                             **({"methods": {"policy": method}} if method else {})}},
                            "stationary": {"a": "k"}}],
               "attached": [{"handler": "a.routine", "settings": settings}]}
    stored = {f: {"form": "cubic-hermite" if slopes else "linear-interpolation", "x": x.tolist(), "y": y.tolist(), "below": "extend", "above": "extend",
                  **({"dydx": slopes[0].tolist()} if slopes else {})} for f, (x, y, *slopes) in functions.items()}
    (run / "problem.json").write_text(json.dumps(problem, ensure_ascii=False), encoding="utf-8")
    (run / "solution.json").write_text(json.dumps({"form": trellis_theory.SOLUTION_FORMS[0], "parameterization": "p",
                                                   "periods": [{"stages": {"x": {"functions": stored}}}]}), encoding="utf-8")
    return run


def lists_of(which="restrained", names=("permanent", "transitory"), n=(5, 5), swapped=False):
    """The setting of a run that holds a list of nodes for each shock beside other things, under names of a toolkit's own."""
    of = {name: {"values": x.tolist(), "probabilities": w.tolist()}
          for name, (x, w) in zip(names, (bins(LOGNORMAL, n[0]), bins(INCOMES[which], n[1])))}
    return {"own": {"results": {"c[~]": "a rule"}, "nodes": dict(reversed(of.items())) if swapped else of}}


def without_a_permanent_shock(folder, which):
    """A household whose permanent shock has no spread, and the pairs of its nodes; and its run `first`, with what the method gives."""
    (xi, likely), v = bins(INCOMES[which]), STAGES[which]
    p = Problem(*(v[k] for k in ("β", "ℒ", "ϱ", "R", "𝒢")), Distribution(NO_SPREAD), Distribution(INCOMES[which]), v.get("a_Art"))
    pairs = np.ones(len(xi)), xi, likely
    functions = egm(p, pairs)

    def change(problem):
        problem["digests"].update(problem_sha256="the problem", settingized_sha256="the solution")
        stage = problem["periods"][0]["stages"]["x"]
        stage["distributions"]["ψ"] = NO_SPREAD
        stage["parameters"].update({"ψ_min": 1.0} if "ψ_min" in v else {})
    edited(a_run(folder, which, functions, pairs=pairs), "problem.json", change)
    return p, pairs, functions


@pytest.fixture(scope="module")
def right():
    """What the method gives for each case, and nobody changes it."""
    return {which: egm(a_problem(which), pairs_of(which)) for which in STAGES}


def unlike(one, other, where="the answer"):
    """The places where two answers differ, a number by more than a millionth of itself. Sums over the same nodes in another
    order are rounded otherwise, and however many figures are kept, a number can lie where the last of them turns over."""
    if isinstance(one, dict) and isinstance(other, dict) and one.keys() == other.keys():
        return [u for k in one for u in unlike(one[k], other[k], f"{where}, {k}")]
    if isinstance(one, list) and isinstance(other, list) and len(one) == len(other):
        return [u for i, (a, b) in enumerate(zip(one, other)) for u in unlike(a, b, f"{where}, {i}")]
    return [] if (one == pytest.approx(other) if isinstance(one, float) else one == other) else [(where, one, other)]


def failing(answer):
    return [s["statement"] for s in answer["statements"] if s["holds"] is False]


def missed(answer):
    """By its entry, how much each equation that could be asked is missed by."""
    return {e["entry"]: e["missed_by"] for e in answer["equations"] if "not_asked" not in e}


@pytest.mark.parametrize("which", STAGES)
def test_a_right_solution_has_every_property_and_misses_no_equation(tmp_path, right, which):
    run = a_run(tmp_path, which, right[which])
    answer = trellis_theory.hold(run)
    assert failing(answer) == [] and all(s["holds"] for s in answer["statements"])
    assert set(missed(answer)) == {"BSM_0000054", "BSM_0000168", "BSM_0000169"} and max(missed(answer).values()) < 1e-10
    assert answer["own_nodes"]["pairs"] == len(pairs_of(which)[0]) and all(e["holds"] is None for e in answer["equations"])
    for shock in answer["own_nodes"]["shocks"].values():                       # five nodes at the means of their bins
        on, own = shock["on_the_nodes"], shock["of_the_distribution"]
        assert on["mean"] == pytest.approx(1) == own["mean"] and 0.9 < on["standard_deviation"] / own["standard_deviation"] < 1
    true, own = (answer["distances"][k] for k in ("from_the_true_solution", "from_the_solution_on_its_own_nodes"))
    assert true["known_within"] <= 1e-6 and own["known_within"] <= 1e-5
    off = {k: v["functions"]["c[~]"]["above"]["share"] for k, v in (("true", true), ("own", own))}
    assert 0.002 < off["true"] < 0.03 and off["own"] < off["true"] / 5       # the nodes cost more than the grid
    assert own["target"] == pytest.approx(answer["distances"]["stored"]["target"], rel=5e-3)
    entries = {s["statement"]: s["entry"] for s in answer["statements"]}
    assert entries["there is one target"] == (None if which == "restrained" else "BSM_0000109")


@pytest.mark.parametrize("which", STAGES)
def test_a_household_without_a_permanent_shock_is_held_to_the_same_theory(tmp_path, right, which):
    """And what is right for the household that has one is wrong for it."""
    _, pairs, _ = without_a_permanent_shock(tmp_path, which)
    run = tmp_path / "solutions" / "first"
    answer = trellis_theory.hold(run, 1e-6)
    assert answer["verdict"] == "holds" and failing(answer) == [] and len(missed(answer)) == 3 and max(missed(answer).values()) < 1e-10
    assert answer["own_nodes"]["pairs"] == len(pairs[0]) == len(bins(INCOMES[which])[0])
    assert [*answer["own_nodes"]["shocks"]["ψ"].values()] == [{"mean": 1, "standard_deviation": 0}] * 2
    true, own = (answer["distances"][k] for k in ("from_the_true_solution", "from_the_solution_on_its_own_nodes"))
    assert true["known_within"] <= 1e-6 and own["known_within"] <= 1e-5
    assert own["target"] == pytest.approx(answer["distances"]["stored"]["target"], rel=5e-3)

    solution = json.loads((run / "solution.json").read_text(encoding="utf-8"))["periods"][0]["stages"]["x"]["functions"]
    edited(run, "solution.json", lambda held: held["periods"][0]["stages"]["x"]["functions"].update(
        {name: {**solution[name], "x": x.tolist(), "y": y.tolist()} for name, (x, y) in right[which].items()}))
    answer = trellis_theory.hold(run, 1e-6)
    assert answer["verdict"] == "fails" and missed(answer)["BSM_0000168"] > 1e-3


def changed(functions, name, change):
    x, y = functions[name]
    return {**functions, name: change(x.copy(), y.copy())}


def flat_at_the_end(x, y):
    y[-20:] = y[-20]
    return x, y + 1e-9 * np.arange(len(y))


def one_point_lower(x, y):
    y[60] -= 1e-4
    return x, y


@pytest.mark.parametrize("name, change, fails", [
    ("c[~]", lambda x, y: (x, 1.01 * y), ["consumption leaves the least assets allowed, or more", "the constraint binds", "the MPC is at most one"]),
    ("c[~]", flat_at_the_end, ["the MPC is at least its limit"]),
    ("c[~]", one_point_lower, ["the MPC falls as resources grow"]),
    ("c[~]", lambda x, y: (x, np.where(x > 1, x - 0.01, y)), ["the MPC falls as resources grow", "consumption is at most what it would be"]),
    ("D_{a}V[>]", lambda x, y: (x, y[::-1]), ["D_{a}V[>] is positive and falls"])])
def test_a_wrong_solution_fails_where_it_is_wrong(tmp_path, right, name, change, fails):
    answer = trellis_theory.hold(a_run(tmp_path, functions=changed(right["restrained"], name, change)))
    assert all(any(f.startswith(said) for f in failing(answer)) for said in fails), failing(answer)
    assert all("missed_by" in s for s in answer["statements"] if s["holds"] is False)


@pytest.mark.parametrize("mistake, entry, least", [
    ({"β": 0.955}, "BSM_0000054", 0.0025),                        # the translation's discount factor
    ({"𝒢": 1.02}, "BSM_0000168", 0.005)])                         # its growth of permanent income
def test_a_wrong_translation_can_have_every_property_and_misses_an_equation(tmp_path, mistake, entry, least):
    """What the command says of itself: a solution inside every bound need not be the right one."""
    pairs = pairs_of("restrained")
    answer = trellis_theory.hold(a_run(tmp_path, functions=egm(a_problem(**mistake), pairs)))
    assert failing(answer) == [] and missed(answer)[entry] > least and missed(answer)["BSM_0000169"] < 1e-10
    own = answer["distances"]["from_the_solution_on_its_own_nodes"]["functions"]["c[~]"]
    assert max(own["above"]["share"], own["below"]["share"]) > least


def test_a_marginal_value_of_another_step_is_seen(tmp_path, right):
    scaled = changed(right["restrained"], "D_{a}V[>]", lambda x, y: (x, 0.96 * y))
    found = missed(trellis_theory.hold(a_run(tmp_path, functions=scaled)))
    assert found["BSM_0000054"] == pytest.approx(1 - 0.96**0.5) and found["BSM_0000169"] == pytest.approx(0.96**-0.5 - 1)
    assert found["BSM_0000168"] < 1e-10


def test_the_nodes_are_read_in_either_order_and_missed_where_there_are_none(tmp_path, right):
    swapped = trellis_theory.hold(a_run(tmp_path / "a", "natural", right["natural"], swapped=True))
    assert missed(swapped)["BSM_0000168"] < 1e-10
    without = trellis_theory.hold(a_run(tmp_path / "b", "natural", right["natural"], nodes=False))
    assert without["own_nodes"] is None and set(missed(without)) == {"BSM_0000054", "BSM_0000169"}
    assert without["distances"]["from_the_solution_on_its_own_nodes"] is None
    assert any("not asked" in line and "no nodes that this check recognizes" in line for line in trellis_theory.table(without))


@pytest.mark.parametrize("swapped", [False, True])
@pytest.mark.parametrize("which", STAGES)
def test_a_list_for_each_shock_is_read_as_the_pairs_it_stands_for(tmp_path, right, which, swapped):
    """The stage draws the two shocks independently, so the pairs are every value of one with every value of the other. The
    answer is the one the same nodes give as pairs. Where income can be zero the distributions tell whose a list is, and in the
    other case the two lists are the same: so it does not matter here which stands first."""
    pairs = trellis_theory.hold(a_run(tmp_path, which, right[which]), 1e-6)
    lists = trellis_theory.hold(a_run(tmp_path, which, right[which], nodes=lists_of(which, swapped=swapped), name="lists"), 1e-6)
    first, second = ("transitory", "permanent") if swapped and which == "restrained" else ("permanent", "transitory")
    assert [a["own_nodes"].pop("setting") for a in (pairs, lists)] == ["a.routine: dp", f"a.routine: own.nodes ({first} for ψ, {second} for ξ)"]
    assert lists["verdict"] == "holds" and max(missed(lists).values()) < 1e-10 and len(missed(lists)) == 3
    assert [u for k in ("own_nodes", "statements", "distances") for u in unlike(pairs[k], lists[k], k)] == []


@pytest.mark.parametrize("which", STAGES)
def test_with_a_list_for_each_shock_a_mistake_fails_at_the_equation_on_the_nodes(tmp_path, right, which):
    """Two mistakes. The run's settings hold another probability than the toolkit took; and the toolkit left the growth of
    permanent income out of the marginal value. Every statement and every other equation holds of the first."""
    lists = lists_of(which)
    probabilities = lists["own"]["nodes"]["permanent"]["probabilities"]
    probabilities[0], probabilities[-1] = probabilities[0] + 0.01, probabilities[-1] - 0.01                # their sum stays one
    answer = trellis_theory.hold(a_run(tmp_path, which, right[which], nodes=lists), 1e-6)
    assert answer["verdict"] == "fails" and failing(answer) == [] and 1e-4 < missed(answer)["BSM_0000168"] < 1e-2
    assert max(missed(answer)[k] for k in ("BSM_0000054", "BSM_0000169")) < 1e-10

    without = egm(a_problem(which), pairs_of(which), growth=False)
    answer = trellis_theory.hold(a_run(tmp_path, which, without, nodes=lists_of(which), name="without"), 1e-6)
    assert answer["verdict"] == "fails" and missed(answer)["BSM_0000168"] > 0.02
    assert max(missed(answer)[k] for k in ("BSM_0000054", "BSM_0000169")) < 1e-10


def test_whose_nodes_a_list_holds_is_told_by_its_name_or_by_its_place(tmp_path):
    """Here both shocks have one distribution, and five nodes stand for ψ and seven for ξ. The first list is then ψ's, as the
    first of a pair is, unless the two are named ψ and ξ. The answer says which was taken for which."""
    (psi, u), (xi, v) = bins(LOGNORMAL, 5), bins(LOGNORMAL, 7)
    functions = egm(a_problem(), (np.repeat(psi, 7), np.tile(xi, 5), np.outer(u, v).ravel()))

    def answer(*names, swapped):
        nodes = lists_of(names=names, n=(5, 7), swapped=swapped)
        return trellis_theory.hold(a_run(tmp_path, functions=functions, nodes=nodes), 1e-6)
    for names, swapped, verdict in ((("one", "other"), False, "holds"), (("one", "other"), True, "fails"),
                                    (("ψ", "ξ"), False, "holds"), (("ψ", "ξ"), True, "holds"), (("ξ", "ψ"), False, "fails")):
        held = answer(*names, swapped=swapped)
        assert held["own_nodes"]["pairs"] == 35 and held["verdict"] == verdict, (names, swapped)
        assert missed(held)["BSM_0000168"] < 1e-10 if verdict == "holds" else missed(held)["BSM_0000168"] > 1e-5
    assert answer("one", "other", swapped=True)["own_nodes"]["setting"] == "a.routine: own.nodes (other for ψ, one for ξ)"


BEYOND = {  # what is said of a run with seven values of ξ that know no bounds, by the stage
    "restrained": "2 of the run's 7 values of ξ, with probability 0.001097 together, lie outside the model's range (0.7341216 to 1.34862)",
    "natural": "2 of the run's 8 values of ξ, with probability 0.001075 together, lie outside the model's range (0 or 0.7491037 to 1.376143)"}


@pytest.mark.parametrize("which, form", [*((which, form) for which in STAGES for form in ("pairs", "lists", "lists named ψ and ξ")),
                                         ("natural", "pairs, ξ first"), ("natural", "lists, ξ's first"), ("restrained", "lists named ξ and ψ")])
def test_values_that_the_model_cannot_have_are_told_and_not_judged(tmp_path, which, form):
    """A rule for a shock without bounds, where the model has some. The solution is right for the values that it was found with, and nothing
    that is judged without them fails. Which shock's they are is told as where they fit: here by the order in which less is amiss."""
    psi, xi = bins(LOGNORMAL), uncut(INCOMES[which])
    pairs, first = every_pair(psi, xi), "first" in form or "ξ and ψ" in form
    of = {name: {"values": x.tolist(), "probabilities": w.tolist()} for name, (x, w) in zip(("ψ", "ξ") if "named" in form else ("one", "other"), (psi, xi))}
    settings = True if "pairs" in form else {"own": {"nodes": dict(reversed(of.items())) if first else of}}
    run = a_run(tmp_path, which, egm(a_problem(which), pairs), nodes=settings, swapped=first, pairs=pairs)
    answer = trellis_theory.hold(run, 1e-6)
    assert answer["verdict"] == "not judged" and answer["own_nodes"] is None and failing(answer) == []
    assert set(missed(answer)) == {"BSM_0000054", "BSM_0000169"} and max(missed(answer).values()) < 1e-10
    assert [e["not_asked"] for e in answer["equations"] if "not_asked" in e] == [BEYOND[which]]
    assert any(line.endswith(BEYOND[which] + "  [BSM_0000168]") for line in trellis_theory.table(answer))
    said = trellis_theory.recorded(run, trellis.SOLUTION, {"equations_within": 1e-6}, tmp_path)
    assert said["not_judged"] == [f"D_{{k}}V[<] = E[R(𝒢ψ)^(−ϱ) u′(c)], on the run's own nodes: {BEYOND[which]}"]


def test_what_else_can_be_amiss_with_the_values_of_a_run(tmp_path):
    """Another probability of zero income than the model's; a spread of a shock that has none; one value too low; and both shocks' values."""
    def says(which, psi, xi, folder=tmp_path):
        run = a_run(folder, which, egm(a_problem(which), pairs_of(which)), pairs=every_pair(psi, xi))
        return [e["not_asked"] for e in trellis_theory.hold(run)["equations"] if "not_asked" in e]
    psi, (xi, likely) = bins(LOGNORMAL), bins(WITH_ZERO_INCOME)
    assert says("natural", psi, (xi, np.array([0.03, *np.full(5, 0.97 / 5)]))) == ["ξ = 0 has the probability 0.03 among the run's values, and 0.02 in the model"]
    assert says("natural", psi, bins(EMPLOYED)) == ["ξ = 0 has the probability 0 among the run's values, and 0.02 in the model"]
    assert says("natural", psi, (np.array([0, 0.5, *xi[2:]]), likely)) == [
        "1 of the run's 6 values of ξ, with probability 0.196, lies outside the model's range (0 or 0.7491037 to 1.376143)"]
    assert says("restrained", uncut(LOGNORMAL), uncut(LOGNORMAL)) == ["; ".join(BEYOND["restrained"].replace("ξ", shock) for shock in ("ψ", "ξ"))]
    without_a_permanent_shock(tmp_path / "constant", "restrained")
    run = tmp_path / "constant/solutions/first"
    x, y, w = every_pair((np.array([0.9, 1, 1.1]), np.array([0.25, 0.5, 0.25])), bins(LOGNORMAL))
    edited(run, "problem.json", lambda p: p["attached"][0]["settings"].update(dp={"nodes": np.stack([x, y], axis=1).tolist(), "weights": w.tolist()}))
    assert [e["not_asked"] for e in trellis_theory.hold(run)["equations"] if "not_asked" in e] == [
        "2 of the run's 3 values of ψ, with probability 0.5 together, lie outside the model's range (1 alone)"]
    whole = Distribution({"family": "LogNormal", "arguments": [-0.005, 0.1]})
    assert whole.amiss(np.array([-1.0, 1]), np.array([0.5, 0.5]), "the run's", "ξ")[1].endswith("lies outside the model's range (above 0)")


def wider(one):
    one["values"] = [1 + 3 * (x - 1) for x in one["values"]]


def negative(one):
    one["probabilities"] = [-0.2, 0.6, *one["probabilities"][2:]]


@pytest.mark.parametrize("change", [
    lambda own: own["nodes"]["permanent"]["probabilities"].append(0.0),                                   # no value for the last
    lambda own: own["nodes"]["permanent"].update(probabilities=[0.2, 0.2, 0.2, 0.2, 0.1]),                # they sum to 0.9
    lambda own: negative(own["nodes"]["permanent"]),
    lambda own: wider(own["nodes"]["transitory"]),                                                        # outside the support
    lambda own: own["nodes"]["permanent"].update(values=["low", "high"]),
    lambda own: own["nodes"]["permanent"].update(rule="a third entry"),
    lambda own: own["nodes"].update(another=own["nodes"]["permanent"]),                                   # a list too many
    lambda own: own["nodes"].pop("transitory"),
    lambda own: own.update(points=own.pop("nodes"))])                                                     # under no name for nodes
def test_what_is_no_list_of_nodes_for_each_shock_is_not_read(tmp_path, right, change):
    settings = lists_of()
    change(settings["own"])
    answer = trellis_theory.hold(a_run(tmp_path, functions=right["restrained"], nodes=settings), 1e-6)
    assert answer["own_nodes"] is None and answer["verdict"] == "not judged" and set(missed(answer)) == {"BSM_0000054", "BSM_0000169"}


def test_a_run_s_nodes_are_the_one_setting_s_that_holds_them(tmp_path, right):
    """Pairs are the run's nodes wherever it has some, and what stands beside them changes nothing. Two settings with lists are
    one too many."""
    psi, xi, w = pairs_of("restrained")
    pairs = {"dp": {"nodes": np.stack([psi, xi], axis=1).tolist(), "weights": w.tolist()}}
    other = lists_of(n=(3, 3))
    beside = trellis_theory.hold(a_run(tmp_path, functions=right["restrained"], nodes={**other, **pairs}), 1e-6)
    assert beside["own_nodes"]["setting"] == "a.routine: dp" and beside["verdict"] == "holds"
    pairs["dp"]["weights"][0] = 1.0                                # pairs that are no distribution, and lists beside them
    assert trellis_theory.hold(a_run(tmp_path, functions=right["restrained"], nodes={**other, **pairs}))["own_nodes"] is None
    top = trellis_theory.hold(a_run(tmp_path, functions=right["restrained"], nodes={"nodes": lists_of()["own"]["nodes"]}), 1e-6)
    assert top["own_nodes"]["setting"] == "a.routine: nodes (permanent for ψ, transitory for ξ)" and top["verdict"] == "holds"
    twice = {**lists_of(), "again": lists_of()["own"]}
    assert trellis_theory.hold(a_run(tmp_path, functions=right["restrained"], nodes=twice))["own_nodes"] is None


@pytest.mark.parametrize("shocks, says", [
    ({"ψ": LOGNORMAL, "ξ": {"family": "LogNormal", "arguments": ["-ψ", S]}}, "'-ψ'"),
    ({"ψ": LOGNORMAL, "ξ": {"family": "Mixture", "arguments": [["p_zero*ψ", {"family": "PointMass", "arguments": [0.0]}],
                                                              ["1 - p_zero*ψ", LOGNORMAL]]}}, r"'p_zero\*ψ'"),
    ({"ψ": LOGNORMAL, "ξ": {"family": "PointMass", "arguments": ["k"]}}, "'k'"),
    ({"ψ_ξ": {"family": "LogNormal", "arguments": [[MU, MU], [[S * S, 0.005], [0.005, S * S]]]}}, "shocks are ψ_ξ, not ψ and ξ")])
def test_shocks_that_are_not_drawn_independently_are_refused(tmp_path, right, shocks, says):
    """As Bellman's package states them: an argument that names the other shock, or the household's state, stands as its text,
    and shocks drawn together are one entry. So no run is asked about pairs that its stage does not draw."""
    run = a_run(tmp_path, functions=right["restrained"], nodes=lists_of())
    edited(run, "problem.json", lambda p: p["periods"][0]["stages"]["x"].update(distributions=shocks))
    with pytest.raises(Unread, match=says):
        trellis_theory.hold(run)


def test_nodes_of_another_distribution_miss_no_equation_and_show_their_spread(tmp_path):
    psi, xi, w = pairs_of("restrained")
    wide = 1 + 1.8 * (psi - 1), xi, w
    answer = trellis_theory.hold(a_run(tmp_path, functions=egm(a_problem(), wide), pairs=wide))
    assert failing(answer) == [] and len(missed(answer)) == 3 and max(missed(answer).values()) < 1e-10
    of = {name: s["on_the_nodes"]["standard_deviation"] / s["of_the_distribution"]["standard_deviation"]
          for name, s in answer["own_nodes"]["shocks"].items()}
    assert of["ψ"] == pytest.approx(1.8 * of["ξ"]) and 0.9 < of["ξ"] < 1


def test_the_asker_sets_how_much_an_equation_may_be_missed_by(tmp_path, right, capsys):
    ask = ["trellis-theory", "--equations-within", "1e-6"]
    run = a_run(tmp_path, functions=right["restrained"])
    assert runner.main([*ask, str(run)]) == 0
    said = capsys.readouterr().out
    assert said.count("at most 1e-06 asked") == 3 and "FAILS" not in said

    moved = changed(right["restrained"], "D_{a}V[>]", lambda x, y: (x, 0.96 * y))         # the discount factor in it
    run = a_run(tmp_path, functions=moved, name="moved")
    assert runner.main(["trellis-theory", str(run)]) == 0 and "FAILS" not in capsys.readouterr().out
    assert runner.main([*ask, str(run)]) == 1 and "FAILS  2.0e-02  u′(c) = β̊ D_{a}V[>]" in capsys.readouterr().out
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["equations_asked_within"] == 1e-6 and [e["holds"] for e in answer["equations"]] == [False, True, False]

    run = a_run(tmp_path, functions=right["restrained"], nodes=False, name="without")
    assert runner.main(["trellis-theory", str(run)]) == 0
    assert runner.main([*ask, str(run)]) == 1                      # what cannot be asked is not taken for a yes
    assert "The solution is not judged as a whole" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="above zero"):
        runner.main(["trellis-theory", "--equations-within", "0", str(run)])


def test_the_trellis_folder_s_own_file_is_asked_where_the_asker_names_no_other(tmp_path, right, capsys):
    run = a_run(tmp_path, functions=changed(right["restrained"], "D_{a}V[>]", lambda x, y: (x, (1 + 1e-4) * y)))
    (tmp_path / trellis.THEORY_TEST).write_text("equations_within: 1.0e-06\n", encoding="utf-8")
    assert runner.main(["trellis-theory", str(run)]) == 1 and "The solution FAILS" in capsys.readouterr().out
    assert runner.main(["trellis-theory", "--equations-within", "1e-3", str(run)]) == 0
    assert "The solution holds" in capsys.readouterr().out
    (tmp_path / trellis.THEORY_TEST).write_text("[1]", encoding="utf-8")
    with pytest.raises(SystemExit, match="holds one entry"):
        runner.main(["trellis-theory", str(run)])


def test_a_solution_holds_only_where_every_line_that_applies_was_judged_and_holds(tmp_path, right):
    """A line whose condition fails does not apply, and one that could not be judged keeps the solution from holding."""
    run = a_run(tmp_path, functions=right["restrained"])
    assert [trellis_theory.hold(run, most)["verdict"] for most in (1e-6, None)] == ["holds", "not judged"]
    assert trellis_theory.hold(a_run(tmp_path, functions=changed(right["restrained"], "c[~]", one_point_lower)))["verdict"] == "fails"

    m, c = right["restrained"]["c[~]"]                             # its points end below the target, and nothing else is amiss
    functions = {**right["restrained"], "c[~]": (m[m < 1], c[m < 1])}
    answer = trellis_theory.hold(a_run(tmp_path, functions=functions), 1.0)
    assert failing(answer) == [] and answer["verdict"] == "not judged" and not trellis_theory.passes(answer)
    assert [s["not_judged"] for s in answer["statements"] if "not_judged" in s] == ["the stored points end below it"]
    assert "not judged, since the stored points end below it" in "\n".join(trellis_theory.table(answer))

    growing = {"β": 0.97, "ϱ": 2.0, "R": 1.04, "𝒢": 1.0}            # return impatience holds, and strong growth impatience fails
    run = a_run(tmp_path, functions=egm(a_problem(**growing), pairs_of("restrained")), name="growing")
    edited(run, "problem.json", lambda p: p["periods"][0]["stages"]["x"]["parameters"].update(growing))
    answer = trellis_theory.hold(run, 1e-6)
    beside = {s["statement"]: s for s in answer["statements"] if not s.get("applies", True)}
    assert list(beside) == ["there is one target"] and beside["there is one target"]["holds"] is None and answer["verdict"] == "holds"
    assert "there is one target: 0, exactly 1; not asked, since it assumes the GIC-Mod" in "\n".join(trellis_theory.table(answer))


def test_a_record_s_words_for_a_solution(tmp_path, right):
    """What a run's record says of it, `recorded`: every line that fails or could not be judged, and how far it is."""
    ask = {"equations_within": 1e-6}
    run = a_run(tmp_path, functions=changed(right["restrained"], "c[~]", one_point_lower), nodes=False)
    said = trellis_theory.recorded(run, trellis.SOLUTION, ask, tmp_path)
    assert (said["verdict"], said["fails"]) == ("fails", ["the MPC falls as resources grow: consumption is concave"])
    assert said["not_judged"] == ["D_{k}V[<] = E[R(𝒢ψ)^(−ϱ) u′(c)], on the run's own nodes: the run's settings hold no nodes that this "
                                  "check recognizes"]
    assert [e["missed_by"] is None for e in said["equations"]] == [False, True, False]
    assert said["distance"]["known_within"] <= 1e-6 and 0.002 < said["distance"]["above"] < 0.03

    edited(run, "problem.json", lambda p: p["periods"][0]["stages"]["x"]["parameters"].update({"β": 1.05}))
    assert trellis_theory.recorded(run, trellis.SOLUTION, ask, tmp_path)["distance"] is None         # no return impatience
    (tmp_path / "stages/x.bl").unlink()
    refused = trellis_theory.recorded(run, trellis.SOLUTION, ask, tmp_path)
    assert refused == {"test": ask, "checked_by": refused["checked_by"], "verdict": None,
                       "refused": "the trellis folder no longer holds the stage file the problem was stated from"}


def test_a_rule_that_spends_everything_near_zero_breaks_the_natural_limit(tmp_path, right):
    def kinked(x, y):
        return np.concatenate([[0, 1e-6], x[1:] + 1e-6]), np.concatenate([[0, 1e-6], y[1:] + 1e-6])
    answer = trellis_theory.hold(a_run(tmp_path, "natural", changed(right["natural"], "c[~]", kinked)))
    assert failing(answer) == ["no period ends at the natural limit; the stored rule ends one there up to m",
                               "the MPC is at most its limit as resources fall"]


def test_a_rule_whose_points_end_below_the_target_is_not_judged_on_it(tmp_path, right):
    m, c = right["restrained"]["c[~]"]
    answer = trellis_theory.hold(a_run(tmp_path, functions={"c[~]": (m[m < 1], c[m < 1])}))
    (target,) = [s for s in answer["statements"] if s["statement"] == "there is one target"]
    assert target["holds"] is None and failing(answer) == [] and missed(answer) == {} and len(answer["equations"]) == 3


def test_a_function_is_read_beyond_its_points_as_its_file_says():
    held = {"form": "point-slope", "x": [0.0, 1.0, 2.0], "y": [0.0, 1.0, 1.5], "below": "undefined", "above": "extend"}
    f = trellis_theory.Stored("c", held)
    assert f(np.array([0.5, 3.0])).tolist() == [0.5, 2.0] and np.isnan(f(-1.0)) and f.limit == 0.5
    f = trellis_theory.Stored("c", {**held, "below": "extend", "above": "undefined"})
    assert np.isnan(f(3.0)) and f(-1.0) == -1.0 and f.limit is None
    line = {"intercept": 1.0, "slope": 0.25, "gap": 0.0, "decay": 1.0}
    assert trellis_theory.Stored("c", {**held, "above": line})(4.0) == 2.0
    for wrong, says in (({"form": "cubic-spline"}, "cubic-spline"), ({"x": [0.0, 1.0, 1.0]}, "two values at one point")):
        with pytest.raises(Unread, match=says):
            trellis_theory.Stored("c", {**held, **wrong})


def edited(run, name, change):
    data = json.loads((run / name).read_text(encoding="utf-8"))
    change(data)
    (run / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def through_marginal_utility(run, letter, power, first=None):
    """The same run with its marginal values stored as the consumption whose marginal utility each is, in the form of 29 December 2026. A
    methods file says what 𝑑𝑢 is, by the parameter's letter. A `first` point can be put before the others, at which nothing is consumed."""
    file = run.parents[1] / "stages/egm.bl"
    file.write_text(f"@methods: x\n    𝑑𝑢(c : ℝ₊₊) := c^(-{letter})    :: [id=du]\n", encoding="utf-8")

    def change(solution):
        solution["form"] = trellis_theory.SOLUTION_FORMS[1]
        for name, held in solution["periods"][0]["stages"]["x"]["functions"].items():
            for part in held.get("each", [held]) if name != "c[~]" else []:
                part.update(through="𝑑𝑢", x=[*([] if first is None else [first]), *part["x"]],
                            y=[*([] if first is None else [0.0]), *(np.array(part["y"]) ** (-1 / power)).tolist()])
    edited(run, "solution.json", change)
    edited(run, "problem.json", lambda p: p["digests"]["files"].update({"stages/egm.bl": trellis.sha256_file(file)}))
    return run


@pytest.mark.parametrize("which, first", [("restrained", None), ("natural", None), ("natural", 0.0)])
def test_marginal_values_stored_through_marginal_utility_are_read_as_what_they_are(tmp_path, right, which, first):
    """At the stored points they are the same numbers. Between them they are nearer the true ones, since consumption is nearer a line than
    its marginal utility is. Where nothing is consumed one is infinite, and higher than any other."""
    plain = trellis_theory.hold(a_run(tmp_path, which, right[which]), 1e-6)
    held = trellis_theory.hold(through_marginal_utility(a_run(tmp_path, which, right[which], name="through"), "ϱ", 2.0, first), 1e-6)
    assert plain["verdict"] == held["verdict"] == "holds" and max(missed(held).values()) < 1e-10
    falls = [s for s in held["statements"] if s["statement"].endswith("is positive and falls")]
    assert len(falls) == 2 and all(s["found"] < 0 for s in falls) and unlike(plain["statements"], held["statements"]) == []
    for name in ("D_{a}V[>]", "D_{k}V[<]"):
        own = [a["distances"]["from_the_solution_on_its_own_nodes"]["functions"][name] for a in (plain, held)]
        at_its_points, between = ([max(f[way]["share"] for way in ("above", "below")) for f in places] for places in (own, [f["between_its_points"] for f in own]))
        assert at_its_points[1] == pytest.approx(at_its_points[0], rel=1e-6) and between[1] < between[0]


def test_a_marginal_value_through_another_power_is_seen(tmp_path, right):
    """The methods file says 𝑑𝑢(c) = c^(-R), and the toolkit meant marginal utility."""
    run = through_marginal_utility(a_run(tmp_path, functions=right["restrained"]), "R", 2.0)
    assert min(missed(trellis_theory.hold(run)).values()) >= 0 and missed(trellis_theory.hold(run))["BSM_0000054"] > 0.1


def test_the_command_writes_its_answer_beside_the_run_and_exits_by_it(tmp_path, right, capsys):
    run = a_run(tmp_path, functions=right["restrained"])
    assert runner.main(["trellis-theory", str(run)]) == 0
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["form"] == trellis_theory.FORM and answer["conditions"]["RIC"]["holds"] is True
    assert answer["digests"]["solution.json"] == trellis.sha256_file(run / "solution.json")
    said = capsys.readouterr().out
    assert trellis_theory.SAYS in said and "[BSM_0000054]" in said and "FAILS" not in said

    wrong = a_run(tmp_path, functions=changed(right["restrained"], "c[~]", one_point_lower), name="wrong")
    assert runner.main(["trellis-theory", str(run), str(wrong)]) == 1
    assert "FAILS  the MPC falls as resources grow" in capsys.readouterr().out
    assert trellis.THEORY in trellis.OWN                           # so no record takes it for a result of the run


@pytest.mark.parametrize("change, says", [
    (lambda run: (run.parents[1] / "stages/x.bl").write_text(stage_text("artificial") + "\n", encoding="utf-8"), "has changed since the run"),
    (lambda run: (run.parents[1] / "stages/x.bl").unlink(), "no longer holds the stage file"),
    (lambda run: (run / "solution.json").unlink(), "no run of a solution"),
    (lambda run: edited(run, "problem.json", lambda p: p.update(form="another")), "does not read"),
    (lambda run: edited(run, "solution.json", lambda s: s.update(parameterization="q")), "two parameterizations"),
    (lambda run: edited(run, "problem.json", lambda p: p["periods"].append({})), "not one stationary period"),
    (lambda run: edited(run, "solution.json", lambda s: s["periods"][0]["stages"]["x"]["functions"].pop("c[~]")), "holds no c")])
def test_a_run_the_check_does_not_read(tmp_path, right, change, says):
    run = a_run(tmp_path, functions=right["restrained"])
    change(run)
    with pytest.raises(SystemExit, match=says):
        runner.main(["trellis-theory", str(run)])
    assert not (run / trellis.THEORY).exists()


def stating(run, text, **values):
    """The same run, of a stage whose file is this text and has these parameters too."""
    stage = run.parents[1] / "stages" / "x.bl"
    stage.write_text(text, encoding="utf-8")

    def change(problem):
        problem["digests"]["files"]["stages/x.bl"] = trellis.sha256_file(stage)
        problem["periods"][0]["stages"]["x"]["parameters"].update(values)
    edited(run, "problem.json", change)
    return run


@pytest.mark.parametrize("limits, line, other, says", [
    ("artificial", "V = 𝑢(c) + β*ℒ*V[>]", "V = 𝑢(c) + β*V[>]", "the value of a decision is not the one this check knows"),
    ("artificial", "m = R*k/(𝒢*ψ) + ξ", "m = R*k/𝒢 + ξ", "market resources is not the one this check knows"),
    ("artificial", "𝒞(x : Xm) := (0, x - a_Art]", "𝒞(x : Xm) := (0, x - a_Art)", "the feasible set is not one that this check knows"),
    ("both", "𝒞(x : Xm) := {c : ℝ₊₊ | x - c >= a_Art, x - c >= -h_min[>]}", "𝒞(x : Xm) := {c : ℝ₊₊ | x - c >= a_Art, x - c > -h_min[>]}",
     "the feasible set is not one that this check knows"),
    ("both", "h_min = ξ_min + h_min[>]", "h_min = ξ_u + h_min[>]", "the least income ahead is not the one this check knows"),
    ("both", "h_min[<] = (𝒢*ψ_min/R)*h_min", "h_min[<] = (𝒢/R)*h_min", "the least income ahead, on arrival is not the one this check knows")])
def test_a_stage_with_another_equation_is_refused(tmp_path, right, limits, line, other, says):
    run = stating(a_run(tmp_path, functions=right["restrained"]), stage_text(limits).replace(line + " ", other + " "))
    with pytest.raises(Unread, match=says):
        trellis_theory.hold(run)


@pytest.mark.parametrize("which, limit", [("restrained", 0.0), ("restrained", -0.3), ("natural", 0.0), ("natural", -0.3), ("natural", "-inf")])
def test_a_stage_that_states_both_limits_is_read_by_the_higher(tmp_path, right, which, limit):
    """The answer is that on the same run of the stage that states the one in force. An artificial limit no higher than the natural one
    adds nothing, and a file writes one that is not there as -inf."""
    functions = right[which] if limit != -0.3 or which == "natural" else egm(a_problem(a_Art=limit), pairs_of(which))
    run = stating(a_run(tmp_path, which, functions), stage_text(LIMITS[which]), a_Art=limit)
    one = trellis_theory.hold(run)
    both = trellis_theory.hold(stating(run, stage_text("both"), ψ_min=math.exp(MU + LOW), ξ_min=Distribution(INCOMES[which]).lowest))
    assert {k for k in one if both[k] != one[k]} == {"digests"} and failing(both) == [] and max(missed(both).values()) < 1e-10
    assert ("with-artificial-constraint" in both["classes"]) == (which == "restrained")


@pytest.mark.parametrize("which, limits, values, says", [
    ("restrained", "both", {"a_Art": "-inf"}, "no zero-income event sets"),
    ("restrained", "both", {"a_Art": 0.1}, "above zero"),
    ("restrained", "both", {"ξ_min": 0.0}, "ξ_min and ψ_min set the natural borrowing limit 0, and .* set -1.9"),
    ("restrained", "both", {"ψ_min": 0.5}, "ξ_min and ψ_min set the natural borrowing limit -0.7"),
    ("natural", "both", {"ξ_min": 0.5}, "ξ_min and ψ_min set .* set 0, which"),
    ("natural", "natural", {"ξ_u": 0.1}, "ξ_u and ψ_min set .* set 0, which")])
def test_a_natural_limit_other_than_that_of_the_shocks_is_refused(tmp_path, right, which, limits, values, says):
    """The stage's own numbers set it, and nothing else would show that the household which the file states faces another one."""
    agree = {"a_Art": 0.0, "ψ_min": math.exp(MU + LOW), "ξ_u": 0.0, "ξ_min": Distribution(INCOMES[which]).lowest}
    run = stating(a_run(tmp_path, which, right[which]), stage_text(limits), **agree)
    trellis_theory.read(run, tmp_path)
    with pytest.raises(Unread, match=says):
        trellis_theory.read(stating(run, stage_text(limits), **values), tmp_path)


def test_a_permanent_shock_without_spread_sets_the_natural_limit_by_its_one_value(tmp_path):
    """Under a stage that states that limit, where income is never zero, the household's ψ_min is one, and the other households' is refused."""
    without_a_permanent_shock(tmp_path, "restrained")
    run = stating(tmp_path / "solutions" / "first", stage_text("both"), a_Art=0.0, ψ_min=1.0, ξ_min=Distribution(LOGNORMAL).lowest)
    assert trellis_theory.hold(run, 1e-6)["verdict"] == "holds"
    with pytest.raises(Unread, match="ξ_min and ψ_min set the natural borrowing limit"):
        trellis_theory.read(stating(run, stage_text("both"), ψ_min=math.exp(MU + LOW)), tmp_path)


def test_where_income_can_be_zero_the_natural_limit_is_zero_whatever_the_lowest_permanent_shock(tmp_path, right):
    run = stating(a_run(tmp_path, "natural", right["natural"]), stage_text("both"), a_Art=0.0, ξ_min=0.0, ψ_min=0.5)
    assert trellis_theory.read(run, tmp_path)[0].a_min == 0


def test_a_grid_that_ends_too_low_passes_what_is_judged_and_is_far_off(tmp_path):
    """For a household whose resources are expected to grow however large they are. The equations are asked at the points, with
    the rule's own reading above the last, so only the distance shows it, and none is judged."""
    growing = {"β": 0.9738, "ϱ": 10.0, "R": 1.0, "𝒢": 0.9976}
    run = a_run(tmp_path, functions=egm(a_problem(**growing), pairs_of("restrained")))
    edited(run, "problem.json", lambda p: p["periods"][0]["stages"]["x"]["parameters"].update(growing))
    answer = trellis_theory.hold(run, 1e-6)
    assert answer["conditions"]["RIC"]["holds"] and not answer["conditions"]["GIC-Mod"]["holds"]
    assert trellis_theory.passes(answer) and max(missed(answer).values()) < 1e-6
    for held in (answer["distances"]["from_the_true_solution"], answer["distances"]["from_the_solution_on_its_own_nodes"]):
        assert held["known_within"] < 1e-4 and held["functions"]["c[~]"]["above"]["share"] > 1.5


def test_without_return_impatience_there_is_no_distance(tmp_path, right):
    run = a_run(tmp_path, functions=right["restrained"])
    edited(run, "problem.json", lambda p: p["periods"][0]["stages"]["x"]["parameters"].update({"β": 1.05}))
    answer = trellis_theory.hold(run)
    assert answer["distances"] is None and answer["conditions"]["RIC"]["holds"] is False
    assert {s["holds"] for s in answer["statements"] if "RIC" in s.get("assumes", ())} <= {None}
    assert "return impatience fails" in "\n".join(trellis_theory.table(answer))


# A method that reads the marginal value between its points --------------------------------------------------------------------

CONCAVE, LEAST_MPC = "the MPC falls as resources grow: consumption is concave", "the MPC is at least its limit as resources grow"
BINDS = "the constraint binds from the lowest resources up to some m"


def at_given_resources(p, pairs, curved, left=0.0, count=40, top=20.0, rounds=200):
    """The Euler equation solved for consumption at given resources, on a marginal value that is read between points of assets: along straight
    lines, or along the cubic spline through them. `left` is the savings that its routine leaves where the constraint binds."""
    psi, xi, w = pairs
    a = p.a_min + np.concatenate([[0.0], np.geomspace(1e-3, top, count)])
    m = a[:, None] * p.R / (p.G * psi) + xi
    most = m - p.a_min

    def value(c):
        v = p.R * ((p.G * psi * c) ** -p.rho) @ w
        return (v, CubicSpline(a, v)(a, 1)) if curved else (v, np.append(np.diff(v) / np.diff(a), (v[-1] - v[-2]) / (a[-1] - a[-2])))

    c = most
    for _ in range(rounds):
        v, slopes = value(c)
        curve = CubicHermiteSpline(a, v, slopes) if curved else lambda s, v=v: np.interp(s, a, v)

        def asks(s, v=v, slopes=slopes, curve=curve):
            return p.worth(np.where(s > a[-1], v[-1] + slopes[-1] * (s - a[-1]), curve(np.minimum(s, a[-1]))))

        low, high = np.zeros_like(m), most
        for _ in range(45):
            s = (low + high) / 2
            enough = asks(p.a_min + s) >= most - s
            low, high = np.where(enough, low, s), np.where(enough, s, high)
        c = most - np.where(asks(p.a_min) >= most, left, (low + high) / 2)
    points, first = np.unique(m, return_index=True)
    ends = (v, slopes), value(c)
    return {"c[~]": (np.append(p.a_min, points), np.append(0.0, c.ravel()[first])),
            **{name: (a, *(one if curved else one[:1])) for name, one in zip(("D_{a}V[>]", "D_{k}V[<]"), ends)}}


@pytest.fixture(scope="module")
def other():
    """What such a method gives with straight lines and with a spline, where its routine leaves a trillionth of savings at the limit."""
    return {curved: at_given_resources(a_problem(), pairs_of("restrained"), curved, left=1e-12) for curved in (False, True)}


@pytest.mark.parametrize("curved", [False, True])
def test_another_method_is_held_to_what_its_own_approximation_keeps(tmp_path, other, curved):
    """It reads the marginal value between points, and so its rule need not be concave. The check says how far from that it is, and does not
    count it. Of an endogenous grid method, and of one that the problem does not name, the same numbers would show a mistake."""
    run = a_run(tmp_path, functions=other[curved], method="!euler_root")
    answer = trellis_theory.hold(run, 1e-6)
    told = {s["statement"]: s for s in answer["statements"] if "not_counted" in s}
    assert answer["verdict"] == "holds" and answer["method"] == "!euler_root" and CONCAVE in told and set(told) <= {CONCAVE, LEAST_MPC}
    assert all(s["holds"] is None and s["applies"] is False and s["missed_by"] > 1e-5 for s in told.values())
    assert sum("not counted, since its method, !euler_root, can miss it by its own approximation" in line for line in trellis_theory.table(answer)) == len(told)
    assert set(missed(answer)) == {"BSM_0000054", "BSM_0000168", "BSM_0000169"} and max(missed(answer).values()) < 1e-7
    short = trellis_theory.in_short(answer, trellis.SOLUTION)
    assert (short["verdict"], short["fails"], short["not_judged"]) == ("holds", [], [])

    for method in ("!egm", None):
        again = trellis_theory.hold(a_run(tmp_path, functions=other[curved], method=method), 1e-6)
        assert again["verdict"] == "fails" and again["method"] == method and failing(again) == [*told]
        assert {at.split(", ")[1] for at, _, _ in unlike(answer, again)} == {"verdict", "method", "statements", "digests"}


def test_a_curve_through_the_same_points_comes_nearer_than_straight_lines(tmp_path, other):
    """To the core's own rule on the same nodes, at the target."""
    off = {}
    for curved, functions in other.items():
        held = trellis_theory.hold(a_run(tmp_path, functions=functions, method="!euler_root"))["distances"]["from_the_solution_on_its_own_nodes"]
        off[curved] = abs(held["functions"]["c[~]"]["at_the_target"])
    assert off[True] < off[False] / 5 and off[False] < 1e-3


@pytest.mark.parametrize("mistake, entry", [({"β": 0.955}, "BSM_0000054"), ({"𝒢": 1.02}, "BSM_0000168")])
def test_a_mistake_of_another_method_fails_at_the_equation(tmp_path, mistake, entry):
    functions = at_given_resources(a_problem(**mistake), pairs_of("restrained"), True)
    answer = trellis_theory.hold(a_run(tmp_path, functions=functions, method="!euler_root"), 1e-6)
    assert answer["verdict"] == "fails" and failing(answer) == [] and missed(answer)[entry] > 1e-3


@pytest.mark.parametrize("change, fails", [
    (lambda m, c: (m, np.where(m > 2, c - 0.5 * (m - 2), c)), "consumption is at least the limiting MPC"),     # which is not counted
    (lambda m, c: (m, 1.01 * c), "consumption leaves the least assets allowed"), (lambda m, c: (m, 0.99 * c), BINDS)])
def test_what_is_not_counted_still_fails_where_it_is_a_mistake(tmp_path, other, change, fails):
    """The equations go on deciding, and so does everything else that every method keeps."""
    answer = trellis_theory.hold(a_run(tmp_path, functions=changed(other[True], "c[~]", change), method="!euler_root"), 1e-6)
    assert answer["verdict"] == "fails" and missed(answer)["BSM_0000054"] > 1e-3
    (line,) = [s for s in answer["statements"] if s["statement"].startswith(fails)]
    assert line["holds"] is (None if "not_counted" in line else False) and ("not_counted" in line) == fails.startswith("consumption is at least")


@pytest.mark.parametrize("which, many", [("restrained", 4), ("natural", 5)])
def test_which_lines_another_method_can_miss(tmp_path, right, which, many):
    """Of a rule that misses every line on its shape: those that rest on the marginal value's shape between its points, and no other."""
    functions = changed(right[which], "c[~]", lambda m, c: (m, c * (1 + 0.95 * np.sin(5 * m))))
    of = {method: trellis_theory.hold(a_run(tmp_path, which, functions, method=method)) for method in ("!egm", "!euler_root")}
    told = [s["statement"] for s in of["!euler_root"]["statements"] if "not_counted" in s]
    assert sorted(failing(of["!egm"])) == sorted(told + failing(of["!euler_root"])) and len(failing(of["!euler_root"])) > 1
    assert len(told) == many and {CONCAVE, LEAST_MPC, "consumption is at most what it would be under perfect foresight"} < set(told)
    assert ("the MPC is at most its limit as resources fall" in told) == (which == "natural") and "the MPC is at most one" not in told


def test_a_curve_between_its_points_is_the_cubic_with_their_values_and_slopes():
    rng = np.random.default_rng(7)
    x, y, slopes = np.cumsum(rng.uniform(0.1, 2, 9)), rng.normal(size=9), rng.normal(size=9)
    held = {"form": "cubic-hermite", "x": x.tolist(), "y": y.tolist(), "dydx": slopes.tolist(), "below": "extend", "above": "undefined"}
    f, same = trellis_theory.Stored("v", held, curved=True), CubicHermiteSpline(x, y, slopes)
    at = np.concatenate([x, rng.uniform(x[0], x[-1], 300)])
    assert np.allclose(f(at), same(at), rtol=0, atol=1e-13) and f(x[0] - 2) == y[0] - 2 * slopes[0] and np.isnan(f(x[-1] + 1)) and f.limit is None
    f = trellis_theory.Stored("v", {**held, "above": "extend"}, curved=True)
    assert f(x[-1] + 1) == pytest.approx(y[-1] + slopes[-1]) and f.limit == slopes[-1]
    line = {"intercept": 1.0, "slope": 0.25, "gap": 0.0, "decay": 1.0}
    assert trellis_theory.Stored("v", {**held, "above": line}, curved=True)(x[-1] + 1) == pytest.approx(1 + 0.25 * (x[-1] + 1))
    turns = np.sort([t for t in same.derivative().roots(extrapolate=False) if x[0] < t < x[-1]])
    assert len(turns) > 3 and np.allclose(np.setdiff1d(f.marks[0], x), turns) and np.allclose(f.marks[1], same(f.marks[0]))
    through = trellis_theory.Stored("v", {**held, "y": (y**2 + 9).tolist(), "through": 2.0}, curved=True)
    assert np.allclose(through(at), CubicHermiteSpline(x, y**2 + 9, slopes)(at) ** -2.0)
    for wrong, says in (({"dydx": slopes[:-1].tolist()}, "no slope, or none that is a number"), ({"dydx": [math.nan, *slopes[1:]]}, "no slope, or none"),
                        ({"form": "cubic-spline"}, "'cubic-spline': this check reads the two that are linear between points, and cubic-hermite")):
        with pytest.raises(Unread, match=says):
            trellis_theory.Stored("v", {**held, **wrong}, curved=True)
    with pytest.raises(Unread, match="v is stored in the form 'cubic-hermite': this check reads the two that are linear between points$"):
        trellis_theory.Stored("v", held)


def test_a_rule_that_is_a_curve_is_refused(tmp_path, other):
    m, c = other[True]["c[~]"]
    with pytest.raises(Unread, match="c\\[~\\] is stored in the form 'cubic-hermite'"):
        trellis_theory.hold(a_run(tmp_path, functions={**other[True], "c[~]": (m, c, np.gradient(c, m))}, method="!euler_root"))


def test_a_marginal_value_that_rises_between_its_points_fails(tmp_path, other):
    """Though it falls from each point to the next. There the Euler equation can have more than one solution."""
    def steeper(a, v):
        slopes = other[True]["D_{a}V[>]"][2].copy()
        slopes[20] *= 8
        return a, v, slopes
    answer = trellis_theory.hold(a_run(tmp_path, functions={**other[True], "D_{a}V[>]": steeper(*other[True]["D_{a}V[>]"][:2])}, method="!euler_root"))
    assert failing(answer) == ["D_{a}V[>] is positive and falls"]
    (line,) = [s for s in answer["statements"] if s["holds"] is False]
    a = other[True]["D_{a}V[>]"][0]
    assert line["found"] > 0 and a[20] < line["at"] < a[21] and line["held_to"].endswith("and where the curve between them turns")


@pytest.mark.parametrize("left, none", [(1e-12, True), (1e-6, False)])
def test_savings_of_a_trillionth_are_none_and_of_a_millionth_are_some(tmp_path, right, left, none):
    """Where the constraint binds, in a right solution otherwise. Then the answer is that of the solution without them."""
    m, c = right["restrained"]["c[~]"]
    m, c = np.insert(m, 1, [0.3, 0.7]), np.insert(c, 1, [0.3, 0.7])
    spent = np.array([0, *np.flatnonzero((c > 0) & (m == c))])
    saves = c.copy()
    saves[spent[1:]] -= left
    alike = trellis_theory.hold(a_run(tmp_path, functions={**right["restrained"], "c[~]": (m, c)}), 1e-6)
    answer = trellis_theory.hold(a_run(tmp_path, functions={**right["restrained"], "c[~]": (m, saves)}), 1e-6)
    assert alike["verdict"] == "holds" and "savings_read_as_none" not in alike and len(spent) > 2
    if none:
        said = answer.pop("savings_read_as_none")
        assert said == {"points": len(spent) - 1, "at_most": pytest.approx(left / 0.3, rel=1e-3)}
        assert unlike(alike, {**answer, "digests": alike["digests"]}) == []
        assert any("of consumption are read as none, at 3 of the stored points" in line for line in trellis_theory.table({**answer, "savings_read_as_none": said}))
    else:
        assert answer["verdict"] == "fails" and BINDS in failing(answer) and "savings_read_as_none" not in answer
