"""A household's problem solved from the lines of its own stage. A TRIAL: `wg1core trellis-experiment` uses it for a model that the core
knows by these lines alone. They say how its households move, and give a solution that no toolkit made, to stand beside the others.

**No line of any model is written here.** Bellman's package reads a stage and turns each of its lines into a function
(trellis_questions.py, `lines`), and five of them are the whole problem: how the period's shock turns what the household brings into
what it can choose with (`arrive`), what its choice leaves (`leave`), what the period is worth to it (`worth`), and what stands inside
and around the expectation over that shock (`inside`, `around`). So a mistake that every adapter makes, in a file that they share, say,
is not made here, and it shows.

**What is asked of a choice:** a little more of it is worth as much now as what it takes from the next period, or the household keeps
the least it may and more would be worth more. What resources are worth is found from a change that leaves the end of the period as it
was: with U what the period is worth, m the resources, c the choice and s what is kept,

    D_m V = U_m - U_c (ds/dm) / (ds/dc),

which holds where the choice is free and where the limit binds. Every derivative is of the stage's own lines, by a step into the complex
numbers, which leaves no difference to round. The solution is found by the method of endogenous gridpoints, from a last period back until
nothing changes, and is linear between its points.

**What it reads:** one period that follows itself, of one stage, with one choice and one asset, and beside the asset at most one state,
which a finite chain in the stage moves. Utility, returns and prices may be any smooth functions for which what is asked of a choice
decides it. A stage says some things twice, and what it says must agree: what its choice maximizes is what the period is worth, and the
set that the choice is taken from ends where the least that may be kept is left. Everything else is refused in words (`Unread`), a
continuous shock too, for which a solution takes nodes that the stage does not state.

**How nearly it is right** is measured and not bounded: it is found once more, on twice as many points that reach twice as far, and what
that moves it by is said beside it.
"""

from __future__ import annotations

import ast
import itertools
import re

import numpy as np

from .population import Way
from .trellis_theory import Unread

LEAST = {"ℝ₊": 0.0, "ℝ₊₊": 0.0, "ℝ": -np.inf}
POINTS = 1000                  # of the coarser of its two solutions
REACH = 10                     # how far they go: this many times what a household could keep that has the most resources asked about
TURNS = 20_000
WITHIN = 1e-10                 # what all later turns would still move, as a share of the choice
ROUNDING = 1e-13               # a change that is none
STEP = 1e-200                  # into the complex numbers
A_ROOT = 1e-10                 # an imaginary part this large comes of no such step, but of a root of a negative number
ARITHMETIC = (ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Assign, ast.Return, ast.Name, ast.Load, ast.Store, ast.Constant,
              ast.Tuple, ast.BinOp, ast.UnaryOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd)
SMOOTH = {"exp", "log", "sqrt"}


# A line as a function --------------------------------------------------------------------------------------------------

def function(text: str):
    """The function that a line's text defines. The text is run, so it may hold arithmetic, `np.exp`, `np.log` and `np.sqrt`, functions of
    its own made of these, and nothing else: what a derivative by a complex step would read wrongly is out with the rest."""
    tree = ast.parse(text)
    own = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            fine = [(a.name, a.asname) for a in node.names] == [("numpy", "np")]
        elif isinstance(node, ast.Attribute):
            fine = isinstance(node.value, ast.Name) and node.value.id == "np" and node.attr in SMOOTH
        elif isinstance(node, ast.Call):
            fine = isinstance(node.func, ast.Attribute) or isinstance(node.func, ast.Name) and node.func.id in own
        else:
            fine = isinstance(node, (*ARITHMETIC, ast.alias))
        if not fine:
            raise Unread(f"a line holds more than smooth arithmetic: {ast.unparse(node)[:80]}")
    [name] = [node.name for node in tree.body if isinstance(node, ast.FunctionDef)]
    space: dict = {}
    exec(compile(tree, "<a line of a stage>", "exec"), space)
    return space[name]


class Line:
    """One line of a stage: a function of the names it takes, for their values or arrays of them."""

    def __init__(self, what: str, held: dict | None):
        if not held or not held.get("python"):
            raise Unread(f"Bellman's package gives no function for the line that is `{what}` here")
        self.takes, self.gives, self.values, self.function = held["takes"], held["gives"], held["values"], function(held["python"])

    def __call__(self, at: dict) -> dict:
        out = self.function(*(at[name] for name in self.takes), *self.values)
        return dict(zip(self.gives, out if len(self.gives) > 1 else [out]))

    def slope(self, at: dict, by: str, of: str | None = None):
        """The derivative of one of its outputs, or of its only one, in one name; no number where the line has no value."""
        out = np.imag(self({**at, by: at[by] + STEP * 1j})[of or self.gives[0]])
        return np.where(np.abs(out) < A_ROOT, out / STEP, np.nan)


def worked_out(text: str, at: dict):
    """An expression in the grammar of a stage, at these values of its names."""
    names = [n for n in at if is_in(n, text)]
    try:
        return function(f"def f({', '.join(names)}):\n    return {text.replace('^', '**')}\n")(*(at[n] for n in names))
    except (SyntaxError, NameError, TypeError) as e:
        raise Unread(f"{text} is not read: {e}") from None


def is_in(name: str, text: str, instead: str | None = None):
    """Whether a name stands in a text, or the text with another in its place."""
    whole = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)")
    return bool(whole.search(text)) if instead is None else whole.sub(lambda _: instead, text)


def only(what: str, found: list[str]) -> str:
    if len(found) != 1:
        raise Unread(f"{len(found)} names for {what}, where one is read here: {', '.join(found) or 'none'}")
    return found[0]


# A stage ---------------------------------------------------------------------------------------------------------------

class Stage:
    """A stage whose names are found by what its lines do with them. `follows` says which name of the next period's beginning each name
    of the end becomes."""

    def __init__(self, held: dict, follows: dict[str, str]):
        self.arrive, self.leave, self.worth, self.around = (Line(k, held["lines"].get(k)) for k in ("arrive", "leave", "worth", "around"))
        self.inside = Line("inside", held["lines"]["inside"]) if held["lines"].get("inside") else None
        shocks = [n for n in self.arrive.takes if n in held["distributions"]]
        brought, now = [n for n in self.arrive.takes if n not in shocks], self.arrive.gives
        self.choice = only("the choice", [n for n in self.leave.takes if n not in now])
        self.shock, self.last, self.states, self.moves = self.chain(held, shocks)
        self.asset = only("the asset", [n for n in brought if n != self.last])
        # Every name at some value, and in each state: what is found of a line below is found there. A stage without a state has None
        # for its name, which no line takes.
        self.at = {n: 1.7 for n in (*brought, *now, *self.worth.takes, *self.around.takes)} | {self.choice: 0.6, self.last: self.states,
                                                                                              self.shock: self.states}
        self.means = only("the resources that the asset moves", [n for n in now if np.any(self.arrive.slope(self.at, self.asset, n))])
        self.state = only("the state beside the asset", [n for n in now if n != self.means]) if self.shock or len(now) > 1 else None
        self.at[self.state] = self.states
        self.end = only("what the choice leaves", [n for n in self.leave.gives if np.any(self.leave.slope(self.at, self.choice, n))])
        self.carried(follows)
        self.value = only("the value", [n for n in self.worth.gives if np.any(self.worth.slope(self.at, self.choice, n))])
        self.expected = only("the expected value", [n for n in self.around.takes if n not in brought
                                                    and np.any(self.around.slope(self.at, n, self.value))])
        steps = {step for step, there in (("value:Expectation:1", self.shock), ("value:Aggregation:1", self.inside)) if there}
        if {step for step in held["steps"] if step.startswith("value:")} != steps:
            raise Unread(f"what is expected of the period is found in other steps than are read here: {', '.join(held['steps'])}")
        self.least = self.least_of(held)
        self.is_what_is_solved(brought)
        self.is_chosen_so(held["written"], {n: v for n, v in held["parameters"].items() if isinstance(v, (int, float))})
        # the values of the state before, or one of them where the lines of the next period read none: only its row matters then
        reads = any(line and self.last in line.takes and np.any(line.slope(self.at, self.last, of))
                    for line, of in ((self.arrive, self.means), (self.inside, None)))
        self.before = self.states if reads else self.states[:1]

    def chain(self, held: dict, shocks: list[str]) -> tuple:
        """The one shock of the stage, the name of the state it is drawn given, and the chain's values and probabilities; of a stage with
        no shock, one value that never changes."""
        if not shocks:
            return None, None, np.zeros(1), np.ones((1, 1))
        shock, given = only("the shock", shocks), held["parameters"]

        def number(entry):
            return [number(e) for e in entry] if isinstance(entry, list) else number(given[entry]) if entry in given else float(entry)
        drawn = held["distributions"][shock]
        if drawn["family"] != "MarkovChain" or len(drawn["arguments"]) != 3:
            raise Unread(f"{shock} ~ {drawn['written']}: a finite chain, given the state before, is the shock that is read here")
        moves, states = (np.array(number(entry)) for entry in drawn["arguments"][:2])
        if moves.shape != (len(states), len(states)) or not np.allclose(moves.sum(1), 1):
            raise Unread(f"{shock} ~ {drawn['written']}: its rows are no probabilities of its {len(states)} values")
        return shock, drawn["arguments"][2], states, moves

    def carried(self, follows: dict[str, str]) -> None:
        """The state of the period is the shock's value, and stays it until the next period begins with it."""
        others = [n for n in self.leave.gives if n != self.end]
        said = {self.end: self.asset, **({n: self.last for n in others})}
        same = [self.arrive(self.at)[self.state], *(self.leave(self.at)[n] for n in others)] if self.state else []
        if len(others) != bool(self.state) or follows != said or any(not np.array_equal(v, self.states) for v in same):
            raise Unread(f"the period begins with {self.asset} and {self.last}, and ends with {self.leave.gives}, which become {follows}: "
                         "an asset, and a state that the chain alone moves, are read here")

    def least_of(self, held: dict) -> float:
        """The least that may be kept, from the set in which the stage's heading puts it."""
        name = re.search(r" : (.+?)(?: @ |$)", held["kept_in"][self.end]).group(1)
        if name not in held["sets"] and name not in LEAST:
            raise Unread(f"{self.end} lies in {name}: the least value of a set is read where the set has a name")
        least, top = (float(held["sets"][name][end]) for end in ("least", "top")) if name in held["sets"] else (LEAST[name], np.inf)
        if not np.isfinite(least) or np.isfinite(top):
            raise Unread(f"{self.end} lies in {name}, from {least:.6g} to {top:.6g}: a least value and no greatest is what is read here")
        return least

    def is_what_is_solved(self, brought: list[str]) -> None:
        """What the method takes for granted of the lines, each held to them: what is kept is linear in the resources and the choice, the
        value in the value that follows, and nothing but the state changes how they enter."""
        v, m, c, k = self.value, self.means, self.choice, self.asset
        aside = [n for n in self.worth.takes if n not in (v, m, c, self.state)]
        asked = [(self.leave, self.end, (m, c), (m, c), "what is kept is no linear function of the resources and the choice"),
                 (self.worth, v, (v,), (v, m, c, *aside), "the value is no linear function of the value that follows"),
                 (self.worth, v, (c,), (v, m, *aside), "what the choice is worth depends on more than itself and the state"),
                 (self.around, v, (self.expected,), (self.expected, k), "the value is no linear function of the expected one"),
                 *([(self.inside, None, (v,), (v, k), "what is expected is no linear function of the value")] if self.inside else [])]
        for line, of, by, moving, words in asked:
            for n, x in itertools.product(by, moving):             # one name at a time: a function of a ratio is the same where both move
                here, there = (line.slope(at, n, of) for at in (self.at, {**self.at, x: 1.3 * self.at[x]}))
                if not np.all(np.isfinite(here)):
                    raise Unread(f"a line gives no number where {self.choice} is {self.at[c]} and every other quantity 1.7")
                if not np.allclose(here, there, rtol=1e-12, atol=0):
                    raise Unread(words)
        for line, of, names in ((self.worth, v, aside), (self.around, v, brought), (self.inside, None, brought)):
            if line and any(np.any(line.slope(self.at, n, of)) for n in names if n in line.takes and n != self.last):
                raise Unread("the value depends on another name than the choice, the resources and the value that follows")

    def is_chosen_so(self, written: dict, parameters: dict) -> None:
        """The choice maximizes what the period is worth, as the stage writes both, and is taken from nothing up to what leaves the least
        that may be kept."""
        said = [one for one in written["chosen"] if one["choice"] == self.choice]
        if len(said) != 1 or "upper" not in said[0]:
            raise Unread(f"{len(said)} lines say what {self.choice} maximizes, and one is read here, which takes it from an interval")
        [one], worth = said, [text for name, text in written["worth"] if name == self.value]
        if worth != [is_in(one["called"], one["of"], self.choice)]:
            raise Unread(f"{self.choice} maximizes {one['of']}, and the period is worth {' and '.join(worth) or 'nothing that is written'}")
        at = {**self.at, self.means: np.array([1.7, 2.9]), self.state: self.states[:, None]}
        names = {**parameters, **{n: at[n] for n in (self.means, self.state) if n}}
        most = worked_out(one["upper"], {**names, **{n: worked_out(text, names) for n, text in one["at"].items()}})
        left = self.leave({**at, self.choice: most})[self.end]
        if one["lower"] != "0" or not np.allclose(left, self.least, rtol=1e-9, atol=1e-9):
            raise Unread(f"{self.choice} is taken from {one['lower']} to {one['upper']}, which leaves {np.min(left):.6g} at the least, and "
                         f"{self.least:.6g} is the least that may be kept")

    # What is asked of its choice ---------------------------------------------------------------------------------------

    def now(self, m, c) -> dict:
        """The names of the period at these resources and choices, in every state: the last axis but one is the state's."""
        return {**self.at, self.means: m, self.choice: c, self.state: self.states[:, None]}

    def before_the_shock(self, k) -> dict:
        """The names of the period's beginning at these assets: the states before go by the first axis, and those now by the second."""
        return {**self.at, self.asset: k, self.last: self.before[:, None, None], self.shock: self.states[:, None]}

    def resources(self, k: np.ndarray) -> np.ndarray:
        return np.broadcast_to(self.arrive(self.before_the_shock(k))[self.means], (len(self.before), len(self.states), len(k)))

    def way(self) -> Way:
        """How the stage's households move, by its lines."""
        return Way(self.least, self.moves, self.resources, lambda m, c: np.broadcast_to(self.leave(self.now(m, c))[self.end], m.shape))

    def worth_of_keeping(self, s: np.ndarray, rules: list[tuple]) -> np.ndarray:
        """What one more unit of what is kept is worth, in each state, to a household that follows the rules in the next period. It is
        infinite where that household could be left with nothing to choose."""
        before, m = self.before_the_shock(s), self.resources(s)
        c = np.stack([read(*rule, m[:, j]) for j, rule in enumerate(rules)], axis=1)
        now, chosen = self.now(m, c), c > 0
        with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
            worth = (self.worth.slope(now, self.means, self.value) - self.worth.slope(now, self.choice, self.value)
                     * self.leave.slope(now, self.means, self.end) / self.leave.slope(now, self.choice, self.end))
            worth = worth * self.arrive.slope(before, self.asset, self.means)
            worth = worth * (self.inside.slope(before, self.value) if self.inside else 1.0)
        likely, worth = self.moves[:, :, None], np.where(chosen, worth, 0.0)
        total = np.where(np.any(~chosen & (likely > 0), axis=1), np.inf, np.sum(likely * worth, axis=1))
        return total * np.broadcast_to(self.around.slope(self.at, self.expected, self.value), len(self.states))[:, None]

    def that_is_worth(self, value: np.ndarray, start: np.ndarray) -> np.ndarray:
        """The choice whose last unit is worth `value`, by Newton's method on logarithms. An infinite one is worth it at nothing."""
        def off(x):
            return np.log(self.worth.slope(self.now(self.at[self.means], np.exp(x)), self.choice, self.value)) - goal
        x, goal, free = np.log(start), np.log(np.where(np.isfinite(value), value, 1.0)), np.isfinite(value)
        for _ in range(200):
            falls = (off(x + 1e-5) - off(x - 1e-5)) / 2e-5
            step = np.clip(off(x) / falls, -1.0, 1.0)
            if not np.all(np.isfinite(step)) or np.any(falls >= 0):
                raise Unread("a unit of the choice is not worth less, the more there is of it")
            x = x - step
            if np.max(np.abs(step)) < 1e-12:
                return np.where(free, np.exp(x), 0.0)
        raise Unread("no choice is worth what keeping is")

    def solve(self, count: int, top: float) -> list[tuple]:
        """The rule of every state, as its points: from a last period, in which the household keeps the least it may, back until nothing
        changes."""
        s = self.least + (top - self.least) * np.linspace(0, 1, count) ** 3
        none = self.now(0.0, 0.0)
        by_means, by_choice, rest = (np.broadcast_to(v, (len(self.states), 1)) for v in (
            self.leave.slope(none, self.means, self.end), self.leave.slope(none, self.choice, self.end), self.leave(none)[self.end]))
        first = (self.least - rest) / by_means                     # the resources that leave nothing to choose
        rules = [(np.array([m, m + 1.0]), np.array([0.0, slope])) for m, slope in zip(first[:, 0], (-by_means / by_choice)[:, 0])]
        price = -by_choice * self.worth.slope(none | {self.choice: 1.0}, self.value, self.value)      # of a unit of the choice
        choice, change = np.ones((len(self.states), count)), np.inf
        for _ in range(TURNS):
            value = price * self.worth_of_keeping(s, rules)
            if np.any(np.isinf(value[:, 1:])):
                raise Unread(f"a household that keeps little more than {self.least:.6g} could be left with nothing to choose")
            if not np.all(value > 0):
                raise Unread("what is kept is worth nothing to some household")
            choice = self.that_is_worth(value, np.where(choice > 0, choice, 1.0))
            means = (s - rest - by_choice * choice) / by_means
            new = [(m, c) if c[0] == 0 else (np.r_[f, m], np.r_[0.0, c]) for f, m, c in zip(first[:, 0], means, choice)]
            if any(np.any(np.diff(m) <= 0) for m, _ in new):
                raise Unread("resources do not rise with what is kept, so what is asked of a choice does not decide it")
            before, change = change, max(float(np.max(np.abs(read(*old, m[1:]) / c[1:] - 1))) for old, (m, c) in zip(rules, new))
            rules = new
            if change <= ROUNDING or change < before < np.inf and change * change / (before - change) < WITHIN:
                return rules                                       # what is still to come, if every later change falls as this one did
        raise Unread(f"the household's choice does not settle in {TURNS:,} periods")


def read(x: np.ndarray, y: np.ndarray, m: np.ndarray) -> np.ndarray:
    """A rule at the resources m: linear between its points, and past the last as before it."""
    return np.where(m > x[-1], y[-1] + (m - x[-1]) * (y[-1] - y[-2]) / (x[-1] - x[-2]), np.interp(m, x, y))


def stage_of(held: dict) -> Stage:
    """The one stage of a trellis folder, from its lines as trellis_questions.py gives them."""
    if "refusal" in held:
        raise Unread(f"Bellman's package refuses: {held['refusal']}")
    if len(held["periods"]) != 1 or len(held["periods"][0]["stages"]) != 1 or not held["periods"][0]["stationary"]:
        raise Unread("one period of one stage, which follows itself, is read here")
    [period] = held["periods"]
    return Stage(*period["stages"].values(), period["stationary"])


def solutions(stage: Stage, reach: float) -> list[list[tuple]]:
    """What the lines of a stage make of the household's choice, a rule for each state: twice, the second time on twice as many points that
    reach twice as far. `reach` is the most resources that the choice will be asked about."""
    kept = float(np.max(stage.leave(stage.now(reach, 0.0))[stage.end]))
    if not kept > stage.least:
        raise Unread(f"nobody who has the resources asked about can keep {stage.least:.6g}")
    return [stage.solve(times * POINTS, stage.least + times * REACH * (kept - stage.least)) for times in (1, 2)]
