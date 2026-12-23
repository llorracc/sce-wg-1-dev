"""A stored cross-section held to the theory: `wg1core trellis-theory` on a run of `trellis-simulate`.

    wg1core trellis-theory <trellis folder>/simulations/<simulation> ... [--equations-within 1e-6]

A simulation stores what each of its agents had in one period: the assets k it entered with, its resources m, its
consumption c, and the assets a it was left with. Everyone follows the rule of a stored solution. The check asks four
things of these numbers, with nothing of the toolkit's beside them.

**Do the stage's equations hold for each agent?** c is the stored rule at m, a is m − c, and m is R k/(𝒢ψ) + ξ at one of the
pairs of nodes that the solution's run gave the shocks. A right simulation misses each by rounding.

**Were the shocks drawn as the measure says?** On those nodes an agent's k and m tell its pair of shocks. How often each
node was drawn is held to its probability: its own under the ordinary measure, and that times ψ under the
permanent-income-neutral one.

**Does the cross-section stand still?** In a stationary population assets do not change on average over a period.

**Does it stand where it should?** The module computes the stationary distribution of the stored rule (buffer_stock.py),
and sets the sample's means beside its. Those of the true rule under the shocks' own distributions stand beside both.

The last three are asked of a random sample. So each comes with its chance: how often a right sample is as far off. One
that is below `CHANCE` fails, and the command then exits nonzero. The arguments are in schemas/theory-check.md.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.special import erfc, gammaincc

from . import VERSION, trellis, trellis_theory
from .buffer_stock import Problem, Unread, solve, stationary

FORM = "stored simulation held to the theory, provisional form of 23 December 2026"
SAMPLED, SAMPLE_FORM = "simulation.json", "stored simulation, provisional form of 19 December 2026"
MEASURES = {"probability": ("the ordinary measure", "BSM_0000060", "BSM_0000100"),        # its entry, and the invariant
            "permanent-income-neutral": ("the permanent-income-neutral measure", "BSM_0000061", "BSM_0000101")}   # distribution's
ENTERING, RESOURCES, SPENT, LEFT = "k", "m", trellis_theory.CONSUMPTION, "a"
LEAST = "share left with the least assets"
CHANCE = 1e-6           # a right sample is as far off less often than this
ON_THE_NODES = 1e-6     # how far resources may be from a pair of nodes, as a share of consumption, and be taken to be on it
SAYS = ("A sample that passes was drawn by the stage's equations, as far as chance lets it be told. How near its means are to "
        "the true ones rests on the number of agents and on the solution they follow, which the check of that solution is for.")


class Sample(NamedTuple):
    """What a simulation stored of its agents in one period."""
    of: dict[str, np.ndarray]
    weights: np.ndarray           # they sum to one
    equal: bool
    measure: str
    time: int


def read(run: Path) -> tuple[Problem, trellis_theory.Stored, dict | None, Sample, dict]:
    """The household, the stored rule its agents follow, the nodes of that solution's run, the sample, and what was read."""
    try:
        problem, held = (json.loads((run / name).read_text(encoding="utf-8")) for name in (trellis.PROBLEM, SAMPLED))
    except (OSError, ValueError) as e:
        raise Unread(f"no run of a simulation: {e}") from None
    if problem.get("form") not in trellis_theory.PROBLEM_FORMS or held.get("form") != SAMPLE_FORM:
        raise Unread(f"{trellis.PROBLEM} is in the form {problem.get('form')!r} and {SAMPLED} in the form {held.get('form')!r}, "
                     "which this check does not read")
    solution = run.parents[1] / trellis.SOLUTION.runs / str(held.get("solution"))
    p, functions, nodes, what = trellis_theory.read(solution)
    solved = json.loads((solution / trellis.PROBLEM).read_text(encoding="utf-8"))["digests"]
    if problem["digests"].get("problem_sha256") != solved.get("problem_sha256"):
        raise Unread(f"the simulation and the solution {solution.name} are of two problems")
    started = (problem.get("solution") or {}).get("settingized_sha256")
    if started not in (None, solved.get("settingized_sha256")):
        raise Unread(f"the solution {solution.name} is another than the one the simulation started from")
    stages = [stage for period in held["periods"] for stage in period["stages"].values()]
    if len(stages) != 1:
        raise Unread(f"a simulation of {len(stages)} stages over its periods: this check reads one stage of one period")
    stage, = stages
    found = {name: stage["samples"][name] for name in (ENTERING, RESOURCES, SPENT, LEFT) if name in stage["samples"]}
    if RESOURCES not in found or SPENT not in found:
        raise Unread(f"the simulation holds no {RESOURCES} or no {SPENT}")
    for what_of in ("time", "measure", "weights"):
        if any(s[what_of] != found[RESOURCES][what_of] for s in found.values()):
            raise Unread(f"the samples differ in their {what_of}")
    first = found[RESOURCES]
    if first["measure"] not in MEASURES:
        raise Unread(f"a sample under the measure {first['measure']!r}: this check knows {' and '.join(MEASURES)}")
    of = {name: np.array(s["values"], dtype=float) for name, s in found.items()}
    count = len(of[RESOURCES])
    weights = np.full(count, 1.0) if first["weights"] == "equal" else np.array(first["weights"], dtype=float)
    if any(len(values) != count or not np.all(np.isfinite(values)) for values in (*of.values(), weights)):
        raise Unread("the samples are not of the same agents, or hold what is no number")
    if np.any(weights < 0) or not weights.sum() > 0:
        raise Unread("the agents' weights are not those of a sample: one is below zero, or all are zero")
    if np.any(of[SPENT] <= 0):
        raise Unread(f"the agent {int(of[SPENT].argmin())} consumes {of[SPENT].min():g}, and every household of this model consumes something")
    equal = bool(np.all(weights == weights[0]))
    return p, functions[SPENT], nodes, Sample(of, weights / weights.sum(), equal, first["measure"], first["time"]), {
        "solution": solution.name, "digests": {**{name: trellis.sha256_file(run / name) for name in (trellis.PROBLEM, SAMPLED)},
                                               "the solution's": what["digests"]}}


# What each agent's numbers satisfy ----------------------------------------------------------------------------------------

def drawn(p: Problem, nodes: dict, k: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For each agent the pair of nodes that comes nearest to its resources, by its place, and how near."""
    pair, near = np.empty(len(k), dtype=int), np.empty(len(k))
    for some in np.array_split(np.arange(len(k)), max(1, len(k) // 2000)):
        off = np.abs(m[some, None] - (p.R / p.G * k[some, None] / nodes["psi"] + nodes["xi"]))
        pair[some] = off.argmin(axis=1)
        near[some] = off.min(axis=1)
    return pair, near


def equations(p: Problem, rule, nodes: dict | None, sample: Sample, most: float | None) -> tuple[list[dict], np.ndarray | None]:
    """By how much an agent's numbers miss each of the stage's equations at most, as a share of its consumption; and each
    agent's pair of nodes, where all are on one."""
    out, of, c, pairs = [], sample.of, sample.of[SPENT], None

    def state(equation, entry, off, why):
        said = {"equation": equation, "entry": entry}
        with np.errstate(divide="ignore", invalid="ignore"):
            miss = None if off is None else np.abs(off / c)
        if miss is None or not np.all(np.isfinite(miss)):
            said.update(missed_by=None, not_asked=why)
        else:
            said.update(missed_by=float(miss.max()), at={"the agent": int(miss.argmax())}, points=len(c))
        out.append({**said, "holds": None if most is None or said["missed_by"] is None else said["missed_by"] <= most})

    state("c = the stored rule at m", "BSM_0000052", c - rule(of[RESOURCES]), "an agent's resources are where the rule is not stored")
    state("a = m − c", "BSM_0000059", of[LEFT] - (of[RESOURCES] - c) if LEFT in of else None, f"the run stores no {LEFT}")
    near = None
    if ENTERING in of and nodes:
        pairs, near = drawn(p, nodes, of[ENTERING], of[RESOURCES])
        pairs = pairs if np.all(near <= ON_THE_NODES * c) else None
    state("m = R k/(𝒢ψ) + ξ at a pair of the nodes of the solution's run", "BSM_0000059", near,
          "the solution's settings hold no nodes that this check recognizes" if ENTERING in of else f"the run stores no {ENTERING}")
    return out, pairs


# What chance allows ------------------------------------------------------------------------------------------------------

def often(counts: np.ndarray, probabilities: np.ndarray) -> tuple[float, int]:
    """Pearson's statistic for how often each value was drawn, and its degrees of freedom. Values expected fewer than five
    times are taken together, and with the next rarest while they are still too few."""
    expected = counts.sum() * probabilities
    order = np.argsort(expected)
    together = max(1, int(np.searchsorted(np.cumsum(expected[order]), 5.0) + 1)) if expected.min() < 5 else 1
    got, due = (np.concatenate([[x[order[:together]].sum()], x[order[together:]]]) for x in (counts, expected))
    return float(((got - due) ** 2 / due).sum()), len(due) - 1


def chances(p: Problem, rule, nodes: dict | None, sample: Sample, pairs: np.ndarray | None) -> tuple[list[dict], dict | None]:
    """What a right sample does on average, each with its chance; and the means set beside each other."""
    of, w, neutral = sample.of, sample.weights, sample.measure != "probability"
    name, entry, invariant = MEASURES[sample.measure]
    out = []

    def state(statement, source, chance, judged=True, **found):
        out.append({"statement": statement, "entry": source, **found, "chance": float(chance), "holds": bool(chance >= CHANCE) if judged else None})

    def missing(statement, source, why):
        out.append({"statement": statement, "entry": source, "not_asked": why, "holds": None})

    def mean(statement, source, values, due, judged, known_to=1e-12):
        """Holds a mean to what is due, which is itself known only to `known_to`: only what is beyond that counts. It is not
        judged where what is due rests on nodes, and the agents drew from others or from none this check knows."""
        found = float(w @ values)
        error = math.sqrt(float(w**2 @ (values - found) ** 2))
        beyond = max(abs(found - due) - known_to, 0.0)
        away = math.copysign(beyond / error if error > 0 else math.inf if beyond else 0.0, found - due)
        state(statement, source, erfc(abs(away) / math.sqrt(2)), judged, found=found, due=due, standard_errors=away)

    known = pairs is not None
    where = p.on(nodes["psi"], nodes["xi"], nodes["weights"]) if known else p
    for shock, key in (("ψ", "psi"), ("ξ", "xi")):
        says = f"each node of {shock} is drawn as often as {name} says"
        if not known or not sample.equal:
            missing(says, entry, "the agents have weights of their own" if known else
                    "the resources of the agents are on no nodes that this check knows: others were drawn from, or none, or the "
                    "transition is another than the stage's")
            continue
        tells = of[ENTERING] > 1e-6 if shock == "ψ" else np.ones(len(w), dtype=bool)      # without assets ψ leaves no trace
        values, place = np.unique(nodes[key], return_inverse=True)
        weight = nodes["weights"] * (nodes["psi"] if neutral else 1.0)
        likely = np.bincount(place, weight / weight.sum())
        counts = np.bincount(place[pairs[tells]], minlength=len(values))
        statistic, freedom = often(counts, likely) if counts.sum() else (0.0, 0)
        if freedom:
            state(says, entry, gammaincc(freedom / 2, statistic / 2), chi_square=statistic, degrees_of_freedom=freedom,
                  agents=int(counts.sum()))
        else:
            missing(says, entry, "it has one node, or too few agents tell")
    if ENTERING in of:
        return_ = p.R / p.G * (1.0 if neutral else where.mean_inverse())
        mean("resources are on average ℛE[ψ⁻¹]k + 1, under the measure", "BSM_0000059", of[RESOURCES] - return_ * of[ENTERING], 1.0,
             neutral or known)                                    # under the neutral measure E[ψ⁻¹] is one, whatever the nodes
    if not p.immortal:
        missing("the cross-section is the stationary one", invariant, "the stage does not say who takes the place of those who die")
        return out, None
    if ENTERING in of and LEFT in of:
        mean("assets do not change on average over the period", invariant, of[LEFT] - of[ENTERING], 0.0, True)
    corner = trellis_theory.spends_all_up_to(p, rule) if p.binds else -math.inf
    own = computed(where, rule, corner, neutral)
    if own is None:
        missing("the means are those of the stationary distribution", invariant, "none was found for the stored rule")
        return out, None
    true = None
    if p.thorn_R < 1:                                             # the module's own solution rests on the RIC
        rule_of_theirs = solve(p, 1e-6)[0]
        true = computed(p, rule_of_theirs, rule_of_theirs.corner, neutral)
    means = {}
    asked = [(quantity, f"the mean of {quantity}", of[quantity]) for quantity in (RESOURCES, SPENT, LEFT) if quantity in of]
    if p.binds:
        asked.append((LEAST, f"the {LEAST}", (of[RESOURCES] <= corner + 1e-12 * max(1, abs(corner))).astype(float)))
    for quantity, called, values in asked:
        due, known_to = own[quantity]
        mean(f"{called} is the stationary distribution's", invariant, values, due, known, known_to)
        means[quantity] = {"sample": float(w @ values), "stored_rule": due, "known_to": known_to,
                           **({"true_rule": true[quantity][0], "true_known_to": true[quantity][1]} if true else {})}
    return out, means


def computed(p: Problem, rule, corner: float, neutral: bool) -> dict | None:
    """The numbers of the stationary distribution, each with how well it is known: what it moves by where it is computed
    with half as many points, and half as many pieces."""
    fine = ({"points": 8000}, {"points": 4000}) if p.pairs is not None else ({"points": 2000, "pieces": 12}, {"points": 1000, "pieces": 6})
    best, other = (stationary(p, rule, corner, neutral, **how) for how in fine)
    if best is None or other is None:
        return None
    return {{"at_the_least": LEAST}.get(name, name): (value, abs(value - other[name])) for name, value in best.items()}


# The answer --------------------------------------------------------------------------------------------------------------

def hold(run: Path, most: float | None = None) -> dict:
    """A stored cross-section held to the theory: what theory.yml says of it."""
    p, rule, nodes, sample, what = read(run)
    asked, pairs = equations(p, rule, nodes, sample, most)
    statements, means = chances(p, rule, nodes, sample, pairs)
    return {"form": FORM, "core_version": VERSION, "simulation": run.name, **what,
            "sample": {"agents": len(sample.weights), "period": sample.time, "measure": sample.measure,
                       "weights": "equal" if sample.equal else "each agent's own"},
            **({} if most is None else {"equations_asked_within": most}), "equations": asked,
            "fails_below_the_chance": CHANCE, "statements": statements, "means": means, "says": SAYS}


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    verdict, sample = {True: "holds", False: "FAILS", None: "  ?  "}, answer["sample"]
    name, entry, _ = MEASURES[sample["measure"]]
    out = [f"  The sample: {sample['agents']} agents in period {sample['period']}, weights {sample['weights']}, under {name}  [{entry}]; "
           f"they follow the stored solution {answer['solution']}",
           "  The stage's equations for each agent: the most one is missed by, as a share of its consumption",
           *trellis_theory.equation_lines(answer),
           f"  What chance allows, with how often a right sample is as far off: below {answer['fails_below_the_chance']:g} it fails"]
    for s in answer["statements"]:
        if "not_asked" in s:
            out.append(f"    {verdict[None]}  not asked  {s['statement']}: {s['not_asked']}  [{s['entry']}]")
            continue
        found = (f"{s['found']:.6g}, where {s['due']:.6g} is due, {s['standard_errors']:+.2f} standard errors" if "due" in s else
                 f"chi-square {s['chi_square']:.4g} for {s['degrees_of_freedom']} degrees of freedom, over {s['agents']} agents")
        unjudged = "" if s["holds"] is not None else "; not judged, since the nodes drawn from are not known"
        out.append(f"    {verdict[s['holds']]}  {s['chance']:.2g}  {s['statement']}: {found}{unjudged}  [{s['entry']}]")
    if answer["means"]:
        out.append("  The means: in the sample; in the stationary distribution of the stored rule, on its nodes where they are known; "
                   "and in that of the true rule, under the shocks' own distributions")
        for quantity, held in answer["means"].items():
            true = f"; {held['true_rule']:.5g} ± {held['true_known_to']:.0e}" if "true_rule" in held else ""
            out.append(f"    {quantity}: {held['sample']:.5g}; {held['stored_rule']:.5g} ± {held['known_to']:.0e}{true}")
    return out
