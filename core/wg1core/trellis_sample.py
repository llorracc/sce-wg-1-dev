"""A stored cross-section held to the theory: `wg1core trellis-theory` on a run of `trellis-simulate`.

    wg1core trellis-theory <trellis folder>/simulations/<simulation> ... [--equations-within 1e-6]

A simulation stores what each of its agents had in one period: the assets k it entered with, its resources m, its
consumption c, and the assets a it was left with. Everyone follows the rule of a stored solution. The check asks four
things of these numbers, with nothing of the toolkit's beside them.

**Do the stage's equations hold for each agent, and its constraint?** c is the stored rule at m, a is m − c, nobody spends more
than m − a_min, and m is R k/(𝒢ψ) + ξ at one of the pairs of nodes that the run gave the shocks. Those are the ones that its own
settings hold, and the solution's where they hold none: who solves and who simulates can have placed them differently. A right
simulation misses each by rounding, so each is judged, within `WITHIN` where the asker names no other share.

**Were the shocks drawn as the measure says?** On those nodes an agent's k and m tell its pair of shocks. How often each
pair was drawn is held to its probability: its own under the ordinary measure, and that times ψ under the
permanent-income-neutral one. The mean of the ψ drawn tells the two apart. And the shocks have nothing to do with k, nor
with each other.

**Does the cross-section stand still?** In a stationary population assets do not change on average over a period.

**Does it stand where it should?** The module computes the stationary distribution of the stored rule (buffer_stock.py),
and holds the sample's means to it, and how its assets are spread. Beside both stand the means of the core's own solution on
the solution's nodes, for the same households, and those of the true rule under the shocks' own distributions.

The last three are asked of a random sample. So each comes with a bound on chance: a right sample is as far off at most that
often, whatever the number of its agents. A line whose bound is below `CHANCE` fails. The sample holds where every line that
applies was judged and holds, and only then does the command exit with zero. The arguments are in schemas/theory-check.md.
"""

from __future__ import annotations

import hashlib
import json
import math
import pickle
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.special import bdtr, bdtrc

from . import VERSION, trellis, trellis_theory
from .buffer_stock import Problem, Settled, Unread, at_rest, onto, solve, stationary
from .population import NOBODY
from .trellis_theory import FAILS, HOLDS, OPEN, verdict

FORM = "stored simulation held to the theory, fifth provisional form of 1 January 2027"
SAMPLED, SAMPLE_FORM = "simulation.json", "stored simulation, provisional form of 19 December 2026"
MEASURES = {"probability": ("the ordinary measure", "BSM_0000060", "BSM_0000100"),        # its entry, and the invariant
            "permanent-income-neutral": ("the permanent-income-neutral measure", "BSM_0000061", "BSM_0000101")}   # distribution's
ENTERING, RESOURCES, SPENT, LEFT = "k", "m", trellis_theory.CONSUMPTION, "a"
LEAST = "share left with the least assets"
ITS_OWN, THE_SOLUTION_S, SOLVED_ON = "the simulation", "the solution", "solved_on"        # who states the nodes that the households face
CHANCE = 1e-6           # a line fails where a right sample is as far off less often than this
WITHIN = 1e-6           # the most an agent's numbers may miss an equation by, as a share of its consumption
CELLS = 10              # of about equal shares, for the agents left with more than the least assets
AT_ONCE = 5_000_000     # points of assets times pairs of shocks, which a stationary distribution is found on
GOALS = (1e-5, 1e-6)    # within what the core's own solution is found, as a share of consumption: twice, to see what it moves
SAYS = {HOLDS: "Every line that applies was judged and holds: as far as chance lets it be told, the sample is one of the "
               "population that follows the stored rule. How near its means are to the true ones rests on that solution too, which "
               "the check of the solution is for.",
        FAILS: "The sample is not one of the population that follows the stored rule, or some of its agents spend more than they "
               "may, or it is named for another measure.",
        OPEN: "No line fails, and one or more could not be judged. So this neither passes the sample nor fails it."}


class Sample(NamedTuple):
    """What a simulation stored of its agents in one period."""
    of: dict[str, np.ndarray]
    weights: np.ndarray           # they sum to one
    equal: bool
    measure: str
    time: int
    total: float = 1.0            # what the weights came to in the file


def documents(run: Path, folder: Path) -> tuple[dict, dict, Path]:
    """The problem that a run was given and the simulation it stored, as their files say them, in forms this check reads; and the
    folder of the stored solution whose rule its agents follow."""
    try:
        problem, held = (json.loads((run / name).read_text(encoding="utf-8")) for name in (trellis.PROBLEM, SAMPLED))
    except (OSError, ValueError) as e:
        raise Unread(f"no run of a simulation: {e}") from None
    if problem.get("form") not in trellis_theory.PROBLEM_FORMS or held.get("form") != SAMPLE_FORM:
        raise Unread(f"{trellis.PROBLEM} is in the form {problem.get('form')!r} and {SAMPLED} in the form {held.get('form')!r}, "
                     "which this check does not read")
    return problem, held, folder / trellis.SOLUTION.runs / str(held.get("solution"))


def agents(problem: dict, held: dict, solution: Path, names: tuple[str, ...], needed: tuple[str, ...]) -> tuple[dict[str, np.ndarray], np.ndarray, dict]:
    """What the simulation stored of its agents under these names, their weights, and the first of the samples as the file has it, with the
    `total` of its weights. The solution has to be the one that the simulation started from, and the samples to be of the same agents."""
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
    found = {name: stage["samples"][name] for name in names if name in stage["samples"]}
    if any(name not in found for name in needed):
        raise Unread(f"the simulation holds no {' or no '.join(needed)}")
    first = found[RESOURCES]
    for what_of in ("time", "measure", "weights"):
        if any(s[what_of] != first[what_of] for s in found.values()):
            raise Unread(f"the samples differ in their {what_of}")
    of = {name: np.array(s["values"], dtype=float) for name, s in found.items()}
    count = len(of[RESOURCES])
    weights = np.full(count, 1.0) if first["weights"] == "equal" else np.array(first["weights"], dtype=float)
    if any(len(values) != count or not np.all(np.isfinite(values)) for values in (*of.values(), weights)):
        raise Unread("the samples are not of the same agents, or hold what is no number")
    if not weights.sum() > 0 or np.any(weights < -NOBODY * weights.sum()):          # a trace of rounding below zero is nobody
        raise Unread("the agents' weights are not those of a sample: one is below zero, or all are zero")
    first = {**first, "total": 1.0 if first["weights"] == "equal" else float(weights.sum())}
    return of, weights / weights.sum(), first


def all_consume(of: dict[str, np.ndarray], weights: np.ndarray) -> None:
    """Refuses a run in which a household consumes nothing."""
    if np.any(some := (of[SPENT] <= 0) & (weights > 0)):
        raise Unread(f"the agent {int(some.argmax())} consumes {of[SPENT][some.argmax()]:g}, and every household of this model consumes something")


def what_was_read(run: Path, solution: Path, digests: dict) -> dict:
    return {"solution": solution.name, "digests": {**{name: trellis.sha256_file(run / name) for name in (trellis.PROBLEM, SAMPLED)},
                                                   "the solution's": digests}}


def read(run: Path, folder: Path) -> tuple[Problem, trellis_theory.Stored, dict | None, str | None, Sample, dict]:
    """The household, the stored rule its agents follow, which is a solution's of the trellis folder, the nodes of the shocks
    that they face, or what is amiss with those that are stated, the sample, and what was read. Where a simulation states
    nodes that the household cannot face, the solution's do not stand in for them: nothing says that its agents faced these."""
    problem, held, solution = documents(run, folder)
    p, functions, solved_on, the_solution_s, what = trellis_theory.read(solution, folder, "the solution's")
    of, weights, first = agents(problem, held, solution, (ENTERING, RESOURCES, SPENT, LEFT), (RESOURCES, SPENT))
    if first["measure"] not in MEASURES:
        raise Unread(f"a sample under the measure {first['measure']!r}: this check knows {' and '.join(MEASURES)}")
    equal = bool(np.all(weights == weights[0]))
    own, amiss = trellis_theory.own_nodes(problem.get("attached") or [], p, "the run's")
    return p, functions[SPENT], None if amiss else faced(own, solved_on), amiss or (None if own else the_solution_s), \
        Sample(of, weights, equal, first["measure"], first["time"], first["total"]), what_was_read(run, solution, what["digests"])


def faced(own: dict | None, solved_on: dict | None) -> dict | None:
    """The nodes of the shocks that a simulation's households face, each pair once: its own where its settings hold them, or those of the
    solution's run. With who states them, and, as `solved_on`, the ones that the solution was found with, where these are known."""
    if not (held := own or solved_on):
        return None
    return {**each_once(held), "setting": held["setting"], "stated_by": ITS_OWN if own else THE_SOLUTION_S, SOLVED_ON: solved_on and each_once(solved_on)}


def said_of(p: Problem, nodes: dict | None) -> dict | None:
    """What the answer says of these nodes: who states them, whether the solution was found with the same, and the mean and the standard
    deviation of each shock on them beside its distribution's. Every line is asked on them, so none shows nodes of another distribution."""
    if nodes is None:
        return None
    other = nodes[SOLVED_ON]
    same = other and all(np.shape(nodes[k]) == np.shape(other[k]) and np.allclose(nodes[k], other[k], rtol=1e-9) for k in ("psi", "xi", "weights"))
    return {"stated_by": nodes["stated_by"], "setting": nodes["setting"], "pairs": len(nodes["weights"]),
            "the_solution_s": "the same" if same else "others" if other else "not known", "shocks": trellis_theory.spreads(p, nodes)}


def node_lines(nodes: dict | None) -> list[str]:
    """The same as the command prints it."""
    if nodes is None:
        return ["    No values of the shocks are taken as those that its households face"]
    return [f"    Its households face {nodes['pairs']} pairs of values of the shocks, as {nodes['stated_by']} states them in the setting "
            f"{nodes['setting']}" + {"others": "; the solution was found with others", "not known": "; those that the solution was found with are not known"}.get(
                nodes["the_solution_s"], ""), *trellis_theory.spread_lines(nodes["shocks"])]


def each_once(nodes: dict) -> dict:
    """The pairs of nodes with each once, since an agent does not show which of two like pairs it drew."""
    pairs, place = np.unique(np.stack([nodes["psi"], nodes["xi"]]), axis=1, return_inverse=True)
    return {"psi": pairs[0], "xi": pairs[1], "weights": np.bincount(place.ravel(), nodes["weights"])}


# What each agent's numbers satisfy ----------------------------------------------------------------------------------------

def drawn(p: Problem, nodes: dict, k: np.ndarray, m: np.ndarray, most: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """For each agent the pair of nodes that comes nearest to its resources, by its place, and how near; and whether its
    pair, and its ξ, can be told: whether no two pairs, or none with another ξ, make resources at its k that are within twice
    the share `most` of all it could spend with any pair. An equation may be missed by no more than that share of what it
    does spend. So whether a pair is told depends on k alone, which is settled before the shocks are drawn, and favors no pair."""
    count, xi = len(k), np.unique(nodes["xi"], return_inverse=True)[1]
    pair, near, pair_told, xi_told = np.empty(count, dtype=int), np.empty(count), np.empty(count, dtype=bool), np.empty(count, dtype=bool)
    for some in np.array_split(np.arange(count), max(1, count // 2000)):
        at = p.R / p.G * k[some, None] / nodes["psi"] + nodes["xi"]
        off = np.abs(m[some, None] - at)
        pair[some], near[some] = off.argmin(axis=1), off.min(axis=1)
        order = np.argsort(at, axis=1)
        gaps, within = np.diff(np.take_along_axis(at, order, axis=1), axis=1), most * (at.max(axis=1) - p.a_min)
        pair_told[some] = gaps.min(axis=1, initial=np.inf) > 2 * within
        others = np.diff(xi[order], axis=1) != 0
        xi_told[some] = np.where(others, gaps, np.inf).min(axis=1, initial=np.inf) > 2 * within
    return pair, near, pair_told, xi_told


class Drew(NamedTuple):
    """The pair of nodes each agent drew, by its place, and whose pair, and whose ξ, can be told."""
    pair: np.ndarray
    pair_told: np.ndarray
    xi_told: np.ndarray


def missed(equation: str, entry: str | None, off: np.ndarray | None, c: np.ndarray, most: float, why: str, applies: bool = True) -> dict:
    """By how much the agents' numbers miss an equation at most, as a share of what each consumes, or why it was not asked."""
    said = {"equation": equation, "entry": entry}
    with np.errstate(divide="ignore", invalid="ignore"):
        miss = None if off is None else np.abs(off / c)
    if miss is None or not np.all(np.isfinite(miss)):
        return {**said, "missed_by": None, "not_asked": why, **({} if applies else {"applies": False}), "holds": None}
    return {**said, "missed_by": float(miss.max()), "at": {"the agent": int(miss.argmax())}, "points": len(c), "holds": bool(miss.max() <= most)}


def equations(p: Problem, rule, nodes: dict | None, sample: Sample, most: float, amiss: str | None = None) -> tuple[list[dict], Drew | None]:
    """By how much an agent's numbers miss each of the stage's equations and its constraint at most, as a share of its
    consumption; and the pairs of nodes the agents drew, where all are on one. `amiss` says what is amiss with nodes that are
    stated and not taken."""
    out, of, c, drew = [], sample.of, sample.of[SPENT], None

    def state(equation, entry, off, why, applies=True):
        out.append(missed(equation, entry, off, c, most, why, applies))

    state("c = the stored rule at m", "BSM_0000052", c - rule(of[RESOURCES]), "an agent's resources are where the rule is not stored")
    state("a = m − c", "BSM_0000059", of[LEFT] - (of[RESOURCES] - c) if LEFT in of else None, f"the run stores no {LEFT}", LEFT in of)
    # Asked of m and c, so also where no a is stored. Nothing else shows a rule that spends a little more than there is.
    state("c ≤ m − a_min", "BSM_0000014", np.maximum(c - (of[RESOURCES] - p.a_min), 0), "")
    near = None
    if ENTERING in of and nodes:
        pair, near, pair_told, xi_told = drawn(p, nodes, of[ENTERING], of[RESOURCES], most)
        drew = Drew(pair, pair_told, xi_told) if np.all(near <= most * c) else None
    state("m = R k/(𝒢ψ) + ξ at a pair of the run's nodes", "BSM_0000059", near,
          f"the run stores no {ENTERING}" if ENTERING not in of else
          amiss or "neither its settings nor the solution's hold nodes that this check recognizes")
    return out, drew


# What chance allows ------------------------------------------------------------------------------------------------------
#
# Each of these two gives a bound for what a sample shows: a right sample is as far off, or farther, at most that often. Both
# hold for any number of agents who draw independently of each other.

def counted(found: np.ndarray, agents: int, low: np.ndarray, high: np.ndarray) -> np.ndarray:
    """For the number of agents in a class, whose probability is between `low` and `high`: twice the smaller of the binomial
    distribution's two tails from there on, each at the end that makes it the larger."""
    low, high = np.clip(low, 0, 1), np.clip(high, 0, 1)
    return np.minimum(1.0, 2 * np.minimum(bdtrc(found - 1, agents, high), bdtr(found, agents, low)))


def summed(found: float, values: np.ndarray, likely: np.ndarray, scale: np.ndarray, times: np.ndarray) -> float:
    """For a sum of independent terms: for each `scale`, so many `times` that number times one of the `values`, which have the
    probabilities `likely` and the mean zero. For every t > 0 a sum S is at least s > 0 with at most the probability
    E[exp(tS)]/exp(ts), Chernoff's bound, and the other side is the same with the signs turned. So twice this is a bound for
    both. Any t gives one, and Newton's steps look for the t that makes it the least."""
    found, values, likely = abs(found), (values if found >= 0 else -values)[likely > 0], likely[likely > 0]
    spread = float(times @ scale**2 * (likely @ values**2))
    if found == 0 or spread == 0:
        return float(found == 0)
    t, low, high, best = found / spread, 0.0, math.inf, 0.0
    for _ in range(100):
        power = (t * scale)[:, None] * values
        top = power.max(axis=1)
        tilted = likely * np.exp(power - top[:, None])
        total = tilted.sum(axis=1)
        first, second = tilted @ values / total, tilted @ values**2 / total
        best = max(best, t * found - float(times @ (np.log(total) + top)))
        slope, curve = found - float(times @ (scale * first)), float(times @ (scale**2 * (second - first**2)))
        step = slope / curve if curve > 0 else math.copysign(math.inf, slope)
        if best > 700 or abs(step * slope) < 1e-9:
            break
        low, high = (t, high) if slope > 0 else (low, t)
        t = t + step if low < t + step < high else 2 * t if high == math.inf else (low + high) / 2
    return min(1.0, 2 * math.exp(-best))


def chances(p: Problem, rule, nodes: dict | None, sample: Sample, drew: Drew | None, amiss: str | None = None) -> tuple[list[dict], dict | None]:
    """What a right sample shows, each with its bound on chance; and the means set beside each other. Nothing is judged of
    agents with weights of their own, for whom the bounds do not hold. And nothing that rests on the nodes is judged where the
    agents drew from others, or from none that this check knows."""
    of, w, neutral = sample.of, sample.weights, sample.measure != "probability"
    name, entry, invariant = MEASURES[sample.measure]
    out, known, unequal = [], drew is not None, "the agents have weights of their own"
    rounding = 1e-12 * max(1.0, float(np.abs(of[RESOURCES]).max()))
    unknown = ("the nodes the agents are said to have drawn from cannot be the model's" if amiss else
               "the nodes the agents drew from are not known" if not nodes else
               f"the run stores no {ENTERING}, without which nobody's pair of nodes can be told" if ENTERING not in of else
               "the resources of an agent are on none of the nodes' pairs")

    def state(statement, source, bound, rests_on_the_nodes=True, **found):
        why = unequal if not sample.equal else unknown if rests_on_the_nodes and not known else None
        out.append({"statement": statement, "entry": source, **found, **({"chance_at_most": min(1.0, float(bound))} if sample.equal else {}),
                    **({"not_judged": why} if why else {}), "holds": None if why else bool(bound >= CHANCE)})

    def missing(statement, source, why, applies=True):
        out.append({"statement": statement, "entry": source, "not_asked": why, **({} if applies else {"applies": False}), "holds": None})

    def mean(statement, source, has, values, likely, known_to=0.0, due=None, **more):
        """Holds the mean of what the agents have to that of a distribution. It is known only to `known_to`, or as nearly as it
        comes to what is `due`."""
        middle, count = float(likely @ values), len(has)
        due, known_to = (middle, known_to) if due is None else (due, abs(middle - due))
        found = float(np.mean(has) if sample.equal else w @ has)
        error = math.sqrt(float(likely @ (values - middle) ** 2) / count if sample.equal else float(w**2 @ (has - found) ** 2))
        beyond = math.copysign(max(abs(found - due) - known_to - rounding, 0.0), found - due)
        bound = summed(count * beyond, values - middle, likely, np.ones(1), np.array([count])) if sample.equal else 1.0
        state(statement, source, bound, **more, found=found, due=due, standard_errors=(found - due) / error if error > 0 else None)

    def classes(statement, source, names, found, agents, share, known_to=0.0):
        """Holds the number of agents in each of these classes to its share. The bound for the farthest off, times the number
        of classes, is one for all of them."""
        bounds = counted(found, agents, share - known_to, share + known_to)
        i = int(np.argmin(bounds))
        state(statement, source, bounds[i] * len(bounds), **({"farthest": names[i]} if len(names) > 1 else {}), found=int(found[i]),
              due=float(agents * share[i]), agents=int(agents), classes=len(bounds))

    # The population the sample should be of. Where everyone in it enters with nothing, no resources show ψ.
    where = p.on(nodes["psi"], nodes["xi"], nodes["weights"]) if known else p
    corner = trellis_theory.spends_all_up_to(p, rule) if p.binds else -math.inf
    own = computed(where, rule, corner, neutral) if p.immortal else None
    shown = own is None or own.settled.least < 1 - 1e-12 or p.a_min != 0
    untold = "nobody's pair can be told" if shown else "in this population everyone enters with nothing, and then no resources show ψ"

    # The shocks.
    by_pair, by_xi, by_psi, by_lean = (
        f"each pair of nodes, and each of ψ, is drawn as often as {name} says", "each node of ξ is drawn as often as it should be",
        f"the ψ drawn are on average what {name} makes them", "the shocks drawn are correlated neither with k nor with each other")
    if not known or not sample.equal:
        for says in (by_pair, by_xi, by_psi, by_lean):
            missing(says, entry, unequal if known else unknown)
    else:
        psi, xi, k = nodes["psi"], nodes["xi"], of[ENTERING]
        likely = nodes["weights"] * (psi if neutral else 1.0)
        likely = likely / likely.sum()
        told, seen = drew.pair_told, drew.xi_told
        (each_psi, of_psi), (each_xi, of_xi) = (np.unique(shock, return_inverse=True) for shock in (psi, xi))
        pairs = np.bincount(drew.pair[told], minlength=len(likely))
        if told.any():
            classes(by_pair, entry, [f"ψ = {x:.4g} with ξ = {y:.4g}" for x, y in zip(psi, xi)] + [f"ψ = {x:.4g}" for x in each_psi],
                    np.concatenate([pairs, np.bincount(of_psi, pairs)]), told.sum(), np.concatenate([likely, np.bincount(of_psi, likely)]))
        else:
            missing(by_pair, entry, untold, applies=shown)
        if seen.any():
            classes(by_xi, entry, [f"ξ = {y:.4g}" for y in each_xi], np.bincount(of_xi[drew.pair[seen]], minlength=len(each_xi)),
                    seen.sum(), np.bincount(of_xi, likely))
        else:
            missing(by_xi, entry, "nobody's ξ can be told")
        if len(each_psi) == 1:
            missing(by_psi, entry, "ψ has one node", applies=False)
        elif told.any():
            mean(by_psi, entry, psi[drew.pair[told]], psi, likely)
        else:
            missing(by_psi, entry, untold, applies=shown)

        # What has nothing to do with k, or with the other shock, has no covariance with it.
        inverse, income = 1 / psi - likely @ (1 / psi), xi - likely @ xi
        both, sums = inverse * income - likely @ (inverse * income), {}
        if len(each_psi) > 1 and told.any() and np.ptp(k[told]) > 1e-12:
            sums["k and 1/ψ"] = inverse[drew.pair[told]], *gathered(inverse, likely), k[told] - k[told].mean()
        if len(each_xi) > 1 and seen.any() and np.ptp(k[seen]) > 1e-12:
            sums["k and ξ"] = income[drew.pair[seen]], *gathered(income, likely), k[seen] - k[seen].mean()
        if min(len(each_psi), len(each_xi)) > 1 and told.any():
            sums["1/ψ and ξ"] = both[drew.pair[told]], both, likely, None
        found = {}
        for between, (drawn_, values, q, by) in sums.items():
            scale, times = (np.ones(1), np.array([len(drawn_)])) if by is None else (by, np.ones(len(by)))
            total = float(drawn_.sum() if by is None else by @ drawn_)
            errors = total / math.sqrt(float(times @ scale**2 * (q @ values**2)))
            found[between] = summed(total, values, q, scale, times), errors, errors / math.sqrt(len(drawn_))
        if found:
            between = min(found, key=lambda b: found[b][0])
            state(by_lean, "BSM_0000059", found[between][0] * len(found), farthest=between, correlation=found[between][2],
                  standard_errors=found[between][1], classes=len(found))
        else:
            missing(by_lean, "BSM_0000059", untold, applies=shown and max(len(each_psi), len(each_xi)) > 1)

    # Where the population stands.
    if not p.immortal:
        missing("the cross-section is the stationary one", invariant, "the stage does not say who takes the place of those who die", applies=False)
        return out, None
    if own is None:
        missing("the cross-section is the stationary one", invariant, "no stationary distribution was found for the stored rule")
        return out, None
    settled = own.settled
    if ENTERING in of and LEFT in of:
        mean("assets do not change on average over the period", invariant, of[LEFT] - of[ENTERING], settled.of[LEFT] - settled.of[ENTERING],
             settled.share, due=0.0)
    core_s, true = on_the_solution_s(p, where, nodes, neutral) if known else None, kept(of_the_core_s_own, p, neutral)

    def beside(quantity):
        """The same of the core's own solution on the solution's nodes, where they are known, and under the shocks' own distributions."""
        return {name: value for one, called in ((core_s, "core_s_own"), (true, "true")) if one
                for name, value in ((f"{called}_rule", one.of[quantity]), (f"{called}_known_to", one.known_to[quantity]))}
    means = {}
    for quantity in (q for q in (RESOURCES, SPENT, LEFT) if q in of):
        mean(f"the mean of {quantity} is the stationary distribution's", invariant, of[quantity], settled.of[quantity], settled.share,
             own.known_to[quantity])
        means[quantity] = {"sample": float(w @ of[quantity]), "stored_rule": settled.means[quantity], "known_to": own.known_to[quantity],
                           **beside(quantity)}
    at_the_least = of[RESOURCES] <= corner + 1e-12 * max(1, abs(corner)) if p.binds else np.zeros(len(w), dtype=bool)
    if p.binds:
        says = f"the {LEAST} is the stationary distribution's"
        if sample.equal:
            classes(says, invariant, [LEAST], np.array([at_the_least.sum()]), len(w), np.array([settled.least]), own.known_to[LEAST])
        else:
            missing(says, invariant, unequal)
        means[LEAST] = {"sample": float(w @ at_the_least), "stored_rule": settled.least, "known_to": own.known_to[LEAST], **beside(LEAST)}
    says = f"the assets a are spread as the stationary distribution's, over {len(own.edges) + 1 + p.binds} cells"
    if LEFT in of and sample.equal and known:
        cells = np.bincount(np.searchsorted(own.edges, of[LEFT][~at_the_least], side="left"), minlength=len(own.edges) + 1)
        ends = [p.a_min, *own.edges, math.inf]
        names = [f"{low:.4g} < a ≤ {high:.4g}" for low, high in zip(ends[:-1], ends[1:])] + [f"a ≤ {edge:.4g}" for edge in own.edges]
        classes(says, invariant, names, np.concatenate([cells, at_the_least.sum() + np.cumsum(cells)[:-1]]), len(w), *own.classes)
    else:
        missing(says, invariant, f"the run stores no {LEFT}" if LEFT not in of else unequal if not sample.equal else unknown)
    return out, means


def gathered(values: np.ndarray, likely: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The values with each once, and its probability."""
    each, place = np.unique(values, return_inverse=True)
    return each, np.bincount(place, likely)


class Computed(NamedTuple):
    """A stationary distribution, and how well each of its numbers is known: its means, the share left with the least assets,
    and the shares in the `classes` of the agents' assets a. These are the cells between two of the edges, and then all that
    is up to an edge."""
    settled: Settled
    known_to: dict[str, float]
    edges: np.ndarray
    classes: tuple[np.ndarray, np.ndarray]


def computed(p: Problem, rule, corner: float, neutral: bool) -> Computed | None:
    """The stationary distribution of a rule, computed twice: how well a number is known is what it moves by where there are
    half as many points, and half as many nodes. For a share it is also the share of agents near its edges. On the run's own there are
    20,000 points, or as many as can be held at once with so many pairs of shocks."""
    many = 20000 if p.pairs is None else min(20000, AT_ONCE // len(p.pairs[0]))
    fine = ({"points": many}, {"points": many // 2}) if p.pairs is not None else ({"points": 2000, "finer": 2}, {"points": 1000, "finer": 1})
    best, other = (stationary(p, rule, corner, neutral, **how) for how in fine)
    if best is None or other is None:
        return None
    edges, near = best.edges(CELLS)

    def in_classes(one):
        up_to = one.reached(edges)
        return np.concatenate([np.diff(np.concatenate([[one.least], up_to, [1.0]])), up_to])
    shares, beside = in_classes(best), np.concatenate([[0.0], near, [0.0]])
    moved = {**{name: abs(value - other.means[name]) for name, value in best.means.items()}, LEAST: abs(best.least - other.least)}
    return Computed(best, moved, edges, (shares, np.abs(shares - in_classes(other)) + np.concatenate([beside[:-1] + beside[1:], near])))


class Means(NamedTuple):
    """What the households of a stationary distribution have on average, and the share of them left with the least assets; and within
    what each number is known."""
    of: dict[str, float]
    known_to: dict[str, float]


KEPT: dict[tuple[str, str], Means | None] = {}


def kept(find: Callable[..., Means | None], *of) -> Means | None:
    """What `find` gives for these, found once: many runs follow one rule, and more are of one household."""
    key = find.__name__, hashlib.sha256(pickle.dumps(of)).hexdigest()
    if key not in KEPT:
        KEPT[key] = find(*of)
    return KEPT[key]


def means_of(p: Problem, rule, corner: float, neutral: bool) -> Means | None:
    """Those of the households that follow a rule, found twice as in `computed`. The two shocks are independent. So a period can be two steps,
    in which what a household kept grows by R/(𝒢ψ), and then its income comes; and it stands on points after each. That is as many moves as
    there are points times the values of one shock, and not times all pairs, so that points can be close together. Where the pairs that the
    households face are not those of two independent shocks, `computed` finds them."""
    if each_by_itself(p) is None:
        whole = computed(p, rule, corner, neutral)
        return whole and Means({**whole.settled.means, LEAST: whole.settled.least}, whole.known_to)
    first = stationary(p, rule, corner, neutral, points=400)
    if first is None:
        return None
    top = 1.1 * max(1e-8, float(first.of[LEFT][first.share > NOBODY / 100].max()) - p.a_min)
    reach = corner + 1e-12 * max(1, abs(corner)) if corner > -math.inf else corner

    def found(many, finer):
        psi, xi = each_by_itself(p, finer)
        grows, likely = p.R / p.G / psi[0], psi[1] * psi[0] if neutral else psi[1]
        likely = likely / likely.sum()
        up_to = np.concatenate([[0.0], np.cumsum(xi[1])])         # the probability of the lowest values of ξ, by how many there are
        a = p.a_min + np.unique(np.concatenate([[0.0], np.geomspace(1e-8, top, many // 4), np.linspace(0, top, many - many // 4)]))
        grown = a[:, None] * grows
        y = np.unique(grown[:, [grows.argmin(), grows.argmax()]])
        m = y[:, None] + xi[0]
        c = rule(m)
        by_growth, by_income = onto(y, grown, likely), onto(a, np.where(np.isfinite(c), m - c, a[-1]), xi[1])
        if (share := at_rest(by_growth, by_income)) is None:
            return None
        has, keeps = float(by_growth @ share @ y + xi[0] @ xi[1]), float(share @ a)
        least = p.xi.below(corner - grown) if p.pairs is None else up_to[np.searchsorted(xi[0], reach - grown, side="right")]
        return {RESOURCES: has, SPENT: has - keeps, LEFT: keeps, ENTERING: keeps, LEAST: float(share @ (least @ likely))}
    once, again = found(5000, 1), found(10000, 2)
    return again and once and Means(again, {name: abs(value - once[name]) for name, value in again.items()})


def each_by_itself(p: Problem, finer: int = 1) -> tuple[tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]] | None:
    """The values of ψ and those of ξ, each with their probabilities: of the problem's pairs, or nodes of the distributions if it has none,
    and `finer` times as many of them. None where the pairs are not those that two independent shocks draw."""
    if p.pairs is None:
        return p.psi.smooth(finer), p.xi.nodes(4, 24 * finer)
    (psi, i), (xi, j) = (np.unique(shock, return_inverse=True) for shock in p.pairs[:2])
    both = np.zeros((len(psi), len(xi)))
    np.add.at(both, (i, j), p.pairs[2] / p.pairs[2].sum())
    likely = both.sum(axis=1), both.sum(axis=0)
    return ((psi, likely[0]), (xi, likely[1])) if np.abs(both - np.outer(*likely)).max() < 1e-12 else None


def of_the_core_s_own(p: Problem, neutral: bool, facing: Problem | None = None) -> Means | None:
    """Those of the households that follow the core's own solution, where they face the problem's pairs of shocks, or the shocks' own
    distributions if it has none; or the pairs of another problem, `facing`. What a mean moves by between the two solutions counts as
    unknown. None where these are not known to be near the true one."""
    if p.thorn_R >= 1:                                            # the bound on its solution rests on the RIC
        return None
    found = [solve(p, goal) for goal in GOALS]
    if max(within for _, within in found) > GOALS[0]:
        return None
    once, again = (means_of(facing or p, rule, rule.corner, neutral) for rule, _ in found)
    return again and once and again._replace(known_to={name: error + abs(again.of[name] - once.of[name]) for name, error in again.known_to.items()})


def on_the_solution_s(p: Problem, facing: Problem, nodes: dict, neutral: bool) -> Means | None:
    """Those of the same households under the core's own solution of their problem on the nodes that the stored one was found with. So they
    differ from those under the stored rule by what its grid costs, and by any mistake in it. None where those nodes are not known."""
    on = nodes.get(SOLVED_ON, nodes)
    return on and kept(of_the_core_s_own, p.on(on["psi"], on["xi"], on["weights"]), neutral, facing)


# The answer --------------------------------------------------------------------------------------------------------------

def passes(answer: dict) -> bool:
    return answer["verdict"] == HOLDS


def hold(run: Path, most: float | None = None, folder: Path | None = None) -> dict:
    """A stored cross-section held to the theory: what theory.yml says of it. `folder` is the trellis folder, where the run is
    not among its stored ones."""
    p, rule, nodes, amiss, sample, what = read(run, folder or run.parents[1])
    all_consume(sample.of, sample.weights)
    most = WITHIN if most is None else most
    asked, drew = equations(p, rule, nodes, sample, most, amiss)
    statements, means = chances(p, rule, nodes, sample, drew, amiss)
    found = verdict([*asked, *statements])
    return {"form": FORM, "core_version": VERSION, "simulation": run.name, **what, "verdict": found,
            "sample": {"agents": len(sample.weights), "period": sample.time, "measure": sample.measure,
                       **({"weights": "equal"} if sample.equal else
                          {"weights": "each agent's own", "worth_agents_of_equal_weight": float(1 / (sample.weights @ sample.weights))})},
            "nodes": said_of(p, nodes), "equations_asked_within": most, "equations": asked,
            "fails_below_the_chance": CHANCE, "statements": statements, "means": means, "says": SAYS[found]}


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    judged, sample = {True: "holds", False: "FAILS", None: "  ?  "}, answer["sample"]
    name, entry, _ = MEASURES[sample["measure"]]
    worth = f", worth {sample['worth_agents_of_equal_weight']:.0f} of equal weight" if "worth_agents_of_equal_weight" in sample else ""
    out = [f"  The sample {answer['verdict'].upper() if answer['verdict'] == FAILS else answer['verdict']}: {sample['agents']} agents in period "
           f"{sample['period']}, weights {sample['weights']}{worth}, under {name}  [{entry}]; they follow the stored solution {answer['solution']}",
           "  The stage's equations and its constraint for each agent: the most one is missed by, as a share of its consumption",
           *trellis_theory.equation_lines(answer), *node_lines(answer["nodes"]),
           f"  What chance allows, with how often at most a right sample is as far off: below {answer['fails_below_the_chance']:g} it fails"]
    for s in answer["statements"]:
        if "not_asked" in s:
            out.append(f"    {judged[None]}  not asked  {s['statement']}: {s['not_asked']}  [{s['entry']}]")
            continue
        away = f", {s['standard_errors']:+.2f} standard errors" if s.get("standard_errors") is not None else ""
        which = f"farthest off {s['farthest']}, " if "farthest" in s else ""
        found = which + (f"{s['found']} of {s['agents']} agents, where {s['due']:.1f} are due" if "agents" in s else
                         f"with a correlation of {s['correlation']:+.4f}{away}" if "correlation" in s else
                         f"{s['found']:.6g}, where {s['due']:.6g} is due{away}")
        unjudged = f"; not judged, since {s['not_judged']}" if "not_judged" in s else ""
        chance = f"{s['chance_at_most']:.2g}" if "chance_at_most" in s else "-"
        out.append(f"    {judged[s['holds']]}  {chance}  {s['statement']}: {found}{unjudged}  [{s['entry']}]")
    if answer["means"]:
        on_the_nodes, true = (any(f"{of}_rule" in held for held in answer["means"].values()) for of in ("core_s_own", "true"))
        out.append("  The means: in the sample; in the stationary distribution of the stored rule, on the run's nodes where they are known"
                   + "; in that of the core's own solution on the solution's nodes" * on_the_nodes
                   + "; and in that of the true rule, under the shocks' own distributions" * true)
        for quantity, held in answer["means"].items():
            out.append(f"    {quantity}: {held['sample']:.5g}" + "".join(
                f"; {held[value]:.5g} ± {held[known_to]:.0e}" for value, known_to in (
                    ("stored_rule", "known_to"), ("core_s_own_rule", "core_s_own_known_to"), ("true_rule", "true_known_to")) if value in held))
    return out
