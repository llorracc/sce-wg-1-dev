"""A stored solution of a household with persistent income held to the theory: `wg1core trellis-theory` on a run whose stage is that of
Aiyagari (1994).

    wg1core trellis-theory <trellis folder>/solutions/<solution> ... [--equations-within 1e-6]

The stage says that the log labor endowment z is an AR(1). A method that works with finitely many incomes puts a chain of states in
its place. That is a setting of the run and no part of the model, and the solution then holds each of its functions once for each
state. So the check asks what trellis_theory.py asks of a buffer-stock model, in every state and where a household in that state can
be: one with the income wℓ and the least assets has the resources (1 + r)a_min + wℓ, and none has less. It keeps three things apart.

**Do the stage's equations hold with the run's chain in the place of the AR(1)?** That is what a toolkit can be held to. A right
translation for an endogenous grid method misses them by rounding and by what is left of the iteration.

**Is the chain the one that its method gives?** A solution on a chain with a wrong probability misses no equation, since it is a right
solution of another household. So the probabilities, the values of z and the labor endowments are held to the method that the
settings name. Under a name that this module does not know, the chain's numbers can still show which method gave them.

**What do the grid and the chain cost?** The module solves the household's problem twice, each time with a bound on how far its own answer
can be off (persistent_income.py): with the run's chain, and with the AR(1) itself. The distance from the first has the grid's cost
in it and any mistake. The distance from the second has the chain's cost besides, which is no fault of the toolkit's and which no
number of gridpoints lowers.

schemas/theory-check.md has the arguments, under "A household with persistent income". The answer is printed and written into
theory.yml as trellis_theory.py says, with a verdict by the same rule. No verdict rests on a distance.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from . import VERSION, trellis, trellis_theory as theory
from .buffer_stock import Unread
from .persistent_income import CHAINS, Autoregressive, Household, Parameters, Rules, falls, solved, stationary, step
from .population import Way
from .trellis_theory import ARRIVING, CONSUMPTION, ENDING, ROUNDING, Stored, passes, verdict

__all__ = ["has_persistent_income", "hold", "passes", "table"]

FORM = "stored solution of a household with persistent income held to the theory, provisional form of 29 December 2026"
EQUATIONS = {  # the stage's, as its file writes them, without their notes
    "the log labor endowment": "z = ρ*z_k + ε",
    "the draw that changes it": "ε ~ Normal(0, σ_ε)",
    "the standard deviation of that draw": "σ_ε : ℝ₊₊ := σ*(1 - ρ^2)^(1/2)",
    "the labor endowment": "ℓ(z : ℝ) := exp(z - σ^2/2)",
    "market resources": "m = (1 + r)*k + w*ℓ(z)",
    "end-of-period assets": "a = m - c",
    "what is carried on of the endowment": "z_a = z",
    "the choice": "c = argmax_{cp : 𝒞(m)}(𝑢(cp) + β*V[>])",
    "the value of a decision": "V = 𝑢(c) + β*V[>]",
    "the value on arrival": "V[<] = E_{ε}(V)"}
WRITTEN = {  # what the two files that are known write differently, by the name of what says how much a household may owe
    "a_min": {"the feasible set": "𝒞(x : ℝ) := (0, x - a_min]", "utility": "𝑢(c : ℝ₊₊) := c^(1-μ)/(1-μ)"},
    "ϕ": {"the feasible set": "𝒞(x : Xm) := {c : ℝ₊₊ | x - c >= -ϕ}", "the limit in force": "ϕ : ℝ₊ := if r > 0 then min(b, w*ℓ_min/r) else b",
          "utility": "𝑢(c : ℝ₊₊) := (c^(1-μ) - 1)/(1-μ)"}}          # the −1 is in what a choice is worth, and in no choice
GIVEN = {CONSUMPTION: "z", ENDING: "z_a", ARRIVING: "z_k"}        # what the second argument of each function is called
PASSED_ON = {"a": "k", "z_a": "z_k"}                              # what a period hands to the next, by its name there
CHAIN = {"log_labor", "labor", "transitions"}                     # what the setting holds that is the run's chain
SAME = 1e-9                                                       # how near a chain's numbers must come to the method's
NEAR = 1e-12                                                      # and how near a first point to the least resources, to be at them


# What a run holds --------------------------------------------------------------------------------------------------------

def has_persistent_income(run: Path) -> bool:
    """Whether a run's problem is one stationary period that hands on assets and a log labor endowment."""
    try:
        periods = json.loads((run / trellis.PROBLEM).read_text(encoding="utf-8"))["periods"]
        return len(periods) == 1 and periods[0].get("stationary") == PASSED_ON
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False                                              # trellis_theory.py says what is wrong with it


class Run:
    """What a run holds: the household's parameters as they are `stated`, the values of `z` at which its functions are stored, each
    function by its name with one part for each of these, the `chain` where its settings hold one, and `what` was read. In each
    state a household has at least the resources `least`; the consumption rule is taken from there on, and `whole` as it is stored."""

    def __init__(self, run: Path, folder: Path):
        problem, solution = theory.documents(run, folder)
        stages = problem["periods"][0]["stages"]
        if len(stages) != 1:
            raise Unread("the period has more than one stage")
        (key, stage), = stages.items()
        files, numbers = problem["digests"]["files"], stage["parameters"]
        limit = theory.stated_as(folder, files, "the feasible set", WRITTEN)
        stage_file = theory.stage_file(folder, files, {**EQUATIONS, **WRITTEN[limit]})
        of = self.stated = {name: float(numbers[name]) for name in ("β", "μ", "r", "w", "ρ", "σ")}
        of["a_min"] = float(numbers["a_min"]) if limit == "a_min" else least_assets(numbers)
        self.p = Parameters(of["β"], of["μ"], 1 + of["r"], of["a_min"])
        held = solution["periods"][0]["stages"][key]["functions"]
        if CONSUMPTION not in held:
            raise Unread(f"the solution holds no {CONSUMPTION}")
        self.z, self.functions = None, {}
        for name in (name for name in GIVEN if name in held):
            z, self.functions[name] = by_state(name, held[name])
            if self.z is not None and not np.array_equal(z, self.z):
                raise Unread(f"{name} is stored at other values of {GIVEN[name]} than {CONSUMPTION} is of z")
            self.z = z
        self.chain = own_chain(problem.get("attached") or [])
        if self.chain:
            if len(self.chain["z"]) != len(self.z) or np.abs(self.chain["z"] - self.z).max() > SAME:
                raise Unread(f"{CONSUMPTION} is stored at other values of z than the run's chain has")
            self.chain["household"] = Household(of["β"], of["μ"], 1 + of["r"], of["a_min"], of["w"] * self.chain["labor"], self.chain["moves"])
        labor = self.chain["labor"] if self.chain else np.exp(self.z - of["σ"] ** 2 / 2)
        self.least = np.maximum(self.p.R * of["a_min"] + of["w"] * labor, of["a_min"])
        self.whole = self.functions[CONSUMPTION]
        self.functions[CONSUMPTION] = [from_the_least(*part) for part in zip(self.whole, self.least, self.z)]
        self.what = theory.what_was_read(run, stage_file, set(held) - set(self.functions))

    def way(self) -> Way:
        """How its households move, by the stage's equations and the run's own chain."""
        if not self.chain:
            raise Unread("the run's settings hold no chain that is recognized, so nothing says how its households move")
        h = self.chain["household"]
        return Way(h.a_min, h.moves, lambda k: (h.R * k + h.income[:, None])[None], lambda m, c: m - c)


def least_assets(numbers: dict) -> float:
    """−ϕ, the least assets where a stage states Aiyagari's limit, by its line for ϕ and with the least labor endowment that its normal
    z allows. That is zero, so at an interest rate above zero nobody can owe anything, and at any other everybody can owe b."""
    if abs(least := float(numbers["ℓ_min"])) > NEAR:
        raise Unread(f"the stage's ℓ_min is {least:.7g}, and the labor endowment of a normal z comes as near to zero as one likes")
    own = 0.0 if float(numbers["r"]) > 0 else float(numbers["b"])
    if not math.isclose(float(numbers["ϕ"]), own, rel_tol=SAME, abs_tol=NEAR):
        raise Unread(f"the problem holds ϕ = {float(numbers['ϕ']):.7g}, and the stage's line for it gives {own:.7g}")
    return -own


def by_state(name: str, held: dict) -> tuple[np.ndarray, list[Stored]]:
    """A stored function's values of z, and its part at each."""
    if held.get("given") != GIVEN[name]:
        raise Unread(f"{name} is not stored as a function of two arguments, the second being {GIVEN[name]}, as the stage calls it there: "
                     + (f"its `given` is {held['given']}" if held.get("given") else "it has no `given`"))
    z = np.array([float(part[GIVEN[name]]) for part in held["each"]])
    if np.any(np.diff(z) <= 0):
        raise Unread(f"{name} has its values of {GIVEN[name]} twice or out of order")
    return z, [Stored(f"{name} at {GIVEN[name]} = {value:.4g}", part) for value, part in zip(z, held["each"])]


def from_the_least(c: Stored, least: float, z: float) -> Stored:
    """A state's stored rule from the least resources a household in it can have, or from its first point where that is higher. What it
    says of the least resources is read off the line between two of its points, where none is there."""
    near = NEAR * max(1, abs(least))
    if c.x[-1] <= least + near:
        raise Unread(f"{CONSUMPTION} at z = {z:.4g} ends below the least resources that a household there can have, {least:.6g}")
    had = c.x >= least - near
    if had.all():
        return c
    x, y = c.x[had], c.y[had]
    if x[0] > least + near:
        x, y = np.append(least, x), np.append(c(least), y)
    return Stored(CONSUMPTION, {"form": "linear-interpolation", "x": x, "y": y, "below": "undefined", "above": c.above})


def own_chain(attached: list) -> dict | None:
    """The chain a run put in the place of the AR(1), from the one setting that holds `log_labor`, `labor` and `transitions`: the values
    of z, the labor endowment at each, and in each row the probabilities of the states that can follow. None where no setting
    holds one, or more than one does, or what it holds is no chain."""
    found = [(f"{row['handler']}: {name}" if name else row["handler"], held) for row in attached
             for name, held in (("", row.get("settings") or {}), *(row.get("settings") or {}).items()) if isinstance(held, dict) and CHAIN <= set(held)]
    if len(found) != 1:
        return None
    (where, held), = found
    try:
        z, labor, moves = (np.array(held[k], dtype=float) for k in ("log_labor", "labor", "transitions"))
    except (TypeError, ValueError):
        return None
    if (z.ndim != 1 or labor.shape != z.shape or moves.shape != 2 * z.shape or np.any(np.diff(z) <= 0) or np.any(moves < 0)
            or np.any(labor <= 0) or np.abs(moves.sum(1) - 1).max() > SAME):
        return None
    return {"setting": where, "z": z, "labor": labor, "moves": moves,
            **{k: held[k] for k in ("discretization", "states", "bound") if k in held}}


# The chain ---------------------------------------------------------------------------------------------------------------

def line(statement: str, off: float, held_to: str, unjudged: str | None = None) -> dict:
    """What is said of the chain in one line, from how far off it is."""
    holds = None if unjudged else off <= SAME
    return {"statement": statement, "found": off, "held_to": held_to, **({"not_judged": unjudged} if unjudged else {}), "holds": holds,
            **({"missed_by": off} if holds is False else {}), "entry": None, "argument": "The chain in the place of the AR(1)"}


def its_method(chain: dict, rho: float, sigma: float) -> tuple[str, bool, float, np.ndarray, str]:
    """The method that the chain is held to, whether that is known to be its own, by how much the chain is off, the probabilities that
    the method gives, and how far its values reach where the settings don't say. A method that the settings name is the one. Where they
    name none of these, it is the one whose numbers are nearest to the chain's, and its own where they are the same."""
    named, bound, tried = str(chain.get("discretization")).strip().lower(), chain.get("bound"), []
    says = isinstance(bound, (int, float))
    reach = bound if says else abs(float(chain["z"][-1])) / sigma
    for method in [named] if named in CHAINS else CHAINS:
        z, moves = CHAINS[method](rho, sigma, len(chain["z"]), reach)
        tried.append((float(max(np.abs(chain["z"] - z).max(), np.abs(chain["moves"] - moves).max())), method, moves))
    off, method, moves = min(tried, key=lambda one: one[0])
    return (method, named in CHAINS or off <= SAME, off, moves,
            "" if says or method != "tauchen" else f", out to {reach:.4g} standard deviations of z, as far as its own do")


def of_the_chain(run: Run) -> dict | None:
    """What the run put in the place of the AR(1): whether it is the chain that its method gives, and whether its labor endowments are
    the stage's. Beside these, how z varies on the chain, and how it does in the AR(1)."""
    if not run.chain:
        return None
    chain, rho, sigma = run.chain, run.stated["ρ"], run.stated["σ"]
    z, moves, share = chain["z"], chain["moves"], stationary(chain["moves"])
    own, (method, known, off, theirs, reach) = np.exp(z - sigma**2 / 2), its_method(chain, rho, sigma)
    means = [1.0, float(share @ own), *([float(stationary(theirs) @ own)] if known else [])]  # what the endowments may have been divided by
    out = [line(f"the chain is the one that {method.capitalize()}'s method gives for its number of states" if known else
                "the chain is the one that its method gives", off, f"at most {SAME:g} off in any value of z and any probability{reach}",
                None if known else "the settings name neither Tauchen's method nor Rouwenhorst's, and neither gives this chain; "
                f"{method.capitalize()}'s comes nearest to it")]
    off = min(float(np.abs(chain["labor"] * mean / own - 1).max()) for mean in means)
    out.append(line("the labor endowments are ℓ(z) at the chain's values of z, or these divided by their mean", off,
                    f"at most {SAME:g} off, as a share"))
    deviation = math.sqrt(share @ z**2 - (share @ z) ** 2)
    return {"setting": chain["setting"], "states": len(z), "statements": out, "varies": {
        "standard deviation of z": {"on_the_chain": deviation, "in_the_ar1": sigma},
        "correlation of z with the last period's": {
            "on_the_chain": float((share * z) @ moves @ z - (share @ z) ** 2) / deviation**2, "in_the_ar1": rho},
        "standard deviation of ℓ(z)": {"on_the_chain": math.sqrt(share @ chain["labor"] ** 2 - (share @ chain["labor"]) ** 2),
                                       "in_the_ar1": math.sqrt(math.exp(sigma**2) - 1)}}}


# What every correct solution has -----------------------------------------------------------------------------------------

def conditions(run: Run) -> dict[str, dict]:
    """The conditions that the statements assume, by their short names."""
    out = {name: {"called": called, "entry": None, "factor": factor, "found": found, "held_to": "below 1", "holds": bool(found < 1)}
           for name, called, factor, found in (("RIC", "return impatience", "return patience factor", run.p.thorn_R),
                                               ("AIC", "absolute impatience", "absolute patience factor", run.p.thorn),
                                               ("FHWC", "finite human wealth", "finite human wealth factor", run.p.fhw))}
    if run.chain:
        found = falls(run.chain["moves"])
        out["monotone chain"] = {"called": "a higher state makes higher states likelier", "entry": None,
                                 "factor": "most by which it makes any less likely", "found": found, "held_to": "at most 0, to rounding",
                                 "holds": found <= NEAR}
    return out


def statements(run: Run, given: dict[str, dict]) -> list[dict]:
    """What every correct solution has in every state, held against the stored one from the least resources that a household in the
    state can have to its last point. Each line tells of the state and the point where it is missed by most, or comes nearest to
    that."""
    p, rules, out = run.p, run.functions[CONSUMPTION], []

    def state(statement, argument, held_to, parts, called=("m", "z"), assumes=(), unjudged=None):
        """One line, from what was found in each state: the numbers found, by how much each misses, what rounding allows, and where."""
        rows = [np.broadcast_arrays(*(np.asarray(v, dtype=float) for v in part), z) for part, z in parts]
        found, missed, allowed, at, z = (np.concatenate([np.atleast_1d(row[k]) for row in rows]) for k in range(5))
        i = int(np.argmax(missed - allowed))
        applies = all(a in given and given[a]["holds"] for a in assumes)
        holds = bool(missed[i] <= allowed[i]) if applies and unjudged is None else None
        out.append({"statement": statement, "found": float(found[i]), "at": dict(zip(called, (float(at[i]), float(z[i])))), "held_to": held_to,
                    **({} if applies else {"applies": False}), **({"not_judged": unjudged} if applies and unjudged else {}), "holds": holds,
                    **({"missed_by": float(missed[i])} if holds is False else {}),
                    "entry": None, "argument": argument, **({"assumes": list(assumes)} if assumes else {})})

    def each(of):
        return [(of(i, c), z) for i, (c, z) in enumerate(zip(rules, run.z))]

    def spent(i, c):
        some = c.x > p.a_min
        return c.x[some], c.y[some] / (c.x[some] - p.a_min)

    state("consumption leaves the least assets allowed, or more", "What a household may spend",
          "at most 1, as a share of the resources above the lowest", each(lambda i, c: (s := spent(i, c)) and (s[1], s[1] - 1, 1e-12, s[0])))
    if run.chain:
        c = rules[0]
        share = float(c.y[0] / (c.x[0] - p.a_min))
        begins = None if c.x[0] <= run.least[0] * (1 + NEAR) or share > 1 - NEAR else (
            f"the stored rule begins at m = {c.x[0]:.6g}, and such a household can have as little as {run.least[0]:.6g}")
        state("the constraint binds for a household with the lowest income and the least assets", "Where the constraint binds",
              "1, as the share of the resources above the lowest that is consumed", [((share, 1 - share, NEAR, c.x[0]), run.z[0])],
              assumes=("AIC", "monotone chain"), unjudged=begins)
    state("consumption is at least the limiting MPC times the resources above the lowest", "The least slope",
          f"at least {p.mpc_min:.6g}, as a share of them", each(lambda i, c: (s := spent(i, c)) and (s[1], p.mpc_min - s[1], 1e-12, s[0])))
    state("the MPC is at least its limit as resources grow", "The least slope", f"at least {p.mpc_min:.6g}",
          each(lambda i, c: (c.slopes, p.mpc_min - c.slopes, c.rounding, c.x[:-1])))
    state("the MPC is at most one", "The greatest slope", "at most 1", each(lambda i, c: (c.slopes, c.slopes - 1, c.rounding, c.x[:-1])))
    if all(len(c.x) > 2 for c in rules):
        state("the MPC falls as resources grow: consumption is concave", "Concavity", "a rise of at most 0",
              each(lambda i, c: (np.diff(c.slopes), np.diff(c.slopes), c.rounding[1:] + c.rounding[:-1], c.x[1:-1])))
    if run.chain and p.mpc_min > 0 and p.fhw < 1:
        human = run.chain["household"].human_wealth()
        state("consumption is at most what it would be under perfect foresight of the income the chain expects", "Perfect foresight is the most",
              "at most 1, as a share of that",
              each(lambda i, c: (s := c.y / (p.mpc_min * (c.x + human[i])), s - 1, 1e-12, c.x)), assumes=("RIC", "FHWC"))
    if run.chain and len(rules) > 1:
        def rise(i):
            low, high = rules[i], rules[i + 1]
            m = np.unique(np.concatenate([low.x, high.x]))
            m = m[(m >= max(low.x[0], high.x[0])) & (m <= min(low.x[-1], high.x[-1])) & (low(m) > 0)]
            return high(m) / low(m) - 1, 1 - high(m) / low(m), 1e-12, m
        state("a household with a higher income now does not consume less at the same m", "What a higher income does",
              "a change of at least 0 from each state to the next, as a share", [(rise(i), run.z[i + 1]) for i in range(len(rules) - 1)],
              assumes=("monotone chain",))
    for name, where in ((ENDING, "a"), (ARRIVING, "k")):
        if name in run.functions:
            parts = []
            for f, z in zip(run.functions[name], run.z):
                change = f.changes()
                parts.append(((change, np.maximum(change, -np.min(f.y)), -1e-300, f.x[:-1]), z))
            state(f"{name} is positive and falls", "Marginal values", "a change below 0 from each point to the next, as a share", parts,
                  (where, GIVEN[name]))
    return out


# The stage's equations among the stored functions ------------------------------------------------------------------------

def equations(run: Run, most: float | None = None) -> list[dict]:
    """By how much the stored functions miss each of the stage's equations, at most over the states and their stored points, as a share of
    the consumption the equation asks for, with the run's chain in the place of the AR(1); or why it cannot be asked. Where
    the asker gives the most a miss may be, each says whether it holds by that."""
    p = run.p
    c, v, w = (run.functions.get(name) for name in (CONSUMPTION, ENDING, ARRIVING))
    lacks = {name: f"the run stores no {name}" for name, f in ((ENDING, v), (ARRIVING, w)) if f is None}
    if not run.chain:
        lacks["chain"] = "the run's settings hold no chain that this check recognizes"

    def state(equation, needs, misses, called):
        def in_every_state():
            parts = [(*misses(i), z) for i, z in enumerate(run.z)]
            miss, *at = (np.concatenate([np.broadcast_to(part[k], np.shape(part[0])) for part in parts]) for k in range(3))
            return miss, dict(zip(called, at))
        return theory.an_equation(equation, None, [lacks[name] for name in needs if name in lacks], in_every_state, most)

    def euler(i):
        m, y, f = c[i].x, c[i].y, v[i]
        a, near = m - y, ROUNDING * np.maximum(1, np.abs(m))
        spends = (y > 0) | (m - p.a_min > near)                   # or could, and then a rule by which it does not misses all of it
        within = np.isin(m, run.whole[i].x) & spends & (a >= f.x[0]) & (a <= f.x[-1])      # and not where the rule was read off a line
        miss, held = y[within] / p.worth(f(a[within])) - 1, (a - p.a_min <= near)[within]
        return np.where(held, np.maximum(miss, 0), miss), m[within]

    def arrival(i):
        f, h = w[i], run.chain["household"]
        ahead = np.stack([rule(h.R * f.x + income) for rule, income in zip(c, h.income)])
        return p.worth(f.y) / p.worth(h.R * h.moves[i] @ ahead ** -p.mu) - 1, f.x

    def connector(i):
        within = (v[i].x >= w[i].x[0]) & (v[i].x <= w[i].x[-1])
        return p.worth(v[i].y[within]) / p.worth(w[i](v[i].x[within])) - 1, v[i].x[within]

    return [state("u′(c) = β D_{a}V[>], and at least that where the constraint binds", (ENDING,), euler, ("m", "z")),
            state("D_{k}V[<] = E[(1 + r) u′(c)], with the run's chain in the place of the AR(1)", (ARRIVING, "chain"), arrival, ("k", "z_k")),
            state("D_{a}V[>] = D_{k}V[<] at k = a and z_k = z_a", (ENDING, ARRIVING), connector, ("a", "z_a"))]


# How far it is from a solution computed here -----------------------------------------------------------------------------

def apart(run: Run, household: Household, goal: float) -> dict | None:
    """The stored functions beside the module's own solution of a household's problem, in every state: how far above and below it they lie
    at most, as shares of it, from the least resources and the least assets to their last points. Consumption is set beside it at the
    points of both and between them, and a marginal value at its own points and, apart from that, between them. What a rule says of
    resources that no household in its state can have is measured by itself. None where the module finds no solution."""
    h, rules, within = solved(household, goal)
    if rules is None:
        return None
    moves = h.moves_from(run.z) if h.quadrature else h.moves      # for the AR(1), one more step gives the rule at the run's own z
    own = Rules(h, rules.a, *step(h, rules, rules.a, moves)) if h.quadrature else rules

    def extremes(where, given, parts):
        off, at, z = (np.concatenate([np.broadcast_to(part[k], np.shape(part[0])) for part in parts]) for k in range(3))
        i, j = int(np.argmax(off)), int(np.argmin(off))
        return {"measured_at": len(off), **{way: {"share": max(0.0, share), where: float(at[k]), given: float(z[k])}
                                            for way, k, share in (("above", i, float(off[i])), ("below", j, -float(off[j])))}}

    def consumption(i, c, low, high):
        m = np.unique(np.concatenate([[low, high], c.x, own.x[i]]))
        m = m[(m >= low) & (m <= high)]
        m = np.concatenate([m, (m[1:] + m[:-1]) / 2])
        m = m[m > run.p.a_min]
        return c(m) / own.of(i, m) - 1, m, run.z[i]

    def marginal(i, f, between):
        x = f.x[np.isfinite(f.y) & (f.x >= run.p.a_min)]
        x = (x[:-1, None] + np.diff(x)[:, None] * np.array([0.25, 0.5, 0.75])).ravel() if between else x
        return f(x) * run.p.discount * step(h, rules, x, moves[[i]])[0][0] ** run.p.mu - 1, x, run.z[i]

    out = {CONSUMPTION: extremes("m", "z", [consumption(i, c, c.x[0], c.x[-1]) for i, c in enumerate(run.functions[CONSUMPTION])])}
    for name, where in ((ENDING, "a"), (ARRIVING, "k")):
        if name in run.functions:
            at_them, off_them = (extremes(where, GIVEN[name], [marginal(i, f, between) for i, f in enumerate(run.functions[name])])
                                 for between in (False, True))
            out[name] = {**at_them, "between_its_points": off_them}
    lower = [consumption(i, c, c.x[0], least) for i, (c, least) in enumerate(zip(run.whole, run.least)) if c.x[0] < least * (1 - NEAR)]
    return {"known_within": within, "functions": out,
            "constraint_binds_up_to": where_it_binds(run, own.x[:, 0]), **({"under_the_least_resources": extremes("m", "z", lower)} if lower else {})}


def where_it_binds(run: Run, up_to) -> list[float | None]:
    """By state, the highest m at which the constraint binds, or none where that is below the least a household there can have."""
    return [float(m) if m >= least * (1 - NEAR) else None for m, least in zip(up_to, run.least)]


def beyond(run: Run) -> dict:
    """What comes of reading the stored functions above their last points, reported and not judged: for each function, that of the state in
    which it comes to what no solution has at the least m, or else that of the state whose last point is the lowest."""
    human = run.chain["household"].human_wealth() if run.chain and run.p.fhw < 1 else [math.inf] * len(run.z)
    out = {}
    for name, parts in run.functions.items():
        said = [{GIVEN[name]: float(z), **theory.beyond(SimpleNamespace(mpc_min=run.p.mpc_min, h=1 + human[i]), {name: f})[name]}
                for i, (f, z) in enumerate(zip(parts, run.z))]
        out[name] = min(said, key=lambda b: (min(b.get("above_perfect_foresight_from", math.inf), b.get("negative_from", math.inf)), b["last_point"]))
    return out


# The answer --------------------------------------------------------------------------------------------------------------

SAYS = ("A solution inside every bound need not be the right one: what the equations and the distances say is how wrong it can be. The "
        "distance from the AR(1)'s own solution has in it what the run's chain costs, beside the cost of its grid and any mistake, and no "
        "verdict rests on it. Nothing here says that the stage file states the model its author meant.")
OWES = {True: "its endowment can come as near to zero as one likes, so nobody could be certain to repay a debt, and a limit below zero is one "
              "that only a chain allows",                          # by whether the interest rate is above zero
        False: "a household may owe something, since at such an interest rate a debt never has to be repaid, and this check solves the "
               "AR(1)'s problem only for one that may not"}
UNFOUND = "this check's own method does not settle for these parameters"


def hold(run: Path, most: float | None = None, folder: Path | None = None) -> dict:
    """A stored solution held to the theory: what theory.yml says of it. The arguments are those of trellis_theory.hold."""
    name, run = run.name, Run(run, folder or run.parents[1])
    of, given = run.stated, conditions(run)
    said, asked, chain = statements(run, given), equations(run, most), of_the_chain(run)
    out = {"form": FORM, "core_version": VERSION, "solution": name, **run.what,
           "verdict": verdict([*asked, *(chain or {}).get("statements", []), *said]), "conditions": given, "statements": said,
           "own_chain": chain, **({} if most is None else {"equations_asked_within": most}), "equations": asked,
           "owes": of["a_min"] < 0, "distances": None}
    if given["RIC"]["holds"]:                                     # the bounds on the module's own solutions rest on it
        spends_all = [theory.spends_all_up_to(run.p, c) for c in run.functions[CONSUMPTION]]
        out["distances"] = {
            "stored": {"least_resources": run.least.tolist(), "constraint_binds_up_to": [
                None if m == run.p.a_min else m for m in spends_all]},
            "from_the_true_solution": apart(run, Autoregressive(of["β"], of["μ"], 1 + of["r"], of["w"], of["ρ"], of["σ"]), 3e-5)
            if not out["owes"] else None,
            "from_the_solution_on_its_own_chain": run.chain and apart(run, run.chain["household"], 1e-6)}
    return {**out, "beyond_the_last_point": beyond(run), "says": SAYS}


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    out = [f"  {theory.IN_ALL[answer['verdict']]}", *theory.condition_lines(answer),
           "  What every correct solution has in every state, from the least resources a household there can have to the stored rule's last "
           "point: where it comes nearest to a miss",
           *theory.statement_lines(answer["statements"]),
           "  The stage's equations among the stored functions, at their own points and in every state: the most each is missed by, as a "
           "share of consumption", *theory.equation_lines(answer)]
    if chain := answer["own_chain"]:
        out += [f"  The run's chain in the place of the AR(1): {chain['states']} states, the setting {chain['setting']}",
                *theory.statement_lines(chain["statements"])]
        out += [f"      {what}: {s['on_the_chain']:.4g}, where the AR(1) has {s['in_the_ar1']:.4g}" for what, s in chain["varies"].items()]
    else:
        out.append("  What the chain costs is not told apart from what the grid costs, since the chain is not known")
    if held := answer["distances"]:
        true, own = held["from_the_true_solution"], held["from_the_solution_on_its_own_chain"]
        why_not = OWES[answer["conditions"]["FHWC"]["holds"]] if answer["owes"] else UNFOUND
        for called, there, why in (("the true solution, that of the AR(1) itself", true, why_not),
                                   ("the solution of the same problem with its own chain", own, UNFOUND)):
            out += (theory.distance_lines(called, there) if there else
                    [f"  No distance from {called}: {why}"] if chain or there is true else [])
        if lower := (own or true or {}).get("under_the_least_resources"):
            out.append(f"    Under the least resources that a household in its state can have, where none is and nothing is judged, {CONSUMPTION} is at "
                       f"most {theory.off_by(lower)}")
    else:
        out.append("  No distance from the true solution: return impatience fails, and the bound rests on it")
    out.append("  Above its last point, by the reading its file gives")
    for name, b in answer["beyond_the_last_point"].items():
        more = ([f"the MPC is {b['limiting_mpc']['stored']:.6g} in the limit, and {b['limiting_mpc']['true']:.6g} in the true solution"]
                if "limiting_mpc" in b else [])
        more += [f"above perfect foresight from m = {b['above_perfect_foresight_from']:.4g}"] if "above_perfect_foresight_from" in b else []
        more += [f"negative from {b['negative_from']:.4g}"] if "negative_from" in b else []
        out.append(f"    {name} at {GIVEN[name]} = {b[GIVEN[name]]:.4g}, from {b['last_point']:.4g}: {'; '.join([b['read'], *more])}")
    return out
