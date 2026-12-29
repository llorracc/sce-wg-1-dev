"""A stored cross-section held to the theory: `wg1core trellis-theory` on a run of `trellis-simulate`.

    wg1core trellis-theory <trellis folder>/simulations/<simulation> ... [--equations-within 1e-6]

A simulation stores what each of its agents had in one period: the assets k it entered with, its resources m, its
consumption c, and the assets a it was left with. Everyone follows the rule of a stored solution. The check asks four
things of these numbers, with nothing of the toolkit's beside them.

**Do the stage's equations hold for each agent, and its constraint?** c is the stored rule at m, a is m − c, nobody spends more
than m − a_min, and m is R k/(𝒢ψ) + ξ at one of the pairs of nodes that the solution's run gave the shocks. A right simulation
misses each by rounding, so each is judged, within `WITHIN` where the asker names no other share.

**Were the shocks drawn as the measure says?** On those nodes an agent's k and m tell its pair of shocks. How often each
pair was drawn is held to its probability: its own under the ordinary measure, and that times ψ under the
permanent-income-neutral one. The mean of the ψ drawn tells the two apart. And the shocks have nothing to do with k, nor
with each other.

**Does the cross-section stand still?** In a stationary population assets do not change on average over a period.

**Does it stand where it should?** The module computes the stationary distribution of the stored rule (buffer_stock.py),
and holds the sample's means to it, and how its assets are spread. The means of the true rule under the shocks' own
distributions stand beside both.

The last three are asked of a random sample. So each comes with a bound on chance: a right sample is as far off at most that
often, whatever the number of its agents. A line whose bound is below `CHANCE` fails. The sample holds where every line that
applies was judged and holds, and only then does the command exit with zero. The arguments are in schemas/theory-check.md.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.special import bdtr, bdtrc

from . import VERSION, trellis, trellis_theory
from .buffer_stock import Problem, Settled, Unread, solve, stationary
from .trellis_theory import FAILS, HOLDS, OPEN, verdict

FORM = "stored simulation held to the theory, third provisional form of 23 December 2026"
SAMPLED, SAMPLE_FORM = "simulation.json", "stored simulation, provisional form of 19 December 2026"
MEASURES = {"probability": ("the ordinary measure", "BSM_0000060", "BSM_0000100"),        # its entry, and the invariant
            "permanent-income-neutral": ("the permanent-income-neutral measure", "BSM_0000061", "BSM_0000101")}   # distribution's
ENTERING, RESOURCES, SPENT, LEFT = "k", "m", trellis_theory.CONSUMPTION, "a"
LEAST = "share left with the least assets"
CHANCE = 1e-6           # a line fails where a right sample is as far off less often than this
WITHIN = 1e-6           # the most an agent's numbers may miss an equation by, as a share of its consumption
CELLS = 10              # of about equal shares, for the agents left with more than the least assets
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
    """What the simulation stored of its agents under these names, their weights, and the first of the samples as the file has it. The
    solution has to be the one that the simulation started from, and the samples to be of the same agents."""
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
    if np.any(weights < 0) or not weights.sum() > 0:
        raise Unread("the agents' weights are not those of a sample: one is below zero, or all are zero")
    if np.any(of[SPENT] <= 0):
        raise Unread(f"the agent {int(of[SPENT].argmin())} consumes {of[SPENT].min():g}, and every household of this model consumes something")
    return of, weights / weights.sum(), first


def what_was_read(run: Path, solution: Path, digests: dict) -> dict:
    return {"solution": solution.name, "digests": {**{name: trellis.sha256_file(run / name) for name in (trellis.PROBLEM, SAMPLED)},
                                                   "the solution's": digests}}


def read(run: Path, folder: Path) -> tuple[Problem, trellis_theory.Stored, dict | None, Sample, dict]:
    """The household, the stored rule its agents follow, which is a solution's of the trellis folder, the nodes of that
    solution's run, the sample, and what was read."""
    problem, held, solution = documents(run, folder)
    p, functions, nodes, what = trellis_theory.read(solution, folder)
    of, weights, first = agents(problem, held, solution, (ENTERING, RESOURCES, SPENT, LEFT), (RESOURCES, SPENT))
    if first["measure"] not in MEASURES:
        raise Unread(f"a sample under the measure {first['measure']!r}: this check knows {' and '.join(MEASURES)}")
    equal = bool(np.all(weights == weights[0]))
    return p, functions[SPENT], nodes and each_once(nodes), Sample(of, weights, equal, first["measure"], first["time"]), \
        what_was_read(run, solution, what["digests"])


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


def missed(equation: str, entry: str | None, off: np.ndarray | None, c: np.ndarray, most: float, why: str) -> dict:
    """By how much the agents' numbers miss an equation at most, as a share of what each consumes, or why it was not asked."""
    said = {"equation": equation, "entry": entry}
    with np.errstate(divide="ignore", invalid="ignore"):
        miss = None if off is None else np.abs(off / c)
    if miss is None or not np.all(np.isfinite(miss)):
        return {**said, "missed_by": None, "not_asked": why, "holds": None}
    return {**said, "missed_by": float(miss.max()), "at": {"the agent": int(miss.argmax())}, "points": len(c), "holds": bool(miss.max() <= most)}


def equations(p: Problem, rule, nodes: dict | None, sample: Sample, most: float) -> tuple[list[dict], Drew | None]:
    """By how much an agent's numbers miss each of the stage's equations and its constraint at most, as a share of its
    consumption; and the pairs of nodes the agents drew, where all are on one."""
    out, of, c, drew = [], sample.of, sample.of[SPENT], None

    def state(equation, entry, off, why):
        out.append(missed(equation, entry, off, c, most, why))

    state("c = the stored rule at m", "BSM_0000052", c - rule(of[RESOURCES]), "an agent's resources are where the rule is not stored")
    state("a = m − c", "BSM_0000059", of[LEFT] - (of[RESOURCES] - c) if LEFT in of else None, f"the run stores no {LEFT}")
    # Asked of m and c, so also where no a is stored. Nothing else shows a rule that spends a little more than there is.
    state("c ≤ m − a_min", "BSM_0000014", np.maximum(c - (of[RESOURCES] - p.a_min), 0), "")
    near = None
    if ENTERING in of and nodes:
        pair, near, pair_told, xi_told = drawn(p, nodes, of[ENTERING], of[RESOURCES], most)
        drew = Drew(pair, pair_told, xi_told) if np.all(near <= most * c) else None
    state("m = R k/(𝒢ψ) + ξ at a pair of the nodes of the solution's run", "BSM_0000059", near,
          "the solution's settings hold no nodes that this check recognizes" if ENTERING in of else f"the run stores no {ENTERING}")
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


def chances(p: Problem, rule, nodes: dict | None, sample: Sample, drew: Drew | None) -> tuple[list[dict], dict | None]:
    """What a right sample shows, each with its bound on chance; and the means set beside each other. Nothing is judged of
    agents with weights of their own, for whom the bounds do not hold. And nothing that rests on the nodes is judged where the
    agents drew from others, or from none that this check knows."""
    of, w, neutral = sample.of, sample.weights, sample.measure != "probability"
    name, entry, invariant = MEASURES[sample.measure]
    out, known, unequal = [], drew is not None, "the agents have weights of their own"
    rounding = 1e-12 * max(1.0, float(np.abs(of[RESOURCES]).max()))
    unknown = ("the nodes the agents drew from are not known" if not nodes else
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
    true = None
    if p.thorn_R < 1:                                             # the module's own solution rests on the RIC
        rule_of_theirs = solve(p, 1e-6)[0]
        true = computed(p, rule_of_theirs, rule_of_theirs.corner, neutral)
    means = {}
    for quantity in (q for q in (RESOURCES, SPENT, LEFT) if q in of):
        mean(f"the mean of {quantity} is the stationary distribution's", invariant, of[quantity], settled.of[quantity], settled.share,
             own.known_to[quantity])
        means[quantity] = {"sample": float(w @ of[quantity]), "stored_rule": settled.means[quantity], "known_to": own.known_to[quantity],
                           **({"true_rule": true.settled.means[quantity], "true_known_to": true.known_to[quantity]} if true else {})}
    at_the_least = of[RESOURCES] <= corner + 1e-12 * max(1, abs(corner)) if p.binds else np.zeros(len(w), dtype=bool)
    if p.binds:
        says = f"the {LEAST} is the stationary distribution's"
        if sample.equal:
            classes(says, invariant, [LEAST], np.array([at_the_least.sum()]), len(w), np.array([settled.least]), own.known_to[LEAST])
        else:
            missing(says, invariant, unequal)
        means[LEAST] = {"sample": float(w @ at_the_least), "stored_rule": settled.least, "known_to": own.known_to[LEAST],
                        **({"true_rule": true.settled.least, "true_known_to": true.known_to[LEAST]} if true else {})}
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
    half as many points, and half as many pieces. For a share it is also the share of agents near its edges."""
    fine = ({"points": 20000}, {"points": 10000}) if p.pairs is not None else ({"points": 2000, "pieces": 12}, {"points": 1000, "pieces": 6})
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


# The answer --------------------------------------------------------------------------------------------------------------

def passes(answer: dict) -> bool:
    return answer["verdict"] == HOLDS


def hold(run: Path, most: float | None = None, folder: Path | None = None) -> dict:
    """A stored cross-section held to the theory: what theory.yml says of it. `folder` is the trellis folder, where the run is
    not among its stored ones."""
    p, rule, nodes, sample, what = read(run, folder or run.parents[1])
    most = WITHIN if most is None else most
    asked, drew = equations(p, rule, nodes, sample, most)
    statements, means = chances(p, rule, nodes, sample, drew)
    found = verdict([*asked, *statements])
    return {"form": FORM, "core_version": VERSION, "simulation": run.name, **what, "verdict": found,
            "sample": {"agents": len(sample.weights), "period": sample.time, "measure": sample.measure,
                       **({"weights": "equal"} if sample.equal else
                          {"weights": "each agent's own", "worth_agents_of_equal_weight": float(1 / (sample.weights @ sample.weights))})},
            "equations_asked_within": most, "equations": asked,
            "fails_below_the_chance": CHANCE, "statements": statements, "means": means, "says": SAYS[found]}


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    judged, sample = {True: "holds", False: "FAILS", None: "  ?  "}, answer["sample"]
    name, entry, _ = MEASURES[sample["measure"]]
    worth = f", worth {sample['worth_agents_of_equal_weight']:.0f} of equal weight" if "worth_agents_of_equal_weight" in sample else ""
    out = [f"  The sample {answer['verdict'].upper() if answer['verdict'] == FAILS else answer['verdict']}: {sample['agents']} agents in period "
           f"{sample['period']}, weights {sample['weights']}{worth}, under {name}  [{entry}]; they follow the stored solution {answer['solution']}",
           "  The stage's equations and its constraint for each agent: the most one is missed by, as a share of its consumption",
           *trellis_theory.equation_lines(answer),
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
        out.append("  The means: in the sample; in the stationary distribution of the stored rule, on its nodes where they are known; "
                   "and in that of the true rule, under the shocks' own distributions")
        for quantity, held in answer["means"].items():
            true = f"; {held['true_rule']:.5g} ± {held['true_known_to']:.0e}" if "true_rule" in held else ""
            out.append(f"    {quantity}: {held['sample']:.5g}; {held['stored_rule']:.5g} ± {held['known_to']:.0e}{true}")
    return out
