"""A stored cross-section held to the theory: `wg1core trellis-theory` on a run of `trellis-simulate`.

    wg1core trellis-theory <trellis folder>/simulations/<simulation> ... [--equations-within 1e-6]

A simulation stores what each of its agents had in one period: the assets k it entered with, its resources m, its
consumption c, and the assets a it was left with. Everyone follows the rule of a stored solution. The check asks four
things of these numbers, with nothing of the toolkit's beside them.

**Do the stage's equations hold for each agent?** c is the stored rule at m, a is m − c, and m is R k/(𝒢ψ) + ξ at one of the
pairs of nodes that the solution's run gave the shocks. A right simulation misses each by rounding, so each is judged,
within `WITHIN` where the asker names no other share.

**Were the shocks drawn as the measure says?** On those nodes an agent's k and m tell its pair of shocks. How often each
pair was drawn is held to its probability: its own under the ordinary measure, and that times ψ under the
permanent-income-neutral one. The mean of the ψ drawn tells the two apart.

**Does the cross-section stand still?** In a stationary population assets do not change on average over a period.

**Does it stand where it should?** The module computes the stationary distribution of the stored rule (buffer_stock.py),
and holds the sample's means to it, and how its assets are spread. The means of the true rule under the shocks' own
distributions stand beside both.

The last three are asked of a random sample. So each comes with its chance: how often a right sample is as far off. One
that is below `CHANCE` fails. The sample holds where every line that applies was judged and holds, and only then does the
command exit with zero. The arguments are in schemas/theory-check.md.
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

FORM = "stored simulation held to the theory, second provisional form of 23 December 2026"
SAMPLED, SAMPLE_FORM = "simulation.json", "stored simulation, provisional form of 19 December 2026"
MEASURES = {"probability": ("the ordinary measure", "BSM_0000060", "BSM_0000100"),        # its entry, and the invariant
            "permanent-income-neutral": ("the permanent-income-neutral measure", "BSM_0000061", "BSM_0000101")}   # distribution's
ENTERING, RESOURCES, SPENT, LEFT = "k", "m", trellis_theory.CONSUMPTION, "a"
LEAST = "share left with the least assets"
CHANCE = 1e-6           # a right sample is as far off less often than this
WITHIN = 1e-6           # the most an agent's numbers may miss an equation by, as a share of its consumption
FEWEST = 20             # values that are due less often than this are taken together, where how often each was drawn is asked
CELLS = 10              # of about equal shares, for the agents left with more than the least assets
HOLDS, FAILS, OPEN = "holds", "fails", "not judged"
SAYS = {HOLDS: "Every line that applies was judged and holds: as far as chance lets it be told, the sample is one of the "
               "population that follows the stored rule. How near its means are to the true ones rests on that solution too, which "
               "the check of the solution is for.",
        FAILS: "The sample is not one of the population that follows the stored rule, or it is named for another measure.",
        OPEN: "No line fails, and one or more could not be judged. So this neither passes the sample nor fails it."}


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
    nodes = nodes and each_once(nodes)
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


def each_once(nodes: dict) -> dict:
    """The pairs of nodes with each once, since an agent does not show which of two like pairs it drew."""
    pairs, place = np.unique(np.stack([nodes["psi"], nodes["xi"]]), axis=1, return_inverse=True)
    return {"psi": pairs[0], "xi": pairs[1], "weights": np.bincount(place.ravel(), nodes["weights"])}


# What each agent's numbers satisfy ----------------------------------------------------------------------------------------

def drawn(p: Problem, nodes: dict, k: np.ndarray, m: np.ndarray, within: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """For each agent the pair of nodes that comes nearest to its resources, by its place, and how near; and whether its
    pair, and its ξ, can be told: whether no two pairs, or none with another ξ, make resources within twice `within` of each
    other at its k. That depends on k alone, which is settled before the shocks are drawn, so it favors no pair."""
    count, xi = len(k), np.unique(nodes["xi"], return_inverse=True)[1]
    pair, near, pair_told, xi_told = np.empty(count, dtype=int), np.empty(count), np.empty(count, dtype=bool), np.empty(count, dtype=bool)
    for some in np.array_split(np.arange(count), max(1, count // 2000)):
        at = p.R / p.G * k[some, None] / nodes["psi"] + nodes["xi"]
        off = np.abs(m[some, None] - at)
        pair[some], near[some] = off.argmin(axis=1), off.min(axis=1)
        order = np.argsort(at, axis=1)
        gaps = np.diff(np.take_along_axis(at, order, axis=1), axis=1)
        pair_told[some] = gaps.min(axis=1, initial=np.inf) > 2 * within
        others = np.diff(xi[order], axis=1) != 0
        xi_told[some] = np.where(others, gaps, np.inf).min(axis=1, initial=np.inf) > 2 * within
    return pair, near, pair_told, xi_told


class Drew(NamedTuple):
    """The pair of nodes each agent drew, by its place, and whose pair, and whose ξ, can be told."""
    pair: np.ndarray
    pair_told: np.ndarray
    xi_told: np.ndarray


def equations(p: Problem, rule, nodes: dict | None, sample: Sample, most: float) -> tuple[list[dict], Drew | None]:
    """By how much an agent's numbers miss each of the stage's equations at most, as a share of its consumption; and the
    pairs of nodes the agents drew, where all are on one."""
    out, of, c, drew = [], sample.of, sample.of[SPENT], None

    def state(equation, entry, off, why):
        said = {"equation": equation, "entry": entry}
        with np.errstate(divide="ignore", invalid="ignore"):
            miss = None if off is None else np.abs(off / c)
        if miss is None or not np.all(np.isfinite(miss)):
            said.update(missed_by=None, not_asked=why)
        else:
            said.update(missed_by=float(miss.max()), at={"the agent": int(miss.argmax())}, points=len(c))
        out.append({**said, "holds": None if said["missed_by"] is None else said["missed_by"] <= most})

    state("c = the stored rule at m", "BSM_0000052", c - rule(of[RESOURCES]), "an agent's resources are where the rule is not stored")
    state("a = m − c", "BSM_0000059", of[LEFT] - (of[RESOURCES] - c) if LEFT in of else None, f"the run stores no {LEFT}")
    near = None
    if ENTERING in of and nodes:
        pair, near, pair_told, xi_told = drawn(p, nodes, of[ENTERING], of[RESOURCES], most * float(c.max()))
        drew = Drew(pair, pair_told, xi_told) if np.all(near <= most * c) else None
    state("m = R k/(𝒢ψ) + ξ at a pair of the nodes of the solution's run", "BSM_0000059", near,
          "the solution's settings hold no nodes that this check recognizes" if ENTERING in of else f"the run stores no {ENTERING}")
    return out, drew


# What chance allows ------------------------------------------------------------------------------------------------------

def often(counts: np.ndarray, probabilities: np.ndarray, known_to: np.ndarray | float = 0.0) -> tuple[float, int]:
    """Pearson's statistic for how often each value came, and its degrees of freedom. Values due fewer than `FEWEST` times
    are taken together, and with the next rarest while they are still too few. Where a probability is known only to
    `known_to`, only what is beyond that counts."""
    due, loose = counts.sum() * probabilities, counts.sum() * np.broadcast_to(known_to, probabilities.shape)
    order = np.argsort(due)
    rare = int((due < FEWEST).sum())
    together = max(rare, int(np.searchsorted(np.cumsum(due[order]), FEWEST)) + 1) if rare else 1
    got, due, loose = (np.concatenate([[x[order[:together]].sum()], x[order[together:]]]) for x in (counts, due, loose))
    return float((np.maximum(np.abs(got - due) - loose, 0) ** 2 / due).sum()), len(due) - 1


def chances(p: Problem, rule, nodes: dict | None, sample: Sample, drew: Drew | None) -> tuple[list[dict], dict | None]:
    """What a right sample does on average, each with its chance; and the means set beside each other. Nothing is judged of
    agents with weights of their own, whose chances are not what they say. And nothing that rests on the nodes is judged where
    the agents drew from others, or from none that this check knows."""
    of, w, neutral = sample.of, sample.weights, sample.measure != "probability"
    name, entry, invariant = MEASURES[sample.measure]
    out, known, unequal = [], drew is not None, "the agents have weights of their own"
    unknown = ("the nodes the agents drew from are not known" if not nodes else
               f"the run stores no {ENTERING}, without which nobody's pair of nodes can be told" if ENTERING not in of else
               "the resources of an agent are on none of the nodes' pairs")

    def state(statement, source, chance, rests_on_the_nodes=True, **found):
        why = unequal if not sample.equal else unknown if rests_on_the_nodes and not known else None
        out.append({"statement": statement, "entry": source, **found, "chance": float(chance),
                    **({"not_judged": why} if why else {}), "holds": None if why else bool(chance >= CHANCE)})

    def missing(statement, source, why, applies=True):
        out.append({"statement": statement, "entry": source, "not_asked": why, **({} if applies else {"applies": False}), "holds": None})

    def mean(statement, source, values, due, known_to=1e-12, among=None, **more):
        """Holds a mean to what is due, which is itself known only to `known_to`: only what is beyond that counts."""
        v = w if among is None else w[among] / w[among].sum()
        found = float(v @ values)
        error = math.sqrt(float(v**2 @ (values - found) ** 2))
        beyond = max(abs(found - due) - known_to, 0.0)
        away = math.copysign(beyond / error if error > 0 else math.inf if beyond else 0.0, found - due)
        state(statement, source, erfc(abs(away) / math.sqrt(2)), **more, found=found, due=float(due), standard_errors=away)

    def counted(statement, source, counts, likely, known_to=0.0):
        statistic, freedom = often(counts, likely, known_to) if counts.sum() else (0.0, 0)
        if freedom:
            state(statement, source, gammaincc(freedom / 2, statistic / 2), chi_square=statistic, degrees_of_freedom=freedom,
                  agents=int(counts.sum()))
        else:
            missing(statement, source, "too few agents tell")

    # The shocks.
    by_pair, by_xi, by_psi = (f"each pair of nodes is drawn as often as {name} says", "each node of ξ is drawn as often as it should be",
                              f"the ψ drawn are on average what {name} makes them")
    if not known or not sample.equal:
        for says in (by_pair, by_xi, by_psi):
            missing(says, entry, unequal if known else unknown)
    if nodes:
        likely = nodes["weights"] * (nodes["psi"] if neutral else 1.0)
        likely = likely / likely.sum()
    if known and sample.equal:
        told = drew.pair_told
        counted(by_pair, entry, np.bincount(drew.pair[told], minlength=len(likely)), likely)
        values, place = np.unique(nodes["xi"], return_inverse=True)
        counted(by_xi, entry, np.bincount(place[drew.pair[drew.xi_told]], minlength=len(values)), np.bincount(place, likely))
        if len(np.unique(nodes["psi"])) == 1:
            missing(by_psi, entry, "ψ has one node", applies=False)
        elif told.sum() > 1:
            mean(by_psi, entry, nodes["psi"][drew.pair[told]], likely @ nodes["psi"], among=told)
        else:
            missing(by_psi, entry, "too few agents tell")

    # Resources.
    where = p.on(nodes["psi"], nodes["xi"], nodes["weights"]) if known else p
    if ENTERING in of:
        inverse, income = (likely @ (1 / nodes["psi"]), likely @ nodes["xi"]) if known else (1.0 if neutral else p.mean_inverse(), 1.0)
        mean("resources are on average ℛE[ψ⁻¹]k + E[ξ], under the measure", "BSM_0000059",
             of[RESOURCES] - p.R / p.G * inverse * of[ENTERING], income)

    # Where the population stands.
    if not p.immortal:
        missing("the cross-section is the stationary one", invariant, "the stage does not say who takes the place of those who die", applies=False)
        return out, None
    if ENTERING in of and LEFT in of:
        mean("assets do not change on average over the period", invariant, of[LEFT] - of[ENTERING], 0.0, rests_on_the_nodes=False)
    corner = trellis_theory.spends_all_up_to(p, rule) if p.binds else -math.inf
    own = computed(where, rule, corner, neutral)
    if own is None:
        missing("the cross-section is the stationary one", invariant, "no stationary distribution was found for the stored rule")
        return out, None
    true = None
    if p.thorn_R < 1:                                             # the module's own solution rests on the RIC
        rule_of_theirs = solve(p, 1e-6)[0]
        true = computed(p, rule_of_theirs, rule_of_theirs.corner, neutral)
    at_the_least = of[RESOURCES] <= corner + 1e-12 * max(1, abs(corner)) if p.binds else np.zeros(len(w), dtype=bool)
    means = {}
    asked = [(quantity, f"the mean of {quantity}", of[quantity]) for quantity in (RESOURCES, SPENT, LEFT) if quantity in of]
    asked += [(LEAST, f"the {LEAST}", at_the_least.astype(float))] if p.binds else []
    for quantity, called, values in asked:
        due, known_to = own.numbers[quantity]
        mean(f"{called} is the stationary distribution's", invariant, values, due, known_to)
        means[quantity] = {"sample": float(w @ values), "stored_rule": due, "known_to": known_to,
                           **({"true_rule": true.numbers[quantity][0], "true_known_to": true.numbers[quantity][1]} if true else {})}
    says = f"the assets a are spread as the stationary distribution's, over {len(own.edges) + 1 + p.binds} cells"
    if LEFT in of and sample.equal and known:
        cells = np.where(at_the_least, 0, 1 + np.searchsorted(own.edges, of[LEFT], side="left"))
        shares, known_to = (x if p.binds else x[1:] for x in (own.shares, own.known_to))
        counted(says, invariant, np.bincount(cells, minlength=len(own.shares))[0 if p.binds else 1:], shares, known_to)
    else:
        missing(says, invariant, f"the run stores no {LEFT}" if LEFT not in of else unequal if not sample.equal else unknown)
    return out, means


class Computed(NamedTuple):
    """A stationary distribution's numbers, each with how well it is known; and its shares of the agents by their assets a:
    those left with the least, and then those between two of the edges, each share with how well it is known."""
    numbers: dict[str, tuple[float, float]]
    edges: np.ndarray
    shares: np.ndarray
    known_to: np.ndarray


def computed(p: Problem, rule, corner: float, neutral: bool) -> Computed | None:
    """The stationary distribution of a rule, computed twice: how well a number is known is what it moves by where there are
    half as many points, and half as many pieces."""
    fine = ({"points": 20000}, {"points": 10000}) if p.pairs is not None else ({"points": 2000, "pieces": 12}, {"points": 1000, "pieces": 6})
    best, other = (stationary(p, rule, corner, neutral, **how) for how in fine)
    if best is None or other is None:
        return None
    edges = best.edges(CELLS)
    shares, others = (np.diff(np.concatenate([[0.0, one.least], one.reached(edges), [1.0]])) for one in (best, other))
    return Computed({**{name: (value, abs(value - other.means[name])) for name, value in best.means.items()},
                     LEAST: (best.least, abs(best.least - other.least))}, edges, shares, np.abs(shares - others))


# The answer --------------------------------------------------------------------------------------------------------------

def verdict(equations: list[dict], statements: list[dict]) -> str:
    """Whether a sample holds to the theory: every line that applies was judged and holds. It fails where one does."""
    held = [line["holds"] for line in (*equations, *statements) if line.get("applies", True)]
    return FAILS if False in held else HOLDS if all(held) else OPEN


def passes(answer: dict) -> bool:
    return answer["verdict"] == HOLDS


def hold(run: Path, most: float | None = None) -> dict:
    """A stored cross-section held to the theory: what theory.yml says of it."""
    p, rule, nodes, sample, what = read(run)
    most = WITHIN if most is None else most
    asked, drew = equations(p, rule, nodes, sample, most)
    statements, means = chances(p, rule, nodes, sample, drew)
    found = verdict(asked, statements)
    return {"form": FORM, "core_version": VERSION, "simulation": run.name, **what, "verdict": found,
            "sample": {"agents": len(sample.weights), "period": sample.time, "measure": sample.measure,
                       **({"weights": "equal"} if sample.equal else
                          {"weights": "each agent's own", "worth_agents_of_equal_weight": float(1 / (sample.weights @ sample.weights))})},
            "equations_asked_within": most, "equations": asked,
            "fails_below_the_chance": CHANCE, "statements": statements, "means": means, "says": SAYS[found]}


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    verdict, sample = {True: "holds", False: "FAILS", None: "  ?  "}, answer["sample"]
    name, entry, _ = MEASURES[sample["measure"]]
    worth = f", worth {sample['worth_agents_of_equal_weight']:.0f} of equal weight" if "worth_agents_of_equal_weight" in sample else ""
    out = [f"  The sample {answer['verdict'].upper() if answer['verdict'] == FAILS else answer['verdict']}: {sample['agents']} agents in period "
           f"{sample['period']}, weights {sample['weights']}{worth}, under {name}  [{entry}]; they follow the stored solution {answer['solution']}",
           "  The stage's equations for each agent: the most one is missed by, as a share of its consumption",
           *trellis_theory.equation_lines(answer),
           f"  What chance allows, with how often a right sample is as far off: below {answer['fails_below_the_chance']:g} it fails"]
    for s in answer["statements"]:
        if "not_asked" in s:
            out.append(f"    {verdict[None]}  not asked  {s['statement']}: {s['not_asked']}  [{s['entry']}]")
            continue
        found = (f"{s['found']:.6g}, where {s['due']:.6g} is due, {s['standard_errors']:+.2f} standard errors" if "due" in s else
                 f"chi-square {s['chi_square']:.4g} for {s['degrees_of_freedom']} degrees of freedom, over {s['agents']} agents")
        unjudged = f"; not judged, since {s['not_judged']}" if "not_judged" in s else ""
        out.append(f"    {verdict[s['holds']]}  {s['chance']:.2g}  {s['statement']}: {found}{unjudged}  [{s['entry']}]")
    if answer["means"]:
        out.append("  The means: in the sample; in the stationary distribution of the stored rule, on its nodes where they are known; "
                   "and in that of the true rule, under the shocks' own distributions")
        for quantity, held in answer["means"].items():
            true = f"; {held['true_rule']:.5g} ± {held['true_known_to']:.0e}" if "true_rule" in held else ""
            out.append(f"    {quantity}: {held['sample']:.5g}; {held['stored_rule']:.5g} ± {held['known_to']:.0e}{true}")
    return out
