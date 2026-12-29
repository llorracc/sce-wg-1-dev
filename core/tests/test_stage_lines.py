"""A household solved from the lines of its own stage (stage_lines.py). The lines stand here as Bellman's package writes them; that it writes
them so is checked by hand, on real trellis folders."""

from __future__ import annotations

import copy
from typing import NamedTuple

import numpy as np
import pytest
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar

from wg1core import persistent_income, stage_lines
from wg1core.trellis_theory import Unread

UTILITY = "    def u(c):\n        return c**(1 - σ)/(1 - σ)\n"
CHAIN = [[0.5, 0.5], [0.075, 0.925]]


def line(body, takes, gives, **parameters):
    """A line as the package gives it: a function of the names it takes and of its parameters, whose values stand beside it."""
    text = f"import numpy as np\n\ndef g({', '.join([*takes, *parameters])}):\n{body}"
    return {"python": text, "takes": list(takes), "gives": list(gives), "values": list(parameters.values())}


def written(of, worth, upper, **at):
    """What the stage writes of its choice, from the interval (0, upper], and of what the period is worth."""
    chosen = {"choice": "c", "called": "x", "of": of, "lower": "0", "upper": upper, "at": at}
    return {"chosen": [chosen], "worth": [["V", worth], ["D_{m}(V)", "𝑑𝑢(c)"]]}


def steps(*between):
    return ["Pullback", *between, "Aggregation", "Evaluation", "marginal:Derivative:1"]


def least(value):
    return {"least": value, "least_included": True, "top": "inf", "top_included": False}


# Huggett's household (1993): a claim to a unit of goods in the next period costs q, and its endowment is low or high.
HUGGETT = {
    "lines": {"arrive": line("    m = 1/q*k + e\n    e_d = e\n    return m, e_d\n", ("k", "e_k", "e"), ("m", "e_d"), q=0.9962),
              "leave": line("    s = m - c\n    e_s = e_d\n    return s, e_s\n", ("m", "e_d", "c"), ("s", "e_s")),
              "worth": line(f"{UTILITY}    return u(c) + β*V\n", ("V", "m", "e_d", "c"), ("V",), β=0.99322, σ=1.5),
              "inside": None,
              "around": line("    return w\n", ("w", "k", "e_k"), ("V",))},
    "written": written("𝑢(x) + β*V[>]", "𝑢(c) + β*V[>]", "x - q*a_min", x="m"), "steps": steps("value:Expectation:1"),
    "kept_in": {"s": "s≻ : Xs @ !state @ !cntn", "e_s": "e_s≻ : E @ !state @ !cntn"},
    "sets": {"Xs": least(-4 * 0.9962), "E": least(0.0)},
    "parameters": {"q": 0.9962, "a_min": -4.0, "Π": CHAIN, "e_l": 0.1, "e_h": 1.0},
    "distributions": {"e": {"family": "MarkovChain", "written": "MarkovChain(Π, (e_l, e_h), e_k)", "arguments": ["Π", ["e_l", "e_h"], "e_k"]}}}
FOLLOWS = {"s": "k", "e_s": "e_k"}


def held(stage, follows=FOLLOWS):
    return {"periods": [{"stationary": follows, "stages": {"household": stage}}]}


def changed(where, new, stage=HUGGETT):
    """The stage with one entry another."""
    out = copy.deepcopy(stage)
    *path, last = where
    at = out
    for key in path:
        at = at[key]
    at[last] = new
    return out


class Rule(NamedTuple):
    """The choice in one state."""
    x: np.ndarray
    y: np.ndarray

    def __call__(self, m):
        return stage_lines.read(self.x, self.y, m)


def solved(given, reach):
    """A stage as its lines are read, and the two solutions of them: the choice in each state, and once more on twice as many points."""
    stage = stage_lines.stage_of(given)
    return stage, *([Rule(*rule) for rule in rules] for rules in stage_lines.solutions(stage, reach))


def test_it_solves_a_household_as_the_core_s_own_method_does():
    """The core's solution of a household with persistent income comes with a bound, and knows its equations; here they are read."""
    (stage, once, again), m = solved(held(HUGGETT), 10.0), np.linspace(-3.9, 10.0, 300)
    assert (stage.choice, stage.end, stage.state) == ("c", "s", "e_d") and stage.least == pytest.approx(-3.9848) and stage.states.tolist() == [0.1, 1.0]
    household = persistent_income.Household(0.99322, 1.5, 1 / 0.9962, -4 * 0.9962, (0.1, 1.0), CHAIN)
    _, true, known = persistent_income.solve(household, 1e-6)
    off, moved = (max(np.max(np.abs(f(m) / g(m) - 1)) for f, g in zip(again, others))
                  for others in ([lambda m, i=i: true.of(i, m) for i in range(2)], once))
    assert known < 1e-6 < off < moved < 5e-4                                # what doubling its points moves says how far off it is
    assert again[0].x[-1] > 1.9 * once[0].x[-1] > 10 * 10.0 and (len(once[0].x), len(again[0].x)) == (1001, 2001)
    k = np.array([-3.0, 0.0, 5.0])                                          # and how its households move is what the household's own names say
    way = stage.way()
    assert np.allclose(way.resources(k), k / 0.9962 + np.array([[[0.1], [1.0]]])) and np.array_equal(way.chain, CHAIN) and way.least == stage.least
    assert np.allclose(way.kept(np.full((1, 2, 3), 2.0), np.full((1, 2, 3), 0.5)), 1.5)


def test_a_household_without_a_shock_is_solved_as_its_own_formula_says():
    """It earns 1 and may not borrow. If it comes to nothing after n more periods, its consumption falls by the factor (Rβ)^(1/σ) until
    then, and the sum of its spending is what it has: a line for each n, of which the lowest is what it does."""
    R, β, σ = 1.03, 0.93, 2.0
    stage = {"lines": {"arrive": line("    m = R*k + 1\n    return m\n", ("k",), ("m",), R=R),
                       "leave": line("    a = m - c\n    return a\n", ("m", "c"), ("a",)),
                       "worth": line(f"{UTILITY}    return u(c) + β*V\n", ("V", "m", "c"), ("V",), β=β, σ=σ), "inside": None,
                       "around": line("    return V\n", ("V", "k"), ("V",))},
             "written": written("𝑢(x) + β*V[>]", "𝑢(c) + β*V[>]", "m"), "steps": steps(),
             "kept_in": {"a": "a≻ : ℝ₊ @ !state @ !cntn"}, "sets": {}, "parameters": {}, "distributions": {}}
    (_, _, (rule,)), m = solved(held(stage, {"a": "k"}), 8.0), np.linspace(0.05, 8.0, 300)
    n, g = np.arange(60)[:, None], (R * β) ** (1 / σ)
    true = np.min((m + (1 - R ** -n) / (R - 1)) / ((1 - (g / R) ** (n + 1)) / (1 - g / R)), axis=0)
    assert np.max(np.abs(rule(m) / true - 1)) < 1e-4


# Consumption at a price, a share of resources taken away, returns that fall with wealth, income that last period's state moves too, pleasure
# in wealth itself, and utility, patience and growth that vary with the states.
ODD = {
    "lines": {"arrive": line("    m = k + r*np.log(1 + k) + y*z**2 + b*z_k\n    return m, z\n", ("k", "z_k", "z"), ("m", "z_d"), r=0.05, y=0.8, b=0.1),
              "leave": line("    return η*m - p*c, z_d\n", ("m", "z_d", "c"), ("a", "z_a"), η=0.97, p=1.3),
              "worth": line("    return np.sqrt(z_d)*np.log(c) + ω*np.log(1 + m) + β*(1 - δ*z_d)*V\n", ("V", "m", "z_d", "c"), ("V",),
                            ω=0.1, β=0.95, δ=0.03),
              "inside": line("    return (1 + γ*z*z_k)*V\n", ("V", "k", "z_k", "z"), ("inside",), γ=0.02),
              "around": line("    return ν*w\n", ("w", "k", "z_k"), ("V",), ν=0.99)},
    "written": written("z_d^(1/2)*log(x) + W(m)", "z_d^(1/2)*log(c) + W(m)", "η*m/p"), "steps": steps("value:Expectation:1", "value:Aggregation:1"),
    "kept_in": {"a": "a≻ : A @ !state @ !cntn", "z_a": "z_a≻ : Z @ !state @ !cntn"}, "sets": {"A": least(0.0), "Z": least(0.0)},
    "parameters": {"η": 0.97, "p": 1.3},
    "distributions": {"z": {"family": "MarkovChain", "written": "", "arguments": [[[0.8, 0.2], [0.3, 0.7]], [0.7, 1.4], "z_k"]}}}


def test_no_other_choice_is_worth_more_by_the_values_of_the_lines_alone():
    """A stage of a form that no solver of the core knows. What its rule is worth is found from the lines' values and none of their
    derivatives, and then, at some resources, the choice that is worth most: it is the rule's."""
    (stage, _, c), states, moves = solved(held(ODD, {"a": "k", "z_a": "z_k"}), 12.0), np.array([0.7, 1.4]), np.array([[0.8, 0.2], [0.3, 0.7]])
    grid = 0.46 + 80 * np.linspace(0, 1, 1200) ** 3                          # from less than the poorest household has
    value = [CubicSpline(grid, np.log(grid) / 0.1) for _ in states]

    def worth(i, m, chosen):
        a, last = 0.97 * m - 1.3 * chosen, states[i]
        follows = sum(moves[i, j] * (1 + 0.02 * z * last) * value[j](np.minimum(a + 0.05 * np.log(1 + a) + 0.8 * z**2 + 0.1 * last, grid[-1]))
                      for j, z in enumerate(states))
        return np.sqrt(states[i]) * np.log(chosen) + 0.1 * np.log(1 + m) + 0.95 * (1 - 0.03 * states[i]) * 0.99 * follows
    for _ in range(400):
        value = [CubicSpline(grid, worth(i, grid, c[i](grid))) for i in range(2)]
    for i in range(2):
        for m in np.geomspace(0.5, 12.0, 25):
            best = minimize_scalar(lambda x: -worth(i, m, x), bounds=(1e-6, 0.97 * m / 1.3), method="bounded", options={"xatol": 1e-9}).x
            assert c[i](m) == pytest.approx(best, rel=2e-4)
    assert c[0](0.5) == pytest.approx(0.97 * 0.5 / 1.3) and c[0](12.0) < 6.0         # the limit binds, and doesn't
    way, k = stage.way(), np.array([0.0, 2.0])                               # the state of the last period moves resources here too
    assert np.allclose(way.resources(k), k + 0.05 * np.log(1 + k) + 0.8 * states[:, None] ** 2 + 0.1 * states[:, None, None])


def test_where_the_household_may_earn_nothing_its_limit_never_binds():
    """At nothing kept, what keeping is worth has no bound: the rule starts at nothing, and is that of a household that earns hardly any."""
    m, lender = np.linspace(0.3, 10, 100), changed(("parameters", "a_min"), 0.0, changed(("sets", "Xs", "least"), 0.0))
    none, hardly = (solved(held(changed(("parameters", "e_l"), low, lender)), 10.0)[2] for low in (0.0, 1e-7))
    assert all(f.x[0] == f.y[0] == 0 and f.y[1] < f.x[1] for f in none)
    assert max(np.max(np.abs(f(m) / g(m) - 1)) for f, g in zip(none, hardly)) < 1e-4


@pytest.mark.parametrize("where, new, said", [
    (("lines", "arrive", "python"), None, "gives no function for the line that is `arrive`"),
    (("lines", "leave"), line("    return m - c**2, e_d\n", ("m", "e_d", "c"), ("s", "e_s")), "no linear function of the resources"),
    (("lines", "leave"), line("    return m - c, e_d**0.9\n", ("m", "e_d", "c"), ("s", "e_s")), "a state that the chain alone moves"),
    (("lines", "leave"), line("    return m - c - x, e_d\n", ("m", "e_d", "c", "x"), ("s", "e_s")), "2 names for the choice"),
    (("lines", "worth"), line("    return (c**0.5 + 0.9*V**0.5)**2\n", ("V", "m", "e_d", "c"), ("V",)), "value that follows"),
    (("lines", "worth"), line("    return np.log(c + 0.1*m) + 0.9*V\n", ("V", "m", "e_d", "c"), ("V",)), "more than itself and the state"),
    (("lines", "worth"), line("    return np.log(c) + h + 0.9*V\n", ("V", "h", "m", "e_d", "c"), ("V",)), "depends on another name"),
    (("lines", "worth"), line("    return c**2 + 0.9*V\n", ("V", "m", "e_d", "c"), ("V",)), "not worth less, the more there is"),
    (("lines", "worth"), line("    return -(c - 0.7)**-0.5 + 0.9*V\n", ("V", "m", "e_d", "c"), ("V",)), "no number where"),
    (("lines", "inside"), line("    return V**2\n", ("V", "k", "e_k", "e"), ("inside",)), "what is expected is no linear"),
    (("lines", "around"), line("    return w + k\n", ("w", "k", "e_k"), ("V",)), "depends on another name"),
    (("lines", "arrive"), line("    return k + 0.1*k**2 + e, e\n", ("k", "e_k", "e"), ("m", "e_d")), "resources do not rise"),
    (("kept_in", "s"), "s≻ : [0, ∞) @ !state @ !cntn", "where the set has a name"), (("sets", "Xs", "least"), "-inf", "from -inf to inf"),
    (("sets", "Xs", "top"), 30.0, "from -3.9848 to 30"), (("parameters", "Π"), [[0.5, 0.4], [0.1, 0.9]], "no probabilities"),
    # what the stage says twice, otherwise: a limit in the choice's own set, a patience that only the choice knows, and no such line at all
    (("written", "chosen", 0, "upper"), "x", "which leaves 0 at the least, and -3.9848"), (("written", "chosen", 0, "lower"), "0.1", "from 0.1"),
    (("written", "chosen", 0, "of"), "𝑢(x) + δ*β*V[>]", r"c maximizes 𝑢\(x\) \+ δ\*β\*V\[>\], and the period is worth"),
    (("written", "chosen"), [], "0 lines say what c maximizes"), (("written", "chosen", 0, "upper"), "x - b_min", "b_min' is not defined"),
    (("steps",), steps("value:Expectation:1", "value:Aggregation:1"), "found in other steps"), (("steps",), steps(), "found in other steps"),
    (("distributions", "e"), {"family": "LogNormal", "written": "LogNormal(0, 1)", "arguments": [0, 1]}, r"e ~ LogNormal\(0, 1\): a finite"),
    (("distributions", "q"), {"family": "PointMass", "written": "", "arguments": [1]}, "2 names for the shock")])
def test_a_stage_that_is_not_read_is_refused_in_words(where, new, said):
    stage = changed(where, new)
    if where[-1] == "inside":
        stage["steps"] = steps("value:Expectation:1", "value:Aggregation:1")
    if where[-1] == "q":                                                    # a price that is drawn, too
        stage["lines"]["arrive"] = line("    return k/q + e, e\n", ("k", "e_k", "e", "q"), ("m", "e_d"))
    with pytest.raises(Unread, match=said):
        solved(held(stage), 10.0)


def test_a_limit_that_the_household_cannot_serve_is_refused():
    """At forty claims of debt a low endowment does not pay the price of carrying it."""
    stage = changed(("parameters", "a_min"), -40.0, changed(("sets", "Xs", "least"), -40 * 0.9962))
    with pytest.raises(Unread, match="could be left with nothing to choose"):
        solved(held(stage), 10.0)


def test_what_is_not_one_stage_that_follows_itself_is_refused(monkeypatch):
    two = {"periods": 2 * held(HUGGETT)["periods"]}
    for given, said in ((two, "one period of one stage"), (held(HUGGETT, None), "follows itself"), ({"refusal": "no such name"}, "no such name"),
                        (held(HUGGETT, {"s": "k", "e_s": "k"}), "which become")):
        with pytest.raises(Unread, match=said):
            solved(given, 10.0)
    monkeypatch.setattr(stage_lines, "TURNS", 30)
    with pytest.raises(Unread, match="does not settle in 30 periods"):
        solved(held(HUGGETT), 10.0)


@pytest.mark.parametrize("body", [
    "    return __import__('os').getcwd(), e\n", "    return open('x'), e\n", "    return np.load('x'), e\n", "    return k.real, e\n",
    "    return np.abs(k), e\n", "    return np.maximum(k, 0), e\n", "    return (k if k > 0 else 0), e\n", "    return [k for k in (k,)], e\n",
    "    import os\n    return k, e\n", "    return (lambda: k)(), e\n"])
def test_a_line_that_is_more_than_smooth_arithmetic_is_not_run(body):
    """A derivative by a complex step would read |x| or a maximum wrongly, and the text of a line is run in the core's own process."""
    with pytest.raises(Unread, match="more than smooth arithmetic"):
        solved(held(changed(("lines", "arrive"), line(body, ("k", "e_k", "e"), ("m", "e_d")))), 10.0)
