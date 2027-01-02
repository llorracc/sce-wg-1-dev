"""`wg1core trellis-theory` on a population that a toolkit computed on points of resources (trellis_histogram.py): right populations and wrong
ones, with no container.

The populations held here are found in this file, by `computed`: the households' moves from point to point as one full matrix, and the shares
that it leaves as they are from a system of linear equations. The core goes period by period, so the two have no line in common. A right
population must hold on any points. One with a mistake must not, however small that is, and must fail only where the numbers of a point show it."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from scipy.stats import wasserstein_distance
from test_trellis_sample import NEUTRAL, ORDINARY, a_simulation, simulated, stating
from test_trellis_theory import (BEYOND, INCOMES, LOGNORMAL, STAGES, a_problem, a_run, at_given_resources, bins, edited, egm, every_pair, pairs_of,
                                 uncut, without_a_permanent_shock)

from wg1core import canonical, runner, trellis, trellis_experiment, trellis_histogram, trellis_sample, trellis_theory
from wg1core.buffer_stock import Unread

POINTS = {"restrained": np.linspace(0.85, 2.5, 160), "natural": np.concatenate([np.geomspace(1e-5, 0.1, 40), np.linspace(0.1, 6, 160)[1:]])}
RULE, BUDGET, LIMIT = EQUATIONS = ("c = the stored rule at m", "a = m − c", "c ≤ m − a_min")
WHOLE, GIVEN = LINES = "its shares sum to one", "it is the population that the histogram method gives for the stored rule"


def solution(folder, which="restrained", functions=None, method=None, **other):
    """A trellis folder with a solution that households can follow, for the stage's own values or for others, and its consumption rule. It is
    an endogenous grid method's, or the `functions` are those of the `method` named."""
    functions = functions or egm(a_problem(which, **other), pairs_of(which))

    def change(problem):
        problem["digests"].update(problem_sha256="the problem", settingized_sha256="the solution")
        problem["periods"][0]["stages"]["x"]["parameters"] = {**STAGES[which], **other}
    edited(a_run(folder, which, functions, method=method), "problem.json", change)
    return folder, functions["c[~]"]


@pytest.fixture(scope="module")
def solved(tmp_path_factory):
    return {which: solution(tmp_path_factory.mktemp(which), which) for which in STAGES}


def split(values, points, nearest=False):
    """Where each of the values goes, with a column for each point: to the two beside it, in the shares that keep its mean, or all to the nearer."""
    low = np.clip(np.searchsorted(points, values, side="right") - 1, 0, len(points) - 2)
    up = np.clip((values - points[low]) / (points[low + 1] - points[low]), 0, 1)
    up, out = np.round(up) if nearest else up, np.zeros((*values.shape, len(points)))
    np.put_along_axis(out, low[..., None], (1 - up)[..., None], -1)
    np.put_along_axis(out, low[..., None] + 1, up[..., None], -1)
    return out


def computed(p, rule, pairs, points, neutral=True, periods=None, assets=None, scale=1.0, R=None, lose=0.0, nearest=False):
    """What a household has on each point, and the share of all that are there: the shares that a period leaves as they are or, given a
    number of `periods`, those after so many from the lowest point. With points of `assets` the population is found on those, and put on the
    points of resources only once it is. The rest puts a mistake in: `scale` into the rule, another `R` into the transition, that some
    `lose` all they have, or that who falls between two points goes to the `nearest`."""
    psi, xi, w = pairs
    likely, grown = (w * psi if neutral else w), (R or p.R) / p.G / psi
    likely = likely / likely.sum()

    def follows(kept):
        return kept[..., None] * grown + xi

    def moves(to, onto):
        return np.einsum("ijk,j->ik", split(to, onto, nearest), likely)

    def spends(m):
        return scale * np.interp(m, *rule)
    c = spends(points)
    if assets is None:
        T = (1 - lose) * moves(follows(points - c), points) + lose * moves(follows(np.full((1,), p.a_min)), points)
    else:
        T = moves(follows(assets) - spends(follows(assets)), assets)
    if periods is None:
        share = np.linalg.solve(np.eye(len(T)) - T.T + 1, np.ones(len(T)))
    else:
        share = np.linalg.matrix_power(T, periods)[0]
    share = share if assets is None else share @ moves(follows(assets), points)
    return {"m": points, "c[~]": c, "a": points - c}, np.maximum(share, 0) / np.maximum(share, 0).sum()


def a_population(folder, samples, share, measure=NEUTRAL, name="first"):
    """A run of a simulation from the folder's solution `first`, whose settings hold the shocks' values as the solution's do."""
    return a_simulation(folder, samples, measure, name, share.tolist(), 1)


def failing(answer):
    return [s.get("equation") or s["statement"] for s in (*answer["equations"], *answer["statements"]) if s["holds"] is False]


def off(answer, *lines):
    return [next(s.get("found") for s in answer["statements"] if s["statement"] == line) for line in lines]


def why_not(answer):
    return {s.get("equation") or s["statement"]: s.get("not_asked") or s["not_judged"] for s in (*answer["equations"], *answer["statements"]) if s["holds"] is None}


# Right populations -------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("on_assets", [False, True])
@pytest.mark.parametrize("neutral", [True, False])
@pytest.mark.parametrize("which, other", [("restrained", {}), ("natural", {}), ("restrained", {"a_Art": -0.3})])
def test_a_right_population_holds(tmp_path, which, other, neutral, on_assets):
    """Whichever way it was found: on its points of resources, or on as many of assets, from where its households are put on those once."""
    p, pairs, points = a_problem(which, **other), pairs_of(which), np.linspace(0.5, 2.2, 160) if other else POINTS[which]
    folder, rule = solution(tmp_path, which, **other)
    samples, share = computed(p, rule, pairs, points, neutral, assets=np.linspace(p.a_min, points[-1], len(points)) if on_assets else None)
    answer = trellis_histogram.hold(a_population(folder, samples, share, NEUTRAL if neutral else ORDINARY), 1e-9)
    assert answer["verdict"] == "holds" and trellis_histogram.passes(answer) and failing(answer) == []
    assert tuple(e["equation"] for e in answer["equations"]) == EQUATIONS and max(e["missed_by"] for e in answer["equations"]) < 1e-12
    assert tuple(s["statement"] for s in answer["statements"]) == LINES and max(off(answer, *LINES)) < 1e-10
    assert answer["statements"][1]["held_to"].endswith("as many points of assets" if on_assets else "its own points of resources")
    mean = answer["mean_assets"]
    assert mean["in_the_run"] == pytest.approx(share @ samples["a"], rel=1e-12) and mean["on_its_own_points"] == pytest.approx(mean["in_the_run"], rel=1e-10)
    # What these points cost, what the solution's do, and what it costs that a shock has five values: none is a mistake of the population.
    rule_s, core_s, true = (mean[f"under_the_{of}"] for of in ("stored_rule", "core_s_own", "true_solution"))
    assert 3e-5 < mean["in_the_run"] - rule_s["mean"] < 6e-4 < 0.01 < true["mean"] - core_s["mean"] < 0.03
    assert 5e-5 < abs(rule_s["mean"] - core_s["mean"]) < 5e-3 and max(one["known_to"] for one in (rule_s, core_s)) < 2e-6 and true["known_to"] < 1e-5
    assert [*trellis_experiment.means_in(answer).values()] == [mean["in_the_run"], rule_s["mean"], core_s["mean"], true["mean"]]


@pytest.mark.parametrize("on_assets", [False, True])
def test_a_right_population_that_follows_another_method_s_rule_holds(tmp_path, on_assets):
    """The rule was found at resources of the method's own choosing, and its marginal value is a curve. Where the constraint binds the routine
    left a trillionth of savings, and the households of the run keep it."""
    p, pairs, points = a_problem(), pairs_of("restrained"), POINTS["restrained"]
    folder, rule = solution(tmp_path, functions=at_given_resources(p, pairs, True, left=1e-12), method="!euler_root")
    samples, share = computed(p, rule, pairs, points, assets=np.linspace(p.a_min, points[-1], len(points)) if on_assets else None)
    answer = trellis_histogram.hold(a_population(folder, samples, share), 1e-9)
    assert answer["verdict"] == "holds" and max(e["missed_by"] for e in answer["equations"]) < 1e-11 and max(off(answer, *LINES)) < 1e-10
    mean = answer["mean_assets"]
    assert abs(mean["under_the_stored_rule"]["mean"] - mean["under_the_core_s_own"]["mean"]) < 5e-3


@pytest.mark.parametrize("on_assets", [False, True])
@pytest.mark.parametrize("which", STAGES)
def test_a_right_population_of_a_household_without_a_permanent_shock_holds(tmp_path, which, on_assets):
    """And one that was found with another interest rate is not taken for it."""
    (p, pairs, functions), points = without_a_permanent_shock(tmp_path, which), POINTS[which]
    how = {"neutral": False, "assets": np.linspace(p.a_min, points[-1], len(points)) if on_assets else None}
    answer = trellis_histogram.hold(a_population(tmp_path, *computed(p, functions["c[~]"], pairs, points, **how), ORDINARY), 1e-9)
    assert answer["verdict"] == "holds" and max(off(answer, *LINES)) < 1e-10
    mean = answer["mean_assets"]
    assert mean["in_the_run"] == pytest.approx(mean["under_the_stored_rule"]["mean"], rel=5e-3)
    wrong = trellis_histogram.hold(a_population(tmp_path, *computed(p, functions["c[~]"], pairs, points, R=1.001 * p.R, **how), ORDINARY), 1e-9)
    assert wrong["verdict"] == "not judged" and off(wrong, GIVEN)[0] > 1e-5


# Who solves and who simulates can have placed the values of the shocks differently, and each its points ---------------------

@pytest.mark.parametrize("which", [*STAGES, "without a permanent shock"])
def test_the_households_face_the_values_that_their_own_run_states(tmp_path, which):
    """Here seven of each shock, where the solution was found with five. Without that word nothing says that the population is right; with
    it a wrong one is still not taken for right, and neither is one that faced the five."""
    stage = which if which in STAGES else "restrained"
    if which in STAGES:
        p, (_, rule), others = a_problem(which), solution(tmp_path, which), pairs_of(which, 7)
    else:
        (p, _, functions), (xi, w) = without_a_permanent_shock(tmp_path, stage), bins(INCOMES[stage], 7)
        rule, others = functions["c[~]"], (np.ones(7), xi, w)
    on_five = (np.ones(5), *bins(INCOMES[stage])) if which not in STAGES else pairs_of(stage)
    right, wrong = (computed(p, rule, others, POINTS[stage], neutral=False, R=R) for R in (None, 1.001 * p.R))
    unsaid = computed(p, rule, on_five, POINTS[stage], neutral=False)
    answer = trellis_histogram.hold(stating(a_population(tmp_path, *right, ORDINARY), others), 1e-9)
    assert answer["verdict"] == "holds" and off(answer, GIVEN)[0] < 1e-10 and answer["population"]["pairs_of_shocks"] == len(others[0])
    assert (answer["nodes"]["stated_by"], answer["nodes"]["the_solution_s"]) == ("the simulation", "others")
    assert trellis_histogram.hold(stating(a_population(tmp_path, *unsaid, ORDINARY)), 1e-9)["verdict"] == "holds"
    for population, said in ((right, None), (wrong, others), (unsaid, others)):
        run = stating(a_population(tmp_path, *population, ORDINARY), said)
        found = trellis_histogram.hold(run, 1e-9)
        assert found["verdict"] == "not judged" and off(found, GIVEN)[0] > 1e-5
        assert found["nodes"]["the_solution_s"] == ("the same" if found["nodes"]["stated_by"] == "the solution" else "others")

    # The core's own solution is found on the solution's five values, and followed by households who face the seven. So it stands beside
    # the stored rule for what the solution's points cost. Found on the seven it would be another rule.
    at, due = np.linspace(POINTS[stage][0], POINTS[stage][-1], 1200), {}
    for name, pairs in (("five", on_five), ("seven", others)):
        samples, share = computed(p, egm(p, pairs, 900)["c[~]"], others, at, neutral=False)
        due[name] = share @ samples["a"]
    core_s = answer["mean_assets"]["under_the_core_s_own"]["mean"]
    assert core_s == pytest.approx(due["five"], rel=1e-3) and abs(due["seven"] - due["five"]) > 5 * abs(core_s - due["five"])


def test_where_the_solution_s_values_are_not_known_the_run_s_own_are_enough(tmp_path):
    """But the core's own solution would have to be found on the solution's, and is left out."""
    folder, rule = solution(tmp_path)
    edited(folder / "solutions/first", "problem.json", lambda problem: problem["attached"][0]["settings"].pop("dp"))
    run = a_population(folder, *computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"]))
    answer = trellis_histogram.hold(stating(run, pairs_of("restrained")), 1e-9)
    assert answer["verdict"] == "holds" and answer["nodes"]["the_solution_s"] == "not known" and "under_the_core_s_own" not in answer["mean_assets"]
    assert "those that the solution was found with are not known" in "\n".join(trellis_histogram.table(answer))


def test_values_that_stand_for_another_distribution_show_their_spread(solved):
    """Every line holds on them. So the answer gives their standard deviation beside the distribution's, as that of a solution does."""
    folder, rule = solved["restrained"]
    psi, xi, w = pairs_of("restrained", 7)
    near = (1 + (psi - 1) / 2, 1 + (xi - 1) / 2, w)
    answer = trellis_histogram.hold(stating(a_population(folder, *computed(a_problem(), rule, near, POINTS["restrained"])), near), 1e-9)
    assert answer["verdict"] == "holds"
    for shock in answer["nodes"]["shocks"].values():
        assert 0.45 < shock["on_the_nodes"]["standard_deviation"] / shock["of_the_distribution"]["standard_deviation"] < 0.5


@pytest.mark.parametrize("top, many, name", [(1.5, 301, "n"), (2.5, 60, "N"), (3, 451, "N")])
def test_the_households_stand_on_the_points_of_assets_that_their_run_states(solved, top, many, name):
    """As `min`, `max` and `n`, for so many points evenly spaced; beside those of another quantity, and wherever in the settings they are."""
    folder, rule = solved["restrained"]
    pairs, points = pairs_of("restrained"), POINTS["restrained"]
    run = a_population(folder, *computed(a_problem(), rule, pairs, points, assets=np.linspace(0, top, many)))
    assert trellis_histogram.hold(stating(run, pairs), 1e-9)["verdict"] == "not judged"
    grids = {"m": {"min": 0.85, "max": 2.5, name: 160}, "k": {"min": 0.0, "max": top, name: many}}
    answer = trellis_histogram.hold(stating(run, pairs, of=[{"grids": grids}]), 1e-9)
    assert answer["verdict"] == "holds" and off(answer, GIVEN)[0] < 1e-10
    assert answer["statements"][1]["held_to"].endswith("the points of assets that its settings state")


@pytest.mark.parametrize("grid", [
    {"min": 0.0, "max": 1.5, "n": 300}, {"min": 0.0, "max": 1.6, "n": 301},                                 # another than it stood on
    {"min": 0.0, "max": 1.5, "n": 301, "order": 1}, {"low": 0.0, "max": 1.5, "n": 301}, [0.0, 1.5, 301],     # or stated in another way
    {"min": 0.1, "max": 1.5, "n": 301}, {"min": 1.5, "max": 0.0, "n": 301}, {"min": 0.0, "max": 1.5, "n": 1}, {"min": 0.0, "max": 1.5, "n": 300.5},
    {"min": 0.0, "max": 1.5, "n": True}, {"min": 0.0, "max": "1.5", "n": 301}, {"min": 0.0, "max": 1.5, "n": float("nan")},
    {"min": 0.0, "max": 1.5, "n": float("inf")}, {"min": float("-inf"), "max": 1.5, "n": 301}, {"min": 0.0, "max": float("inf"), "n": 301}])
def test_any_other_statement_of_points_judges_nothing(solved, grid):
    folder, rule = solved["restrained"]
    pairs = pairs_of("restrained")
    run = a_population(folder, *computed(a_problem(), rule, pairs, POINTS["restrained"], assets=np.linspace(0, 1.5, 301)))
    answer = trellis_histogram.hold(stating(run, pairs, grid=grid), 1e-9)
    assert answer["verdict"] == "not judged" and off(answer, GIVEN)[0] > 1e-7


@pytest.mark.parametrize("many, top", [(126, 2.0), (162, 2.0), (37, 2.0), (484, 2.2), (2, 2.5), (5, 2.5), (1600, 30.0)])
def test_a_right_population_holds_on_any_points(solved, many, top):
    """How far one way is from the other changes from one number of points to the next, and says nothing of whether a run went one of them."""
    folder, rule = solved["restrained"]
    points = np.linspace(0.85, top, many)
    for assets in (None, np.linspace(0, top, many)):
        if many < 1000 or assets is None:
            answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(), rule, pairs_of("restrained"), points, assets=assets)), 1e-9)
            assert answer["verdict"] == "holds" and off(answer, GIVEN)[0] < 1e-11


@pytest.mark.parametrize("neutral", [True, False])
@pytest.mark.parametrize("which", STAGES)
def test_the_mean_that_is_found_without_a_run_s_points_is_the_one_that_more_of_them_come_near(solved, which, neutral):
    """The mean by the program of this file is too high by about a fourth as much where another point stands between each two."""
    folder, rule = solved[which]
    p, points, off_by = a_problem(which), POINTS[which], []
    for at in (points, np.sort(np.concatenate([points, (points[1:] + points[:-1]) / 2]))):
        samples, share = computed(p, rule, pairs_of(which), at, neutral)
        answer = trellis_histogram.hold(a_population(folder, samples, share, NEUTRAL if neutral else ORDINARY))
        off_by.append(share @ samples["a"] - answer["mean_assets"]["under_the_stored_rule"]["mean"])
    assert 0 < off_by[1] < off_by[0] / 3.5


@pytest.mark.parametrize("points, mean_off, share_off", [
    (np.linspace(0.85, 2.5, 12), 0.1267, -0.1029), (np.linspace(0.85, 2.5, 25), 0.0297, -0.0558), (np.linspace(0.85, 2.5, 50), 0.00726, -0.0178),
    (np.linspace(0.85, 2.5, 160), 0.00105, 0.00315), (np.linspace(0.85, 1.3, 160), -0.0377, 0.0028), (np.linspace(0.95, 2.5, 160), 0.00051, -0.0064)])
def test_what_a_run_s_points_cost_shows_in_its_numbers_and_in_no_verdict(solved, points, mean_off, share_off):
    """Few points, points that end where some would have more, and points that begin where some have less."""
    folder, rule = solved["restrained"]
    answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(), rule, pairs_of("restrained"), points)))
    mean, least = answer["mean_assets"], answer["share_left_with_the_least"]
    assert answer["verdict"] == "holds" and mean["in_the_run"] / mean["under_the_stored_rule"]["mean"] - 1 == pytest.approx(mean_off, rel=0.01)
    assert least["in_the_run"] - least["under_the_stored_rule"]["mean"] == pytest.approx(share_off, rel=0.02)


# Others ------------------------------------------------------------------------------------------------------------------

def more_often_poor(which):
    """The pairs of shocks, with a probability of the lowest ξ that is too high."""
    psi, xi, w = pairs_of(which)
    w = w * np.where(xi == xi.min(), 1.3, 1)
    return psi, xi, w / w.sum()


@pytest.mark.parametrize("which, how, fails", [
    ("restrained", {"periods": 5}, []), ("natural", {"periods": 20}, []),
    ("restrained", {"lose": 0.02}, []), ("natural", {"lose": 0.02}, []),
    ("restrained", {"R": 1.09}, []), ("natural", {"R": 1.09}, []),
    ("restrained", {"R": 1.09, "points": np.linspace(0.85, 2.5, 12)}, []),    # where the points cost more than the mistake does
    ("restrained", {"R": 1.04 + 1e-5}, []), ("natural", {"R": 1.04 + 1e-6}, []),
    ("restrained", {"scale": 0.99}, [RULE]), ("restrained", {"scale": 1.01}, [RULE, LIMIT]), ("natural", {"scale": 1.01}, [RULE]),
    ("restrained", {"nearest": True}, []), ("natural", {"nearest": True}, []),
    ("restrained", {"neutral": False}, []), ("natural", {"neutral": False}, []),                        # named for the other measure
    ("restrained", {"pairs": pairs_of("restrained", 4)}, []), ("restrained", {"pairs": more_often_poor("restrained")}, []),
    ("restrained", {"assets": np.linspace(0, 2.5, 60)}, []), ("natural", {"assets": np.linspace(0, 6, 300)}, [])])                    # which is no mistake
def test_any_other_population_is_not_judged_and_a_mistake_that_its_points_show_fails(solved, which, how, fails):
    """Beside it stands how far it is from the nearer of the two that the method gives, which this file finds too."""
    folder, rule = solved[which]
    p, how = a_problem(which), {"pairs": pairs_of(which), "points": POINTS[which], **how}
    points = how["points"]
    samples, share = computed(p, rule, how.pop("pairs"), how.pop("points"), **how)
    answer = trellis_histogram.hold(a_population(folder, samples, share))
    right = [computed(p, rule, pairs_of(which), points, assets=assets)[1] for assets in (None, np.linspace(0, points[-1], len(points)))]
    due = min(wasserstein_distance(points, points, share, one) for one in right) / (share @ samples["c[~]"])
    assert answer["verdict"] == ("fails" if fails else "not judged") and failing(answer) == fails and not trellis_histogram.passes(answer)
    assert [*why_not(answer)] == [GIVEN] and "with a mistake, and its numbers do not say which" in why_not(answer)[GIVEN]
    assert off(answer, GIVEN)[0] == pytest.approx(due, rel=1e-6, abs=1e-12) and due > 1e-6


def test_savings_that_are_not_what_is_left_fail(solved):
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])
    answer = trellis_histogram.hold(a_population(folder, {**samples, "a": samples["a"] + 1e-3 * (samples["m"] > 1.2)}, share))
    assert answer["verdict"] == "fails" and failing(answer) == [BUDGET] and answer["equations"][1]["at"]["m"] > 1.2


@pytest.mark.parametrize("times", [0.9, 160, 1 - 2e-6])
def test_shares_that_do_not_sum_to_one_fail(solved, times):
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])
    answer = trellis_histogram.hold(a_population(folder, samples, times * share))
    assert answer["verdict"] == "fails" and failing(answer) == [WHOLE] and off(answer, WHOLE)[0] == pytest.approx(abs(times - 1), rel=1e-6)


def test_a_trace_of_rounding_below_zero_is_no_mistake(solved):
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])
    share[-1] = -1.6e-16
    assert trellis_histogram.hold(a_population(folder, samples, share))["verdict"] == "holds"
    share[-1] = -1e-9
    with pytest.raises(Unread, match="one is below zero"):
        trellis_histogram.hold(a_population(folder, samples, share))


def test_households_can_be_put_on_a_point_where_nothing_can_be_consumed(solved):
    """At the natural limit nobody ever is, but who has less than the second point is put on the first in part."""
    folder, rule = solved["natural"]
    samples, share = computed(a_problem("natural"), rule, pairs_of("natural"), np.linspace(0, 6, 31))
    assert samples["c[~]"][0] == 0 and share[0] > 1e-4
    answer = trellis_histogram.hold(a_population(folder, samples, share))
    assert answer["verdict"] == "holds" and "share_left_with_the_least" not in answer


# What can't be judged ----------------------------------------------------------------------------------------------------

def test_what_the_run_does_not_store_is_not_asked(solved):
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])
    in_all = trellis_histogram.hold(a_population(folder, samples, share))["mean_assets"]
    del samples["a"]
    answer = trellis_histogram.hold(a_population(folder, samples, share, name="no savings"))
    assert answer["verdict"] == "holds" and why_not(answer) == {BUDGET: "the run stores no a"}
    assert answer["mean_assets"].keys() == in_all.keys() and answer["mean_assets"]["in_the_run"] == pytest.approx(in_all["in_the_run"])


def test_without_the_values_of_the_shocks_nothing_says_where_its_households_go(tmp_path):
    folder, rule = solution(tmp_path)
    edited(folder / "solutions/first", "problem.json", lambda problem: problem["attached"][0]["settings"].pop("dp"))
    answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])))
    assert answer["verdict"] == "not judged" and failing(answer) == [] and set(answer["mean_assets"]) == {"in_the_run", "on_its_own_points"}
    assert why_not(answer) == {GIVEN: "neither its settings nor the solution's hold values of the shocks that are recognized"}


@pytest.mark.parametrize("which", STAGES)
def test_households_said_to_face_values_that_the_model_cannot_have_are_not_judged(solved, which):
    """With the reason. The solution's values do not stand in for them."""
    folder, rule = solved[which]
    beyond = every_pair(bins(LOGNORMAL), uncut(INCOMES[which]))
    run = a_population(folder, *computed(a_problem(which), rule, beyond, POINTS[which], neutral=False), ORDINARY, name="beyond")
    answer = trellis_histogram.hold(stating(run, beyond), 1e-9)
    assert answer["verdict"] == "not judged" and answer["nodes"] is None and why_not(answer) == {GIVEN: BEYOND[which]}
    assert BEYOND[which] in "\n".join(trellis_histogram.table(answer))


def test_a_rule_that_says_nothing_of_some_households_judges_no_population(tmp_path):
    folder, rule = solution(tmp_path)

    def cut(at):
        def change(stored):
            held = stored["periods"][0]["stages"]["x"]["functions"]["c[~]"]
            last = int(np.searchsorted(held["x"], at))
            held.update(x=held["x"][:last], y=held["y"][:last], above="undefined")
        edited(folder / "solutions/first", "solution.json", change)
    points = np.linspace(0.85, 3, 160)
    found = [computed(a_problem(), rule, pairs_of("restrained"), points, assets=assets) for assets in (None, np.linspace(0, 3, 160))]
    cut(2.6)                                                                  # which is past everyone, and before the last of the points
    assert [trellis_histogram.hold(a_population(folder, *one))["verdict"] for one in found] == ["holds", "holds"]
    cut(1.3)
    answer = trellis_histogram.hold(a_population(folder, *found[0]))
    why = why_not(answer)
    assert answer["verdict"] == "not judged" and failing(answer) == [] and why[RULE] == "a household's resources are where the rule is not stored"
    assert why[GIVEN].startswith("the stored rule says nothing of the resources that 0.")
    assert "under_the_stored_rule" not in answer["mean_assets"] and "under_the_core_s_own" in answer["mean_assets"]


def test_a_population_that_only_its_last_point_holds_is_not_judged(tmp_path):
    """Its households are growth patient and save without end, so that none stays as it is. On points that end one does."""
    other = {"β": 0.98, "𝒢": 1.0}
    p, (folder, rule) = a_problem(**other), solution(tmp_path, **other)
    answer = trellis_histogram.hold(a_population(folder, *computed(p, rule, pairs_of("restrained"), np.linspace(0.85, 20, 160))))
    assert p.thorn_R < 1 < p.thorn_G_mod and answer["verdict"] == "not judged" and off(answer, GIVEN)[0] < 1e-10
    assert why_not(answer)[GIVEN].startswith("without points no population was found: some households save without end")
    assert set(answer["mean_assets"]) == {"in_the_run", "on_its_own_points"} and "without points" in "\n".join(trellis_histogram.table(answer))


def test_a_population_in_which_some_die_is_not_judged(tmp_path):
    folder, rule = solution(tmp_path, **{"ℒ": 0.99})
    answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(**{"ℒ": 0.99}), rule, pairs_of("restrained"), POINTS["restrained"])))
    assert answer["verdict"] == "not judged" and failing(answer) == [] and why_not(answer) == {GIVEN: "the stage does not say who takes the place of those who die"}


# Which runs are asked these questions --------------------------------------------------------------------------------------

@pytest.mark.parametrize("change", [
    lambda s, w: (s, "equal"), lambda s, w: (s, [1 / len(w)] * len(w)), lambda s, w: ({q: v[::-1] for q, v in s.items()}, w[::-1]),
    lambda s, w: ({q: np.append(v, v[-1]) for q, v in s.items()}, [*w, 0.0]), lambda s, w: ({**s, "k": s["a"]}, w),
    lambda s, w: ({q: v for q, v in s.items() if q != "m"}, w)])
def test_only_points_that_rise_with_a_share_for_each_are_a_population(solved, change):
    """Not households of equal weight, nor in another order, nor two of them alike, nor any whose assets on arrival are stored."""
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])
    run = a_population(folder, samples, share, name="this one")
    assert trellis_histogram.is_one(run) and trellis_theory.asked_of(trellis.SIMULATION, run) is trellis_histogram
    samples, weights = change(samples, share.tolist())
    run = a_simulation(folder, samples, NEUTRAL, "another", weights, 1)
    assert not trellis_histogram.is_one(run) and trellis_theory.asked_of(trellis.SIMULATION, run) is trellis_sample


def test_a_drawn_sample_a_file_that_is_none_and_two_stages_are_no_population(solved, tmp_path):
    folder, rule = solved["natural"]
    drawn = simulated(a_problem("natural"), rule, pairs_of("natural"), agents=200, periods=20)
    for name, samples in (("drawn", drawn), ("no arrival", {q: v for q, v in drawn.items() if q != "k"})):
        assert not trellis_histogram.is_one(a_simulation(folder, samples, name=name, weights=np.linspace(1, 2, 200).tolist()))
    assert not trellis_histogram.is_one(tmp_path)
    run = a_population(folder, *computed(a_problem("natural"), rule, pairs_of("natural"), POINTS["natural"]), name="two stages")
    edited(run, "simulation.json", lambda held: held["periods"].append(held["periods"][0]))
    assert not trellis_histogram.is_one(run)


# The command -------------------------------------------------------------------------------------------------------------

def test_the_command_takes_such_a_population_and_writes_its_answer_beside_the_run(solved, capsys):
    folder, rule = solved["restrained"]
    run, few = (a_population(folder, *computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"], periods=periods), name=name)
                for periods, name in ((None, "asked"), (5, "few periods")))
    assert runner.main(["trellis-theory", str(run)]) == 0
    said = capsys.readouterr().out
    assert said.count("at most 1e-06 asked") == len(EQUATIONS) and "FAILS" not in said and "?" not in said and trellis_histogram.SAYS["holds"] in said
    assert "160 points of resources in period 1, under the permanent-income-neutral measure  [BSM_0000061], each facing 25 pairs of shocks" in said
    assert "The mean of the assets that they keep: 0.06722437 in the run, 0.1% above the 0.06715404; 0.06722437 on its own points" in said
    assert "0.06715404 ± 2e-08 without points, under the stored rule" in said and "The share of them left with the least assets: 0.2365" in said
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["form"] == trellis_histogram.FORM and answer["verdict"] == "holds" and answer["solution"] == "first"
    assert answer["digests"]["simulation.json"] == trellis.sha256_file(run / "simulation.json") and answer["digests"]["the solution's"]
    assert answer["population"] == {"points": 160, "pairs_of_shocks": 25, "period": 1, "measure": NEUTRAL}
    assert runner.main(["trellis-theory", str(run), str(few)]) == 1 and "not judged, since the ways of going about it" in capsys.readouterr().out
    assert runner.main(["trellis-theory", "--equations-within", "0.05", str(few)]) == 0


def test_a_record_s_words_for_such_a_population(solved):
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"], periods=5)
    ask = {"equations_within": 1e-6}
    said = trellis_theory.recorded(a_population(folder, samples, share, name="recorded"), trellis.SIMULATION, ask, folder)
    assert set(said) == {"test", "checked_by", "verdict", "equations", "fails", "not_judged"} and said["test"] == ask
    assert (said["verdict"], said["fails"]) == ("not judged", []) and [line.split(": ")[0] for line in said["not_judged"]] == [GIVEN]
    said = trellis_theory.recorded(a_population(folder, {**samples, "c[~]": 0 * samples["m"]}, share, name="recorded"), trellis.SIMULATION, ask, folder)
    assert said["verdict"] is None and "every household of this model consumes something" in said["refused"]


def test_what_many_runs_have_in_common_is_found_once(solved, monkeypatch):
    folder, rule = solved["restrained"]
    monkeypatch.setattr(trellis_sample, "KEPT", {})
    asked, means_of = [], trellis_sample.means_of

    def once(p, rule, corner, neutral):
        asked.append((p.pairs is None, neutral))
        return means_of(p, rule, corner, neutral)
    monkeypatch.setattr(trellis_sample, "means_of", once)
    for neutral, times in ((True, 5), (True, 5), (False, 10)):                # the rule's; and the core's own twice, on the values and without
        run = a_population(folder, *computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"], neutral), NEUTRAL if neutral else ORDINARY)
        assert trellis_histogram.hold(run)["verdict"] == "holds" and len(asked) == times
    assert math.isfinite(trellis_histogram.hold(run)["mean_assets"]["under_the_true_solution"]["mean"])
