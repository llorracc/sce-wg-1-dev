"""A stored solution of a household with perfect foresight held to the theory: `wg1core trellis-theory` on a run whose stage has no
shocks, and no limit on debt but what can be repaid.

    wg1core trellis-theory <trellis folder>/solutions/<solution> ... [--equations-within 1e-6]

Income is certain and grows by the factor Γ, and every quantity is a ratio to it. Of such a household the true solution is known
exactly:

    c(m) = κ(m - 1 + h),    κ = 1 - Þ_R,    Þ_R = (βR)^(1/ρ)/R,    h = 1/(1 - Γ/R).

Þ_R is the return patience factor, and h is human wealth, this period's income among it. That takes return impatience, Þ_R < 1, and
finite human wealth, Γ/R < 1. Where one of them fails, no solution exists that a run could be held to, and the run is refused.

The check asks three things of a stored solution, with nothing of the toolkit's and no other solution beside it.

**Has it what every correct one has,** however many steps back its iteration took? The rule is a line at each of them. It leaves no
less than the most that a household can owe, 1 - h, and its slope is between κ and one.

**Do the stage's equations hold among the stored functions?** Each is asked at the stored points, and where a household owns as much as
it could have owed at most, which is m = 1 + h. Its two sides are read as consumption. By how much they differ is a share of what a
household without assets consumes, κh, and not of consumption where it is asked, since that goes to zero with what can still be
borrowed.

**How far is it from the closed form?** The largest difference in consumption, from the stored rule's first point to m = 1 + h. It is an
absolute one, in units of permanent income, for the same reason. Both rules are lines between the stored points, so it is found
exactly, at one of them or at the end. It holds all that is left of the iteration, and any mistake.

schemas/theory-check.md has the arguments, under "A household with perfect foresight". The answer is printed and written into theory.yml
beside the run, as for a buffer-stock model. No verdict rests on the distance.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import NamedTuple

import numpy as np

from . import VERSION, trellis
from . import trellis_theory as theory
from .buffer_stock import Unread
from .trellis_theory import ARRIVING, CONSUMPTION, ENDING, ROUNDING, Stored, passes, verdict

__all__ = ["hold", "passes", "table"]                             # what trellis_theory.py asks of the module that answers

FORM = "stored solution of a household with perfect foresight held to the theory, provisional form of 29 December 2026"
EQUATIONS = {  # the stage's, as its file writes them, without their notes
    "market resources": "m = R*k/Γ + 1",
    "end-of-period assets": "a = m - c",
    "utility": "𝑢(c : ℝ₊₊) := c^(1-ρ)/(1-ρ)",
    "the choice": "c = argmax_{cp : Γ_c(m)}(𝑢(cp) + β*V[>])",
    "the value of a decision": "V = 𝑢(c) + β*V[>]",
    "human wealth": "h = 1 + h[>]",
    "the value on arrival": "V[<] = Γ^(1-ρ) * V",
    "human wealth on arrival": "h[<] = h*Γ/R"}
WRITTEN = {  # what a file can write in two ways: nobody is at the end of the set, with nothing to consume in any period after it
    "with its end": {"the feasible set": "Γ_c(x : Xm) := {c : ℝ₊₊ | c <= x + h[>]}"},
    "without its end": {"the feasible set": "Γ_c(x : Xm) := {c : ℝ₊₊ | c < x + h[>]}"}}


class Household(NamedTuple):
    """A household with perfect foresight, by the stage's own letters, and its closed form."""
    β: float
    ρ: float
    R: float
    Γ: float

    @property
    def thorn_R(self) -> float:
        return (self.β * self.R) ** (1 / self.ρ) / self.R

    @property
    def fhw(self) -> float:
        return self.Γ / self.R

    @property
    def mpc(self) -> float:
        return 1 - self.thorn_R

    @property
    def h(self) -> float:
        return 1 / (1 - self.fhw)

    @property
    def without_assets(self) -> float:
        """What it consumes when it begins a period with no assets, and so with m = 1."""
        return self.mpc * self.h

    @property
    def top(self) -> float:
        """The resources of one that owns h - 1, as much as the most that one can owe."""
        return 1 + self.h

    def consumes(self, m):
        """Its consumption, undefined where it could not repay what it owes."""
        return np.where(m >= 1 - self.h, self.mpc * (m - 1 + self.h), np.nan)

    def worth(self, value):
        """The consumption at which β times this marginal value is marginal utility: none where that is infinite."""
        return (self.β * value) ** (-1 / self.ρ)


# What a run holds --------------------------------------------------------------------------------------------------------

def has_perfect_foresight(run: Path) -> bool:
    """Whether a run's problem is one stationary period of one stage that hands on assets alone and has no shocks."""
    try:
        [period] = json.loads((run / trellis.PROBLEM).read_text(encoding="utf-8"))["periods"]
        [stage] = period["stages"].values()
        return period.get("stationary") == {"a": "k"} and stage["distributions"] == {}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False                                              # trellis_theory.py says what is wrong with it


def read(run: Path, folder: Path) -> tuple[Household, dict[str, Stored], dict]:
    """The household whose problem a run solved, the functions that it stored, and what was read."""
    problem, solution = theory.documents(run, folder)
    (key, stage), = problem["periods"][0]["stages"].items()
    files = problem["digests"]["files"]
    known = theory.stage_file(folder, files, {**EQUATIONS, **WRITTEN[theory.stated_as(folder, files, "the feasible set", WRITTEN)]})
    p = Household(*(float(stage["parameters"][name]) for name in Household._fields))
    for called, factor in (("return patience factor", p.thorn_R), ("finite human wealth factor", p.fhw)):
        if factor >= 1:
            raise Unread(f"the problem has no solution that a run could be held to, since the {called} is {factor:.6g} and has to be below one")
    held = solution["periods"][0]["stages"][key]["functions"]
    functions = {name: Stored(name, held[name]) for name in (CONSUMPTION, ENDING, ARRIVING) if name in held}
    if CONSUMPTION not in functions:
        raise Unread(f"the solution holds no {CONSUMPTION}")
    if functions[CONSUMPTION].x[0] >= p.top:
        raise Unread(f"{CONSUMPTION} is stored for no resources below m = {p.top:.6g}, up to which it is set beside the closed form")
    return p, functions, theory.what_was_read(run, known, set(held) - set(functions))


# What every correct solution has -----------------------------------------------------------------------------------------

def conditions(p: Household) -> dict[str, dict]:
    """The two conditions under which there is a solution. Both hold, since a problem without one is refused."""
    return {name: {"called": called, "entry": entry, "factor": factor, "found": getattr(p, place), "held_to": "below 1", "holds": True}
            for name, (entry, called, factor, place) in theory.CONDITIONS.items() if name in ("RIC", "FHWC")}


def statements(p: Household, c: Stored) -> list[dict]:
    """What the rule has at every step of the iteration, held against the stored one from its first point to its last."""
    def state(statement, argument, found, held_to, missed_by, allowed, i):
        holds = bool(missed_by[i] <= allowed[i])
        return {"statement": statement, "found": float(found[i]), "at": float(c.x[i]), "held_to": held_to, "holds": holds,
                **({} if holds else {"missed_by": float(missed_by[i])}), "entry": None, "argument": argument}

    left, slack = c.x - c.y, ROUNDING * np.maximum(1, np.abs(c.x))
    return [
        state("consumption leaves no more debt than can be repaid", "What a household may spend", left, f"at least {1 - p.h:.6g}",
              1 - p.h - left, slack, np.argmin(left)),
        state("the MPC is at least its limit", "The slope", c.slopes, f"at least {p.mpc:.6g}", p.mpc - c.slopes, c.rounding,
              np.argmin(c.slopes + c.rounding)),
        state("the MPC is at most one", "The slope", c.slopes, "at most 1", c.slopes - 1, c.rounding, np.argmax(c.slopes - c.rounding))]


def equations(p: Household, functions: dict[str, Stored], most: float | None = None) -> list[dict]:
    """By how much the stored functions miss each of the stage's equations, at most over the stored points and at m = 1 + h, as a share of
    what a household without assets consumes; or why it cannot be asked. Where the asker gives the most a miss may be, each says
    whether it holds by that."""
    c, v, w = (functions.get(name) for name in (CONSUMPTION, ENDING, ARRIVING))
    lacks = {name: f"the run stores no {name}" for name, f in ((ENDING, v), (ARRIVING, w)) if f is None}

    def state(equation, needs, called, points, sides):
        def misses():
            at = np.unique(points())
            one, other = sides(at)
            return (one - other) / p.without_assets, {called: at}
        return theory.an_equation(equation, None, [lacks[name] for name in needs if name in lacks], misses, most)

    return [
        state("u′(c) = β D_{a}V[>]", (ENDING,), "m", lambda: [*c.x, p.top], lambda m: (c(m), p.worth(v(m - c(m))))),
        state("D_{k}V[<] = R Γ^(−ρ) u′(c)", (ARRIVING,), "k", lambda: [*w.x, p.h - 1],
              lambda k: (p.worth(w(k)), p.worth(p.R * (p.Γ * c(p.R * k / p.Γ + 1)) ** -p.ρ))),
        state("D_{a}V[>] = D_{k}V[<] at k = a", (ENDING, ARRIVING), "a", lambda: [*v.x, p.h - 1], lambda a: (p.worth(v(a)), p.worth(w(a))))]


# How far it is from the closed form ---------------------------------------------------------------------------------------

def apart(p: Household, c: Stored) -> dict:
    """How far above and below the closed form the stored rule lies at most, in consumption, over all the resources that the two
    have in common up to m = 1 + h; and the numbers that say how they differ, each with the true one."""
    m = np.append(c.x[c.x < p.top], p.top)
    m = m[np.isfinite(c(m))]
    off = c(m) - p.mpc * (m - 1 + p.h)
    beside = {"the MPC past the last point": (c.limit, p.mpc), "what a household without assets consumes": (float(c(1.0)), p.without_assets),
              "the least resources": (float(c.x[0]), 1 - p.h)}
    return {"measured_to": p.top,
            **{way: {"consumption": max(0.0, float(share[i])), "m": float(m[i])} for way, share in (("above", off), ("below", -off))
               for i in [int(np.argmax(share))]},
            "beside": {what: {"stored": float(stored), "true": true, "off_by": float(stored - true)} for what, (stored, true) in beside.items()
                       if stored is not None and np.isfinite(stored)}}


# The answer --------------------------------------------------------------------------------------------------------------

SAYS = ("The true solution is known exactly here, so the distance from it holds all that is left of the run's iteration, and any mistake. No "
        "verdict rests on it, since the theory sets no tolerance. Nothing here says that the stage file states the model its author meant.")


def hold(run: Path, most: float | None = None, folder: Path | None = None) -> dict:
    """A stored solution held to the theory: what theory.yml says of it. The arguments are those of trellis_theory.hold."""
    p, functions, what = read(run, folder or run.parents[1])
    said, asked = statements(p, functions[CONSUMPTION]), equations(p, functions, most)
    return {"form": FORM, "core_version": VERSION, "solution": run.name, **what, "verdict": verdict([*asked, *said]), "conditions": conditions(p),
            "closed_form": {"mpc": p.mpc, "human_wealth": p.h, "entry": "BSM_0000115"}, "statements": said,
            **({} if most is None else {"equations_asked_within": most}), "equations": asked,
            "distances": {"from_the_closed_form": apart(p, functions[CONSUMPTION])}, "says": SAYS}


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    held, form = answer["distances"]["from_the_closed_form"], answer["closed_form"]
    ways = [f"{held[way]['consumption']:.5g} {way} at m = {held[way]['m']:.6g}" for way in ("above", "below") if held[way]["consumption"]]
    return [f"  {theory.IN_ALL[answer['verdict']]}", *theory.condition_lines(answer),
            f"    So the true rule is c = {form['mpc']:.6g} (m - 1 + {form['human_wealth']:.6g})  [{form['entry']}]",
            "  What every correct solution has, from the stored one's first point to its last", *theory.statement_lines(answer["statements"]),
            "  The stage's equations among the stored functions: the most each is missed by, as a share of what a household without assets "
            "consumes", *theory.equation_lines(answer),
            f"  How far it is from the closed form, in consumption, up to m = {held['measured_to']:.6g}",
            f"    {CONSUMPTION}: at most {', and '.join(ways) or '0'}",
            *(f"    {what}: {x['stored']:.7g}, there {x['true']:.7g}, off by {x['off_by']:.2g}" for what, x in held["beside"].items())]
