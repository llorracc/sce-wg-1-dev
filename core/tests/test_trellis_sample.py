"""`wg1core trellis-theory` on a run of `trellis-simulate`: right cross-sections and wrong ones, with no container.

The simulation held here is a few lines of numpy in the test, `simulated`: agents who follow the rule of a stored solution,
which the endogenous grid method of test_trellis_theory.py gives, and draw their shocks on its nodes. It writes the files a
run would hold. Each wrong cross-section has one mistake made on purpose."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from scipy.stats import kstest
from test_trellis_theory import STAGES, a_problem, a_run, edited, egm, pairs_of

from wg1core import canonical, runner, trellis, trellis_sample, trellis_theory
from wg1core.buffer_stock import Unread, stationary

NEUTRAL, ORDINARY = "permanent-income-neutral", "probability"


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


def simulated(p, rule, pairs, neutral=True, agents=20000, periods=120, seed=1, growth=1.0, chance=None):
    """What agents have in the last period, all of whom start from nothing. `growth` puts a mistake into the transition,
    and `chance` other probabilities in the place of the nodes' own."""
    psi, xi, w = pairs
    rng, likely = np.random.default_rng(seed), (w if chance is None else chance) * (psi if neutral else 1.0)
    x, y = rule
    a = np.full(agents, p.a_min)
    for _ in range(periods):
        i = rng.choice(len(w), agents, p=likely / likely.sum())
        k, m = a, growth * p.R / p.G * a / psi[i] + xi[i]
        c = np.interp(m, x, y)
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


def lines(answer):
    return {s["statement"]: s for s in answer["statements"]}


def failing(answer):
    return [s["statement"] for s in answer["statements"] if s["holds"] is False]


def missed(answer):
    return [e["missed_by"] for e in answer["equations"]]


@pytest.mark.parametrize("measure", [NEUTRAL, ORDINARY])
@pytest.mark.parametrize("which", STAGES)
def test_a_right_cross_section_passes(solved, which, measure):
    folder, functions = solved[which]
    p, pairs = a_problem(which), pairs_of(which)
    sample = simulated(p, functions["c[~]"], pairs, neutral=measure == NEUTRAL)
    answer = trellis_sample.hold(a_simulation(folder, sample, measure, name=measure))
    assert max(missed(answer)) < 1e-12 and failing(answer) == [] and all(s["holds"] for s in answer["statements"])
    assert len(answer["statements"]) == (8 if which == "restrained" else 7)          # the natural limit never binds
    for name, held in answer["means"].items():
        assert held["sample"] == pytest.approx(held["stored_rule"], rel=0.05), name
        assert held["true_rule"] == pytest.approx(held["stored_rule"], rel=0.25)
        assert max(held["known_to"], held["true_known_to"]) < 5e-3 * held["true_rule"], name


def test_a_cross_section_named_for_another_measure_fails(solved):
    folder, functions = solved["natural"]
    sample = simulated(a_problem("natural"), functions["c[~]"], pairs_of("natural"), neutral=False)
    answer = trellis_sample.hold(a_simulation(folder, sample, NEUTRAL, name="misnamed"))
    assert max(missed(answer)) < 1e-12 and f"each node of ψ is drawn as often as {trellis_sample.MEASURES[NEUTRAL][0]} says" in failing(answer)
    assert not any("ξ" in s for s in failing(answer))


def test_too_few_periods_are_seen(solved):
    folder, functions = solved["natural"]
    sample = simulated(a_problem("natural"), functions["c[~]"], pairs_of("natural"), periods=8)
    answer = trellis_sample.hold(a_simulation(folder, sample, name="short"))
    assert max(missed(answer)) < 1e-12 and "assets do not change on average over the period" in failing(answer)
    assert "the mean of a is the stationary distribution's" in failing(answer) and not any("drawn" in s for s in failing(answer))


def test_another_transition_misses_the_equation_and_the_mean(solved):
    folder, functions = solved["natural"]
    p = a_problem("natural")
    sample = simulated(p, functions["c[~]"], pairs_of("natural"), growth=p.G)                       # growth is left out
    answer = trellis_sample.hold(a_simulation(folder, sample, name="growth"))
    assert missed(answer)[0] < 1e-12 and missed(answer)[1] < 1e-12 and missed(answer)[2] > 1e-3
    assert "resources are on average ℛE[ψ⁻¹]k + 1, under the measure" in failing(answer)
    assert [s["holds"] for s in answer["statements"] if "drawn" in s["statement"]] == [None, None]
    assert any("not asked" in line and "on no nodes that this check knows" in line for line in trellis_sample.table(answer))


def test_another_rule_and_other_probabilities_are_seen(solved):
    folder, functions = solved["natural"]
    p, pairs, (x, y) = a_problem("natural"), pairs_of("natural"), functions["c[~]"]
    answer = trellis_sample.hold(a_simulation(folder, simulated(p, (x, 0.99 * y), pairs), name="rule"))
    assert missed(answer)[0] == pytest.approx(1 / 0.99 - 1) and max(missed(answer)[1:]) < 1e-12
    twice = pairs[2] * np.where(pairs[1] == 0, 2, 1)                                                # the event of no income
    answer = trellis_sample.hold(a_simulation(folder, simulated(p, (x, y), pairs, chance=twice), name="chances"))
    assert max(missed(answer)) < 1e-12 and any(s.startswith("each node of ξ") for s in failing(answer))
    assert not any(s.startswith("each node of ψ") for s in failing(answer))


def test_weights_of_the_agents_own_are_taken(solved):
    """Agents of the ordinary measure, weighted by permanent income, are a sample of the neutral one."""
    folder, functions = solved["natural"]
    p, (psi, xi, w), (x, y) = a_problem("natural"), pairs_of("natural"), functions["c[~]"]
    rng, a, level = np.random.default_rng(4), np.zeros(60000), np.ones(60000)
    for _ in range(60):
        i = rng.choice(len(w), len(a), p=w)
        k, m, level = a, p.R / p.G * a / psi[i] + xi[i], level * psi[i]
        a = m - np.interp(m, x, y)
    sample = {"k": k, "m": m, "c[~]": np.interp(m, x, y), "a": a}
    answer = trellis_sample.hold(a_simulation(folder, sample, name="weighted", weights=level.tolist()))
    assert max(missed(answer)) < 1e-12 and failing(answer) == [] and answer["sample"]["weights"] == "each agent's own"
    assert "weights of their own" in next(s["not_asked"] for s in answer["statements"] if "drawn" in s["statement"])
    unweighted = trellis_sample.hold(a_simulation(folder, sample, name="unweighted"))
    assert failing(unweighted) != []


def test_a_list_of_the_same_weights_is_equal_weights(solved):
    folder, functions = solved["restrained"]
    sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"), agents=5000)
    answer = trellis_sample.hold(a_simulation(folder, sample, name="listed", weights=[1 / 5000] * 5000))
    assert answer["sample"]["weights"] == "equal" and all(s["holds"] for s in answer["statements"])


def test_without_the_nodes_the_stationary_distribution_judges_nothing(tmp_path, solved):
    """Agents who drew from three nodes a shock, by a solution whose run does not say what they were. The population is not
    the one under the shocks' own distributions, and a large sample shows it; that is no mistake of the simulation."""
    p, few = a_problem("natural"), pairs_of("natural", 3)
    functions = egm(p, few)
    a_run(tmp_path, "natural", functions, nodes=False)
    run = a_simulation(tmp_path, simulated(p, functions["c[~]"], few, agents=200_000, periods=100), name="unknown")
    edited(run, "problem.json", lambda q: q.pop("solution"))                                          # as in the earlier form
    answer = trellis_sample.hold(run)
    held = lines(answer)["the mean of a is the stationary distribution's"]
    assert held["holds"] is None and held["chance"] < 1e-6 and failing(answer) == []
    assert [e["missed_by"] is None for e in answer["equations"]] == [False, False, True]
    assert lines(answer)["assets do not change on average over the period"]["holds"] is True
    assert any("not judged, since the nodes drawn from are not known" in line for line in trellis_sample.table(answer))


def test_what_is_not_stored_is_not_asked(solved):
    folder, functions = solved["restrained"]
    sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"))
    answer = trellis_sample.hold(a_simulation(folder, {q: sample[q] for q in ("m", "c[~]")}, name="two"))
    assert missed(answer)[0] < 1e-12 and missed(answer)[1:] == [None, None]
    assert set(answer["means"]) == {"m", "c[~]", trellis_sample.LEAST}
    assert failing(answer) == [] and "the run stores no k" in "\n".join(trellis_sample.table(answer))


def test_how_often_takes_rare_values_together():
    counts, likely = np.array([0, 3, 497, 500]), np.array([0.001, 0.003, 0.496, 0.5])
    statistic, freedom = trellis_sample.often(counts, likely)               # 1 and 3 expected, and the 496 with them
    assert freedom == 1 and statistic == pytest.approx(0.0)
    statistic, freedom = trellis_sample.often(np.array([250, 750]), np.array([0.5, 0.5]))
    assert freedom == 1 and statistic == pytest.approx(250.0)


@pytest.mark.parametrize("which", STAGES)
@pytest.mark.parametrize("neutral", [True, False])
def test_the_stationary_distribution_balances(which, neutral):
    """Resources are what assets and incomes make them, on average too: E[m] = ℛE[ψ⁻¹]E[a] + 1 under the measure, over
    nodes to rounding and under the distributions as nearly as ten nodes of ψ have its mean. And the distribution over many
    nodes comes near the one under the distributions."""
    p, (x, y) = a_problem(which), egm(a_problem(which), pairs_of(which))["c[~]"]

    def rule(m):
        return np.interp(m, x, y) + np.where(m > x[-1], (y[-1] - y[-2]) / (x[-1] - x[-2]) * (m - x[-1]), 0)
    corner = 0.98 if which == "restrained" else -math.inf
    on = p.on(*pairs_of(which))
    for household, near in ((on, 1e-10), (p, 1e-7)):
        found = stationary(household, rule, corner, neutral)
        assert found["m"] == pytest.approx(p.R / p.G * (1 if neutral else household.mean_inverse()) * found["a"] + 1, abs=near)
        assert found["c[~]"] == pytest.approx(found["m"] - found["a"], abs=1e-12)
        assert (found["at_the_least"] > 0.1) == (which == "restrained")
    fine = stationary(p.on(*pairs_of(which, 40)), rule, corner, neutral)
    assert fine["a"] == pytest.approx(stationary(p, rule, corner, neutral)["a"], rel=2e-3)


def test_a_rule_that_ends_above_everyone_is_enough_for_the_stationary_distribution():
    p, (x, y) = a_problem("restrained"), egm(a_problem("restrained"), pairs_of("restrained"))["c[~]"]
    on, x, y = p.on(*pairs_of("restrained")), np.array(x), np.array(y)

    def ending(at):
        return lambda m: np.where(m > at, np.nan, np.interp(m, x, y))
    whole, enough = (stationary(on, rule, 0.98, True) for rule in (lambda m: np.interp(m, x, y), ending(20.0)))
    assert enough == pytest.approx(whole, abs=1e-12) and stationary(on, ending(1.2), 0.98, True) is None


def test_a_distribution_s_share_below_a_value():
    xi = a_problem("natural").xi
    x, w = xi.nodes(40, 60)
    for at in (0.0, 0.9, 1.0, 1.1, 5.0):
        assert float(xi.below(at)) == pytest.approx(w[x <= at].sum(), abs=2e-3)
    assert float(xi.below(-0.1)) == 0 and float(xi.below(0.0)) == pytest.approx(0.02)


def test_the_command_takes_a_simulation_and_exits_by_it(solved, capsys):
    folder, functions = solved["restrained"]
    p, pairs = a_problem(), pairs_of("restrained")
    run = a_simulation(folder, simulated(p, functions["c[~]"], pairs), name="asked")
    assert runner.main(["trellis-theory", "--equations-within", "1e-6", str(run)]) == 0
    said = capsys.readouterr().out
    assert said.count("at most 1e-06 asked") == 3 and "FAILS" not in said and trellis_sample.SAYS in said
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["form"] == trellis_sample.FORM and answer["solution"] == "first" and answer["sample"]["agents"] == 20000
    short = a_simulation(folder, simulated(p, functions["c[~]"], pairs, periods=2), name="too short")
    assert runner.main(["trellis-theory", str(run), str(short)]) == 1 and "FAILS" in capsys.readouterr().out
    assert runner.main(["trellis-theory", str(folder / "solutions/first"), str(run)]) == 0


@pytest.mark.parametrize("which, neutral", [("restrained", True), ("natural", False)])
def test_the_chances_are_true(solved, monkeypatch, which, neutral):
    """A chance says how often a right sample is as far off. So over many right samples each is as often below 0.1 as one in
    ten, and spread evenly. The stationary distributions are the same for each sample and are computed once."""
    p, pairs, (x, y) = a_problem(which), pairs_of(which), solved[which][1]["c[~]"]
    rule = trellis_theory.Stored("c[~]", {"form": "linear-interpolation", "x": x, "y": y, "below": "extend", "above": "extend"})
    nodes, measure = dict(zip(("psi", "xi", "weights"), pairs)), NEUTRAL if neutral else ORDINARY
    own, true, kept, found = trellis_sample.computed, trellis_sample.solve(p, 1e-6), {}, {}

    def once(problem, *given):
        of_nodes = problem.pairs is not None
        return kept[of_nodes] if of_nodes in kept else kept.setdefault(of_nodes, own(problem, *given))
    monkeypatch.setattr(trellis_sample, "computed", once)
    monkeypatch.setattr(trellis_sample, "solve", lambda *_: true)
    for seed in range(300):
        of = simulated(p, (x, y), pairs, neutral, agents=2000, periods=50, seed=seed)
        sample = trellis_sample.Sample(of, np.full(2000, 1 / 2000), True, measure, 50)
        drew = trellis_sample.equations(p, rule, nodes, sample, None)[1]
        for s in trellis_sample.chances(p, rule, nodes, sample, drew)[0]:
            found.setdefault(s["statement"], []).append(s["chance"])
    assert len(kept) == 2 and len(found) == (8 if which == "restrained" else 7)
    for statement, chances in found.items():
        assert kstest(chances, "uniform").pvalue > 1e-3 and 0.05 < np.mean(np.array(chances) < 0.1) < 0.16, statement


def test_a_large_right_sample_is_not_failed_by_the_computation_s_own_error(solved):
    """The means due are computed, and a sample can be so large that it knows them better."""
    folder, functions = solved["restrained"]
    sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"), agents=1_000_000, periods=60, seed=2)
    answer = trellis_sample.hold(a_simulation(folder, sample, name="large", time=60))
    assert failing(answer) == [] and answer["means"][trellis_sample.LEAST]["known_to"] > 1e-5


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
