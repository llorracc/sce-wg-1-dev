"""Euler-equation errors at common points (accuracy.py), and stored solutions side by side by them (trellis_accuracy.py):
a trial.

The measure is tried where the answer has a closed form, and on solutions that an endogenous grid method makes here, right ones
and wrong ones, whose distance from the true one is known."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from scipy.stats import norm

from test_trellis_theory import STAGES, a_problem, a_run, egm, pairs_of
from wg1core import runner, trellis_accuracy
from wg1core.accuracy import common_points, euler_errors, measures
from wg1core.trellis_accuracy import Asked
from wg1core.trellis_theory import Stored

R, BETA, RHO = 1.04, 0.96, 2.0
THORN_R = (BETA * R) ** (1 / RHO) / R                             # the return patience factor
KAPPA = 1 - THORN_R                                               # what a household without risk spends of all it has


def without_risk(rule, states, follows, most=lambda m, *_: np.full(len(m), np.inf)):
    """The errors of a rule for a household whose next period is certain: `follows` gives its states there."""
    def after(*now):
        return tuple(np.asarray(s)[:, None] for s in follows(*now)), np.array([BETA * R])
    return euler_errors(rule, states, after, lambda c: c ** -RHO, lambda v: v ** (-1 / RHO), most)


def test_the_points_are_equal_shares_of_a_lognormal_cut_off_at_the_top():
    x = common_points(0.1, 0.3, 1.5, 400)
    share = norm.cdf((np.log(x) - 0.1) / 0.3) / norm.cdf((math.log(1.5) - 0.1) / 0.3)
    assert share == pytest.approx((np.arange(400) + 0.5) / 400) and x[-1] < 1.5
    assert np.array_equal(x, common_points(0.1, 0.3, 1.5, 400))
    for wrong in ((0.1, 0.0, 1.5), (0.1, 0.3, 0.0), (math.nan, 0.3, 1.5), (0.1, 0.3, 1.5, 0)):
        with pytest.raises(ValueError, match="no lognormal"):
            common_points(*wrong)


def test_an_error_can_be_far_less_than_the_distance_from_the_true_rule():
    """A household without income that always spends one percent too much has an error of a twenty-fifth of that: it does the
    same in the next period, so next period's marginal utility is wrong too, and nearly agrees."""
    m = np.geomspace(0.1, 100, 250)
    for off in (0.0, 0.01, -0.02):
        e = without_risk(lambda m: (1 + off) * KAPPA * m, (m,), lambda m, c: (R * (m - c),))
        assert e == pytest.approx(-off * KAPPA / THORN_R, abs=1e-14)


def test_a_rule_of_two_states_is_asked_at_both():
    """Income that alternates between two levels, foreseen: the true rule is what the household spends of its resources and the
    present value of what is to come."""
    y = np.array([0.4, 1.6])
    ahead = np.linalg.solve(np.eye(2) - np.array([[0, 1], [1, 0]]) / R, y[::-1] / R)          # from each level on
    m, i = np.tile(np.linspace(0.5, 8, 90), 2), np.repeat([0, 1], 90)

    def right(m, i):
        return KAPPA * (m + ahead[i])
    states = m, i
    assert without_risk(right, states, lambda m, i, c: (R * (m - c) + y[1 - i], 1 - i)) == pytest.approx(0, abs=1e-13)
    confused = without_risk(lambda m, i: right(m, 1 - i), states, lambda m, i, c: (R * (m - c) + y[1 - i], 1 - i))
    assert np.abs(confused).min() > 1e-3


def test_where_the_most_is_spent_there_is_no_error_and_more_than_that_is_one():
    m, most = np.array([0.5, 1.0]), lambda m: m
    all_of_it = without_risk(lambda m: np.where(m < 2, m, 2.0), (m,), lambda m, c: (R * (m - c) + 5,), most)
    assert np.array_equal(all_of_it, [0, 0])
    assert without_risk(lambda m: np.where(m < 2, 1.1 * m, 2.0), (m,), lambda m, c: (0 * m + 5,), most) == pytest.approx(1 / 1.1 - 1)


def test_the_measures_of_some_errors():
    e = np.array([1e-4, -1e-2, 0.0, 1e-3])
    said = measures(e)
    assert said["largest"] == {"share": 1e-2, "log10": -2, "point": 1}
    assert said["mean"]["share"] == pytest.approx(0.0111 / 4) and said["mean"]["log10"] == pytest.approx(math.log10(0.0111 / 4))
    assert measures(e, np.array([1, 0, 0, 1]))["mean"]["share"] == pytest.approx(5.5e-4)
    assert measures(np.zeros(3))["largest"]["log10"] is None
    assert measures(np.append(e, math.nan)) == {"largest": None, "mean": None, "unread": 1}


# Solutions whose distance from the true one is known -------------------------------------------------------------------

@pytest.fixture(scope="module")
def asked():
    return {which: Asked(a_problem(which), 200, None) for which in STAGES}


def said_of(asked, which, functions, nodes=None):
    held = {name: Stored(name, {"form": "linear-interpolation", "x": x, "y": y, "below": "extend", "above": "extend"})
            for name, (x, y) in functions.items()}
    said = trellis_accuracy.held(asked[which], held, nodes and dict(zip(("psi", "xi", "weights"), nodes)))
    return {k: v["largest"]["share"] for k, v in said.items() if isinstance(v, dict)} | {"nodes": said["expectation_known_to"]}


@pytest.mark.parametrize("which", STAGES)
def test_the_true_rule_has_no_more_error_than_its_bound(asked, which):
    a = asked[which]
    assert a.within <= 1e-6
    assert np.abs(a.errors(a.problem, a.rule, a.rule.corner, a.points, 48)).max() <= a.within


@pytest.mark.parametrize("which", STAGES)
def test_a_finer_grid_lowers_the_errors_on_the_run_s_own_nodes_and_more_nodes_lower_the_others(asked, which):
    """On a finite number of nodes the rule has a corner wherever one of next period's resources passes the constraint's. There a
    straight line between points misses by the distance between them, and by its square elsewhere."""
    grids = [said_of(asked, which, egm(a_problem(which), pairs_of(which), count), pairs_of(which)) for count in (25, 100, 400)]
    own, all_shocks = ([g[k] for g in grids] for k in ("on_its_own_nodes", "under_the_distributions"))
    assert own[1] < own[0] / 4 and own[2] < own[1] / 4                                        # four times the points
    assert all_shocks[2] > 0.8 * all_shocks[1] > 10 * own[2]                                  # the nodes' cost, which stays
    more = said_of(asked, which, egm(a_problem(which), pairs_of(which, 15), 200), pairs_of(which, 15))
    assert more["under_the_distributions"] < all_shocks[2] / 4
    for g in [*grids, more]:
        assert g["nodes"] < 0.05 * g["under_the_distributions"]


@pytest.mark.parametrize("which", STAGES)
def test_a_mistake_shows(asked, which):
    pairs = pairs_of(which, 9)
    right = said_of(asked, which, egm(a_problem(which), pairs, 200), pairs)
    impatient = said_of(asked, which, egm(a_problem(which, β=0.95), pairs, 200), pairs)
    ungrown = said_of(asked, which, egm(a_problem(which), pairs, 200, growth=False), pairs)
    for wrong in (impatient, ungrown):
        assert wrong["on_its_own_nodes"] > 10 * right["on_its_own_nodes"]
        assert wrong["from_the_true_solution"] > wrong["on_its_own_nodes"]
    psi, xi, w = pairs
    spread = 1 + 1.5 * (psi - 1), xi, w                                                       # half as much again as the stage says
    apart = said_of(asked, which, egm(a_problem(which), spread, 200), spread)
    assert apart["on_its_own_nodes"] < 3 * right["on_its_own_nodes"]                          # its own nodes agree with it,
    assert apart["under_the_distributions"] > 10 * right["under_the_distributions"]           # and the stage's shocks do not


def test_the_numbers_the_points_are_made_of_are_the_population_s(asked):
    """Beside a sample of households that follow the true rule."""
    a, p, rng = asked["restrained"], a_problem(), np.random.default_rng(12)
    (psi, u), (xi, v) = p.psi.nodes(9), p.xi.nodes(9)
    m = np.ones(60000)
    for _ in range(150):
        m = (p.R / p.G) * (m - a.rule(m)) / rng.choice(psi, len(m), p=u / u.sum()) + rng.choice(xi, len(m), p=v / v.sum())
    mean, deviation, top = a.lognormal
    assert (np.log(m).mean(), np.log(m).std()) == pytest.approx((mean, deviation), abs=2e-3)
    assert np.mean(m > top) < 5e-4 and m.max() > 0.95 * top


# The command -------------------------------------------------------------------------------------------------------------

def said_by_the_command(capsys, *args):
    assert runner.main(["trellis-accuracy", *map(str, args)]) == 0
    return capsys.readouterr().out


def test_the_command_asks_every_run_of_a_model_at_the_same_points(tmp_path, capsys):
    p = a_problem()
    runs = [a_run(tmp_path, functions=egm(p, pairs_of("restrained"), count), name=name, nodes=nodes)
            for name, count, nodes in (("coarse", 20, True), ("fine", 200, True), ("unknown", 200, False))]
    before = {f: f.read_bytes() for f in tmp_path.rglob("*") if f.is_file()}
    answer = json.loads(said_by_the_command(capsys, *runs, "--json", "--points", 150))
    (model,) = answer["models"]
    assert model["points"]["count"] == 150 and model["points"]["from"] == "the model's own population" and list(model["runs"]) == ["coarse", "fine", "unknown"]
    coarse, fine, unknown = model["runs"].values()
    assert coarse["on_its_own_nodes"]["mean"]["share"] > 20 * fine["on_its_own_nodes"]["mean"]["share"]
    assert unknown["on_its_own_nodes"] is None and unknown["under_the_distributions"] == fine["under_the_distributions"]
    text = said_by_the_command(capsys, *runs, "--points", 150)
    assert "nodes unknown" in text and f"cut off at {model['points']['below']:g}" in text and text.count("coarse") == 1
    points = [model["points"][k] for k in ("mean_of_log", "deviation_of_log", "below")]
    stated = json.loads(said_by_the_command(capsys, *runs, "--json", "--points", 150, "--lognormal", *points))["models"][0]
    assert stated["runs"] == model["runs"] and stated["points"]["from"] == "the asker"
    assert {f: f.read_bytes() for f in tmp_path.rglob("*") if f.is_file()} == before          # nothing is written


def test_a_rule_that_cannot_be_read_everywhere_has_no_measure(tmp_path, capsys):
    run = a_run(tmp_path, functions=egm(a_problem(), pairs_of("restrained"), top=0.3))
    held = json.loads((run / "solution.json").read_text(encoding="utf-8"))
    held["periods"][0]["stages"]["x"]["functions"]["c[~]"]["above"] = "none"
    (run / "solution.json").write_text(json.dumps(held), encoding="utf-8")
    said = json.loads(said_by_the_command(capsys, run, "--json"))["models"][0]["runs"]["first"]["under_the_distributions"]
    assert said["largest"] is None and 0 < said["unread"] < 1000 and "unread at" in said_by_the_command(capsys, run)


def test_what_the_command_cannot_ask_is_refused(tmp_path):
    run = a_run(tmp_path)
    for args, says in (([run.parent / "none"], "no run of a solution"), ([run, "--lognormal", 0, 0, 1], "no lognormal")):
        with pytest.raises(SystemExit, match=says):
            runner.main(["trellis-accuracy", *map(str, args)])
