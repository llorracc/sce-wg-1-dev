"""`wg1core trellis-theory` on a population that a toolkit computed for a household with persistent income (trellis_population.py): right
populations and wrong ones, with no container.

The populations held here are found in this file, by `computed`: the households' moves over points and states as one matrix, and the
shares that it leaves as they are from a system of linear equations. The core goes period by period, so the two have no line in common.
Each wrong population has one mistake, made on purpose, and must fail where that shows and nowhere else."""

from __future__ import annotations

import json

import numpy as np
import pytest
from test_trellis_persistent import VALUES, a_run, as_in_the_paper, egm, the_chain, turned
from test_trellis_theory import edited

from wg1core import canonical, runner, trellis, trellis_experiment, trellis_population, trellis_sample, trellis_theory
from wg1core.buffer_stock import Unread

OF = {**VALUES, "r": 0.02}                                                    # at the interest rate of VALUES some save past any of these points
BASELINE = {**VALUES, "r": 0.038784910632275155, "w": 1.194117088308737}        # Aiyagari's, at the prices of its equilibrium on the seven-state chain
CHAIN = the_chain(OF, states=5)
POINTS = np.linspace(0, 1, 160) ** 2 * 60
RULE, BUDGET, LIMIT, TRANSITION = EQUATIONS = ("c = the stored rule at m, in the state z", "a = m − c", "c ≤ m − a_min",
                                               "m = (1 + r) k + w ℓ(z), with the run's chain in the place of the AR(1)")
SAME_CHAIN, WHOLE, SHARES, REACH, BRING, SPREAD, MEAN = LINES = (
    "its chain is the one that the solution was found on", "its shares sum to one", "each state has the share of the households that the chain leaves it",
    "its points reach as far as its households do", "those in each state bring on average what those who came to it kept",
    "its households are spread as those that the stored rule leaves as they are, on its own points", "they bring as much on average as those do")


def solution(folder, of=OF, chain=CHAIN, name="first", top=100.0):
    """A trellis folder with a solution that households can follow, and its consumption rule, which says more than any of the points here need."""
    functions = egm(of, chain, 200, top)
    edited(a_run(folder, functions, of, chain, name), "problem.json",
           lambda p: p["digests"].update(problem_sha256="the problem", settingized_sha256="the solution"))
    return folder, functions["c[~]"]


@pytest.fixture(scope="module")
def solved(tmp_path_factory):
    return solution(tmp_path_factory.mktemp("persistent"))


def computed(rule, chain=CHAIN, of=OF, points=POINTS, periods=None, scale=1.0, R=None, last_state=False, lose=0.0):
    """What a household has in each state and at each point, and the share of all that are there: the shares that a period leaves as they
    are or, given a number of `periods`, those after so many from no assets. The rest puts a mistake in: `scale` into the rule, another
    `R` into the transition, the `last_state` in the place of the period's own, or that some `lose` all they have."""
    moves, income, R = np.array(chain["transitions"]), of["w"] * np.array(chain["labor"]), R or 1 + of["r"]
    states, n = len(moves), len(points)
    m = R * points + income[:, None]
    c = np.stack([scale * np.interp(row, x, y) for row, (x, y) in zip(m, rule)])
    a = m - c
    low = np.clip(np.searchsorted(points, a, side="right") - 1, 0, n - 2)
    up = np.clip((a - points[low]) / (points[low + 1] - points[low]), 0, 1)
    one, (i, j) = np.zeros((states, n, n)), np.indices(a.shape)               # from each point of a state to each point
    one[i, j, low], one[i, j, low + 1] = (1 - lose) * (1 - up), (1 - lose) * up
    one[:, :, 0] += lose
    T = np.einsum("st,tjk->sjtk" if last_state else "st,sjk->sjtk", moves, one).reshape(2 * (states * n,))
    if periods is None:
        share = np.linalg.solve(np.eye(states * n) - T.T + 1, np.ones(states * n))
    else:
        share = np.zeros(states * n)
        share[::n] = np.linalg.matrix_power(moves, 500)[0]
        for _ in range(periods):
            share = share @ T
    k, z = np.broadcast_to(points, a.shape), np.broadcast_to(np.array(chain["log_labor"])[:, None], a.shape)
    return {"k": k.ravel(), "z": z.ravel(), "m": m.ravel(), "c[~]": c.ravel(), "a": a.ravel()}, np.maximum(share, 0)


def a_population(folder, samples, weights, name="first", measure="probability", chain=CHAIN):
    """A run of a simulation from the folder's solution `first`, in the forms the package and an executor write, with the weights as given."""
    problem = json.loads((folder / "solutions/first/problem.json").read_text(encoding="utf-8"))
    problem["solution"] = {"name": "first", "settingized_sha256": "the solution"}
    problem["attached"] = [{"handler": "a.population", "settings": {"tolerance": 1e-12, **({"incomes": chain} if chain else {})}}]
    run = folder / "simulations" / name
    run.mkdir(parents=True, exist_ok=True)
    (run / "problem.json").write_text(json.dumps(problem, ensure_ascii=False), encoding="utf-8")
    weights = weights if isinstance(weights, str) else weights.tolist()
    held = {q: {"time": 1, "measure": measure, "values": v.tolist(), "weights": weights} for q, v in samples.items()}
    (run / "simulation.json").write_text(json.dumps({"form": trellis_sample.SAMPLE_FORM, "solution": "first",
                                                     "periods": [{"stages": {"x": {"samples": held}}}]}), encoding="utf-8")
    return run


def failing(answer):
    return [s.get("equation") or s["statement"] for s in (*answer["equations"], *answer["statements"]) if s["holds"] is False]


def off(answer, *lines):
    return [next(s.get("found") for s in answer["statements"] if s["statement"] == line) for line in lines]


# Right populations -------------------------------------------------------------------------------------------------------

def test_a_population_of_a_stage_that_states_the_paper_s_own_limit_gets_the_same_answer(tmp_path):
    answers = []
    for name, of in (("one", OF), ("other", as_in_the_paper(**{k: v for k, v in OF.items() if k != "a_min"}))):
        folder, rule = solution(tmp_path / name, of)
        answers.append(trellis_population.hold(a_population(folder, *computed(rule, of=of)), 1e-6))
        del answers[-1]["digests"]
    assert answers[0] == answers[1] and answers[0]["verdict"] == "holds"


@pytest.mark.parametrize("a_min", [0.0, -1.0])
def test_a_right_population_holds(tmp_path, a_min):
    of = {**OF, "a_min": a_min}
    folder, rule = solution(tmp_path, of)
    samples, shares = computed(rule, of=of, points=POINTS + a_min)
    answer = trellis_population.hold(a_population(folder, samples, shares), 1e-9)
    assert answer["verdict"] == "holds" and trellis_population.passes(answer) and failing(answer) == []
    assert tuple(e["equation"] for e in answer["equations"]) == EQUATIONS and max(e["missed_by"] for e in answer["equations"]) < 1e-13
    assert tuple(s["statement"] for s in answer["statements"]) == LINES and max(off(answer, *LINES)) < 1e-10
    mean = answer["mean_assets"]
    assert mean["in_the_run"] == pytest.approx(shares @ samples["k"], rel=1e-10) and mean["on_its_own_points"] == pytest.approx(mean["in_the_run"], rel=1e-10)
    # What these 160 points cost, and what the solution's 200 do: neither is a mistake of the population.
    many, true = mean["under_the_stored_rule"], mean["under_the_core_s_own"]
    assert 1e-3 < mean["in_the_run"] - many["mean"] < 5e-3 and 1e-3 < many["mean"] - true["mean"] < 6e-3 and many["known_to"] < 1e-4 > true["known_to"]
    assert [*trellis_experiment.means_in(answer).values()] == [mean["in_the_run"], many["mean"], true["mean"], None]


@pytest.mark.parametrize("how, fails", [
    ({"last_state": True}, [BRING, SPREAD]),                                  # who brings what is wrong, and what all bring is not
    ({"periods": 40}, [BRING, SPREAD, MEAN]),
    ({"lose": 0.01}, [BRING, SPREAD, MEAN]),
    ({"R": 1.03}, [TRANSITION, SPREAD, MEAN]),
    ({"scale": 0.99}, [RULE, SPREAD, MEAN]),
    ({"scale": 1.01}, [RULE, LIMIT, SPREAD, MEAN]),
    ({"chain": {**CHAIN, "transitions": turned(np.array(CHAIN["transitions"]))}}, [SHARES, BRING, SPREAD, MEAN]),
    ({"points": POINTS / 10}, [REACH]),
    ({"points": POINTS + 0.3}, [REACH])])
def test_a_mistake_fails_where_it_shows(solved, how, fails):
    folder, rule = solved
    answer = trellis_population.hold(a_population(folder, *computed(rule, **how)), 1e-6)
    assert answer["verdict"] == "fails" and failing(answer) == fails and not trellis_population.passes(answer)


def test_a_small_change_from_one_period_to_the_next_is_no_small_distance(solved):
    """Why the population is held to the one that no longer changes, and not to how little it changes."""
    folder, rule = solved
    (samples, shares), (_, later) = (computed(rule, periods=n) for n in (150, 151))
    change = np.abs(later - shares).max()
    answer = trellis_population.hold(a_population(folder, samples, shares), 1e-6)
    assert change < 3e-8 and failing(answer) == [SPREAD, MEAN] and off(answer, MEAN)[0] > 500 * change


def test_points_that_end_too_low_are_judged_by_where_its_households_would_be_and_not_by_what_one_period_loses(tmp_path):
    """At the values of Aiyagari's baseline, with points up to 20, where one household in seven hundred stands."""
    of, points = BASELINE, POINTS / 3
    chain = the_chain(of)
    folder, rule = solution(tmp_path, of, chain, top=400.0)
    far = np.append(points, np.linspace(points[-1], 100, 250)[1:])
    (samples, shares), (more, whole) = (computed(rule, chain, of, at) for at in (points, far))
    spent, rich = shares @ samples["c[~]"], samples["k"] == points[-1]
    lost = shares @ np.maximum(samples["a"] - points[-1], 0) / spent
    assert 1 / 750 < shares[rich].sum() < 1 / 650 and 1 / 6500 < lost < 1 / 5500 and shares @ samples["k"] == pytest.approx(0.982 * (whole @ more["k"]), rel=1e-3)
    answer = trellis_population.hold(a_population(folder, samples, shares, chain=chain), 1e-3)
    assert failing(answer) == [REACH] and off(answer, REACH)[0] == pytest.approx((whole @ more["k"] - shares @ samples["k"]) / spent, rel=2e-2) and off(answer, REACH)[0] > 400 * lost


def test_what_some_would_gain_makes_up_for_nothing_that_others_would_lose(solved):
    """On points from 0.5 to 3, where some would bring less and others more, and the mean says little of either."""
    folder, rule = solved
    samples, shares = computed(rule, points=0.5 + 2.5 * np.linspace(0, 1, 160) ** 2)
    answer = trellis_population.hold(a_population(folder, samples, shares), 5e-3)
    mean, spent = answer["mean_assets"], shares @ samples["c[~]"]
    assert failing(answer) == [REACH] and off(answer, REACH)[0] == pytest.approx(0.163, abs=1e-3)
    assert abs(mean["in_the_run"] - mean["under_the_stored_rule"]["mean"]) / spent < 3e-3


def test_what_a_run_s_points_cost_shows_in_the_means_and_fails_nothing(tmp_path):
    """At the same values, with 401 points up to 60: evenly spaced, and closer together toward the least assets."""
    chain = the_chain(BASELINE)
    folder, rule = solution(tmp_path, BASELINE, chain, top=400.0)
    for spread, too_high in ((np.linspace(0, 1, 401), 0.008), (np.linspace(0, 1, 401) ** 2, 0.003)):
        answer = trellis_population.hold(a_population(folder, *computed(rule, chain, BASELINE, 60 * spread), chain=chain), 1e-6)
        mean = answer["mean_assets"]
        assert answer["verdict"] == "holds" and mean["in_the_run"] / mean["under_the_stored_rule"]["mean"] - 1 == pytest.approx(too_high, abs=5e-4)


def test_no_points_hold_households_who_save_without_end(tmp_path):
    of = {**VALUES, "r": 0.043}                                              # beyond the rate at which they discount
    folder, rule = solution(tmp_path, of)
    answer = trellis_population.hold(a_population(folder, *computed(rule, of=of)), 1e-3)
    assert failing(answer) == [REACH] and "save without end" in "\n".join(trellis_population.table(answer))
    assert off(answer, REACH)[0] > 0 and "under_the_stored_rule" not in answer["mean_assets"]


@pytest.mark.parametrize("change", [
    lambda chain: {**chain, "labor": [labor + 1e-6 for labor in chain["labor"]]}, lambda chain: the_chain(OF, states=7),
    lambda chain: {**chain, "transitions": the_chain({**OF, "ρ": 0.61}, states=5)["transitions"]}])
def test_another_chain_in_the_settings_is_seen_beside_the_solution_s(solved, change):
    folder, rule = solved
    answer = trellis_population.hold(a_population(folder, *computed(rule), chain=change(CHAIN)))
    assert answer["verdict"] == "fails" and failing(answer) == [SAME_CHAIN]


def test_savings_that_are_not_what_is_left_fail(solved):
    folder, rule = solved
    samples, shares = computed(rule)
    answer = trellis_population.hold(a_population(folder, {**samples, "a": samples["a"] + 1e-3}, shares))
    assert answer["verdict"] == "fails" and failing(answer) == [BUDGET]


def test_shares_that_do_not_sum_to_one_fail(solved):
    folder, rule = solved
    samples, shares = computed(rule)
    answer = trellis_population.hold(a_population(folder, samples, 0.9 * shares))
    assert answer["verdict"] == "fails" and failing(answer) == [WHOLE] and off(answer, WHOLE)[0] == pytest.approx(0.1)


# What can't be judged ----------------------------------------------------------------------------------------------------

def test_what_the_run_does_not_say_is_not_judged(solved):
    folder, rule = solved
    samples, shares = computed(rule)
    without_a_chain = trellis_population.hold(a_population(folder, samples, shares, chain=None))
    assert without_a_chain["verdict"] == "holds" and without_a_chain["statements"][0]["not_asked"] == "the simulation's settings hold no chain that is recognized"
    assert "not asked  its chain is the one" in "\n".join(trellis_population.table(without_a_chain))
    del samples["a"]
    without_savings = trellis_population.hold(a_population(folder, samples, shares))
    assert without_savings["verdict"] == "holds" and [e["not_asked"] for e in without_savings["equations"] if e["holds"] is None] == ["the run stores no a"]


def test_a_rule_that_says_nothing_of_some_households_judges_no_population(tmp_path):
    folder, rule = solution(tmp_path)

    def cut(stored):
        for part in stored["periods"][0]["stages"]["x"]["functions"]["c[~]"]["each"]:
            last = int(np.searchsorted(part["x"], 4.0))
            part.update(x=part["x"][:last], y=part["y"][:last], above="undefined")
    edited(folder / "solutions/first", "solution.json", cut)
    answer = trellis_population.hold(a_population(folder, *computed(rule)))
    assert answer["verdict"] == "not judged" and failing(answer) == []
    assert answer["equations"][0]["not_asked"] == "a household's resources are where the rule is not stored"
    why = {s["statement"]: s.get("not_asked", "") for s in answer["statements"]}
    assert why[REACH] == why[SPREAD] == why[MEAN] and why[MEAN].startswith("the stored rule says nothing of the resources that 0.") and why[BRING] == ""
    assert "under_the_stored_rule" not in answer["mean_assets"] and "under_the_core_s_own" in answer["mean_assets"]


@pytest.mark.parametrize("change, why", [
    (lambda s, w: (s, w, "permanent-income-neutral"), "each household counts by its share alone"),
    (lambda s, w: ({**s, "k": s["k"] + 1e-6 * np.arange(len(w))}, "equal"), "can't say what chance allows them"),
    (lambda s, w: ({q: v[1:] for q, v in s.items()}, w[1:]), "no share for each pair of a value of z and a point of k"),
    (lambda s, w: ({**s, "z": np.exp(s["z"])}, w), "z = 1.82212, which the chain of the solution does not have"),
    (lambda s, w: ({**s, "c[~]": np.where(np.arange(len(w)) == 7, 0.0, s["c[~]"])}, w), "the agent 7 consumes 0, and every household of this model"),
    (lambda s, w: ({q: v for q, v in s.items() if q != "z"}, w), "the simulation holds no k or no z or no m or no")])
def test_another_kind_of_population_is_refused_with_the_reason(solved, change, why):
    folder, rule = solved
    samples, weights, *measure = change(*computed(rule))
    with pytest.raises(Unread) as refused:
        trellis_population.hold(a_population(folder, samples, weights, "refused", *measure))
    assert why in str(refused.value)


def test_a_solution_whose_settings_show_no_chain_says_nothing_of_how_its_households_move(tmp_path):
    folder, rule = solution(tmp_path)
    edited(folder / "solutions/first", "problem.json", lambda p: p["attached"][0]["settings"].pop("incomes"))
    with pytest.raises(Unread, match="nothing says how its households move"):
        trellis_population.hold(a_population(folder, *computed(rule)))


# The command -------------------------------------------------------------------------------------------------------------

def test_the_command_takes_such_a_population_and_writes_its_answer_beside_the_run(solved, capsys):
    folder, rule = solved
    run, few = (a_population(folder, *computed(rule, periods=periods), name) for periods, name in ((None, "asked"), (40, "few periods")))
    assert trellis_theory.asked_of(trellis.SIMULATION, run) is trellis_population
    assert runner.main(["trellis-theory", str(run)]) == 0
    said = capsys.readouterr().out
    assert said.count("at most 1e-06 asked") == len(EQUATIONS) and "FAILS" not in said and "?" not in said and trellis_population.SAYS["holds"] in said
    assert ("The mean of the assets that they bring: 1.267159 in the run, 0.24% above the 1.264093; 1.267159 on its own points, once nothing changes; "
            "1.264093 ± 6e-06 without points, under the stored rule; 1.259847 ± 6e-06 under the core's own solution on that chain") in said
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["form"] == trellis_population.FORM and answer["verdict"] == "holds" and answer["solution"] == "first"
    assert answer["digests"]["simulation.json"] == trellis.sha256_file(run / "simulation.json") and answer["digests"]["the solution's"]
    assert runner.main(["trellis-theory", str(run), str(few)]) == 1 and "FAILS  they bring as much on average" in capsys.readouterr().out
    assert runner.main(["trellis-theory", "--equations-within", "0.05", str(few)]) == 0


def test_a_record_s_words_for_such_a_population(solved):
    folder, rule = solved
    samples, shares = computed(rule, periods=40)
    ask = {"equations_within": 1e-6}
    said = trellis_theory.recorded(a_population(folder, samples, shares), trellis.SIMULATION, ask, folder)
    assert set(said) == {"test", "checked_by", "verdict", "equations", "fails", "not_judged"} and said["test"] == ask
    assert (said["verdict"], said["fails"], said["not_judged"]) == ("fails", [BRING, SPREAD, MEAN], [])
    said = trellis_theory.recorded(a_population(folder, samples, shares, measure="permanent-income-neutral"), trellis.SIMULATION, ask, folder)
    assert said["verdict"] is None and "each household counts by its share alone" in said["refused"]
