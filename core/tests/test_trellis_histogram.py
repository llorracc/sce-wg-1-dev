"""`wg1core trellis-theory` on a population that a toolkit computed on points of resources (trellis_histogram.py): right populations and wrong
ones, with no container.

The populations held here are found in this file, by `computed`: the households' moves from point to point as one full matrix, and the shares
that it leaves as they are from a system of linear equations. The core goes period by period, so the two have no line in common. Each wrong
population has one mistake, made on purpose, and must fail where that shows and nowhere else."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from scipy.optimize import brentq
from scipy.stats import wasserstein_distance
from test_trellis_sample import NEUTRAL, ORDINARY, a_simulation, simulated
from test_trellis_theory import STAGES, a_problem, a_run, edited, egm, pairs_of

from wg1core import canonical, runner, trellis, trellis_experiment, trellis_histogram, trellis_sample, trellis_theory

POINTS = {"restrained": np.linspace(0.85, 2.5, 160), "natural": np.concatenate([np.geomspace(1e-5, 0.1, 40), np.linspace(0.1, 6, 160)[1:]])}
RULE, BUDGET, LIMIT = EQUATIONS = ("c = the stored rule at m", "a = m − c", "c ≤ m − a_min")
SHOCKS, STILL, REACH, SPREAD, KEEP = LINES = (
    "its shocks have the values that the solution was found with", "what they have on average is what the assets they kept bring, and their income",
    "its points reach as far as its households do", "its households are spread as those that the stored rule leaves as they are, on its own points",
    "they keep as much on average as those do")


def solution(folder, which="restrained", **other):
    """A trellis folder with a solution that households can follow, for the stage's own values or for others, and its consumption rule."""
    functions = egm(a_problem(which, **other), pairs_of(which))

    def change(problem):
        problem["digests"].update(problem_sha256="the problem", settingized_sha256="the solution")
        problem["periods"][0]["stages"]["x"]["parameters"] = {**STAGES[which], **other}
    edited(a_run(folder, which, functions), "problem.json", change)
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
    return {s.get("equation") or s["statement"]: s["not_asked"] for s in (*answer["equations"], *answer["statements"]) if "not_asked" in s}


# Right populations -------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("neutral", [True, False])
@pytest.mark.parametrize("which, other", [("restrained", {}), ("natural", {}), ("restrained", {"a_Art": -0.3})])
def test_a_right_population_holds(tmp_path, which, other, neutral):
    p, pairs, points = a_problem(which, **other), pairs_of(which), np.linspace(0.5, 2.2, 160) if other else POINTS[which]
    folder, rule = solution(tmp_path, which, **other)
    samples, share = computed(p, rule, pairs, points, neutral)
    answer = trellis_histogram.hold(a_population(folder, samples, share, NEUTRAL if neutral else ORDINARY), 1e-9)
    assert answer["verdict"] == "holds" and trellis_histogram.passes(answer) and failing(answer) == []
    assert tuple(e["equation"] for e in answer["equations"]) == EQUATIONS and max(e["missed_by"] for e in answer["equations"]) < 1e-12
    assert tuple(s["statement"] for s in answer["statements"]) == LINES and max(off(answer, *LINES)) < 1e-10
    mean = answer["mean_assets"]
    assert mean["in_the_run"] == pytest.approx(share @ samples["a"], rel=1e-12) and mean["on_its_own_points"] == pytest.approx(mean["in_the_run"], rel=1e-10)
    # What these points cost, what the solution's do, and what it costs that a shock has five values: none is a mistake of the population.
    rule_s, core_s, true = (mean[f"under_the_{of}"] for of in ("stored_rule", "core_s_own", "true_solution"))
    assert 3e-5 < mean["in_the_run"] - rule_s["mean"] < 3e-4 < 0.01 < true["mean"] - core_s["mean"] < 0.03
    assert 5e-5 < abs(rule_s["mean"] - core_s["mean"]) < 5e-3 and max(one["known_to"] for one in (rule_s, core_s, true)) < 2e-6
    assert [*trellis_experiment.means_in(answer).values()] == [mean["in_the_run"], rule_s["mean"], core_s["mean"], true["mean"]]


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


@pytest.mark.parametrize("which", STAGES)
def test_a_population_that_is_found_on_points_of_assets_holds_too(solved, which):
    """Such a program puts households on points twice, and is off by what that costs. It fails once it finds them on far fewer points than it
    stores, since nothing that is stored says so."""
    folder, rule = solved[which]
    for many, fails in ((160, []), (60, [KEEP])):
        assets = np.linspace(0, POINTS[which][-1], many)
        answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(which), rule, pairs_of(which), POINTS[which], assets=assets)))
        assert failing(answer) == fails and off(answer, KEEP)[0] > 1e-5


@pytest.mark.parametrize("many, too_high", [(12, 0.127), (25, 0.0297), (50, 0.0073)])
def test_what_a_run_s_points_cost_shows_in_the_means_and_fails_nothing(solved, many, too_high):
    folder, rule = solved["restrained"]
    answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(), rule, pairs_of("restrained"), np.linspace(0.85, 2.5, many))))
    mean = answer["mean_assets"]
    assert answer["verdict"] == "holds" and mean["in_the_run"] / mean["under_the_stored_rule"]["mean"] - 1 == pytest.approx(too_high, rel=0.01)


# Wrong ones --------------------------------------------------------------------------------------------------------------

def more_often_poor(which):
    """The pairs of shocks, with a probability of the lowest ξ that is too high."""
    psi, xi, w = pairs_of(which)
    w = w * np.where(xi == xi.min(), 1.3, 1)
    return psi, xi, w / w.sum()


@pytest.mark.parametrize("which, how, fails", [
    ("restrained", {"periods": 5}, [STILL, SPREAD, KEEP]),
    ("natural", {"periods": 20}, [STILL, KEEP]),                              # how they are spread is told less closely by these points
    ("restrained", {"lose": 0.02}, [STILL, KEEP]),
    ("natural", {"lose": 0.02}, [STILL, SPREAD, KEEP]),
    ("restrained", {"R": 1.09}, [STILL, SPREAD, KEEP]),
    ("natural", {"R": 1.09}, [STILL, SPREAD, KEEP]),
    ("restrained", {"scale": 0.99}, [RULE, SPREAD, KEEP]),                    # their own rule leaves them as they are
    ("restrained", {"scale": 1.01}, [RULE, LIMIT, STILL, SPREAD, KEEP]),
    ("natural", {"scale": 1.01}, [RULE, SPREAD, KEEP]),
    ("restrained", {"nearest": True}, [STILL]),                               # which keeps no mean, so more come in than were kept
    ("restrained", {"neutral": False}, [STILL, KEEP]),                        # named for the other measure
    ("natural", {"neutral": False}, [STILL, SPREAD, KEEP]),
    ("restrained", {"pairs": pairs_of("restrained", 4)}, [SPREAD, KEEP]),     # others than the settings say; and here than are as likely
    ("restrained", {"pairs": more_often_poor("restrained")}, [STILL, SPREAD, KEEP]),
    ("restrained", {"points": np.linspace(0.85, 1.4, 60)}, [REACH]),
    ("restrained", {"points": np.linspace(0.95, 2.5, 160)}, [REACH]),         # who has less than the first point is given more, and keeps nothing
    ("natural", {"points": np.linspace(0.2, 6, 160)}, [REACH])])
def test_a_mistake_fails_where_it_shows(solved, which, how, fails):
    folder, rule = solved[which]
    how = {"pairs": pairs_of(which), "points": POINTS[which], **how}
    answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(which), rule, how.pop("pairs"), how.pop("points"), **how)))
    assert answer["verdict"] == "fails" and failing(answer) == fails and not trellis_histogram.passes(answer)


def test_points_that_end_too_soon_on_both_sides_fail_even_where_the_mean_is_right(solved):
    """What some lose past the last point is here what others are given before the first, so the mean of what they have is right."""
    (folder, rule), p, pairs = solved["restrained"], a_problem(), pairs_of("restrained")

    def on(points):
        samples, share = computed(p, rule, pairs, points)
        return samples, share, share @ points

    def longer(points):
        return np.concatenate([np.linspace(0.85, points[0], 60)[:-1], points, np.linspace(points[-1], 2.2, 180)[1:]])

    def too_much(low):
        points = np.linspace(low, 1.3, 80)
        return on(points)[2] - on(longer(points))[2]
    points = np.linspace(brentq(too_much, 0.88, 0.94), 1.3, 80)
    (samples, share, has), (_, true, right) = on(points), on(longer(points))
    answer = trellis_histogram.hold(a_population(folder, samples, share), 1e-3)
    spent = share @ samples["c[~]"]
    assert failing(answer) == [REACH] and abs(has - right) < 1e-9
    assert off(answer, REACH)[0] == pytest.approx(wasserstein_distance(points, longer(points), share, true) / spent, rel=1e-3) and off(answer, REACH)[0] > 5e-3


def test_savings_that_are_not_what_is_left_fail(solved):
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])
    answer = trellis_histogram.hold(a_population(folder, {**samples, "a": samples["a"] + 1e-3 * (samples["m"] > 1.2)}, share))
    assert answer["verdict"] == "fails" and failing(answer) == [BUDGET] and answer["equations"][1]["at"]["m"] > 1.2


def test_the_shocks_in_the_settings_are_seen_beside_the_solution_s(solved):
    """Whatever their order. The run's numbers are right, and only the line on its settings says otherwise."""
    folder, rule = solved["restrained"]
    of_the_run = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])

    def with_shocks(change):
        def settings(problem):
            held = problem["attached"][0]["settings"]["dp"]
            held["nodes"], held["weights"] = (part.tolist() for part in change(np.array(held["nodes"]), np.array(held["weights"])))
        run = a_population(folder, *of_the_run, name="shocks")
        edited(run, "problem.json", settings)
        return trellis_histogram.hold(run)
    psi, xi, w = pairs_of("restrained", 4)
    for change, by in ((lambda at, w: (at[::-1], w[::-1]), None), (lambda at, w: (at + 1e-6, w), 1e-6), (lambda *_: (np.stack([psi, xi], axis=1), w), 9),
                       (lambda at, w: (at, w + 1e-6 * np.where(np.arange(25) % 2, 1, -1) * (np.arange(25) < 24)), 1e-6)):
        answer = with_shocks(change)
        assert failing(answer) == ([SHOCKS] if by else []) and off(answer, SHOCKS)[0] == pytest.approx(by or 0, rel=1e-6)


# What can't be judged ----------------------------------------------------------------------------------------------------

def test_what_the_run_does_not_say_is_not_judged(solved):
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])
    run = a_population(folder, samples, share, name="no shocks")
    edited(run, "problem.json", lambda problem: problem["attached"][0]["settings"].pop("dp"))
    answer = trellis_histogram.hold(run)
    assert answer["verdict"] == "holds" and why_not(answer) == {SHOCKS: "the settings of the simulation hold no values that are recognized"}
    in_all = answer["mean_assets"]["in_the_run"]
    del samples["a"]
    answer = trellis_histogram.hold(a_population(folder, samples, share, name="no savings"))
    assert answer["verdict"] == "not judged" and not trellis_histogram.passes(answer) and failing(answer) == []
    assert why_not(answer) == {BUDGET: "the run stores no a"} and answer["mean_assets"]["in_the_run"] == pytest.approx(in_all, rel=1e-12)


def test_without_the_values_of_the_shocks_nothing_says_where_its_households_go(tmp_path):
    folder, rule = solution(tmp_path)
    edited(folder / "solutions/first", "problem.json", lambda problem: problem["attached"][0]["settings"].pop("dp"))
    answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"])))
    assert answer["verdict"] == "not judged" and failing(answer) == [] and set(answer["mean_assets"]) == {"in_the_run", "on_its_own_points"}
    assert [*why_not(answer).values()] == ["the settings of the solution hold no values that are recognized",
                                           "the settings of the solution hold no values of the shocks that are recognized"]


def test_a_rule_that_says_nothing_of_some_households_judges_no_population(tmp_path):
    folder, rule = solution(tmp_path)

    def cut(at):
        def change(stored):
            held = stored["periods"][0]["stages"]["x"]["functions"]["c[~]"]
            last = int(np.searchsorted(held["x"], at))
            held.update(x=held["x"][:last], y=held["y"][:last], above="undefined")
        edited(folder / "solutions/first", "solution.json", change)
    of_the_run = computed(a_problem(), rule, pairs_of("restrained"), np.linspace(0.85, 3, 160))
    cut(2.6)                                                                  # which is past everyone, and before the last of the points
    assert trellis_histogram.hold(a_population(folder, *of_the_run))["verdict"] == "holds"
    cut(1.3)
    answer = trellis_histogram.hold(a_population(folder, *of_the_run))
    why = why_not(answer)
    assert answer["verdict"] == "not judged" and failing(answer) == [] and why[RULE] == "a household's resources are where the rule is not stored"
    assert why[STILL] == why[REACH] == why[SPREAD] == why[KEEP] and why[KEEP].startswith("the stored rule says nothing of the resources that 0.")
    assert "under_the_stored_rule" not in answer["mean_assets"] and "under_the_core_s_own" in answer["mean_assets"]


def test_how_far_households_go_who_save_without_end_is_not_judged(tmp_path):
    """They are growth patient, and no population of theirs comes to rest. On points that end it does, at the last."""
    other = {"β": 0.98, "𝒢": 1.0}
    p, (folder, rule) = a_problem(**other), solution(tmp_path, **other)
    answer = trellis_histogram.hold(a_population(folder, *computed(p, rule, pairs_of("restrained"), np.linspace(0.85, 20, 160))))
    assert p.thorn_R < 1 < p.thorn_G_mod and answer["verdict"] == "not judged" and [*why_not(answer)] == [REACH]
    assert "save without end" in why_not(answer)[REACH] and set(answer["mean_assets"]) == {"in_the_run", "on_its_own_points"}


def test_a_population_in_which_some_die_is_not_judged(tmp_path):
    folder, rule = solution(tmp_path, **{"ℒ": 0.99})
    answer = trellis_histogram.hold(a_population(folder, *computed(a_problem(**{"ℒ": 0.99}), rule, pairs_of("restrained"), POINTS["restrained"])))
    assert answer["verdict"] == "not judged" and failing(answer) == [] and [s["holds"] for s in answer["statements"]] == [True, None]
    assert [*why_not(answer).values()] == ["the stage does not say who takes the place of those who die"]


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
    assert "The mean of the assets that they keep: 0.06722437 in the run; 0.06722437 on its own points" in said
    assert "0.067154 ± 2e-08 under the stored rule, without its points" in said.replace("0.06715404", "0.067154")
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["form"] == trellis_histogram.FORM and answer["verdict"] == "holds" and answer["solution"] == "first"
    assert answer["digests"]["simulation.json"] == trellis.sha256_file(run / "simulation.json") and answer["digests"]["the solution's"]
    assert answer["population"] == {"points": 160, "pairs_of_shocks": 25, "period": 1, "measure": NEUTRAL}
    assert runner.main(["trellis-theory", str(run), str(few)]) == 1 and "FAILS  they keep as much on average" in capsys.readouterr().out
    assert runner.main(["trellis-theory", "--equations-within", "0.05", str(few)]) == 0


def test_a_record_s_words_for_such_a_population(solved):
    folder, rule = solved["restrained"]
    samples, share = computed(a_problem(), rule, pairs_of("restrained"), POINTS["restrained"], periods=5)
    ask = {"equations_within": 1e-6}
    said = trellis_theory.recorded(a_population(folder, samples, share, name="recorded"), trellis.SIMULATION, ask, folder)
    assert set(said) == {"test", "checked_by", "verdict", "equations", "fails", "not_judged"} and said["test"] == ask
    assert (said["verdict"], said["fails"], said["not_judged"]) == ("fails", [STILL, SPREAD, KEEP], [])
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
