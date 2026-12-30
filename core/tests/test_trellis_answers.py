"""Whether two toolkits' stored solutions are the same answer (trellis_answers.py): the rule, and what is found of each kind of household
that it reads. The runs are written here, with solutions found on few points, as a toolkit would find them."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
import test_stage_lines
import test_trellis_persistent
import test_trellis_theory

from wg1core import population, stage_lines, trellis_answers, trellis_theory
from wg1core.trellis_answers import TWICE, Choice, Unread, furthest, known, limit, same

HUGGETT, held = test_stage_lines.HUGGETT, test_stage_lines.held


# The rule ---------------------------------------------------------------------------------------------------------------

def on_all(*numbers, cost=0.0):
    return [(n + cost, n) for n in numbers]


def test_a_toolkit_s_answer_is_the_limit_to_which_its_runs_go():
    to, within, steady = limit(on_all(*(2 + 0.25**i for i in range(4)), cost=1e-6))
    assert to == pytest.approx(2, abs=1e-12) and within == pytest.approx(0.75 * 0.25**2) and steady     # the last step
    to, within, steady = limit(on_all(3.0, 2.8, 2.64))                      # what is still to come is more than the last step
    assert (to, within, steady) == (pytest.approx(2.64 - 0.16 * 4), pytest.approx(0.16 * 4), True)


@pytest.mark.parametrize("numbers, steady", [
    ((1.0, 1.1, 1.05), False), ((1.0, 1.1, 1.3), False), ((1.0, 1.1, 1.1), False), ((math.inf, 1.1, 1.05), False), ((1.0, 1.1, math.inf), False),
    ((1.0, 1.1), None), ((1.0,), None), ((1.0, math.nan, 1.1), None), ((math.inf,) * 3, None)])
def test_where_runs_do_not_go_steadily_or_are_too_few_their_limit_is_not_known(numbers, steady):
    to, within, said = limit(on_all(*numbers))
    assert said is steady and within is None and (to == numbers[-1])


def test_runs_that_move_by_less_than_the_points_of_a_population_cost_are_at_their_limit():
    assert limit(on_all(1.0, 1.0 + 1e-9, 1.0 - 1e-9, cost=1e-6)) == (1.0 - 1e-9, pytest.approx(1e-6), True)


def test_two_answers_are_the_same_where_they_differ_by_no_more_than_both_are_known_within():
    assert same((1.0, 0.1, True), (1.25, 0.2, True)) == {"apart": 0.25, "allowed": pytest.approx(0.3), "holds": True}
    assert same((1.0, 0.1, True), (1.35, 0.2, True))["holds"] is False
    assert same((1.0, None, False), (1.0, 0.2, True))["holds"] is None      # no verdict
    assert same((math.nan, None, None), (1.0, 0.2, True))["holds"] is None
    assert same((math.inf, None, None), (1.0, 0.2, True))["holds"] is False   # the households of one save without end, and the other's don't
    assert same((math.inf, None, None), (math.inf, None, None))["holds"] is None
    assert known(on_all(1.0, 1.1)) == (1.1, pytest.approx(0.1), True)


def test_the_largest_difference_of_two_rules_is_found_between_their_points_and_where_households_are():
    def a_choice(x, y, state=0.5):
        return Choice(np.array([state]), [np.array(x)], lambda _, m: np.interp(m, x, y, right=np.nan))
    one, other = a_choice([0.0, 4.0], [0.0, 4.0]), a_choice([0.0, 2.0, 4.0], [0.0, 2.0, 5.0])
    assert furthest(one, one) == {"share": 0.0, "at": 0.0, "given": 0.5}
    assert furthest(one, other) == {"share": pytest.approx(0.2), "at": 4.0, "given": 0.5}
    assert furthest(one, other, np.array([3.0])) == {"share": 0.0, "at": 0.0, "given": 0.5}               # nobody comes to where they differ
    waves = Choice(np.array([0.5]), [np.array([0.0, 2.0, 4.0])], lambda _, m: m + 0.1 * np.sin(np.pi * m / 2))
    assert furthest(one, waves) == {"share": pytest.approx(0.1 / 1.1), "at": 1.0, "given": 0.5}          # the same at each point of both
    assert furthest(one, a_choice([0.0, 4.0], [0.0, 4.0], state=0.6)) is None
    assert furthest(one, a_choice([5.0, 6.0], [5.0, 6.0])) is None


# What is found of a household ---------------------------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def few_points(monkeypatch):
    """So that the tests are quick: what is held here holds on few points too."""
    monkeypatch.setattr(population, "POINTS", 601)
    monkeypatch.setattr(stage_lines, "POINTS", 200)
    monkeypatch.setattr(trellis_answers, "GOALS", (1e-4, 1e-5))


def a_run(folder, name, functions, problem=None, form=trellis_theory.SOLUTION_FORMS[0]):
    run = folder / "solutions" / name
    run.mkdir(parents=True)
    (run / "solution.json").write_text(json.dumps({"form": form, "periods": [{"stages": {"x": {"functions": functions}}}]}), encoding="utf-8")
    (run / "problem.json").write_text(json.dumps({"form": trellis_theory.PROBLEM_FORMS[-1], **(problem or {
        "periods": [{"stages": {"x": {}}, "stationary": {"s": "k", "e_s": "e_k"}}]})}), encoding="utf-8")
    return run


def on_a_chain(rules, above="extend", more=1.0):
    return {"c[~]": {"coordinate": "m", "given": "e_d", "each": [
        {"e_d": z, "form": "linear-interpolation", "x": x.tolist(), "y": (more * y).tolist(), "below": "undefined", "above": above}
        for z, (x, y) in zip((0.1, 1.0), rules)]}}


@pytest.fixture(scope="module")
def solved():
    """Huggett's household as two toolkits would find it, whose points reach to 20 and to 30, each on 100, 200 and 400 of them."""
    stage = stage_lines.stage_of(held(HUGGETT))
    return {(top, count): stage.solve(count, top) for top in (20.0, 30.0) for count in (100, 200, 400)}


def asked(folder, runs, lines=lambda: held(HUGGETT)):
    return trellis_answers.answers({name: folder / "solutions" / name for name in runs}, lines)


def test_two_toolkits_that_solve_a_stage_known_by_its_lines_give_the_same_answer(tmp_path, solved):
    for (top, count), rules in solved.items():
        a_run(tmp_path, f"{top:g}-{count}", on_a_chain(rules))
    got = asked(tmp_path, [f"{top:g}-{count}" for top, count in solved])
    assert got.by == "the mean of s in the population" and got.choice == "c[~]" and got.why == {} and got.own == "of the lines of the stage itself"
    ends = [limit([got.found[f"{top:g}-{count}"] for count in (100, 200, 400)]) for top in (20.0, 30.0)] + [known([got.found[k] for k in TWICE])]
    assert all(steady for *_, steady in ends) and all(same(a, b)["holds"] for a in ends for b in ends)
    assert ends[2][0] == pytest.approx(0.8694, abs=0.02) and 6 < got.up_to[1] < 9     # as the core's bounded solution has it
    assert furthest(got.chosen["20-400"], got.chosen[TWICE[1]], got.up_to)["share"] < 0.01


def test_a_mistake_that_every_toolkit_makes_shows_beside_the_stage_s_own_solution(tmp_path, solved):
    """One percent more of the choice: the toolkits agree, and their households hold a third less than the stage's own."""
    for (top, count), rules in solved.items():
        a_run(tmp_path, f"{top:g}-{count}", on_a_chain(rules, more=1.01))
    got = asked(tmp_path, [f"{top:g}-{count}" for top, count in solved])
    one, other = (limit([got.found[f"{top:g}-{count}"] for count in (100, 200, 400)]) for top in (20.0, 30.0))
    own = known([got.found[k] for k in TWICE])
    assert same(one, other)["holds"] and same(one, own)["holds"] is False and one[0] < 0.75 * own[0]


def test_a_run_that_says_nothing_of_what_households_have_gives_no_number_and_one_that_saves_without_end_an_infinite_one(tmp_path, solved):
    rules = solved[20.0, 100]
    low = [(x[x < 2.0], y[x < 2.0]) for x, y in rules]
    a_run(tmp_path, "low", on_a_chain(low, above="undefined"))
    a_run(tmp_path, "saves", on_a_chain([(x, np.minimum(y, 0.2)) for x, y in rules]))
    a_run(tmp_path, "right", on_a_chain(rules))
    got = asked(tmp_path, ["low", "saves", "right"])
    assert math.isnan(got.found["low"][1]) and got.why["low"].startswith("it stores nothing for the resources that 0.")
    assert got.found["saves"] == (math.inf, math.inf) and got.why["saves"] == trellis_answers.NO_END
    assert got.found["right"][1] == pytest.approx(0.9, abs=0.05) and set(got.why) == {"low", "saves"}


def test_a_run_in_a_form_that_is_not_read_is_not_judged_by_the_lines_either(tmp_path, solved):
    a_run(tmp_path, "right", on_a_chain(solved[20.0, 100]))
    a_run(tmp_path, "to-come", on_a_chain(solved[20.0, 100]), form="a form to come")
    with pytest.raises(Unread, match="; and by the stage's lines, .*in the form 'a form to come', which this check does not read"):
        asked(tmp_path, ["right", "to-come"])


def test_what_a_run_must_store_for_the_lines_to_judge_it(tmp_path, solved):
    rules = solved[20.0, 100]
    a_run(tmp_path, "other-name", {"d[~]": on_a_chain(rules)["c[~]"]})
    a_run(tmp_path, "other-states", on_a_chain(rules) | {"c[~]": {**on_a_chain(rules)["c[~]"], "each": on_a_chain(rules)["c[~]"]["each"][:1]}})
    a_run(tmp_path, "right", on_a_chain(rules))
    for name, said in (("other-name", r"stores c\[~\] in no one place"), ("other-states", r"stores c\[~\] at other values of its second")):
        with pytest.raises(Unread, match=f"; and by the stage's lines, {name} {said}"):
            asked(tmp_path, ["right", name])

    def none():
        raise Unread("nobody has them")
    with pytest.raises(Unread, match="and by the stage's lines, nobody has them"):
        asked(tmp_path, ["right"], none)


def test_where_the_stage_s_lines_are_read_and_not_solved_the_runs_are_judged_without_them(tmp_path, solved, monkeypatch):
    a_run(tmp_path, "right", on_a_chain(solved[20.0, 100]))
    monkeypatch.setattr(stage_lines, "TURNS", 5)
    got = asked(tmp_path, ["right"])
    assert got.own == "none, since the stage's own lines are not solved here: the household's choice does not settle in 5 periods"
    assert [*got.found] == ["right"] and got.found["right"][1] == pytest.approx(0.9, abs=0.05)


VALUES = {**test_trellis_persistent.VALUES, "r": 0.02}


@pytest.mark.parametrize("states", [(5, 5), (5, 3)])
def test_a_household_with_persistent_income_is_judged_on_the_runs_own_chain(tmp_path, states):
    """The stage's income is an AR(1), and each run holds the chain that it put in its place. Where these differ, so do the households that
    the runs solve for, and no one solution of the core's own stands beside them."""
    counts = (40, 80, 160)
    for toolkit, n in zip(("one", "other"), states):
        chain = test_trellis_persistent.the_chain(VALUES, states=n)
        for count in counts:
            test_trellis_persistent.a_run(tmp_path, test_trellis_persistent.egm(VALUES, chain, count, top=40.0 if toolkit == "one" else 60.0),
                                          VALUES, chain, name=f"{toolkit}-{count}")
    got = asked(tmp_path, [f"{toolkit}-{count}" for toolkit in ("one", "other") for count in counts], None)
    assert got.by == "the mean of a in the population" and got.choice == "c[~]" and got.why == {}
    one, other = (limit([got.found[f"{toolkit}-{count}"] for count in counts]) for toolkit in ("one", "other"))
    assert one[2] and other[2]
    if states == (5, 5):
        assert got.own == "of the same household with the runs' own chain"
        assert all(same(a, b)["holds"] for a in (one, other) for b in (one, other, known([got.found[k] for k in TWICE])))
    else:
        assert got.own == "none, since the runs have different chains" and TWICE[0] not in got.found
        assert same(one, other)["holds"] is False


def test_the_core_s_own_solution_stands_beside_the_runs_only_where_it_is_known_to_be_near_the_true_one(tmp_path, monkeypatch):
    test_trellis_theory.a_run(tmp_path)
    solve, near = trellis_answers.buffer_stock.solve, 2 * trellis_answers.GOALS[0]
    monkeypatch.setattr(trellis_answers.buffer_stock, "solve", lambda p, goal: (solve(p, goal)[0], near))
    got = asked(tmp_path, ["first"], None)
    assert got.own == "none, since none was found that is known to be near the true one" and [*got.found] == [*got.chosen] == ["first"]


def test_a_buffer_stock_household_is_judged_by_the_assets_that_it_expects_to_keep(tmp_path):
    p, pairs = test_trellis_theory.a_problem(), test_trellis_theory.pairs_of("restrained")
    counts = (30, 60, 120)
    for toolkit, top in (("one", 20.0), ("other", 40.0)):
        for count in counts:
            test_trellis_theory.a_run(tmp_path, functions=test_trellis_theory.egm(p, pairs, count, top), name=f"{toolkit}-{count}")
    names = [f"{toolkit}-{count}" for toolkit in ("one", "other") for count in counts]
    got = asked(tmp_path, names, None)
    assert got.by.startswith("k̄, the assets") and got.own == "of the same household with the runs' own nodes" and len(got.up_to) == 1
    one, other = (limit([got.found[f"{toolkit}-{count}"] for count in counts]) for toolkit in ("one", "other"))
    own = known([got.found[k] for k in TWICE])
    assert all(same(a, b)["holds"] for a in (one, other) for b in (one, other, own)) and own[1] < 1e-6

    # k̄ is where a household that draws both shocks from their distributions, and follows the rule, keeps on average what it came with
    rng, k = np.random.default_rng(5), own[0]
    logs = [test_trellis_theory.MU + test_trellis_theory.S * z[np.abs(z) < test_trellis_theory.CUT][:400_000] for z in rng.standard_normal((2, 420_000))]
    m = p.R / p.G * k / np.exp(logs[0]) + np.exp(logs[1])
    kept = m - got.chosen[TWICE[1]].of(0, m)
    assert np.mean(kept) == pytest.approx(k, abs=4 * np.std(kept) / math.sqrt(len(kept)))

    functions = test_trellis_theory.egm(p, pairs, 120)
    test_trellis_theory.a_run(tmp_path, functions=functions | {"c[~]": (functions["c[~]"][0], 1.001 * functions["c[~]"][1])}, name="spends-more")
    test_trellis_theory.a_run(tmp_path, functions=test_trellis_theory.egm(p, pairs, 120, growth=False), name="without-growth")
    got = asked(tmp_path, [*names, "spends-more", "without-growth"], None)
    assert k - got.found["spends-more"][1] > 10 * (one[1] + own[1])           # a thousandth more is seen
    assert math.isnan(got.found["without-growth"][1]) and got.why["without-growth"].startswith("there are no assets that its household expects")
