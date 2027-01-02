"""A stored solution held to the theory: the `wg1core trellis-theory` command.

    wg1core trellis-theory <trellis folder>/solutions/<solution> ... [--equations-within 1e-6]

It also takes a run of `trellis-simulate`, <trellis folder>/simulations/<simulation>: trellis_sample.py says what it asks of
one that drew its households, and trellis_histogram.py of one that computed what share of them has the resources of each point. It
takes a run of an experiment too, <experiment>/runs/<run>/solution or .../simulation (trellis_experiment.py). And it takes a
solution of two other households, one with persistent income and one with perfect foresight: trellis_persistent.py and
trellis_perfect_foresight.py say what it asks of these, and trellis_population.py of a computed population of the first. What
follows is of a solution of a buffer-stock model.

The command reads a run of `trellis-solve`: the problem it solved, problem.json, and the functions it stored,
solution.json. It asks three things, with nothing of the toolkit's and no other solution beside it.

**Has the stored solution what every correct solution of its model has?** The parameters and the distributions alone give
bounds on consumption and on the marginal propensity to consume, the concavity of consumption, where the constraint
binds, and one target. An endogenous grid method keeps each of these whatever its nodes and grid, so its result breaks one
only by a mistake, or by how the rule is read outside its points. A method that reads the marginal value between its points
can miss those that rest on its shape there, by its own approximation. The answer says where, and by how much, and where the
problem names such a method it does not count them.

**Do the stage's equations hold among the stored functions?** Each is asked at the stored points, on the nodes the run
gave the shocks where its settings hold them. There a right translation for an endogenous grid method misses by rounding
and by what is left of the iteration, and a wrong one by more, however small the approximation's own error. The nodes are
then themselves held to the distributions, by their means and standard deviations.

**How far is it from the true solution?** The module solves the problem itself, with a bound on how far its own answer is
from the true one (buffer_stock.py), and measures how far the stored functions are from that answer; then once more on the
run's own nodes, so that what the nodes cost is seen apart from what the grid costs.

schemas/theory-check.md has the argument for each statement and for the bound, says what in the bound is an estimate, and
names the statements that the ontology of buffer-stock models has.

The answer is printed, and written into theory.yml beside the run, a file of the command's own that no digest covers. It
gives a verdict: the solution holds where every line that applies was judged and holds, and fails where one fails. An
equation is judged only where the asker gives the most that it may be missed by, with `--equations-within` or, for every run
of a trellis folder, in the folder's own file theory-check.yml. The command exits nonzero where a line fails and, where
that most is given, where one could not be judged; and never for a distance, for which the theory sets no tolerance.

A run of a trellis folder that keeps theory-check.yml is asked this by the command that makes it (trellis.py), and its
record holds the answer in short, which `recorded` gives.

**What it cannot say.** A solution inside every bound need not be the right one; the equations and the distances say more,
and none of them says that the stage file states the model its author meant. The equations the module knows are those of
`EQUATIONS` and, for the limits on borrowing, one of the three sets of `CONSTRAINT`, word for word, and it refuses a stage file
that has others.
"""

from __future__ import annotations

import json
import math
import re
import sys
import traceback
from pathlib import Path

import numpy as np
import yaml

from . import VERSION, trellis
from .buffer_stock import Distribution, Problem, Unread, cubics, natural_limit, solve, step, target

FORM = "stored solution held to the theory, third provisional form of 1 January 2027"
PROBLEM_FORMS = ("stated problem, provisional form of 19 December 2026",
                 "stated problem, provisional form of 22 December 2026")
SOLUTION_FORMS = ("stored solution, provisional form of 19 December 2026",
                  "stored solution, provisional form of 29 December 2026")   # in which a function may be stored through another
EQUATIONS = {  # the stage's equations as its file writes them, without their notes
    "market resources": "m = R*k/(𝒢*ψ) + ξ",
    "end-of-period assets": "a = m - c",
    "utility": "𝑢(c : ℝ₊₊) := c^(1-ϱ)/(1-ϱ)",
    "the choice": "c = argmax_{cp : 𝒞(m)}(𝑢(cp) + β*ℒ*V[>])",
    "the value of a decision": "V = 𝑢(c) + β*ℒ*V[>]",
    "the value on arrival": "V[<] = E_{ψ,ξ}((𝒢*ψ)^(1-ϱ) * V)"}
CONSTRAINT = {  # by the limits on borrowing that the stage states, which its line for the feasible set tells
    "artificial": {"the feasible set": "𝒞(x : Xm) := (0, x - a_Art]"},
    "natural": {"the feasible set": "𝒞(x : Xm) := (0, x + h_min[>])", "the least income ahead": "h_min = ξ_u + h_min[>]",
                "the least income ahead, on arrival": "h_min[<] = (𝒢*ψ_min/R)*h_min"},
    "both": {"the feasible set": "𝒞(x : Xm) := {c : ℝ₊₊ | x - c >= a_Art, x - c >= -h_min[>]}",
             "the least income ahead": "h_min = ξ_min + h_min[>]", "the least income ahead, on arrival": "h_min[<] = (𝒢*ψ_min/R)*h_min"}}
LEAST_INCOME = {"natural": "ξ_u", "both": "ξ_min"}               # the parameter that holds it, where the stage states the natural limit
CONSUMPTION, ENDING, ARRIVING = "c[~]", "D_{a}V[>]", "D_{k}V[<]"
POWER = r"(\w+)\((\w+) : ℝ₊₊\) := \2\^\(-(\w+)\)"             # a function that is a power of its argument, as marginal utility is
ROUNDING = 16 * np.finfo(float).eps
NONE = 1e-9                                                      # savings of at most this share of consumption are none (`to_the_limit`)
STRAIGHT, CURVED = ("linear-interpolation", "point-slope"), "cubic-hermite"   # the forms of a stored function that are read here
POINTWISE = "!egm"                                               # the method that reads a marginal value at its points alone
HOLDS, FAILS, OPEN = "holds", "fails", "not judged"


# What a run holds --------------------------------------------------------------------------------------------------------

class Stored:
    """A function a solution holds, linear between its points, and beyond them what its file says. Where it is stored `through`
    a power (`documents`), the line is that of an inner function x, and the stored one is x^(-power): as a marginal value is
    marginal utility of consumption. It is infinite where x is zero, and it is undefined below that.

    A function that may be `curved` can also be, between each two points, the cubic that has their values and the slopes that the file
    holds for them under `dydx`. Beyond its points it goes on along a line with the slope at the last of them."""

    def __init__(self, name: str, held: dict, curved: bool = False):
        cubic = curved and held.get("form") == CURVED
        if held.get("form") not in STRAIGHT and not cubic:
            raise Unread(f"{name} is stored in the form {held.get('form')!r}: this check reads the two that are linear "
                         "between points" + (f", and {CURVED}" if curved else ""))
        self.x, self.line, self.power = np.array(held["x"], dtype=float), np.array(held["y"], dtype=float), held.get("through")
        if not np.all(np.diff(self.x) > 0):
            raise Unread(f"{name} has two values at one point, or points out of order")
        if self.power is not None and np.any(self.line < 0):
            raise Unread(f"{name} is stored through a power of a number below zero, {self.line.min():g}, which has none")
        self.y = self.of(self.line)
        self.below, self.above = held["below"], held["above"]
        self.slopes = np.diff(self.line) / np.diff(self.x)
        size = np.maximum(np.abs(self.x), np.abs(self.line))
        self.rounding = ROUNDING * (size[1:] + size[:-1]) / np.diff(self.x)       # how far rounded points can put a slope off
        self.first, last, self.cubic, self.marks = self.slopes[0], self.slopes[-1], None, (self.x, self.y)
        if cubic:
            at = np.array(held["dydx"], dtype=float)
            if at.shape != self.x.shape or not np.all(np.isfinite(at)):
                raise Unread(f"{name} holds no slope, or none that is a number, for one or more of its points")
            self.first, last, self.cubic = at[0], at[-1], (at[:-1], *cubics(self.x, self.line, at))
            self.marks = self.and_where_it_turns()
        self.limit = self.above["slope"] if isinstance(self.above, dict) else last if self.above == "extend" else None

    def of(self, line):
        """The stored function's value where its line has this one."""
        if self.power is None:
            return line
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(line >= 0, np.abs(line) ** -self.power, np.nan)

    def and_where_it_turns(self) -> tuple[np.ndarray, np.ndarray]:
        """The points of a curve and, in their order, those between them where it ceases to rise or to fall, with its values there. One whose
        value is that of a point beside it, but for rounding, is none."""
        slope, second, third = self.cubic
        with np.errstate(divide="ignore", invalid="ignore"):                               # where slope + 2 second t + 3 third t² is zero
            q = -(second + np.copysign(np.sqrt(second**2 - 3 * third * slope), second))
            t = np.stack([q / (3 * third), slope / q], axis=1)
        piece, which = np.nonzero((t > 0) & (t < np.diff(self.x)[:, None]))
        at = self.x[piece] + t[piece, which]
        value = self.of(self.inside(at))
        apart = np.minimum(np.abs(value - self.y[piece]), np.abs(value - self.y[piece + 1])) > ROUNDING * np.abs(value)
        x, y = np.append(self.x, at[apart]), np.append(self.y, value[apart])
        order = np.argsort(x)
        return x[order], y[order]

    def inside(self, at: np.ndarray) -> np.ndarray:
        """Its line, or its curve, between the first point and the last."""
        if self.cubic is None:
            return np.interp(at, self.x, self.line)
        piece = np.clip(np.searchsorted(self.x, at, side="right") - 1, 0, len(self.x) - 2)
        (slope, second, third), t = (part[piece] for part in self.cubic), at - self.x[piece]
        return self.line[piece] + t * (slope + t * (second + t * third))

    def changes(self) -> np.ndarray:
        """By what share it changes from each point to the next, those where a curve turns among them. From where it is infinite it falls by
        all of it."""
        y = self.marks[1]
        with np.errstate(invalid="ignore"):
            change = np.diff(y) / np.abs(y[:-1])
        return np.where(np.isinf(y[:-1]), np.where(np.isfinite(y[1:]), -1.0, 0.0), change)

    def __call__(self, at):
        at, (x, y) = np.asarray(at, dtype=float), (self.x, self.line)
        low = y[0] + self.first * (at - x[0]) if self.below == "extend" else np.nan
        if isinstance(self.above, dict):
            high = (self.above["intercept"] + self.above["slope"] * at
                    - self.above["gap"] * np.exp(-self.above["decay"] * np.maximum(at - x[-1], 0)))
        else:
            high = y[-1] + self.limit * (at - x[-1]) if self.above == "extend" else np.nan
        return self.of(np.where(at < x[0], low, np.where(at > x[-1], high, self.inside(at))))


def documents(run: Path, folder: Path | None = None) -> tuple[dict, dict]:
    """The problem a run solved and the solution it stored, as their files say them, in forms this check reads. Where a function
    is stored through another, `through` is no longer that one's name here and is its power."""
    try:
        problem, solution = (json.loads((run / name).read_text(encoding="utf-8")) for name in (trellis.PROBLEM, trellis.SOLVED))
    except (OSError, ValueError) as e:
        raise Unread(f"no run of a solution: {e}") from None
    if problem.get("form") not in PROBLEM_FORMS or solution.get("form") not in SOLUTION_FORMS:
        raise Unread(f"{trellis.PROBLEM} is in the form {problem.get('form')!r} and {trellis.SOLVED} in the form "
                     f"{solution.get('form')!r}, which this check does not read")
    if problem.get("parameterization") != solution.get("parameterization"):
        raise Unread("the problem and the solution are of two parameterizations")
    for i, period in enumerate(solution["periods"]):
        for key, stage in period["stages"].items():
            for name, held in stage["functions"].items():
                for part in (part for part in held.get("each", [held]) if "through" in part):
                    if name == CONSUMPTION or solution["form"] == SOLUTION_FORMS[0]:
                        raise Unread(f"{name} is stored through {part['through']}, which " + (
                            "this check does not read of consumption" if name == CONSUMPTION else f"no file in the form {SOLUTION_FORMS[0]!r} can say"))
                    part["through"] = power_of(part["through"], name, problem["digests"].get("files", {}),
                                               problem["periods"][i]["stages"][key]["parameters"], folder or run.parents[1])
    return problem, solution


def power_of(through: str, name: str, files: dict, parameters: dict, folder: Path) -> float:
    """The power of the function that a stored one goes through, as a file of the stage's defines it that the run was made
    from: p, where that has the line `f(x : ℝ₊₊) := x^(-p)`."""
    for file, digest in files.items():
        path = folder / file
        for line in lines_in(path):
            said = re.fullmatch(POWER, line)
            if said and said[1] == through and said[3] in parameters:
                if trellis.sha256_file(path) != digest:
                    raise Unread(f"{file} has changed since the run")
                return float(parameters[said[3]])
    raise Unread(f"{name} is stored through {through}, which no file of the stage's defines as a power of its argument, as in "
                 "`𝑑𝑢(c : ℝ₊₊) := c^(-ρ)`: this check reads no other")


def lines_in(path: Path) -> list[str]:
    """The lines of a stage file or of a methods file, without their notes, and none of a file that is not there."""
    text = path.read_text(encoding="utf-8") if path.suffix == ".bl" and path.is_file() else ""
    return [" ".join(line.split("::")[0].split("#")[0].split()) for line in text.splitlines()]


def read(run: Path, folder: Path, whose: str = "the run's") -> tuple[Problem, dict[str, Stored], dict | None, str | None, dict]:
    """The problem a run of a trellis folder solved, the functions it stored, the nodes it gave the shocks where its settings
    hold them, or what is amiss with those they hold, and what was read: the hashes of the files, and the functions the check
    leaves aside."""
    problem, solution = documents(run, folder)
    periods = problem["periods"]
    if len(periods) != 1 or len(periods[0]["stages"]) != 1 or periods[0].get("stationary") != {"a": "k"}:
        raise Unread("the trellis is not one stationary period of one stage that hands its assets a, and nothing else, to the next "
                     "period as its k")
    (key, stage), = periods[0]["stages"].items()
    of, shocks, files = stage["parameters"], stage["distributions"], problem["digests"]["files"]
    limits = stated_as(folder, files, "the feasible set", CONSTRAINT)
    known = stage_file(folder, files, {**EQUATIONS, **CONSTRAINT[limits]})
    if set(shocks) != {"ψ", "ξ"}:
        raise Unread(f"the stage's shocks are {', '.join(sorted(shocks)) or 'none'}, not ψ and ξ")
    stated = Problem(*(float(of[name]) for name in ("β", "ℒ", "ϱ", "R", "𝒢")), Distribution(shocks["ψ"]),
                     Distribution(shocks["ξ"]), None if limits == "natural" else float(of["a_Art"]))
    if limits in LEAST_INCOME:
        own = natural_limit(float(of[LEAST_INCOME[limits]]), float(of["ψ_min"]), stated.R / stated.G)
        if not math.isclose(own, stated.natural, rel_tol=1e-9, abs_tol=1e-12):
            raise Unread(f"the stage's {LEAST_INCOME[limits]} and ψ_min set the natural borrowing limit {own:.7g}, and the lowest values "
                         f"of its shocks set {stated.natural:.7g}, which is the one that this check knows")
    held = solution["periods"][0]["stages"][key]["functions"]
    functions = {name: Stored(name, held[name], curved=name != CONSUMPTION) for name in (CONSUMPTION, ENDING, ARRIVING) if name in held}
    if CONSUMPTION not in functions:
        raise Unread(f"the solution holds no {CONSUMPTION}")
    functions[CONSUMPTION], none = to_the_limit(held[CONSUMPTION], functions[CONSUMPTION], stated.a_min)
    return stated, functions, *own_nodes(problem.get("attached") or [], stated, whose), {
        **what_was_read(run, known, set(held) - set(functions)), "method": (stage.get("methods") or {}).get("policy"), **none}


def to_the_limit(held: dict, c: Stored, a_min: float) -> tuple[Stored, dict]:
    """The stored rule with the savings that are none read as none, and what is said of them: savings above the least assets by more than
    rounding, and by at most a billionth of consumption. A routine that finds where the constraint binds to a tolerance of its own leaves
    such savings there, and no number here is known to a billionth of consumption."""
    left = c.x - a_min - c.y
    none = (left > ROUNDING * np.maximum(1, np.abs(c.x))) & (left <= NONE * c.y)
    if not none.any():
        return c, {}
    return (Stored(CONSUMPTION, {**held, "y": np.where(none, c.x - a_min, c.y).tolist()}),
            {"savings_read_as_none": {"points": int(none.sum()), "at_most": float((left[none] / c.y[none]).max())}})


def what_was_read(run: Path, stage: dict, aside: set[str]) -> dict:
    """The hashes of the files a check read, that of the stage file among them, and the functions it leaves aside."""
    return {"digests": {**{name: trellis.sha256_file(run / name) for name in (trellis.PROBLEM, trellis.SOLVED)}, **stage},
            **({"not_read": sorted(aside)} if aside else {})}


def stage_file(folder: Path, files: dict, equations: dict[str, str]) -> dict:
    """The stage file the problem was stated from, by its hash, once its equations are found to be, word for word, those
    the theory is of."""
    name, lines = the_stage(folder, files)
    for what, equation in equations.items():
        if equation not in lines:
            raise Unread(f"{name} has no line `{equation}`: its equation for {what} is not the one this check knows")
    return {name: files[name]}


def stated_as(folder: Path, files: dict, what: str, ways: dict[str, dict[str, str]]) -> str:
    """In which of the known `ways` the stage states something: the one whose line for it the file has."""
    name, lines = the_stage(folder, files)
    for way, states in ways.items():
        if states[what] in lines:
            return way
    known = ", ".join(f"`{states[what]}`" for states in ways.values())
    raise Unread(f"{name} has none of the lines {known}: its equation for {what} is not one that this check knows")


def the_stage(folder: Path, files: dict) -> tuple[str, set[str]]:
    """The stage file the problem was stated from, which has to be as it was then, and its lines."""
    for name, digest in files.items():
        path = folder / name
        lines = set(lines_in(path))
        if any(line.startswith("@stage:") for line in lines):
            if trellis.sha256_file(path) != digest:
                raise Unread(f"{name} has changed since the run")
            return name, lines
    raise Unread("the trellis folder no longer holds the stage file the problem was stated from")


def own_nodes(attached: list, p: Problem, whose: str) -> tuple[dict | None, str | None]:
    """The nodes a run gave the two shocks, and None: the one setting that holds `nodes`, pairs of them, with their `weights`;
    or, where no setting does, the pairs that a list for each shock stands for. The pairs are read as (ψ, ξ), the stage's
    order, unless only the other order fits the distributions. Where neither does: None, and what is amiss in the order in
    which less is. And where the settings hold no nodes that are recognized: None and None."""
    found = [(f"{row['handler']}: {name}", held) for row in attached for name, held in (row.get("settings") or {}).items()
             if isinstance(held, dict) and set(held) == {"nodes", "weights"}]
    lists = [] if found else lists_among(attached)
    if len(found) + len(lists) != 1:
        return None, None
    where, held = (found or lists)[0]
    try:
        nodes, w = combined(*held.values()) if lists else (np.array(held[k], dtype=float) for k in ("nodes", "weights"))
    except (TypeError, ValueError):
        return None, None
    if nodes.ndim != 2 or nodes.shape[1] != 2 or w.shape != (len(nodes),) or abs(w.sum() - 1) > 1e-9:
        return None, None
    orders = []
    for order in ((0, 1), (1, 0)):
        psi, xi = nodes[:, order[0]], nodes[:, order[1]]
        amiss = [one for one in (p.psi.amiss(psi, w, whose, "ψ"), p.xi.amiss(xi, w, whose, "ξ")) if one]
        if not amiss:
            took = " ({} for ψ, {} for ξ)".format(*(list(held)[i] for i in order)) if lists else ""
            return {"setting": where + took, "psi": psi, "xi": xi, "weights": w}, None
        orders.append((sum(share for share, _ in amiss), "; ".join(words for _, words in amiss)))
    return None, min(orders, key=lambda one: one[0])[1]


def lists_among(attached: list) -> list[tuple[str, dict]]:
    """Where the settings, or one of them, hold under `nodes` a list for each of two shocks, its `values` with their
    `probabilities`. The two stand as they are held, or ψ's first where they are named ψ and ξ."""
    out = []
    for row in attached:
        settings = row.get("settings") or {}
        for where, held in (("nodes", settings), *((f"{name}.nodes", held) for name, held in settings.items())):
            lists = held.get("nodes") if isinstance(held, dict) else None
            if isinstance(lists, dict) and len(lists) == 2 and all(isinstance(one, dict) and set(one) == {"values", "probabilities"}
                                                                   for one in lists.values()):
                names = ("ψ", "ξ") if set(lists) == {"ψ", "ξ"} else lists
                out.append((f"{row['handler']}: {where}", {name: lists[name] for name in names}))
    return out


def combined(one: dict, other: dict) -> tuple[np.ndarray, np.ndarray]:
    """Every value of one shock with every value of the other, and the product of their probabilities: the pairs that two
    independent shocks draw. A problem has no others, since `Distribution` reads none."""
    (x, u), (y, v) = (np.array([held["values"], held["probabilities"]], dtype=float) for held in (one, other))
    if any(w.ndim != 1 or np.any(w < 0) or abs(w.sum() - 1) > 1e-9 for w in (u, v)):
        raise ValueError("the probabilities of a list are not those of a distribution")
    return np.stack([np.repeat(x, len(y)), np.tile(y, len(x))], axis=1), np.outer(u, v).ravel()


# What every correct solution has -----------------------------------------------------------------------------------------

# The entries of the ontology of buffer-stock models that the check cites: each one's name and, for a result, the class of
# models it is stated within and the conditions it assumes. A test holds them to the ontology's source.
ENTRIES = {
    "BSM_0000014": ("constraint-in-force", None, ()), "BSM_0000054": ("euler-equation", None, ()),
    "BSM_0000168": ("marginal-value-arrival", None, ()), "BSM_0000169": ("marginal-value-continuation", None, ()),
    "BSM_0000083": ("ric", None, ()), "BSM_0000084": ("wric", None, ()), "BSM_0000085": ("fhwc", None, ()),
    "BSM_0000087": ("fvac", None, ()), "BSM_0000089": ("gic-mod", None, ()), "BSM_0000199": ("discounted-return", None, ()),
    "BSM_0000108": ("mpc-bounds-of-the-limit", "bst-model", ("WRIC", "RIC")),
    "BSM_0000115": ("pf-unconstrained", "perfect-foresight-benchmark", ("FHWC", "RIC")),
    "BSM_0000109": ("target", "bst-model", ("WRIC", "FVAC", "GIC-Mod")),
    "BSM_0000192": ("natural-constraint-never-binds", "natural-with-point-mass", ()),
    "BSM_0000193": ("artificial-constraint-binds", "with-artificial-constraint", ()),
    "BSM_0000202": ("mst-existence", "liquidity-constrained", ("FVAC", "MST-βR"))}
CONDITIONS = {  # by its short name: the entry, what it is called, its factor, and the factor's place in Problem
    "RIC": ("BSM_0000083", "return impatience", "return patience factor", "thorn_R"),
    "WRIC": ("BSM_0000084", "weak return impatience", "weak return patience factor", "wrp"),
    "FHWC": ("BSM_0000085", "finite human wealth", "finite human wealth factor", "fhw"),
    "FVAC": ("BSM_0000087", "finite value of autarky", "value-of-autarky factor", "vaf"),
    "GIC-Mod": ("BSM_0000089", "strong growth impatience", "risk-modified growth patience factor", "thorn_G_mod"),
    "MST-βR": ("BSM_0000199", "the discounted-return condition of Ma, Stachurski and Toda", "discounted return factor", "g_beta_R")}


def covering(entries, inside: set[str], given: dict[str, dict]) -> str | None:
    """The first of the entries that covers the model: the model is in the entry's class, and the entry's conditions hold."""
    for entry in entries:
        _, within, assumed = ENTRIES[entry]
        if (within is None or within in inside) and all(given[name]["holds"] for name in assumed):
            return entry
    return None


def classes(p: Problem) -> set[str]:
    """The ontology's classes the problem is in, of those its results are stated within."""
    if p.binds:
        return {"with-artificial-constraint"} | ({"liquidity-constrained"} if p.a_min == 0 else set())
    return {"natural-with-point-mass"} | ({"bst-model"} if p.immortal and p.psi.bounded and p.xi.bounded else set())


def conditions(p: Problem) -> dict[str, dict]:
    """The conditions the statements assume, by their short names: each holds where its factor is below one."""
    return {name: {"called": called, "entry": entry, "factor": factor, "found": getattr(p, place), "held_to": "below 1",
                   "holds": bool(getattr(p, place) < 1)}
            for name, (entry, called, factor, place) in CONDITIONS.items() if name != ("WRIC" if p.binds else "MST-βR")}


def spends_all_up_to(p: Problem, c: Stored) -> float:
    """The highest stored point up to which, from the lowest on, consumption leaves the least assets allowed."""
    on = np.abs(c.x - p.a_min - c.y) <= ROUNDING * np.maximum(1, np.abs(c.x))
    return float(c.x[len(on) - 1 if on.all() else np.argmin(on) - 1]) if on[0] else p.a_min


def crossings(p: Problem, c: Stored) -> list[float]:
    """The resources that a household following the stored rule expects to keep."""
    change = p.expected_change(c.x, c.y)
    i = np.flatnonzero((change[:-1] > 0) != (change[1:] > 0))
    return [float(c.x[j] - change[j] * (c.x[j + 1] - c.x[j]) / (change[j + 1] - change[j])) for j in i]


def statements(p: Problem, functions: dict[str, Stored], given: dict[str, dict], method: str | None = None) -> list[dict]:
    """What every correct solution of the model has, held against the stored one from its first point to its last. A bound
    may be missed by the rounding of the stored points and by nothing more.

    Some of it rests on the `shape` of the marginal value between the points of assets that it is stored at. A `method` that reads the
    marginal value there can miss these by its own approximation, and then they are told and not counted."""
    c, inside, out = functions[CONSUMPTION], classes(p), []
    some = c.x > p.a_min
    m, spent = c.x[some], c.y[some] / (c.x[some] - p.a_min)

    def state(statement, argument, found, held_to, missed_by, allowed=0.0, at=None, entries=(), assumes=(), unjudged=None, shape=False):
        applies = all(given[a]["holds"] for a in assumes)
        holds = bool(missed_by <= allowed) if applies and unjudged is None else None
        uncounted = shape and holds is False and method not in (None, POINTWISE)
        out.append({"statement": statement, "found": found, **({} if at is None else {"at": float(at)}), "held_to": held_to,
                    **({"applies": False} if uncounted or not applies else {}), **({"not_judged": unjudged} if applies and unjudged else {}),
                    **({"not_counted": f"its method, {method}, can miss it by its own approximation"} if uncounted else {}),
                    "holds": None if uncounted else holds, **({"missed_by": float(missed_by)} if holds is False else {}),
                    "entry": covering(entries, inside, given), "argument": argument, **({"assumes": list(assumes)} if assumes else {})})

    i, j = np.argmax(spent), np.argmin(spent)
    state("consumption leaves the least assets allowed, or more", "What a household may spend", float(spent[i]),
          "at most 1, as a share of the resources above the lowest", spent[i] - 1, 1e-12, m[i], ["BSM_0000014"])
    bound = spends_all_up_to(p, c)
    if p.binds:
        state("the constraint binds from the lowest resources up to some m", "Where the constraint binds", bound,
              f"above {p.a_min:g}", float(bound <= p.a_min), entries=["BSM_0000193"])
    else:
        state("no period ends at the natural limit; the stored rule ends one there up to m", "Where the constraint binds",
              bound, f"no m above {p.a_min:g}", bound - p.a_min, entries=["BSM_0000192"])
    state("consumption is at least the limiting MPC times the resources above the lowest", "The least slope",
          float(spent[j]), f"at least {p.mpc_min:.6g}, as a share of them", p.mpc_min - spent[j], 1e-12, m[j],
          ["BSM_0000202", "BSM_0000108"], shape=True)
    low, high = np.argmin(c.slopes + c.rounding), np.argmax(c.slopes - c.rounding)
    state("the MPC is at least its limit as resources grow", "The least slope", float(c.slopes[low]),
          f"at least {p.mpc_min:.6g}", p.mpc_min - c.slopes[low], c.rounding[low], c.x[low], ["BSM_0000108"], shape=True)
    state("the MPC is at most one" if p.binds else "the MPC is at most its limit as resources fall", "The greatest slope",
          float(c.slopes[high]), f"at most {p.mpc_max:.6g}", c.slopes[high] - p.mpc_max, c.rounding[high], c.x[high],
          ["BSM_0000108"], () if p.binds else ("WRIC",), shape=not p.binds)
    rise, slack = np.diff(c.slopes), c.rounding[1:] + c.rounding[:-1]
    if len(rise):
        i = np.argmax(rise - slack)
        state("the MPC falls as resources grow: consumption is concave", "Concavity", float(rise[i]), "a rise of at most 0",
              rise[i], slack[i], c.x[i + 1], shape=True)
    if p.mpc_min > 0 and p.h < math.inf:
        share = c.y[some] / (p.mpc_min * (m - 1 + p.h))
        i = np.argmax(share)
        state("consumption is at most what it would be under perfect foresight", "Perfect foresight is the most",
              float(share[i]), "at most 1, as a share of that", share[i] - 1, 1e-12, m[i], assumes=("RIC", "FHWC"), shape=True)
    found = crossings(p, c)
    short = not found and p.expected_change(c.x[-1], c.y[-1]) > 0
    state("there is one target", "One target", len(found), "exactly 1", float(len(found) != 1),
          at=found[0] if len(found) == 1 else None, entries=["BSM_0000109"], assumes=("GIC-Mod",),
          unjudged="the stored points end below it" if short else None)
    for name in (ENDING, ARRIVING):
        if name in functions:
            v, (at, value) = functions[name], functions[name].marks
            change = v.changes()
            i = np.argmax(change)
            state(f"{name} is positive and falls", "Marginal values", float(change[i]), "a change below 0 from each point to the next, as a share"
                  + (", and where the curve between them turns" if v.cubic else ""), max(change[i], -np.min(value)), -1e-300, at[i])
    return out


# The stage's equations among the stored functions ------------------------------------------------------------------------

def an_equation(equation: str, entry: str | None, why: list[str], misses, most: float | None) -> dict:
    """What is said of one equation: the most that it is missed by, and where, over the points at which its two sides can be read
    together, or `why` it is not asked. `misses` gives by how much it is missed at each point, and the points by the name of each of
    their coordinates."""
    said = {"equation": equation, "entry": entry}
    if not why:
        with np.errstate(divide="ignore", invalid="ignore"):
            miss, places = misses()
        kept = np.flatnonzero(np.isfinite(miss))
        if len(kept):
            i = kept[np.argmax(np.abs(miss[kept]))]
            said.update(missed_by=float(abs(miss[i])), at={name: float(at[i]) for name, at in places.items()}, points=len(kept))
        else:
            why = ["its two sides can be read together at no stored point"]
    if why:
        said.update(missed_by=None, not_asked="; ".join(why))
    return {**said, "holds": None if most is None or why else said["missed_by"] <= most}


def equations(p: Problem, functions: dict[str, Stored], nodes: dict | None, most: float | None = None, amiss: str | None = None) -> list[dict]:
    """By how much the stored functions miss each of the stage's equations, at most over the stored points at which it can
    be asked, as a share of the consumption the equation asks for; or why it cannot be asked at any, among them what is
    `amiss` with the run's nodes. Where the asker gives the most a miss may be, each says whether it holds by that."""
    c, v, w = functions[CONSUMPTION], functions.get(ENDING), functions.get(ARRIVING)
    lacks = {name: f"the run stores no {name}" for name, f in ((ENDING, v), (ARRIVING, w)) if f is None}
    if not nodes:
        lacks["nodes"] = amiss or "the run's settings hold no nodes that this check recognizes"

    def state(equation, entry, needs, misses):
        return an_equation(equation, entry, [lacks[name] for name in needs if name in lacks], misses, most)

    def euler():
        a = c.x - c.y
        within = (c.y > 0) & (a >= v.x[0]) & (a <= v.x[-1])
        miss = c.y[within] / p.worth(v(a[within])) - 1
        held = a[within] - p.a_min <= ROUNDING * np.maximum(1, np.abs(c.x[within])) if p.binds else np.zeros(len(miss), bool)
        return np.where(held, np.maximum(miss, 0), miss), {"m": c.x[within]}

    def arrival():
        m = w.x[:, None] * (p.R / p.G) / nodes["psi"] + nodes["xi"]
        value = p.R * ((p.G * nodes["psi"] * c(m)) ** -p.rho) @ nodes["weights"]
        return p.worth(w.y) / p.worth(value) - 1, {"k": w.x}

    def connector():
        within = (v.x >= w.x[0]) & (v.x <= w.x[-1])
        return p.worth(v.y[within]) / p.worth(w(v.x[within])) - 1, {"a": v.x[within]}

    return [state("u′(c) = β̊ D_{a}V[>], and at least that where the constraint binds", "BSM_0000054", (ENDING,), euler),
            state("D_{k}V[<] = E[R(𝒢ψ)^(−ϱ) u′(c)], on the run's own nodes", "BSM_0000168", (ARRIVING, "nodes"), arrival),
            state("D_{a}V[>] = D_{k}V[<] at k = a", "BSM_0000169", (ENDING, ARRIVING), connector)]


def spreads(p: Problem, nodes: dict) -> dict:
    """The mean and the standard deviation of each shock on the run's own nodes, beside its distribution's. The equations
    are asked on those nodes, so they say nothing of nodes that stand for another distribution."""
    def of(x, w):
        mean = float(w @ x)
        return {"mean": mean, "standard_deviation": math.sqrt(max(float(w @ (x - mean) ** 2), 0.0))}
    return {name: {"on_the_nodes": of(nodes[key], nodes["weights"]), "of_the_distribution": of(*own.nodes(120))}
            for name, key, own in (("ψ", "psi", p.psi), ("ξ", "xi", p.xi))}


def spread_lines(shocks: dict) -> list[str]:
    return [f"      {name}: mean {s['on_the_nodes']['mean']:.6g} and standard deviation {s['on_the_nodes']['standard_deviation']:.4g}, where its "
            f"distribution has {s['of_the_distribution']['mean']:.6g} and {s['of_the_distribution']['standard_deviation']:.4g}" for name, s in shocks.items()]


# How far it is from the true solution ------------------------------------------------------------------------------------

def apart(p: Problem, functions: dict[str, Stored], goal: float) -> dict:
    """The stored functions beside the module's own solution of a problem: how far above and below it they lie at most, as
    shares of it, where they are set beside it, from their first points to their last. Consumption is set beside it at the
    points of both and between them. A marginal value is at its own points, and apart from that between them, where a
    straight line can be far too high however right the points are."""
    rule, within = solve(p, goal)
    c, out = functions[CONSUMPTION], {}

    def extremes(stored, own, at, where):
        off = stored / own - 1
        i, j = np.argmax(off), np.argmin(off)
        return {"measured_at": len(at), "above": {"share": max(0.0, float(off[i])), where: float(at[i])},
                "below": {"share": max(0.0, -float(off[j])), where: float(at[j])}}

    m = np.unique(np.concatenate([c.x, rule.x[(rule.x > c.x[0]) & (rule.x < c.x[-1])]]))
    m = np.concatenate([m, (m[1:] + m[:-1]) / 2])
    m = m[m > p.a_min]
    out[CONSUMPTION] = extremes(c(m), rule(m), m, "m")
    for name, where in ((ENDING, "a"), (ARRIVING, "k")):
        if name in functions:
            x = functions[name].x[np.isfinite(functions[name].y)]        # one that is infinite is no share above the true one
            x = x[x >= p.a_min if p.binds else x > p.a_min]
            between = (x[:-1, None] + np.diff(x)[:, None] * np.array([0.25, 0.5, 0.75])).ravel()
            at_them, off_them = (extremes(functions[name](at), step(p, rule, at, 48)[0] ** -p.rho / p.discount, at, where)
                                 for at in (x, between))
            out[name] = {**at_them, "between_its_points": off_them}
    keeps = target(p, rule)
    if keeps is not None and c.x[0] <= keeps <= c.x[-1]:
        out[CONSUMPTION]["at_the_target"] = float(c(keeps) / rule(keeps) - 1)
    known = {"known_within": within if within < math.inf else None}
    if keeps is not None and within < math.inf and p.thorn_G_mod < 1:     # the expected change falls by at least this per m
        known["target_known_within"] = p.R / p.G * p.E_psi_inv * within * float(rule(keeps)) / (1 - p.thorn_G_mod)
    return {**known, "functions": out, "target": keeps, **({"constraint_binds_up_to": float(rule.x[0])} if p.binds else {})}


def beyond(p: Problem, functions: dict[str, Stored]) -> dict:
    """What comes of reading the stored functions above their last points. Reported and not judged: there a function is what
    its reading makes it."""
    out = {}
    for name, f in functions.items():
        entry = {"last_point": float(f.x[-1]), "read": "toward a line" if isinstance(f.above, dict) else f.above}
        if name == CONSUMPTION and f.limit is not None:
            entry["limiting_mpc"] = {"stored": float(f.limit), "true": p.mpc_min}
            line = f.above["intercept"] if isinstance(f.above, dict) else f.y[-1] - f.limit * f.x[-1]
            if p.h < math.inf and f.limit > p.mpc_min * (1 + 1e-9):
                entry["above_perfect_foresight_from"] = float((p.mpc_min * (p.h - 1) - line) / (f.limit - p.mpc_min))
        elif name != CONSUMPTION and f.above == "extend" and f.limit < 0:
            entry["negative_from"] = float(f.x[-1] - f.y[-1] / f.limit)
        out[name] = entry
    return out


# The command -------------------------------------------------------------------------------------------------------------

SAYS = ("A solution inside every bound need not be the right one: what the equations and the distances say is how wrong it "
        "can be. The distance from the true solution holds the cost of the run's nodes and grid beside any mistake, and no verdict "
        "rests on it. Nothing here says that the stage file states the model its author meant.")
IN_ALL = {HOLDS: "The solution holds: every line that applies was judged and holds.",
          FAILS: "The solution FAILS: it lacks what every correct one has, or misses an equation of the stage by more than was asked.",
          OPEN: "The solution is not judged as a whole: no line fails, and one or more could not be judged, or, for an equation, was "
                "not asked to be."}


def verdict(lines: list[dict]) -> str:
    """Of the lines asked of a run: it holds where each that applies was judged and holds, and fails where one fails."""
    held = [line["holds"] for line in lines if line.get("applies", True)]
    return FAILS if False in held else HOLDS if all(held) else OPEN


def hold(run: Path, most: float | None = None, folder: Path | None = None) -> dict:
    """A stored solution held to the theory: what theory.yml says of it. `most` is how much an equation may be missed by,
    where the asker sets that, and `folder` the trellis folder, where the run is not among its stored ones."""
    p, functions, nodes, amiss, what = read(run, folder or run.parents[1])
    given = conditions(p)
    said, asked = statements(p, functions, given, what["method"]), equations(p, functions, nodes, most, amiss)
    out = {"form": FORM, "core_version": VERSION, "solution": run.name, **what, "verdict": verdict([*asked, *said]),
           "classes": sorted(classes(p)), "conditions": given, "statements": said,
           "own_nodes": nodes and {"setting": nodes["setting"], "pairs": len(nodes["weights"]), "shocks": spreads(p, nodes)},
           **({} if most is None else {"equations_asked_within": most}), "equations": asked}
    stored = {"target": (crossings(p, functions[CONSUMPTION]) or [None])[0],
              **({"constraint_binds_up_to": spends_all_up_to(p, functions[CONSUMPTION])} if p.binds else {})}
    if given["RIC"]["holds"]:
        out["distances"] = {"stored": stored, "from_the_true_solution": apart(p, functions, 1e-6),
                            "from_the_solution_on_its_own_nodes":
                                nodes and apart(p.on(nodes["psi"], nodes["xi"], nodes["weights"]), functions, 1e-5)}
    else:
        out["distances"] = None                                   # the bound on the module's own solution rests on the RIC
    return {**out, "beyond_the_last_point": beyond(p, functions), "says": SAYS}


def rounded(value):
    """The same with every number to seven figures: what is beyond them is no part of the answer."""
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return float(f"{value:.7g}") if isinstance(value, float) else value


JUDGED = {True: "holds", False: "FAILS", None: "  ?  "}


def source(entry: str | None) -> str:
    """Where a line's argument stands: the ontology's entry, or this repository's own page."""
    return entry or "schemas/theory-check.md"


def condition_lines(answer: dict) -> list[str]:
    return ["  Its model's conditions, from the parameters and the distributions alone",
            *(f"    {JUDGED[c['holds']]}  {name}, {c['called']}: the {c['factor']} is {c['found']:.6g}, {c['held_to']}  [{source(c['entry'])}]"
              for name, c in answer["conditions"].items())]


def statement_lines(statements: list[dict]) -> list[str]:
    """A line for each statement: what was found and where, what it is held to, and whether it holds."""
    out = []
    for s in statements:
        at = "" if "at" not in s else f" at {place(s['at']) if isinstance(s['at'], dict) else format(s['at'], '.6g')}"
        by = f", missed by {s['missed_by']:.2g}" if "missed_by" in s else ""
        why = (f"; not judged, since {s['not_judged']}" if "not_judged" in s else f"; not counted, since {s['not_counted']}" if "not_counted" in s else
               "" if s.get("applies", True) else f"; not asked, since it assumes the {' and the '.join(s['assumes'])}")
        out.append(f"    {JUDGED[s['holds']]}  {s['statement']}: {s['found']:.6g}{at}, {s['held_to']}{by}{why}  [{source(s['entry'])}]")
    return out


def distance_lines(called: str, held: dict) -> list[str]:
    """How far the stored functions are from a solution computed here, a line for each."""
    within = held["known_within"]
    known = "with no bound on its own distance from it" if within is None else f"within {within:.0e} of it"
    out = [f"  How far it is from {called}, measured against one computed here, {known}"]
    for f, d in held["functions"].items():
        more = f"; at the target {d['at_the_target']:+.2g}" if "at_the_target" in d else ""
        more = f"; between its points at most {off_by(d['between_its_points'])}" if "between_its_points" in d else more
        out.append(f"    {f}: at most {off_by(d)}{more}")
    return out


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    out = [f"  {IN_ALL[answer['verdict']]}", *condition_lines(answer)]
    out += ["  What every correct solution has, from the stored one's first point to its last", *statement_lines(answer["statements"])]
    if none := answer.get("savings_read_as_none"):
        out.append(f"    Savings of at most {none['at_most']:.1e} of consumption are read as none, at {none['points']} of the stored points")
    nodes = answer["own_nodes"]
    out.append("  The stage's equations among the stored functions, at their own points: the most each is missed by, as a share "
               "of consumption")
    out += equation_lines(answer)
    if nodes:
        out += [f"    The run's own nodes: {nodes['pairs']} pairs of shocks, the setting {nodes['setting']}", *spread_lines(nodes["shocks"])]
    else:
        out.append("    What the nodes cost is not told apart from what the grid costs, since none are taken as the run's own")
    held = answer["distances"]
    if held is None:
        out.append("  No distance from the true solution: return impatience fails, and the bound rests on it")
    else:
        for name, called in (("from_the_true_solution", "the true solution"),
                             ("from_the_solution_on_its_own_nodes", "the solution of the same problem on its own nodes")):
            if held[name]:
                out += distance_lines(called, held[name])
                for k in held["stored"]:
                    known = f", known to {held[name][f'{k}_known_within']:.0e}" if f"{k}_known_within" in held[name] else ""
                    out.append(f"    the {k.replace('_', ' ')}: {number(held['stored'][k])}, there {number(held[name][k])}{known}")
    out.append("  Above its last point, by the reading its file gives")
    for name, b in answer["beyond_the_last_point"].items():
        more = ([f"the MPC is {b['limiting_mpc']['stored']:.6g} in the limit, and {b['limiting_mpc']['true']:.6g} in the true solution"]
                if "limiting_mpc" in b else [])
        more += [f"above perfect foresight from m = {b['above_perfect_foresight_from']:.4g}"] if "above_perfect_foresight_from" in b else []
        more += [f"negative from {b['negative_from']:.4g}"] if "negative_from" in b else []
        out.append(f"    {name}, from {b['last_point']:.4g}: {'; '.join([b['read'], *more])}")
    return out


def equation_lines(answer: dict) -> list[str]:
    """A line for each equation: the most it is missed by and where, or why it was not asked."""
    out, most, judged = [], answer.get("equations_asked_within"), {True: "holds  ", False: "FAILS  ", None: "  ?    "}
    for e in answer["equations"]:
        held = "" if most is None else judged[e["holds"]]
        if e["missed_by"] is None:
            out.append(f"    {held}not asked  {e['equation']}: {e['not_asked']}  [{source(e['entry'])}]")
        else:
            asked = "" if most is None else f", at most {most:g} asked"
            out.append(f"    {held}{e['missed_by']:.1e}  {e['equation']}: at {place(e['at'])}, of {e['points']}{asked}  [{source(e['entry'])}]")
    return out


def off_by(held: dict) -> str:
    """How far above and below a function lies at most, and where."""
    return ", and ".join(f"{held[k]['share']:.2g} {k} at {place(held[k])}" for k in ("above", "below") if held[k]["share"] > 0) or "0"


def place(held: dict) -> str:
    """Where a number was found, such as `m = 1.04`."""
    return ", ".join(f"{k} {v}" if isinstance(v, int) else f"{k} = {v:.4g}" for k, v in held.items() if k != "share")


def number(value: float | None) -> str:
    return "none" if value is None else f"{value:.6g}"


def passes(answer: dict) -> bool:
    """Whether the solution holds, or, where the asker does not say within what an equation should, no other line fails."""
    return answer["verdict"] == HOLDS or ("equations_asked_within" not in answer and answer["verdict"] != FAILS)


def asked_of(kind: trellis.Kind, run: Path):
    """The module that asks a run of its kind: this one of a solution, and trellis_sample.py of a simulation that drew its households, or
    trellis_histogram.py of one that computed what share of them has the resources of each point; where the household has persistent
    income, trellis_persistent.py and trellis_population.py; and of the solution of one with perfect foresight, trellis_perfect_foresight.py."""
    from . import trellis_histogram, trellis_perfect_foresight, trellis_persistent, trellis_population, trellis_sample

    if trellis_persistent.has_persistent_income(run):
        return trellis_population if kind is trellis.SIMULATION else trellis_persistent
    if kind is trellis.SOLUTION and trellis_perfect_foresight.has_perfect_foresight(run):
        return trellis_perfect_foresight
    if kind is trellis.SIMULATION:
        return trellis_histogram if trellis_histogram.is_one(run) else trellis_sample
    return sys.modules[__name__]


def answered(run: Path, kind: trellis.Kind, most: float | None, folder: Path) -> dict:
    """A run of a trellis folder held to the theory: the answer, which is written into theory.yml beside the run."""
    answer = rounded(asked_of(kind, run).hold(run, most, folder))
    answer = json.loads(json.dumps(answer))                           # each block apart: the strict YAML subset has no anchors
    (run / trellis.THEORY).write_text(yaml.safe_dump(answer, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    return answer


def command(args) -> int:
    from . import trellis_experiment

    failed = False
    if args.equations_within is not None and not 0 < args.equations_within < math.inf:
        raise SystemExit("--equations-within is a share of consumption above zero, such as 1e-6")
    for path in args.runs:
        with trellis_experiment.around(Path(path).resolve()) as (kind, run, folder):
            most = args.equations_within or (trellis.theory_test_for(folder) or {}).get("equations_within")
            try:
                answer = answered(run, kind, most, folder)
            except Unread as e:
                raise SystemExit(f"{path}: {e}") from None
            print(path, *asked_of(kind, run).table(answer), f"  {answer['says']}", f"  Written into {trellis.THEORY} beside the run.", sep="\n")
            failed = failed or not asked_of(kind, run).passes(answer)
    return int(failed)


def recorded(run: Path, kind: trellis.Kind, test: dict, folder: Path) -> dict:
    """What a run's record says of the check that its trellis folder asks for: the answer in short, or why there is none. The
    whole answer is in theory.yml. A check that ends in an error gives none, and the record says so."""
    entry = {"test": test, "checked_by": {"program": "wg1core trellis-theory", "version": VERSION}}
    try:
        answer = answered(run, kind, test["equations_within"], folder)
    except Exception as e:
        why = str(e) if isinstance(e, Unread) else f"the check ended in an error, {type(e).__name__}: {e}"
        if not isinstance(e, Unread):
            traceback.print_exc()
        return {**entry, "verdict": None, "refused": why.replace(f"{run}/", "").replace(f"{folder}/", "")}
    return {**entry, **in_short(answer, kind)}


def in_short(answer: dict, kind: trellis.Kind) -> dict:
    """The verdict of an answer, what each equation is missed by, what fails and what was not judged, and a solution's distance: none
    where it has none that is a share of consumption, as the record's is."""
    said = [*(answer.get("own_chain") or {}).get("statements", []), *answer["statements"]]
    lines = [*answer["equations"], *said]
    out = {"verdict": answer["verdict"],
           "equations": [{"equation": e["equation"], "missed_by": e["missed_by"]} for e in answer["equations"]],
           "fails": [s["statement"] for s in said if s["holds"] is False],
           "not_judged": [f"{s.get('equation') or s['statement']}: {s.get('not_asked') or s['not_judged']}"
                          for s in lines if s["holds"] is None and s.get("applies", True)]}
    if kind is trellis.SOLUTION:
        true = answer["distances"] and answer["distances"].get("from_the_true_solution")
        out["distance"] = true and {**{way: true["functions"][CONSUMPTION][way]["share"] for way in ("above", "below")},
                                    "known_within": true["known_within"]}
    return out
