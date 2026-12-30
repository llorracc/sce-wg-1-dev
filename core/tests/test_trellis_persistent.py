"""A stored solution of a household with persistent income held to the theory, `wg1core trellis-theory` (trellis_persistent.py).

The command is tried on a trellis folder made here, whose solutions come from an endogenous grid method written for these tests alone:
right ones, with either of the two chains the check knows, and wrong ones, each of which must fail where its mistake is and
nowhere else. What the solutions are held to is tried in test_persistent_income.py."""

from __future__ import annotations

import hashlib
import json
import math
from types import SimpleNamespace

import numpy as np
import pytest

from test_trellis_theory import edited, failing, through_marginal_utility, unlike
from wg1core import canonical, runner, trellis, trellis_persistent, trellis_theory
from wg1core.buffer_stock import Unread
from wg1core.persistent_income import CHAINS, Parameters, stationary

VALUES = {"β": 0.96, "μ": 3.0, "r": 0.04, "w": 1.18, "ρ": 0.6, "σ": 0.2, "a_min": 0.0}
CHAIN = ("tauchen", 7, 3.0)
GIVEN = {"c[~]": ("m", "z"), "D_{a}V[>]": ("a", "z_a"), "D_{k}V[<]": ("k", "z_k")}
EQUATIONS = ("u′(c) = β D_{a}V[>], and at least that where the constraint binds",
             "D_{k}V[<] = E[(1 + r) u′(c)], with the run's chain in the place of the AR(1)", "D_{a}V[>] = D_{k}V[<] at k = a and z_k = z_a")
THE_CHAIN, THE_LABOR = ("the chain is the one that Tauchen's method gives for its number of states",
                        "the labor endowments are ℓ(z) at the chain's values of z, or these divided by their mean")


def stage_text(limit="a_min"):
    lines = {**trellis_persistent.EQUATIONS, **trellis_persistent.WRITTEN[limit]}
    return "# a stage\n@stage: x\n" + "".join(f"    {line}    :: [id=x]\n" for line in lines.values())


def as_in_the_paper(**other):
    """The household's values where its stage states Aiyagari's own limit on borrowing, with ϕ as the stage's line for it gives it."""
    of = {**{k: v for k, v in VALUES.items() if k != "a_min"}, "b": 0.0, "ℓ_min": 0.0, **other}
    return {"ϕ": min(of["b"], of["w"] * of["ℓ_min"] / of["r"]) if of["r"] > 0 else of["b"], **of}


def the_chain(of=VALUES, method="tauchen", states=7, bound=3.0, divided=True):
    """What a run's setting holds of its chain."""
    z, moves = CHAINS[method](of["ρ"], of["σ"], states, bound)
    labor = np.exp(z - of["σ"] ** 2 / 2)
    labor = labor / (stationary(moves) @ labor) if divided else labor
    return {"discretization": method, "states": states, "bound": bound, "log_labor": z.tolist(), "labor": labor.tolist(), "transitions": moves.tolist()}


def egm(of=VALUES, chain=None, count=150, top=60.0, growth=1.0):
    """The endogenous grid method on a chain, with straight lines between its points and past the last: what it stores of each function,
    a pair of lists for each state. With `growth` other than one a translator's mistake is in the marginal value on arrival."""
    chain = chain or the_chain(of)
    R, a_min, mu = 1 + of["r"], of["a_min"] if "a_min" in of else -of["ϕ"], of["μ"]
    income, moves = of["w"] * np.array(chain["labor"]), np.array(chain["transitions"])
    a = a_min + np.append(0.0, np.geomspace(1e-5, top, count))
    m, c = np.tile([a_min, a_min + 1], (len(income), 1)), np.tile([0.0, 0.5], (len(income), 1))

    def value():
        ahead = []
        for x, y, more in zip(m, c, income):
            at = R * a + more
            ahead.append(np.where(at > x[-1], y[-1] + (y[-1] - y[-2]) / (x[-1] - x[-2]) * (at - x[-1]), np.interp(at, x, y)))
        return growth * R * moves @ np.array(ahead) ** -mu

    for _ in range(2000):
        ending = value()
        new = (of["β"] * ending) ** (-1 / mu)
        settled = c.shape[1] > 2 and np.abs(new / c[:, 1:] - 1).max() < 1e-13
        c, m = np.insert(new, 0, 0.0, axis=1), np.insert(a + new, 0, a_min, axis=1)
        if settled:
            break
    arriving = value()
    return {"c[~]": [*zip(m, c)], "D_{a}V[>]": [(a, row) for row in ending], "D_{k}V[<]": [(a, row) for row in arriving]}


def a_run(folder, functions=None, of=VALUES, chain=None, name="first", settings=None):
    """A trellis folder with one run, in the forms the package and an executor write. Its settings hold the chain it was solved with
    under a name of their own, unless `settings` are given."""
    chain = chain or the_chain(of)
    functions = functions or egm(of, chain)
    (folder / "stages").mkdir(parents=True, exist_ok=True)
    (folder / "stages" / "x.bl").write_text(stage_text("a_min" if "a_min" in of else "ϕ"), encoding="utf-8")
    run = folder / "solutions" / name
    run.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256((folder / "stages" / "x.bl").read_bytes()).hexdigest()
    problem = {"form": trellis_theory.PROBLEM_FORMS[1], "parameterization": "p", "digests": {"files": {"stages/x.bl": digest}},
               "periods": [{"stages": {"x": {"parameters": of, "distributions": {}}}, "stationary": {"a": "k", "z_a": "z_k"}}],
               "attached": [{"handler": "a.routine", "settings": {"tolerance": 1e-8, "incomes": chain} if settings is None else settings}]}
    stored = {f: {"coordinate": GIVEN[f][0], "given": GIVEN[f][1], "each": [
        {GIVEN[f][1]: z, "form": "linear-interpolation", "x": np.asarray(x).tolist(), "y": np.asarray(y).tolist(), "below": "undefined", "above": "extend"}
        for z, (x, y) in zip(chain["log_labor"], parts)]} for f, parts in functions.items()}
    (run / "problem.json").write_text(json.dumps(problem, ensure_ascii=False), encoding="utf-8")
    (run / "solution.json").write_text(json.dumps({"form": trellis_theory.SOLUTION_FORMS[0], "parameterization": "p",
                                                   "periods": [{"stages": {"x": {"functions": stored}}}]}), encoding="utf-8")
    return run


@pytest.fixture(scope="module")
def right():
    """What the method gives, and nobody changes it."""
    return egm()


def missed(answer):
    """How much each equation that could be asked is missed by."""
    return {e["equation"]: e["missed_by"] for e in answer["equations"] if "not_asked" not in e}


def amiss(answer):
    """Every line that fails: of the chain, of the theory and of the equations."""
    said = [s["statement"] for s in [*(answer["own_chain"] or {"statements": []})["statements"], *answer["statements"]] if s["holds"] is False]
    return said + [e["equation"] for e in answer["equations"] if e["holds"] is False]


def off(answer, true=False):
    """How far consumption is above and below the module's own, on the run's chain or, where it is the `true` one, with the AR(1)."""
    c = answer["distances"]["from_the_true_solution" if true else "from_the_solution_on_its_own_chain"]["functions"]["c[~]"]
    return c["above"]["share"], c["below"]["share"]


# A right solution --------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("divided", [True, False])
@pytest.mark.parametrize("method, states, bound", [CHAIN, ("rouwenhorst", 5, None)])
def test_a_right_solution_has_every_property_and_misses_no_equation(tmp_path, method, states, bound, divided):
    chain = the_chain(VALUES, method, states, bound, divided)
    answer = trellis_persistent.hold(a_run(tmp_path, egm(chain=chain), chain=chain), 1e-6)
    assert answer["verdict"] == "holds" and amiss(answer) == [] and all(s["holds"] for s in answer["statements"])
    assert set(missed(answer)) == set(EQUATIONS) and max(missed(answer).values()) < 1e-11
    assert all(c["holds"] for c in answer["conditions"].values()) and [*answer["conditions"]] == ["RIC", "AIC", "FHWC", "monotone chain"]
    assert max(off(answer)) < 2e-3 < max(off(answer, true=True))   # this grid costs less than this chain does
    own, true = (answer["distances"][k] for k in ("from_the_solution_on_its_own_chain", "from_the_true_solution"))
    assert own["known_within"] <= 1e-6 and true["known_within"] <= 3e-5 and "under_the_least_resources" in own
    spread = answer["own_chain"]["varies"]
    assert answer["own_chain"]["setting"] == "a.routine: incomes" and answer["own_chain"]["states"] == states
    for what in ("standard deviation of z", "correlation of z with the last period's"):
        near = spread[what]["on_the_chain"] / spread[what]["in_the_ar1"]
        assert near == pytest.approx(1, rel=1e-9) if method == "rouwenhorst" else 1e-3 < abs(near - 1) < 0.1


def test_the_constraint_binds_where_it_does(tmp_path, right):
    """At resources a household can have: for the lowest incomes here, and for none of the higher ones."""
    answer = trellis_persistent.hold(a_run(tmp_path, right))
    stored, own = answer["distances"]["stored"], answer["distances"]["from_the_solution_on_its_own_chain"]
    least = [VALUES["w"] * labor for labor in the_chain()["labor"]]
    assert stored["least_resources"] == pytest.approx(least)
    binds = [m is not None for m in stored["constraint_binds_up_to"]]
    assert binds == [m is not None for m in own["constraint_binds_up_to"]] and binds == sorted(binds, reverse=True) and binds[0] and not binds[-1]
    assert stored["constraint_binds_up_to"][0] == pytest.approx(own["constraint_binds_up_to"][0], rel=2e-3)


def test_marginal_values_stored_through_marginal_utility_are_read_in_every_state(tmp_path, right):
    plain = trellis_persistent.hold(a_run(tmp_path, right), 1e-6)
    held = trellis_persistent.hold(through_marginal_utility(a_run(tmp_path, right, name="through"), "μ", VALUES["μ"]), 1e-6)
    assert plain["verdict"] == held["verdict"] == "holds" and max(missed(held).values()) < 1e-11 and off(plain) == pytest.approx(off(held))
    assert unlike(plain["statements"], held["statements"]) == []
    wrong = trellis_persistent.hold(through_marginal_utility(a_run(tmp_path, right, name="wrong"), "ρ", VALUES["μ"]), 1e-6)
    assert wrong["verdict"] == "fails" and missed(wrong)[EQUATIONS[0]] > 0.1


def test_a_limit_below_zero_has_no_distance_from_the_ar1(tmp_path):
    """Its income can come as near to zero as one likes, so no debt is one that everybody can repay."""
    of = {**VALUES, "a_min": -2.0}
    answer = trellis_persistent.hold(a_run(tmp_path, egm(of), of), 1e-6)
    assert answer["verdict"] == "holds" and answer["owes"] and max(off(answer)) < 2e-3
    assert answer["distances"]["from_the_true_solution"] is None
    assert trellis_theory.recorded(tmp_path / "solutions/first", trellis.SOLUTION, {"equations_within": 1e-6}, tmp_path)["distance"] is None
    assert "  No distance from the true solution, that of the AR(1) itself: its endowment can come as near to zero" in "\n".join(trellis_persistent.table(answer))


# Aiyagari's own limit on borrowing ----------------------------------------------------------------------------------------

def test_a_stage_that_states_the_paper_s_own_limit_gets_the_same_answer(tmp_path, right):
    """At b = 0, as in the paper's table, nobody may owe anything, whichever of the two files says so."""
    one, other = (trellis_persistent.hold(a_run(tmp_path / name, right, of), 1e-6) for name, of in (("one", VALUES), ("other", as_in_the_paper())))
    assert one["verdict"] == other["verdict"] == "holds" and one["digests"].pop("stages/x.bl") != other["digests"].pop("stages/x.bl")
    for answer in (one, other):
        del answer["digests"]["problem.json"]
    assert one == other


def test_at_an_interest_rate_above_zero_nobody_may_owe_whatever_b_is(tmp_path, right):
    """The least endowment is zero, and nobody can pay interest out of that."""
    of = as_in_the_paper(b=2.0)
    assert of["ϕ"] == 0 and trellis_persistent.hold(a_run(tmp_path, right, of), 1e-6)["verdict"] == "holds"
    owing = trellis_persistent.hold(a_run(tmp_path, egm({**VALUES, "a_min": -2.0}), of, name="owing"), 1e-6)
    assert owing["verdict"] == "fails" and "consumption leaves the least assets allowed, or more" in amiss(owing)


@pytest.mark.parametrize("r", [0.0, -0.01])
def test_at_no_interest_rate_above_zero_everybody_may_owe_b(tmp_path, r):
    of = as_in_the_paper(b=1.0, r=r)
    answer = trellis_persistent.hold(a_run(tmp_path, egm(of, count=300), of), 1e-6)
    assert of["ϕ"] == 1 and answer["verdict"] == "holds" and answer["owes"] and max(off(answer)) < 2e-3
    said = "\n".join(trellis_persistent.table(answer))
    assert "No distance from the true solution, that of the AR(1) itself: a household may owe something" in said and "certain to repay" not in said


@pytest.mark.parametrize("r, less_than_the_least", [(0.0, True), (-0.01, True), (-0.05, False)])           # the last without return impatience
def test_a_solution_in_which_nobody_owes_what_they_may_fails(tmp_path, r, less_than_the_least):
    """A household with nothing to its name consumes nothing in it, though it could owe for that."""
    lending = trellis_persistent.hold(a_run(tmp_path, egm({**VALUES, "r": r}), as_in_the_paper(b=1.0, r=r)), 1e-6)
    assert lending["verdict"] == "fails" and amiss(lending) == [
        *["consumption is at least the limiting MPC times the resources above the lowest"] * less_than_the_least,
        "u′(c) = β D_{a}V[>], and at least that where the constraint binds"]
    assert lending["equations"][0]["missed_by"] == 1


@pytest.mark.parametrize("other, says", [
    ({"ℓ_min": 0.1}, "ℓ_min is 0.1, and the labor endowment of a normal z comes as near to zero as one likes"),
    ({"b": 1.0, "ϕ": 1.0}, "holds ϕ = 1, and the stage's line for it gives 0"),
    ({"b": 1.0, "r": -0.01, "ϕ": 0.0}, "holds ϕ = 0, and the stage's line for it gives 1")])
def test_a_limit_that_is_not_the_one_its_own_numbers_set_is_refused(tmp_path, right, other, says):
    with pytest.raises(Unread, match=says):
        trellis_persistent.hold(a_run(tmp_path, right, as_in_the_paper(**other)))


def test_nothing_is_asked_where_nothing_can_be_consumed():
    """What a household there would give for a little more may have no limit, and then its share of nothing is no number."""
    c = np.array([0.0, 0.5, 0.9])
    held = {"form": "linear-interpolation", "below": "undefined", "above": "extend"}
    rule = trellis_theory.Stored("c[~]", {**held, "x": [0.0, 1.0, 2.0], "y": c})
    value = trellis_theory.Stored("D_{a}V[>]", {**held, "x": rule.x - c, "y": 0.96 ** (1 / 3) * c, "through": 3.0})
    run = SimpleNamespace(p=Parameters(0.96, 3.0, 1.04, 0.0), functions={"c[~]": [rule], "D_{a}V[>]": [value]}, z=[0.0], whole=[rule], chain=None)
    assert value.y[0] == math.inf and trellis_persistent.equations(run, 1e-9)[0]["holds"]


# Mistakes ----------------------------------------------------------------------------------------------------------------

def one_probability(moves):
    moves[3, 3], moves[3, 4] = moves[3, 3] - 1e-6, moves[3, 4] + 1e-6
    return moves


def turned(moves):
    return moves.T / moves.T.sum(1, keepdims=True)


@pytest.mark.parametrize("change", [one_probability, lambda moves: the_chain({**VALUES, "ρ": 0.7})["transitions"], turned])
def test_a_wrong_chain_misses_no_equation_and_is_seen_beside_its_method(tmp_path, change):
    """A solution that is right for the chain it was given, which is not the one its method gives."""
    chain = the_chain()
    chain["transitions"] = np.array(change(np.array(chain["transitions"]))).tolist()
    answer = trellis_persistent.hold(a_run(tmp_path, egm(chain=chain), chain=chain), 1e-6)
    assert answer["verdict"] == "fails" and amiss(answer) == [THE_CHAIN] and max(missed(answer).values()) < 1e-11
    assert max(off(answer)) < 2e-3


@pytest.mark.parametrize("mistake", ["one income", "the logarithm's mean left out"])
def test_wrong_labor_endowments_are_seen_beside_the_stage_s(tmp_path, mistake):
    chain = the_chain(divided=False)
    labor = np.array(chain["labor"])
    chain["labor"] = (labor * np.where(np.arange(7) == 2, 1 + 1e-6, 1) if mistake == "one income" else labor * math.exp(0.02)).tolist()
    answer = trellis_persistent.hold(a_run(tmp_path, egm(chain=chain), chain=chain), 1e-6)
    assert amiss(answer) == [THE_LABOR] and max(missed(answer).values()) < 1e-11


def other_way_round(chain):
    return {**chain, "transitions": turned(np.array(chain["transitions"])).tolist()}


@pytest.mark.parametrize("solved, fails, least", [
    (lambda: egm(chain=other_way_round(the_chain())), EQUATIONS[1], 0.1),            # the matrix read by its columns
    (lambda: egm(chain=the_chain(divided=False)), EQUATIONS[1], 1e-3),                 # other endowments than the settings say
    (lambda: egm({**VALUES, "β": 0.955}), EQUATIONS[0], 1e-3),                       # another discount factor
    (lambda: egm(growth=1 / 1.04), EQUATIONS[1], 0.01)])                              # the return left out of the marginal value
def test_a_wrong_translation_misses_an_equation(tmp_path, solved, fails, least):
    answer = trellis_persistent.hold(a_run(tmp_path, solved()), 1e-6)
    assert answer["verdict"] == "fails" and fails in amiss(answer) and missed(answer)[fails] > least
    assert not {THE_CHAIN, THE_LABOR} & set(amiss(answer)) and max(off(answer)) > least / 10


def changed(functions, name, change, states=range(7)):
    return {**functions, name: [change(x.copy(), y.copy()) if i in states else (x, y) for i, (x, y) in enumerate(functions[name])]}


def one_point_lower(x, y):
    y[120] *= 1 - 3e-3
    return x, y


@pytest.mark.parametrize("name, change, states, fails", [
    ("c[~]", lambda x, y: (x, np.minimum(1.02 * y, x)), range(7), ["consumption is at most what it would be under perfect foresight"]),
    ("c[~]", lambda x, y: (x, 1.02 * y), [0], ["consumption leaves the least assets allowed, or more", "the MPC is at most one"]),
    ("c[~]", lambda x, y: (x, 0.99 * y), [0], ["the constraint binds for a household with the lowest income and the least assets"]),
    ("c[~]", one_point_lower, [4], ["the MPC falls as resources grow"]),
    ("c[~]", lambda x, y: (x, 0.96 * y), [6], ["a household with a higher income now does not consume less"]),
    ("D_{a}V[>]", lambda x, y: (x, y[::-1]), [5], ["D_{a}V[>] is positive and falls"]),
    ("D_{k}V[<]", lambda x, y: (x, y - y[-1]), [1], ["D_{k}V[<] is positive and falls"])])
def test_a_wrong_solution_fails_where_it_is_wrong(tmp_path, right, name, change, states, fails):
    answer = trellis_persistent.hold(a_run(tmp_path, changed(right, name, change, states)))
    assert all(any(f.startswith(said) for f in failing(answer)) for said in fails), failing(answer)
    z = the_chain()["log_labor"]
    for s in answer["statements"]:
        if s["holds"] is False:
            assert "missed_by" in s and (len(states) == 7 or min(abs(s["at"][k] - z[states[0]]) for k in s["at"]) < 0.21)


def test_two_states_that_are_mixed_up_are_seen(tmp_path, right):
    mixed = {**right, "c[~]": [right["c[~]"][i] for i in (0, 1, 3, 2, 4, 5, 6)]}
    answer = trellis_persistent.hold(a_run(tmp_path, mixed), 1e-6)
    assert "a household with a higher income now does not consume less at the same m" in failing(answer)
    assert {EQUATIONS[0], EQUATIONS[1]} <= set(amiss(answer))


# Where a household can be ------------------------------------------------------------------------------------------------

def test_what_a_rule_says_where_nobody_can_be_is_reported_and_not_judged(tmp_path, right):
    """Rules that begin at the least resources of their states, as a method with a grid of assets on arrival gives them, and then
    with the point (0, 0) put before the first: the line between the two is no rule of anybody's."""
    chain = the_chain()
    least = VALUES["w"] * np.array(chain["labor"])

    def begun(x, y, at):                                          # its first point is read off a line, so an equation is missed there
        return np.append(at, x[x > at]), np.append(np.interp(at, x, y), y[x > at])
    rules = [begun(x, y, at) for (x, y), at in zip(right["c[~]"], least)]
    told = {}
    for name, parts in (("from the least", rules), ("from nothing", [(np.append(0.0, x), np.append(0.0, y)) for x, y in rules])):
        answer = trellis_persistent.hold(a_run(tmp_path, {**right, "c[~]": parts}, name=name.split()[-1]), 1e-4)
        assert answer["verdict"] == "holds" and max(off(answer)) < 2e-3
        told[name] = answer["distances"]["from_the_solution_on_its_own_chain"].get("under_the_least_resources")
        assert ("Under the least resources" in "\n".join(trellis_persistent.table(answer))) == (name == "from nothing")
    assert told["from the least"] is None and told["from nothing"]["below"]["share"] > 0.1 > 1e-3 > told["from nothing"]["above"]["share"]


def test_a_rule_that_begins_above_the_least_resources_is_not_judged_on_the_constraint(tmp_path, right):
    later = changed(right, "c[~]", lambda x, y: (x[60:], y[60:]), [0])
    answer = trellis_persistent.hold(a_run(tmp_path, later), 1.0)
    (line,) = [s for s in answer["statements"] if "not_judged" in s]
    assert line["statement"].startswith("the constraint binds") and line["not_judged"].startswith("the stored rule begins at m =")
    assert answer["verdict"] == "not judged" and amiss(answer) == []


def test_a_chain_that_turns_round_is_not_held_to_what_a_higher_income_does(tmp_path):
    """Where a higher income now makes a lower one likelier next, neither the order of the states nor the constraint at the lowest
    income is known."""
    of = {**VALUES, "ρ": -0.5}
    chain = the_chain(of)
    answer = trellis_persistent.hold(a_run(tmp_path, egm(of, chain), of, chain), 1e-6)
    beside = [s["statement"].split(" for ")[0].split(" now ")[0] for s in answer["statements"] if s.get("applies") is False]
    assert beside == ["the constraint binds", "a household with a higher income"] and answer["verdict"] == "holds"
    assert answer["conditions"]["monotone chain"]["holds"] is False


# What the settings hold --------------------------------------------------------------------------------------------------

def test_without_a_chain_the_equation_that_needs_one_is_not_asked(tmp_path, right):
    answer = trellis_persistent.hold(a_run(tmp_path, right, settings={"tolerance": 1e-8}), 1e-6)
    assert answer["verdict"] == "not judged" and answer["own_chain"] is None and set(missed(answer)) == {EQUATIONS[0], EQUATIONS[2]}
    assert answer["distances"]["from_the_solution_on_its_own_chain"] is None and off(answer, true=True)[1] > 2e-3
    said = "\n".join(trellis_persistent.table(answer))
    assert "What the chain costs is not told apart from what the grid costs" in said and "hold no chain that this check recognizes" in said


@pytest.mark.parametrize("change", [
    lambda chain: {"one": chain, "another": chain},               # which of them was used?
    lambda chain: {"one": {**chain, "transitions": np.array(chain["transitions"]).T.tolist()}},                # rows that do not add to one
    lambda chain: {"one": {**chain, "labor": chain["labor"][1:]}},
    lambda chain: {"one": {**chain, "log_labor": chain["log_labor"][::-1]}},
    lambda chain: {"one": {**chain, "labor": ["a"] * 7}},
    lambda chain: {"one": {k: v for k, v in chain.items() if k != "transitions"}}])
def test_what_is_no_chain_is_not_taken_for_one(tmp_path, right, change):
    answer = trellis_persistent.hold(a_run(tmp_path, right, settings=change(the_chain())))
    assert answer["own_chain"] is None and set(missed(answer)) == {EQUATIONS[0], EQUATIONS[2]}


def test_the_chain_may_be_all_that_a_routine_was_given(tmp_path, right):
    assert trellis_persistent.hold(a_run(tmp_path, right, settings=the_chain()), 1e-6)["own_chain"]["setting"] == "a.routine"


NAMED = [{"discretization": "Tauchen (1986)"}, {"discretization": "my own"}, {"discretization": None}, {"bound": None},
         {"discretization": "TAUCHEN", "bound": "three"}, {"discretization": "mine", "bound": None}]


@pytest.mark.parametrize("says", NAMED)
def test_a_right_chain_is_known_by_its_numbers_whatever_the_settings_call_it(tmp_path, right, says):
    answer = trellis_persistent.hold(a_run(tmp_path, right, chain={**the_chain(), **says}), 1e-6)
    line = answer["own_chain"]["statements"][0]
    assert answer["verdict"] == "holds" and line["statement"] == THE_CHAIN and line["found"] < 1e-14
    assert line["held_to"].endswith("out to 3 standard deviations of z, as far as its own do") == ("bound" in says)


def test_rouwenhorst_s_chain_is_known_by_its_numbers_too(tmp_path):
    chain = {**the_chain(method="rouwenhorst", bound=None), "discretization": None}
    line = trellis_persistent.hold(a_run(tmp_path, egm(chain=chain), chain=chain), 1e-6)["own_chain"]["statements"][0]
    assert line["statement"] == THE_CHAIN.replace("Tauchen", "Rouwenhorst") and line["holds"] is True and "standard deviations" not in line["held_to"]


@pytest.mark.parametrize("says", NAMED)
def test_a_wrong_chain_passes_under_no_name(tmp_path, says):
    """One that the settings name fails. Of any other nothing says what it should be, but nor is it said to hold."""
    chain = {**the_chain(divided=False), **says}
    chain["transitions"] = one_probability(np.array(chain["transitions"])).tolist()
    answer = trellis_persistent.hold(a_run(tmp_path, egm(chain=chain), chain=chain), 1e-6)
    line, said = answer["own_chain"]["statements"][0], "\n".join(trellis_persistent.table(answer))
    assert line["found"] == pytest.approx(1e-6) and max(missed(answer).values()) < 1e-11
    if str(says.get("discretization", "tauchen")).lower() == "tauchen":
        assert answer["verdict"] == "fails" and amiss(answer) == [THE_CHAIN] and f"FAILS  {THE_CHAIN}: 1e-06" in said
    else:
        assert answer["verdict"] == "not judged" and amiss(answer) == [] and line["not_judged"].endswith("Tauchen's comes nearest to it")
        assert "  the chain is the one that its method gives: 1e-06, " in said and f"; not judged, since {line['not_judged']}" in said


def test_a_chain_that_ends_elsewhere_than_the_settings_say_fails(tmp_path):
    chain = {**the_chain(bound=2.0), "bound": 3.0}
    assert amiss(trellis_persistent.hold(a_run(tmp_path, egm(chain=chain), chain=chain), 1e-6)) == [THE_CHAIN]


# What the check does not read --------------------------------------------------------------------------------------------

def functions_of(solution):
    return solution["periods"][0]["stages"]["x"]["functions"]


@pytest.mark.parametrize("file, change, says", [
    ("solution.json", lambda s: functions_of(s).pop("c[~]"), "holds no c"),
    ("solution.json", lambda s: functions_of(s)["c[~]"].pop("given"), "not stored as a function of two arguments, the second being z, as the stage calls it there: it has no `given`"),
    ("solution.json", lambda s: functions_of(s)["D_{k}V[<]"].update(given="z"), "the second being z_k, as the stage calls it there: its `given` is z"),
    ("solution.json", lambda s: functions_of(s)["c[~]"]["each"].reverse(), "twice or out of order"),
    ("solution.json", lambda s: functions_of(s)["D_{a}V[>]"]["each"].pop(), "at other values of z_a than"),
    ("solution.json", lambda s: functions_of(s)["c[~]"]["each"][6].update(x=[0.0, 1.0], y=[0.0, 1.0]), "ends below the least resources"),
    ("solution.json", lambda s: functions_of(s)["c[~]"]["each"][2].update(form="cubic-spline"), "cubic-spline"),
    ("problem.json", lambda p: p["periods"][0]["stages"]["x"]["parameters"].update(a_min=-100.0), "could not keep to"),
    ("problem.json", lambda p: p["attached"][0]["settings"]["incomes"]["log_labor"].__setitem__(0, -0.7), "other values of z than the run's chain"),
    ("problem.json", lambda p: p["periods"][0]["stages"].update(y={}), "more than one stage"),
    ("problem.json", lambda p: p.update(form="another"), "does not read")])
def test_a_run_the_check_does_not_read(tmp_path, right, file, change, says):
    run = a_run(tmp_path, right)
    edited(run, file, change)
    with pytest.raises(SystemExit, match=says):
        runner.main(["trellis-theory", str(run)])
    assert not (run / trellis.THEORY).exists()


@pytest.mark.parametrize("of, line, other, says", [
    (VALUES, "exp(z - σ^2/2)", "exp(z)", "its equation for the labor endowment is not the one this check knows"),
    (VALUES, "c^(1-μ)/(1-μ)", "(c^(1-μ) - 1)/(1-μ)", "its equation for utility is not the one this check knows"),
    (VALUES, "(0, x - a_min]", "(0, x]", r"none of the lines `𝒞\(x : ℝ\) := .*a_min\]`, `𝒞\(x : Xm\) := .*-ϕ}`: its equation for the feasible set"),
    (as_in_the_paper(), "else b", "else 0", "its equation for the limit in force is not the one this check knows")])
def test_a_stage_with_another_equation_is_refused(tmp_path, right, of, line, other, says):
    run = a_run(tmp_path, right, of)
    stage = tmp_path / "stages" / "x.bl"
    text = stage.read_text(encoding="utf-8")
    assert text.count(line + " ") == 1
    stage.write_text(text.replace(line + " ", other + " "), encoding="utf-8")
    edited(run, "problem.json", lambda p: p["digests"]["files"].update({"stages/x.bl": trellis.sha256_file(stage)}))
    with pytest.raises(Unread, match=says):
        trellis_persistent.hold(run)


def test_without_return_impatience_there_is_no_distance(tmp_path, right):
    run = a_run(tmp_path, right)
    edited(run, "problem.json", lambda p: p["periods"][0]["stages"]["x"]["parameters"].update({"β": 1.2}))
    answer = trellis_persistent.hold(run)
    assert answer["distances"] is None and [k for k, c in answer["conditions"].items() if not c["holds"]] == ["RIC", "AIC"]
    assert {s["holds"] for s in answer["statements"] if s.get("assumes")} == {None, True}         # the order of the states needs neither
    assert "return impatience fails" in "\n".join(trellis_persistent.table(answer))


# The command -------------------------------------------------------------------------------------------------------------

def test_the_command_takes_either_household_and_writes_its_answer_beside_the_run(tmp_path, right, capsys):
    ask = ["trellis-theory", "--equations-within", "1e-6"]
    run = a_run(tmp_path, right)
    assert trellis_theory.asked_of(trellis.SOLUTION, run) is trellis_persistent
    assert runner.main([*ask, str(run)]) == 0
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["form"] == trellis_persistent.FORM and answer["verdict"] == "holds" and [e["holds"] for e in answer["equations"]] == [True] * 3
    assert answer["digests"]["solution.json"] == trellis.sha256_file(run / "solution.json") and "stages/x.bl" in answer["digests"]
    said = capsys.readouterr().out
    assert "The solution holds" in said and trellis_persistent.SAYS in said and said.count("at most 1e-06 asked") == 3 and "FAILS" not in said

    chain = {**the_chain(), "transitions": the_chain({**VALUES, "ρ": 0.61})["transitions"]}
    wrong = a_run(tmp_path, right, chain=chain, name="wrong")
    assert runner.main([*ask, str(run), str(wrong)]) == 1
    said = capsys.readouterr().out
    assert f"FAILS  {THE_CHAIN}" in said and f"FAILS  {missed(trellis_persistent.hold(wrong))[EQUATIONS[1]]:.1e}  {EQUATIONS[1]}" in said


def test_a_record_s_words_for_a_solution(tmp_path, right):
    ask = {"equations_within": 1e-6}
    chain = the_chain()
    chain["transitions"] = one_probability(np.array(chain["transitions"])).tolist()
    said = trellis_theory.recorded(a_run(tmp_path, egm(chain=chain), chain=chain), trellis.SOLUTION, ask, tmp_path)
    assert (said["verdict"], said["fails"]) == ("fails", [THE_CHAIN]) and [e["missed_by"] < 1e-6 for e in said["equations"]] == [True] * 3
    assert said["distance"]["known_within"] <= 3e-5 and 2e-3 < said["distance"]["below"] < 0.02
    chain.update(labor=the_chain(divided=False)["labor"], discretization="mine")
    unknown = trellis_theory.recorded(a_run(tmp_path, egm(chain=chain), chain=chain, name="b"), trellis.SOLUTION, ask, tmp_path)
    assert unknown["verdict"] == "not judged" and unknown["not_judged"] == [
        "the chain is the one that its method gives: the settings name neither Tauchen's method nor Rouwenhorst's, and neither gives this chain; "
        "Tauchen's comes nearest to it"]


def test_the_accuracy_command_says_that_it_does_not_know_this_household(tmp_path, right):
    with pytest.raises(SystemExit, match="hands its assets a, and nothing else"):
        runner.main(["trellis-accuracy", str(a_run(tmp_path, right))])
