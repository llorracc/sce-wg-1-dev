"""`wg1core trellis-theory` on a run of `trellis-simulate`: right cross-sections and wrong ones, with no container.

The simulation held here is a few lines of numpy in the test, `simulated`: agents who follow the rule of a stored solution,
which the endogenous grid method of test_trellis_theory.py gives, and draw their shocks on its nodes. It writes the files a
run would hold. Each wrong cross-section has one mistake made on purpose; several are those of the check's two independent
readers."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from scipy.optimize import linprog
from scipy.stats import binom, norm
from test_trellis_theory import (BEYOND, INCOMES, LOGNORMAL, STAGES, a_problem, a_run, bins, edited, egm, every_pair, lists_of, pairs_of, uncut,
                                 unlike, without_a_permanent_shock)

from wg1core import buffer_stock, canonical, runner, trellis, trellis_experiment, trellis_sample, trellis_theory
from wg1core.buffer_stock import Distribution, Problem, Unread, stationary

NEUTRAL, ORDINARY = "permanent-income-neutral", "probability"
PAIRS, PSI = (f"{one} {trellis_sample.MEASURES[NEUTRAL][0]} {other}" for one, other in
              (("each pair of nodes, and each of ψ, is drawn as often as", "says"), ("the ψ drawn are on average what", "makes them")))
XI, STILL = "each node of ξ is drawn as often as it should be", "assets do not change on average over the period"
LEAN = "the shocks drawn are correlated neither with k nor with each other"
RULE, BUDGET, LIMIT, TRANSITION = EQUATIONS = ("c = the stored rule at m", "a = m − c", "c ≤ m − a_min",
                                               "m = R k/(𝒢ψ) + ξ at a pair of the run's nodes")


@pytest.fixture(scope="module")
def solved(tmp_path_factory):
    """A trellis folder for each case, with the solution its agents follow, and nobody changes it."""
    out = {}
    for which in STAGES:
        folder, functions = tmp_path_factory.mktemp(which), egm(a_problem(which), pairs_of(which))
        run = a_run(folder, which, functions)
        edited(run, "problem.json", lambda p: p["digests"].update(problem_sha256="the problem", settingized_sha256="the solution"))
        out[which] = folder, functions
    return out


def simulated(p, rule, pairs, neutral=True, agents=20000, periods=120, seed=1, growth=1.0, chance=None, scale=1.0, start=None, draw=None):
    """What agents have in the last period, all of whom start from nothing where `start` says no other. The rest puts a
    mistake in: `growth` into the transition, `scale` into the rule, `chance` other probabilities in the place of the nodes'
    own, and `draw` pairs of nodes drawn in another way, by agents who enter with given assets."""
    psi, xi, w = pairs
    rng, likely = np.random.default_rng(seed), (w if chance is None else chance) * (psi if neutral else 1.0)
    x, y = rule
    a = np.full(agents, p.a_min) if start is None else start(rng, agents)
    for _ in range(periods):
        i = rng.choice(len(w), agents, p=likely / likely.sum()) if draw is None else draw(rng, a)
        k, m = a, growth * p.R / p.G * a / psi[i] + xi[i]
        c = scale * np.interp(m, x, y)
        a = m - c
    return {"k": k, "m": m, "c[~]": c, "a": a}


def a_simulation(folder, samples, measure=NEUTRAL, name="first", weights="equal", time=120):
    """A run of a simulation from the folder's solution `first`, in the forms the package and an executor write."""
    problem = json.loads((folder / "solutions/first/problem.json").read_text(encoding="utf-8"))
    problem["solution"] = {"name": "first", "settingized_sha256": "the solution"}
    run = folder / "simulations" / name
    run.mkdir(parents=True, exist_ok=True)
    (run / "problem.json").write_text(json.dumps(problem, ensure_ascii=False), encoding="utf-8")
    held = {q: {"time": time, "measure": measure, "values": v.tolist(), "weights": weights} for q, v in samples.items()}
    (run / "simulation.json").write_text(json.dumps({"form": trellis_sample.SAMPLE_FORM, "solution": "first",
                                                     "periods": [{"stages": {"x": {"samples": held}}}]}), encoding="utf-8")
    return run


def stating(run, pairs=None, **settings):
    """The same run of a simulation, whose settings are these, with the pairs of nodes that its households face where there are any."""
    drawn = {} if pairs is None else {"draws": {"nodes": np.stack(pairs[:2], axis=1).tolist(), "weights": pairs[2].tolist()}}
    edited(run, "problem.json", lambda problem: problem.update(attached=[{"handler": "a.simulator", "settings": {**settings, **drawn}}]))
    return run


def asked(p, points, pairs, of, measure=NEUTRAL):
    """The lines on a sample with no run beside it: its equations, and its statements."""
    x, y = points
    rule = trellis_theory.Stored("c[~]", {"form": "linear-interpolation", "x": x, "y": y, "below": "extend", "above": "extend"})
    nodes, count = dict(zip(("psi", "xi", "weights"), pairs)), len(of["m"])
    sample = trellis_sample.Sample(of, np.full(count, 1 / count), True, measure, 60)
    lines, drew = trellis_sample.equations(p, rule, nodes, sample, 1e-6)
    return lines, trellis_sample.chances(p, rule, nodes, sample, drew)[0]


def failing(answer):
    """The lines that fail: the equations and the statements."""
    return [s.get("equation") or s["statement"] for s in (*answer["equations"], *answer["statements"]) if s["holds"] is False]


def missed(answer, *but):
    """By how much each equation is missed, but for those named."""
    assert tuple(e["equation"] for e in answer["equations"]) == EQUATIONS
    return [e["missed_by"] for e in answer["equations"] if e["equation"] not in but]


def unasked(answer):
    return [e["equation"] for e in answer["equations"] if e["missed_by"] is None]


def spread(answer):
    return next(s for s in answer["statements"] if s["statement"].startswith("the assets a are spread"))


# Right samples -----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("measure", [NEUTRAL, ORDINARY])
@pytest.mark.parametrize("which", STAGES)
def test_a_right_cross_section_holds(solved, which, measure):
    folder, functions = solved[which]
    p, pairs = a_problem(which), pairs_of(which)
    sample = simulated(p, functions["c[~]"], pairs, neutral=measure == NEUTRAL)
    answer = trellis_sample.hold(a_simulation(folder, sample, measure, name=measure))
    assert answer["verdict"] == "holds" and trellis_sample.passes(answer) and max(missed(answer)) < 1e-12
    assert all(line["holds"] for line in (*answer["equations"], *answer["statements"]))
    assert len(answer["statements"]) == (10 if which == "restrained" else 9)         # the natural limit never binds
    for name, held in answer["means"].items():
        assert held["sample"] == pytest.approx(held["stored_rule"], rel=0.05), name
        assert held["true_rule"] == pytest.approx(held["stored_rule"], rel=0.25)
        assert held["core_s_own_rule"] == pytest.approx(held["stored_rule"], rel=0.01), name                          # both on the nodes
        assert max(held["known_to"], held["core_s_own_known_to"], held["true_known_to"]) < 5e-3 * held["true_rule"], name
    of_a = answer["means"]["a"]
    assert [*trellis_experiment.means_in(answer).values()] == [of_a[of] for of in ("sample", "stored_rule", "core_s_own_rule", "true_rule")]
    said = "\n".join(trellis_sample.table(answer))
    assert "; in that of the core's own solution on the solution's nodes; and in that of the true rule, under the shocks' own distributions" in said


@pytest.mark.parametrize("which", STAGES)
def test_a_right_cross_section_of_a_household_without_a_permanent_shock_holds(tmp_path, which):
    """Every line is judged but the one on the ψ drawn on average, which has one value. And a mistake in the transition is seen."""
    p, pairs, functions = without_a_permanent_shock(tmp_path, which)
    sample = simulated(p, functions["c[~]"], pairs, neutral=False)
    answer = trellis_sample.hold(a_simulation(tmp_path, sample, ORDINARY))
    assert answer["verdict"] == "holds" and max(missed(answer)) < 1e-12
    (left,) = [s for s in answer["statements"] if s["holds"] is None]
    assert (left["not_asked"], left["applies"]) == ("ψ has one node", False)
    wrong = simulated(p, functions["c[~]"], pairs, neutral=False, growth=1.001)
    assert failing(trellis_sample.hold(a_simulation(tmp_path, wrong, ORDINARY)))[0] == TRANSITION


@pytest.mark.parametrize("which", STAGES)
def test_agents_face_the_nodes_that_their_own_run_states(solved, which):
    """Here seven of each shock, where the solution was found with five. By the solution's alone a right sample is on none of the pairs."""
    folder, functions = solved[which]
    p, others = a_problem(which), pairs_of(which, 7)
    run = a_simulation(folder, simulated(p, functions["c[~]"], others), name="others")
    assert failing(trellis_sample.hold(stating(run)))[0] == TRANSITION                                # its settings say nothing of them
    answer = trellis_sample.hold(stating(run, others))
    assert answer["verdict"] == "holds" and max(missed(answer)) < 1e-12 and all(s["holds"] for s in answer["statements"])
    assert {k: v for k, v in answer["nodes"].items() if k != "shocks"} == {
        "stated_by": "the simulation", "setting": "a.simulator: draws", "pairs": len(others[0]), "the_solution_s": "others"}
    assert f"{len(others[0])} pairs of values of the shocks, as the simulation states them in the setting a.simulator: draws; the solution was found " \
           "with others" in "\n".join(trellis_sample.table(answer))
    for held in answer["means"].values():
        assert held["core_s_own_rule"] == pytest.approx(held["stored_rule"], rel=0.01)                # both for households on the seven
    wrong = a_simulation(folder, simulated(p, functions["c[~]"], others, growth=1.001), name="wrong")
    unsaid = a_simulation(folder, simulated(p, functions["c[~]"], pairs_of(which)), name="unsaid")      # they faced the solution's five
    assert trellis_sample.hold(stating(unsaid))["verdict"] == "holds"
    for run in (wrong, unsaid):
        assert failing(trellis_sample.hold(stating(run, others)))[0] == TRANSITION


@pytest.mark.parametrize("which", STAGES)
def test_agents_said_to_face_values_that_the_model_cannot_have_are_not_judged(solved, tmp_path, which):
    """By a rule for a shock without bounds, where the model has some. They drew none of the solution's values, so these say nothing of them,
    and by these a right sample would fail. What is asked without them is asked as before."""
    folder, functions = solved[which]
    p, beyond = a_problem(which), every_pair(bins(LOGNORMAL), uncut(INCOMES[which]))
    run = a_simulation(folder, simulated(p, functions["c[~]"], beyond), name="beyond")
    assert failing(trellis_sample.hold(stating(run)))[0] == TRANSITION                                # its settings say nothing of them
    answer = trellis_sample.hold(stating(run, beyond))
    assert answer["verdict"] == "not judged" and failing(answer) == [] and answer["nodes"] is None and unasked(answer) == [TRANSITION]
    assert answer["equations"][-1]["not_asked"] == BEYOND[which] and max(missed(answer, TRANSITION)) < 1e-12
    assert any("not judged, since the nodes the agents are said to have drawn from cannot be the model's" in line for line in trellis_sample.table(answer))
    wrong = a_simulation(folder, simulated(p, functions["c[~]"], beyond, scale=1.001), name="wrong beyond")
    assert failing(trellis_sample.hold(stating(wrong, beyond)))[0] == RULE

    functions = egm(p, beyond)                                          # the solution's are such, and the simulation states none
    edited(a_run(tmp_path, which, functions, pairs=beyond), "problem.json",
           lambda q: q["digests"].update(problem_sha256="the problem", settingized_sha256="the solution"))
    run = a_simulation(tmp_path, simulated(p, functions["c[~]"], beyond))
    answer = trellis_sample.hold(stating(run))
    assert (answer["verdict"], answer["equations"][-1]["not_asked"]) == ("not judged", BEYOND[which].replace("the run's", "the solution's"))
    others = a_simulation(tmp_path, simulated(p, functions["c[~]"], pairs_of(which)), name="others")
    assert trellis_sample.hold(stating(others, pairs_of(which)))["verdict"] == "holds"                # its own are the model's: they are enough


@pytest.mark.parametrize("which, neutral, agents", [("restrained", True, 200), ("natural", False, 2000)])
def test_a_right_sample_is_as_far_off_at_most_as_often_as_a_line_says(solved, monkeypatch, which, neutral, agents):
    """Over many right samples a line's bound is below one half in at most half of them, and below 0.1 in at most a tenth, as
    far as so many can tell. The stationary distribution is the same for each sample. It is computed once, and on fewer
    points than the command takes. No bound rests on the means of the core's own solution, which are left out."""
    p, pairs, points = a_problem(which), pairs_of(which), solved[which][1]["c[~]"]
    own, kept, found = trellis_sample.computed, [], {}

    def once(*given):
        kept.extend([] if kept else [own(*given)])
        return kept[0]
    monkeypatch.setattr(trellis_sample, "stationary", lambda *given, points, **how: stationary(*given, points=points // 5, **how))
    monkeypatch.setattr(trellis_sample, "computed", once)
    monkeypatch.setattr(trellis_sample, "of_the_core_s_own", lambda *_: None)
    for seed in range(300):
        of = simulated(p, points, pairs, neutral, agents=agents, periods=60, seed=seed)
        for s in asked(p, points, pairs, of, NEUTRAL if neutral else ORDINARY)[1]:
            found.setdefault(s["statement"], []).append(s["chance_at_most"])
    assert len(found) == (10 if which == "restrained" else 9)
    for statement, bounds in found.items():
        for level in (0.5, 0.1, 0.01):
            assert binom.sf((np.array(bounds) <= level).sum() - 1, 300, level) > 1e-3, statement


def test_a_small_right_sample_holds(solved):
    """Every line is judged whatever the number of agents. That nobody is left with the least assets says nothing among ten."""
    folder, functions = solved["restrained"]
    p, pairs = a_problem(), pairs_of("restrained")
    of_ten = (simulated(p, functions["c[~]"], pairs, agents=10, seed=seed) for seed in range(1000))
    for name, sample in (("ten", next(s for s in of_ten if s["a"].min() > p.a_min + 1e-9)),
                         ("a thousand", simulated(p, functions["c[~]"], pairs, agents=1000))):
        answer = trellis_sample.hold(a_simulation(folder, sample, name=name))
        assert answer["verdict"] == "holds" and all(s["holds"] for s in answer["statements"]), name


@pytest.mark.parametrize("least, cannot_apply", [(0.0, [PAIRS, PSI, LEAN]), (-0.3, [])])
def test_a_population_in_which_nobody_saves_is_answered_too(least, cannot_apply):
    """So impatient that everyone spends all they can, whatever they draw. Those who enter with nothing have resources that do
    not show ψ, in a right sample too, and the lines that need it do not apply. Those who keep a debt have others; their
    assets change by rounding alone, which fails no line. A sample in which some have more fails."""
    p, pairs = a_problem(**{"β": 0.4, "a_Art": least}), pairs_of("restrained")
    points = egm(p, pairs)["c[~]"]
    lines, statements = asked(p, points, pairs, simulated(p, points, pairs, agents=500, periods=5))
    assert trellis_sample.verdict([*lines, *statements]) == "holds"
    assert [s["statement"] for s in statements if not s.get("applies", True)] == cannot_apply
    some = simulated(p, points, pairs, agents=500, periods=1, start=lambda rng, n: np.full(n, 5.0))
    lines, statements = asked(p, points, pairs, some)
    assert some["a"].max() > 0.1 and trellis_sample.verdict([*lines, *statements]) == "fails"


def test_a_large_right_sample_is_not_failed_by_the_computation_s_own_error(solved):
    """What is due is computed, and a sample can be so large that it knows it better."""
    folder, functions = solved["restrained"]
    sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"), agents=1_000_000, periods=60, seed=2)
    answer = trellis_sample.hold(a_simulation(folder, sample, name="large", time=60))
    assert answer["verdict"] == "holds" and answer["means"][trellis_sample.LEAST]["known_to"] > 1e-6


# Wrong ones --------------------------------------------------------------------------------------------------------------

def test_a_cross_section_named_for_another_measure_fails(solved):
    folder, functions = solved["restrained"]
    sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"), neutral=False)
    answer = trellis_sample.hold(a_simulation(folder, sample, NEUTRAL, name="misnamed"))
    assert max(missed(answer)) < 1e-12 and PSI in failing(answer) and XI not in failing(answer)


def test_too_few_periods_are_seen(solved):
    folder, functions = solved["natural"]
    sample = simulated(a_problem("natural"), functions["c[~]"], pairs_of("natural"), periods=8)
    answer = trellis_sample.hold(a_simulation(folder, sample, name="short"))
    assert {STILL, "the mean of a is the stationary distribution's", spread(answer)["statement"]} <= set(failing(answer))
    assert max(missed(answer)) < 1e-12 and not any("drawn" in s for s in failing(answer))


@pytest.mark.parametrize("measure", [NEUTRAL, ORDINARY])
@pytest.mark.parametrize("which", STAGES)
def test_another_transition_fails_with_nothing_asked_for(solved, which, measure, capsys):
    """Growth is left out. The agents are then on none of the pairs of nodes, and no line that needs the pairs is asked."""
    folder, functions = solved[which]
    p = a_problem(which)
    sample = simulated(p, functions["c[~]"], pairs_of(which), neutral=measure == NEUTRAL, growth=p.G)
    run = a_simulation(folder, sample, measure, name=f"growth {measure}")
    answer = trellis_sample.hold(run)
    assert answer["verdict"] == "fails" and TRANSITION in failing(answer) and max(missed(answer)) > 1e-4
    assert max(missed(answer, TRANSITION)) < 1e-12
    assert [s["holds"] for s in answer["statements"] if "drawn" in s["statement"]] == [None] * 4
    assert runner.main(["trellis-theory", str(run)]) == 1
    assert "on none of the nodes' pairs" in capsys.readouterr().out


def test_another_rule_and_other_probabilities_fail(solved):
    folder, functions = solved["natural"]
    p, pairs, (x, y) = a_problem("natural"), pairs_of("natural"), functions["c[~]"]
    answer = trellis_sample.hold(a_simulation(folder, simulated(p, (x, y), pairs, scale=0.999), name="rule"))
    assert RULE in failing(answer) and max(missed(answer)) == pytest.approx(1 / 0.999 - 1) and max(missed(answer, RULE)) < 1e-12
    twice = pairs[2] * np.where(pairs[1] == 0, 2, 1)                                                # the event of no income
    answer = trellis_sample.hold(a_simulation(folder, simulated(p, (x, y), pairs, chance=twice), name="chances"))
    assert max(missed(answer)) < 1e-12 and XI in failing(answer) and PSI not in failing(answer)


@pytest.mark.parametrize("least", [0.0, -0.3])
def test_a_rule_that_spends_more_than_a_household_may_fails(least):
    """Whoever the constraint holds is left with a little less than the least. The agents follow the stored rule, and the
    population they are held to is that rule's with nobody below the least, which differs by that little. So of all lines
    only the one on the constraint shows it."""
    p, pairs = a_problem(a_Art=least), pairs_of("restrained")
    x, y = egm(p, pairs)["c[~]"]
    for more, fails in ((0.0, []), (0.001, [LIMIT])):
        points = x, y + np.where(np.arange(len(x)) < 2, more, 0)                                  # up to the rule's corner
        of = simulated(p, points, pairs)
        lines, statements = asked(p, points, pairs, of)
        assert [s.get("equation") or s["statement"] for s in (*lines, *statements) if not s["holds"]] == fails
        assert next(e for e in lines if e["equation"] == LIMIT)["missed_by"] == pytest.approx(((least - of["a"]) / of["c[~]"]).max(), abs=1e-12)


def test_shocks_that_hang_together_fail(solved):
    """Each shock is drawn as often as it should be, and the high ψ come with the high ξ. Only the pairs show it at once."""
    folder, functions = solved["restrained"]
    p, (psi, xi, w) = a_problem(), pairs_of("restrained")
    parts = [np.unique(shock, return_inverse=True) for shock in (psi, xi)]
    up_to = [np.cumsum(np.bincount(place, w * psi)) / (w @ psi) for _, place in parts]
    at = {pair: i for i, pair in enumerate(zip(parts[0][1], parts[1][1]))}

    def draw(rng, a):
        u = rng.random(len(a))
        return np.array([at[pair] for pair in zip(*(np.minimum(np.searchsorted(s, u), len(s) - 1) for s in up_to))])
    answer = trellis_sample.hold(a_simulation(folder, simulated(p, functions["c[~]"], (psi, xi, w), draw=draw), name="together"))
    assert {PAIRS, LEAN} <= set(failing(answer)) and max(missed(answer)) < 1e-12
    assert XI not in failing(answer) and PSI not in failing(answer)


def test_shocks_that_lean_on_assets_fail(solved):
    """Who enters with more draws a high ψ more often, and who enters with less, less often. Nobody's numbers are off, and
    over all agents each pair is drawn as often as it should be."""
    folder, functions = solved["natural"]
    p, (psi, xi, w) = a_problem("natural"), pairs_of("natural")
    q = w * psi / (w @ psi)
    lean = 0.1 * (psi - q @ psi) / math.sqrt(q @ (psi - q @ psi) ** 2)

    def draw(rng, a):
        high = a > np.median(a)
        return np.where(high, rng.choice(len(w), len(a), p=q * (1 + lean)), rng.choice(len(w), len(a), p=q * (1 - lean)))
    answer = trellis_sample.hold(a_simulation(folder, simulated(p, functions["c[~]"], (psi, xi, w), draw=draw), name="leaning"))
    assert LEAN in failing(answer) and max(missed(answer)) < 1e-12 and not {PAIRS, XI, PSI} & set(failing(answer))
    assert next(s for s in answer["statements"] if s["statement"] == LEAN)["farthest"] == "k and 1/ψ"


def test_a_population_with_the_right_means_and_another_spread_fails(solved):
    """The agents start on a few values of k, chosen so that the means of k, m, c and a and the share left with the least
    assets are the stationary distribution's one period later. Only how the assets are spread shows it."""
    folder, functions = solved["restrained"]
    p, (psi, xi, w), (x, y) = a_problem(), pairs_of("restrained"), functions["c[~]"]
    settled = stationary(p.on(psi, xi, w), lambda m: np.interp(m, x, y), x[1], True, points=8000)
    k, q = np.linspace(0, 0.4, 201), w * psi / (w @ psi)
    m = p.R / p.G * k[:, None] / psi + xi
    of_k = np.stack([np.ones_like(k), k, (m - np.interp(m, x, y)) @ q, (m <= x[1] + 1e-12) @ q])
    few = linprog(k**2, A_eq=of_k, b_eq=[1, settled.means["a"], settled.means["a"], settled.least], method="highs-ds")
    assert few.status == 0 and (few.x > 1e-9).sum() <= 4
    sample = simulated(p, functions["c[~]"], (psi, xi, w), periods=1, start=lambda rng, n: rng.choice(k, n, p=few.x / few.x.sum()))
    answer = trellis_sample.hold(a_simulation(folder, sample, name="few values"))
    assert failing(answer) == [spread(answer)["statement"]] and spread(answer)["chance_at_most"] < 1e-9


# What cannot be judged -----------------------------------------------------------------------------------------------------

def test_agents_with_weights_of_their_own_are_not_judged(solved, capsys):
    """Agents of the ordinary measure, weighted by permanent income, are a sample of the neutral one, whose means theirs come
    near. But the bounds are for agents of equal weight, so nothing is judged, and none is given."""
    folder, functions = solved["natural"]
    p, (psi, xi, w), (x, y) = a_problem("natural"), pairs_of("natural"), functions["c[~]"]
    rng, a, level = np.random.default_rng(4), np.zeros(60000), np.ones(60000)
    for _ in range(60):
        i = rng.choice(len(w), len(a), p=w)
        k, m, level = a, p.R / p.G * a / psi[i] + xi[i], level * psi[i]
        a = m - np.interp(m, x, y)
    sample = {"k": k, "m": m, "c[~]": np.interp(m, x, y), "a": a}
    run = a_simulation(folder, sample, name="weighted", weights=level.tolist())
    answer = trellis_sample.hold(run)
    assert answer["verdict"] == "not judged" and max(missed(answer)) < 1e-12 and {s["holds"] for s in answer["statements"]} == {None}
    assert not any("chance_at_most" in s for s in answer["statements"])
    away = [abs(s["standard_errors"]) for s in answer["statements"] if "standard_errors" in s]
    assert len(away) == 4 and max(away) < 4                                                              # a − k, m, c and a
    assert answer["sample"]["worth_agents_of_equal_weight"] == pytest.approx(level.sum() ** 2 / (level**2).sum())
    assert runner.main(["trellis-theory", str(run)]) == 1 and "of equal weight" in capsys.readouterr().out
    assert trellis_sample.hold(a_simulation(folder, sample, name="unweighted"))["verdict"] == "fails"


def test_a_list_of_the_same_weights_is_equal_weights(solved):
    folder, functions = solved["restrained"]
    sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"), agents=5000)
    answer = trellis_sample.hold(a_simulation(folder, sample, name="listed", weights=[1 / 5000] * 5000))
    assert answer["sample"]["weights"] == "equal" and answer["verdict"] == "holds"


def test_without_the_nodes_nothing_that_rests_on_them_is_judged(tmp_path):
    """Agents who drew from three nodes a shock, by a solution whose run does not say what they were. The population is not
    the one under the shocks' own distributions, and a large sample shows it; that is no mistake of the simulation."""
    p, few = a_problem("natural"), pairs_of("natural", 3)
    functions = egm(p, few)
    edited(a_run(tmp_path, "natural", functions, nodes=False), "problem.json",
           lambda q: q["digests"].update(problem_sha256="the problem", settingized_sha256="the solution"))
    run = a_simulation(tmp_path, simulated(p, functions["c[~]"], few, agents=200_000, periods=100), name="unknown")
    edited(run, "problem.json", lambda q: q.pop("solution"))                                          # as in the earlier form
    answer = trellis_sample.hold(run)
    lines = {s["statement"]: s for s in answer["statements"]}
    held = lines["the mean of a is the stationary distribution's"]
    assert held["holds"] is None and held["chance_at_most"] < 1e-6 and answer["verdict"] == "not judged"
    assert unasked(answer) == [TRANSITION] and lines[STILL]["chance_at_most"] > 1e-3
    assert not any(s["holds"] is not None for s in lines.values())
    assert any("not judged, since the nodes the agents drew from are not known" in line for line in trellis_sample.table(answer))
    means = trellis_experiment.means_in(answer)                       # the stored rule's is then under the shocks' own distributions, not on the nodes
    assert (means["rule_mean"], means["own_mean"]) == (None, None) and means["mean"] > 0 < means["true_mean"] and "on the solution's nodes" not in "".join(trellis_sample.table(answer))


def test_what_is_not_stored_is_not_asked(solved):
    folder, functions = solved["restrained"]
    sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"))
    answer = trellis_sample.hold(a_simulation(folder, {q: sample[q] for q in ("m", "c[~]")}, name="two"))
    assert unasked(answer) == [BUDGET, TRANSITION] and max(missed(answer, BUDGET, TRANSITION)) < 1e-12 and answer["verdict"] == "not judged"
    assert [e["equation"] for e in answer["equations"] if not e.get("applies", True)] == [BUDGET]
    assert set(answer["means"]) == {"m", "c[~]", trellis_sample.LEAST}
    said = "\n".join(trellis_sample.table(answer))
    assert "the run stores no k" in said and "not judged, since the run stores no k, without which nobody's pair of nodes can be told" in said


def test_a_line_that_does_not_apply_keeps_no_sample_from_holding():
    lines = [{"holds": True}, {"holds": None, "applies": False}]
    assert trellis_sample.verdict(lines) == "holds" and trellis_sample.verdict([*lines, {"holds": None}]) == "not judged"
    assert trellis_sample.verdict([*lines, {"holds": None}, {"holds": False}]) == "fails"


# The parts ---------------------------------------------------------------------------------------------------------------

def test_a_pair_is_told_only_where_no_other_makes_the_same_resources():
    """ℛ is R/𝒢. At the first k both nodes of ψ make the same resources, at the second two pairs with other ξ do."""
    p, nodes = a_problem(), {"psi": np.array([0.8, 0.8, 1.25, 1.25]), "xi": np.array([0.9, 1.1, 0.9, 1.1]), "weights": np.full(4, 0.25)}
    same = 0.2 / (p.R / p.G * (1 / 0.8 - 1 / 1.25))
    k = np.array([0.0, same, same + 1e-9, 0.1])
    m = p.R / p.G * k / 0.8 + 1.1
    pair, near, pair_told, xi_told = trellis_sample.drawn(p, nodes, k, m, 1e-7)
    assert pair_told.tolist() == [False, False, False, True] and xi_told.tolist() == [True, False, False, True]
    assert pair[-1] == 1 and near.max() == 0


def test_pairs_given_twice_are_one(solved, tmp_path):
    """A setting may list a pair twice, each time with half its weight. Nobody's draws tell the two apart."""
    twice = trellis_sample.each_once({"psi": np.array([1.1, 0.9, 1.1]), "xi": np.array([1.0, 1.0, 1.0]), "weights": np.array([0.2, 0.5, 0.3])})
    assert twice["psi"].tolist() == [0.9, 1.1] and twice["weights"].tolist() == [0.5, 0.5] and twice["xi"].tolist() == [1.0, 1.0]

    def halved(problem):
        held, = (h for a in problem["attached"] for h in a["settings"].values() if isinstance(h, dict) and "nodes" in h)
        held["nodes"], held["weights"] = held["nodes"] * 2, [w / 2 for w in held["weights"]] * 2
    functions = solved["restrained"][1]
    edited(a_run(tmp_path, "restrained", functions), "problem.json",
           lambda p: (p["digests"].update(problem_sha256="the problem", settingized_sha256="the solution"), halved(p)))
    answer = trellis_sample.hold(a_simulation(tmp_path, simulated(a_problem(), functions["c[~]"], pairs_of("restrained"))))
    psi = pairs_of("restrained")[0]
    assert answer["verdict"] == "holds" and answer["statements"][0]["classes"] == len(psi) + len(np.unique(psi))


@pytest.mark.parametrize("which", STAGES)
def test_the_nodes_of_a_solution_with_a_list_for_each_shock_are_known(solved, tmp_path, which):
    """The answer is the one that the same nodes give as pairs."""
    functions = solved[which][1]
    edited(a_run(tmp_path, which, functions, nodes=lists_of(which)), "problem.json",
           lambda p: p["digests"].update(problem_sha256="the problem", settingized_sha256="the solution"))
    sample = simulated(a_problem(which), functions["c[~]"], pairs_of(which))
    pairs, lists = (trellis_sample.hold(a_simulation(folder, sample, name="lists")) for folder in (solved[which][0], tmp_path))
    assert lists["verdict"] == "holds"
    assert [u for k in ("equations", "statements", "means") for u in unlike(pairs[k], lists[k], k)] == []


LEVELS = 10.0 ** -np.arange(1, 11)


@pytest.mark.parametrize("agents", [1, 10, 200, 2000])
@pytest.mark.parametrize("share", [1e-4, 0.01, 0.23, 0.5, 0.99])
def test_a_number_of_agents_is_as_far_off_at_most_as_often_as_its_bound_says(agents, share):
    """Added up over every number that can be found, for levels down to one in ten billion."""
    found, exactly = np.arange(agents + 1), np.array(share)
    bound, likely = trellis_sample.counted(found, agents, exactly, exactly), binom.pmf(found, agents, share)
    assert all(likely[bound <= level].sum() <= level * (1 + 1e-9) for level in LEVELS)
    assert np.all(trellis_sample.counted(found, agents, 0.9 * exactly, 1.1 * exactly) >= bound)          # a share less well known


@pytest.mark.parametrize("raw, likely, scales", [
    ([0, 1], [0.9, 0.1], {1: 40}), ([0, 1], [0.999, 0.001], {1: 1000}), ([0, 1, 5], [0.7, 0.28, 0.02], {1: 60}),
    ([-3, 0, 1], [0.05, 0.6, 0.35], {1: 200, -2: 30}), ([0, 1, 2, 3], [0.1, 0.4, 0.4, 0.1], {1: 300, 2: 100, -3: 50, 7: 2})])
def test_a_sum_is_as_far_off_at_most_as_often_as_its_bound_says(raw, likely, scales):
    """The same of a sum, whose distribution is found term by term. And the bound is near the tail that it bounds: a search that
    ended early would make it larger, and the check blunt with nothing to show for it."""
    raw, likely, total, lowest = np.array(raw), np.array(likely), np.ones(1), 0
    for scale, times in scales.items():
        first = min(scale * raw)
        one = np.zeros(abs(scale) * np.ptp(raw) + 1)
        one[scale * raw - first] = likely
        for _ in range(times):
            total = np.convolve(total, one)
        lowest += times * first
    middle = likely @ raw
    at = (lowest + np.arange(len(total)) - middle * sum(scale * times for scale, times in scales.items()))[total > 0]
    total = total[total > 0]
    by = np.array(list(scales), dtype=float), np.array(list(scales.values()), dtype=float)
    bound = np.array([trellis_sample.summed(x, raw - middle, likely, *by) for x in at])
    assert all(total[bound <= level].sum() <= level for level in LEVELS)
    tail = np.where(at > 0, np.cumsum(total[::-1])[::-1], np.cumsum(total))
    asked = (tail > 1e-10) & (tail < 1e-2)
    assert asked.sum() > 5 and np.all(bound[asked] < 40 * tail[asked])


def test_a_sum_that_cannot_be_and_one_that_is_where_it_should_be():
    values, likely, one = np.array([-1.0, 1.0]), np.array([0.5, 0.5]), np.ones(1)
    assert trellis_sample.summed(10.0, values, likely, one, np.array([10])) == pytest.approx(2 * 0.5**10, rel=1e-6)      # the most there is
    assert trellis_sample.summed(10.5, values, likely, one, np.array([10])) < 1e-100
    assert trellis_sample.summed(0.0, values, likely, one, np.array([10])) == 1
    assert trellis_sample.summed(1.0, np.zeros(2), likely, one, np.array([10])) == 0                                    # nothing varies
    never = np.array([-1.0, 1.0, 1e4]), np.array([0.5, 0.5, 0.0])                                       # a value nobody can draw
    assert trellis_sample.summed(8.0, *never, one, np.array([10])) == trellis_sample.summed(8.0, values, likely, one, np.array([10])) > 1e-3


def wider(cut, which="restrained", s=0.1):
    """The same problem with a ψ that is cut at so many standard deviations, or, at infinity, is a whole lognormal. Its mean is one."""
    mu = -s * s / 2 - math.log((norm.cdf(cut - s) - norm.cdf(-cut - s)) / (norm.cdf(cut) - norm.cdf(-cut)))
    psi = {"family": "TruncatedLogNormal", "arguments": [mu, s, math.exp(mu - cut * s), math.exp(mu + cut * s)]}
    return Problem(*(STAGES[which][k] for k in ("β", "ℒ", "ϱ", "R", "𝒢")), Distribution(psi), Distribution(INCOMES[which]), STAGES[which].get("a_Art"))


@pytest.mark.parametrize("which", STAGES)
@pytest.mark.parametrize("neutral", [True, False])
def test_the_stationary_distribution_balances(which, neutral):
    """Resources are what assets and incomes make them, on average too: E[m] = ℛE[ψ⁻¹]E[a] + 1 under the measure, over
    nodes to rounding and under the distributions as nearly as the nodes of ψ have its mean, also where it has no bounds or few
    values are near them. And the distribution over many nodes comes near the one under the distributions."""
    p, (x, y) = a_problem(which), egm(a_problem(which), pairs_of(which))["c[~]"]

    def rule(m):
        return np.interp(m, x, y) + np.where(m > x[-1], (y[-1] - y[-2]) / (x[-1] - x[-2]) * (m - x[-1]), 0)
    corner = x[1] if which == "restrained" else -math.inf
    on = p.on(*pairs_of(which))
    for household, near in ((on, 1e-10), (p, 1e-7), (wider(8 if which == "restrained" else math.inf, which), 1e-7)):
        found = stationary(household, rule, corner, neutral)
        assert found.means["m"] == pytest.approx(p.R / p.G * (1 if neutral else household.mean_inverse()) * found.means["a"] + 1, abs=near)
        assert found.means["c[~]"] == pytest.approx(found.means["m"] - found.means["a"], abs=1e-12)
        assert (found.least > 0.1) == (which == "restrained")
    fine = stationary(p.on(*pairs_of(which, 40)), rule, corner, neutral)
    assert fine.means["a"] == pytest.approx(stationary(p, rule, corner, neutral).means["a"], rel=2e-3)

    settled = stationary(on, rule, corner, neutral, points=8000)
    edges, near = settled.edges(10)
    shares = np.diff(np.concatenate([[settled.least], settled.reached(edges), [1.0]]))
    assert len(edges) == 9 and 0.04 < shares.min() / (1 - settled.least) and shares.max() / (1 - settled.least) < 0.16
    assert np.all(near < 3e-3) and np.all(settled.reached(edges + 1e-4) - settled.reached(edges - 1e-4) < 3e-3)   # few are near
    assert settled.reached(p.a_min + 1e-9) == pytest.approx(settled.least, abs=1e-6)


@pytest.mark.parametrize("which", STAGES)
@pytest.mark.parametrize("neutral", [True, False])
def test_the_means_are_the_same_where_a_period_is_taken_in_two_steps(which, neutral):
    """First what was kept grows, and then income comes, as two shocks that are independent allow: on pairs of nodes, and under the shocks'
    own distributions. Where the shocks hang together all pairs are held at once."""
    p, (psi, xi, w), (x, y) = a_problem(which), pairs_of(which), egm(a_problem(which), pairs_of(which))["c[~]"]
    rule = trellis_theory.Stored("c[~]", {"form": "linear-interpolation", "x": x, "y": y, "below": "extend", "above": "extend"})
    corner, together = x[1] if which == "restrained" else -math.inf, w * (1 + 0.5 * np.sign(psi - np.median(psi)) * np.sign(xi - np.median(xi)))
    order = np.random.default_rng(1).permutation(len(w))
    for household, alone in ((p.on(psi, xi, w), True), (p.on(psi[order], xi[order], w[order]), True), (p, True), (p.on(psi, xi, together / together.sum()), False)):
        assert (trellis_sample.each_by_itself(household) is not None) == alone
        found, whole = trellis_sample.means_of(household, rule, corner, neutral), trellis_sample.computed(household, rule, corner, neutral)
        for name, value in {**whole.settled.means, trellis_sample.LEAST: whole.settled.least}.items():
            assert abs(found.of[name] - value) <= 1.5 * (found.known_to[name] + whole.known_to[name]) + 1e-12, name
        assert found.known_to["a"] < (4e-7 if household.pairs is not None and alone else 4e-6)


@pytest.mark.parametrize("which, cut", [("restrained", 3), ("restrained", 6), ("restrained", 8), ("natural", math.inf)])
def test_a_mean_is_known_no_better_than_it_is(monkeypatch, which, cut):
    """Under the shocks' own distributions, beside what it is on many more nodes of them, however far ψ ranges. And had it too few for that,
    the mean would say so."""
    p, (x, y) = wider(cut, which), egm(a_problem(which), pairs_of(which))["c[~]"]
    rule = trellis_theory.Stored("c[~]", {"form": "linear-interpolation", "x": x, "y": y, "below": "extend", "above": "extend"})
    households = p, rule, x[1] if which == "restrained" else -math.inf, True
    found = trellis_sample.means_of(*households)
    with monkeypatch.context() as few:
        few.setattr(buffer_stock, "WIDE", 99.0)
        fewer = trellis_sample.means_of(*households)
    monkeypatch.setattr(trellis_sample, "each_by_itself", lambda *_, many=(p.psi.nodes(60), p.xi.nodes(4, 150)): many)
    near = trellis_sample.means_of(*households)
    assert abs(found.of["a"] - near.of["a"]) < found.known_to["a"] < 4e-6 and near.known_to["a"] < 3e-7
    assert abs(fewer.of["a"] - near.of["a"]) < fewer.known_to["a"] and (fewer.known_to["a"] > 1e-5) == (cut > 3)


def test_no_means_are_given_of_a_solution_that_is_not_known_to_be_near_the_true_one():
    p = a_problem(**{"β": 0.98, "ϱ": 3.6, "R": 1.008, "𝒢": 1.022}).on(np.ones(3), np.array([0.9, 1.0, 1.1]), np.full(3, 1 / 3))
    assert trellis_sample.of_the_core_s_own(p, True) is None and trellis_sample.of_the_core_s_own(a_problem().on(*pairs_of("restrained")), True)


def test_a_rule_that_ends_above_everyone_is_enough_for_the_stationary_distribution():
    p, (x, y) = a_problem("restrained"), egm(a_problem("restrained"), pairs_of("restrained"))["c[~]"]
    on, x, y = p.on(*pairs_of("restrained")), np.array(x), np.array(y)

    def ending(at):
        return lambda m: np.where(m > at, np.nan, np.interp(m, x, y))
    whole, enough = (stationary(on, rule, x[1], True) for rule in (lambda m: np.interp(m, x, y), ending(20.0)))
    assert enough.means == pytest.approx(whole.means, abs=1e-12) and stationary(on, ending(1.2), x[1], True) is None


def test_a_distribution_s_share_below_a_value():
    xi = a_problem("natural").xi
    x, w = xi.nodes(40, 60)
    for at in (0.0, 0.9, 1.0, 1.1, 5.0):
        assert float(xi.below(at)) == pytest.approx(w[x <= at].sum(), abs=2e-3)
    assert float(xi.below(-0.1)) == 0 and float(xi.below(0.0)) == pytest.approx(0.02)


# The command -------------------------------------------------------------------------------------------------------------

def test_the_command_takes_a_simulation_and_exits_by_it(solved, capsys):
    folder, functions = solved["restrained"]
    p, pairs = a_problem(), pairs_of("restrained")
    run = a_simulation(folder, simulated(p, functions["c[~]"], pairs), name="asked")
    assert runner.main(["trellis-theory", str(run)]) == 0
    said = capsys.readouterr().out
    assert said.count("at most 1e-06 asked") == len(EQUATIONS) and "FAILS" not in said and trellis_sample.SAYS["holds"] in said
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["form"] == trellis_sample.FORM and answer["solution"] == "first" and answer["sample"]["agents"] == 20000
    assert answer["verdict"] == "holds" and answer["equations_asked_within"] == 1e-6
    short = a_simulation(folder, simulated(p, functions["c[~]"], pairs, periods=2), name="too short")
    assert runner.main(["trellis-theory", str(run), str(short)]) == 1 and "FAILS" in capsys.readouterr().out
    assert runner.main(["trellis-theory", str(folder / "solutions/first"), str(run)]) == 0


def test_a_record_s_words_for_a_simulation(solved):
    """What a run's record says of it: its verdict, and with the reason each line that applies and could not be judged. It has
    no distance from the true solution, which is a solution's."""
    folder, functions = solved["restrained"]
    p, pairs, ask = a_problem(), pairs_of("restrained"), {"equations_within": 1e-6}
    said = trellis_theory.recorded(a_simulation(folder, simulated(p, functions["c[~]"], pairs), name="recorded"), trellis.SIMULATION, ask, folder)
    assert set(said) == {"test", "checked_by", "verdict", "equations", "fails", "not_judged"}
    assert (said["test"], said["verdict"], said["fails"], said["not_judged"]) == (ask, "holds", [], [])
    assert max(missed(said)) < 1e-6

    sample = simulated(p, functions["c[~]"], pairs, agents=2000)
    weighted = a_simulation(folder, sample, name="weighted", weights=np.linspace(1, 2, 2000).tolist())
    said = trellis_theory.recorded(weighted, trellis.SIMULATION, ask, folder)
    assert said["verdict"] == "not judged" and said["fails"] == [] and len(said["not_judged"]) == 10
    assert all(line.endswith(": the agents have weights of their own") for line in said["not_judged"])

    few = a_simulation(folder, simulated(p, functions["c[~]"], pairs, periods=2), name="few periods")
    said = trellis_theory.recorded(few, trellis.SIMULATION, ask, folder)
    assert said["verdict"] == "fails" and STILL in said["fails"]


def test_the_asker_s_share_is_taken(solved, capsys):
    folder, functions = solved["restrained"]
    sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"), scale=1 + 1e-8)
    run = a_simulation(folder, sample, name="nearly")
    assert runner.main(["trellis-theory", str(run)]) == 0 and runner.main(["trellis-theory", "--equations-within", "1e-9", str(run)]) == 1
    assert "at most 1e-09 asked" in capsys.readouterr().out


@pytest.mark.parametrize("name, change, says", [
    ("problem.json", lambda p: p["digests"].update(problem_sha256="another"), "of two problems"),
    ("problem.json", lambda p: p["solution"].update(settingized_sha256="another"), "is another than the one the simulation started from"),
    ("simulation.json", lambda s: s.update(form="another"), "does not read"),
    ("simulation.json", lambda s: s["periods"][0]["stages"]["x"]["samples"]["m"].update(time=3), "differ in their time"),
    ("simulation.json", lambda s: [h.update(measure="mine") for h in s["periods"][0]["stages"]["x"]["samples"].values()], "under the measure 'mine'"),
    ("simulation.json", lambda s: s["periods"][0]["stages"]["x"]["samples"]["m"]["values"].pop(), "not of the same agents"),
    ("simulation.json", lambda s: s["periods"].append(s["periods"][0]), "of 2 stages over its periods"),
    ("simulation.json", lambda s: [h.update(weights=[-1.0] + [1.0] * 9) for h in s["periods"][0]["stages"]["x"]["samples"].values()],
     "not those of a sample"),
    ("simulation.json", lambda s: s["periods"][0]["stages"]["x"]["samples"]["c[~]"]["values"].__setitem__(4, 0.0), "the agent 4 consumes 0"),
    ("simulation.json", lambda s: s["periods"][0]["stages"]["x"]["samples"].pop("c[~]"), "holds no m or no c")])
def test_a_simulation_the_check_does_not_read(solved, name, change, says):
    folder, functions = solved["restrained"]
    run = a_simulation(folder, simulated(a_problem(), functions["c[~]"], pairs_of("restrained"), agents=10, periods=3), name="odd")
    edited(run, name, change)
    with pytest.raises(Unread, match=says):
        trellis_sample.hold(run)
