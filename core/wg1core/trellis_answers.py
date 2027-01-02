"""Whether two toolkits' stored solutions of one model are the same answer. A TRIAL, by which `wg1core trellis-experiment` judges.

**One number of each solution judges, and never the largest difference between two rules,** which depends on where their points are:
- for a model with a target, k̄: the assets that a household which begins a period with them expects to end it with, under the shocks'
  own distributions. This module finds it for a buffer-stock household. The expectation is taken in pieces that meet at the rule's points,
  where its slope can jump;
- for a model without one, what its population holds on average at the given prices, once it no longer changes (population.py). This
  module finds it for a household whose state moves along a finite chain: that of Aiyagari (1994), with the chain that the run put in
  the place of the AR(1), and any other whose stage's lines stage_lines.py reads.

**Where the true solution is known exactly none of this is needed,** as with perfect foresight, which has a closed form
(trellis_perfect_foresight.py). Then each run is set beside the true solution itself: by what a household without assets consumes, and by
the largest difference in consumption. That is an absolute one, since consumption goes to zero with what can still be borrowed. It says
how wrong a run is, so no verdict on two answers is asked, and none on the distance, for which the theory sets no tolerance.

Every run's number is found by one program, on the same points or nodes for all, and once more on half as many, which says what these
cost. They cost every run nearly the same, and leave the difference of two. From the mean of a population that cost is taken off, and the
mean is taken to be known within as much (population.py).

**A toolkit's answer is the limit to which its runs go as points are added.** They must go there steadily: each step has the direction
of the one before it, and is shorter. With each a share q of the one before, what is still to come is q/(1 - q) times the last step.
That much is added to the last run's number, and the limit is taken to be known within the last step, or within what was added where
that is more. Runs that no step moves by more than the points cost, or than rounding, are there already, and their limit is known
within that. Fewer than three can't show how they go, and give no verdict.

**Two toolkits give the same answer** when their limits differ by no more than the two are known within. That is the owner's rule of 20
December 2026, and that the population's mean judges a model without a target is the owner's decision of the 29th. How far a limit is
trusted, that it takes three runs, and what follows here are the author's proposals, an AI agent's.

**A solution that no toolkit made** stands beside them where the core can find one: of the same household with the runs' own nodes or
chain (buffer_stock.py, persistent_income.py), or from the lines of the stage itself (stage_lines.py). It is found twice, the second
time more exactly, and is taken to be known within what that moves its number by. The first two need all runs to have the same nodes or
the same chain, since otherwise they go to no one household's solution.

**For diagnosis, and judged by nothing:** by how much two rules differ at most, as a share of the larger, where the households are.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Hashable
from pathlib import Path
from typing import NamedTuple

import numpy as np

from . import buffer_stock, persistent_income, population, stage_lines, trellis_perfect_foresight, trellis_persistent, trellis_theory
from .trellis_theory import CONSUMPTION, Stored, Unread

OWN = "the core's own solution"                                   # as it is named among the toolkits
TWICE = ((OWN, "once"), (OWN, "more exactly"))                    # and among the runs
GOALS = (1e-5, 1e-6)                                              # within what, as a share of consumption, where it has a bound
NODES = (32, 64)                                                  # of an expectation under a shock's own distribution: half of them, and all
FAR = 10                                                          # how far households are followed: this many times the runs' last points
RARE = 1e-6                                                       # a share of the households that can be left out
NEAR = 1e-12                                                      # numbers that differ by rounding alone
NO_END = "its households save without end"


class Choice(NamedTuple):
    """What a solution says is chosen: by state, its points and its value at any resources."""
    states: np.ndarray                                            # none is a number where the choice has no second argument
    points: list[np.ndarray]
    of: Callable[[int, np.ndarray], np.ndarray]


class Answers(NamedTuple):
    """What judges the runs of a model under one parameterization: the number `by` which it does, of each run and of the core's own
    solution where there is one, found twice, the second time more exactly. It is infinite where households save without end, and no
    number where a run's rule does not give one, and `why` says so of either."""
    by: str
    choice: str
    found: dict[Hashable, tuple[float, float]]
    why: dict[Hashable, str]
    chosen: dict[Hashable, Choice]
    up_to: np.ndarray | None                                      # by state, the most resources that count when two rules are set side by side
    own: str                                                      # what the core's own solution is of, or why there is none
    kept: str | None = None                                       # the assets whose mean in the population judges, where that does
    exact: bool = False                                           # whether the core's own is the true solution, and each run is set beside that alone


# What a run chooses ------------------------------------------------------------------------------------------------------

def read(parts: list[Stored]):
    """Stored parts as one rule. The least resources that a household can have may be a part's first point to rounding alone."""
    def rule(state, m):
        first = parts[state].x[0]
        return parts[state](np.where(np.abs(m - first) <= NEAR * max(1.0, abs(first)), first, m))
    return rule


def choice_of(parts: list[Stored], states=(math.nan,)) -> Choice:
    return Choice(np.array(states, dtype=float), [f.x for f in parts], read(parts))


def functions_of(run: Path) -> dict[str, Choice]:
    """The functions that a run stores in one place of the trellis alone, by their names. `Unread` where its files are in a form that is
    not read here, since the points of a function may then stand for something else than its values. Any but consumption may be a curve."""
    places: dict[str, list] = {}
    for period in trellis_theory.documents(run)[1]["periods"]:
        for name, held in ((name, held) for stage in period["stages"].values() for name, held in stage["functions"].items()):
            places.setdefault(name, []).append((held.get("given"), held["each"] if "given" in held else [held]))
    return {name: choice_of([Stored(name, part, curved=name != CONSUMPTION) for part in parts], [part[given] if given else math.nan for part in parts])
            for name, [(given, parts), *others] in places.items() if not others}


def alike(one, other) -> bool:
    return np.shape(one) == np.shape(other) and np.allclose(one, other, rtol=NEAR, atol=NEAR, equal_nan=True)


# What judges -------------------------------------------------------------------------------------------------------------

def of_populations(kept: str, choice: str, ways: dict[Hashable, population.Way], chosen: dict[Hashable, Choice], solved) -> Answers:
    """The mean assets of the population of each run, and of the core's own solution: `solved`, given the most resources that anybody comes
    to under the runs, says what that is of, and gives its two rules, or none."""
    far = max(ways[name].least + FAR * (max(float(x[-1]) for x in one.points) - ways[name].least) for name, one in chosen.items())
    tops = {name: population.reach(ways[name], one.of, far) for name, one in chosen.items()}
    way = next(iter(ways.values()))
    own, rules = solved(float(np.max(way.resources(np.array([max((top for top in tops.values() if top is not None), default=far)])))))
    for name, one in zip(TWICE, rules):
        ways[name], chosen[name], tops[name] = way, one, population.reach(way, one.of, far)
    settled = dict(zip(chosen, population.side_by_side([(ways[name], one.of) for name, one in chosen.items()], list(tops.values()))))
    found, why, ends = {}, {}, []
    for name, both in settled.items():
        found[name] = (math.inf, math.inf) if both is None else population.mean_twice(*both)
        if both is None:
            why[name] = NO_END
            continue
        ends.append(both[1])
        if both[1].untold > RARE:
            found[name] = (math.nan, math.nan)
            why[name] = f"it stores nothing for the resources that {both[1].untold:.2g} of its households have"
    up_to = None
    if ends:                                                       # where the households are, by the core's own solution if there is one
        top = max(float(s.assets[np.argmax(np.cumsum(s.share.sum(0)) > 1 - RARE)]) for s in (ends[-1:] if rules else ends))
        up_to = np.max(way.resources(np.array([top])), axis=(0, 2))
    return Answers(f"the mean of {kept} in the population", choice, found, why, chosen, up_to, own, kept)


def of_persistent_income(runs: dict[str, Path]) -> Answers:
    """Of Aiyagari's household, whose log labor endowment is an AR(1) in the stage and a chain in each run."""
    held = {name: trellis_persistent.Run(run, run.parents[1]) for name, run in runs.items()}
    ways, first = {name: run.way() for name, run in held.items()}, next(iter(held.values()))

    def solved(_):
        h = first.chain["household"]
        if not all(alike(run.chain["household"].income, h.income) and alike(run.chain["household"].moves, h.moves) for run in held.values()):
            return "none, since the runs have different chains", []
        rules = [persistent_income.solved(h, goal)[1] for goal in GOALS] if h.thorn_R < 1 else [None]
        if None in rules:
            return "none, since its method does not settle for these parameters", []
        return "of the same household with the runs' own chain", [Choice(first.z, list(own.x), own.of) for own in rules]
    return of_populations("a", CONSUMPTION, ways, {name: choice_of(run.functions[CONSUMPTION], run.z) for name, run in held.items()}, solved)


def of_the_stage(runs: dict[str, Path], lines: dict) -> Answers:
    """Of a household that the lines of its stage describe, as Bellman's package reads them."""
    stage = stage_lines.stage_of(lines)
    name, chosen = f"{stage.choice}[~]", {}
    for run, path in runs.items():
        held = functions_of(path)
        if name not in held:
            raise Unread(f"{run} stores {name} in no one place")
        if not alike(held[name].states, stage.states if stage.state else [math.nan]):
            raise Unread(f"{run} stores {name} at other values of its second argument than the stage's chain has")
        chosen[run] = held[name]

    def solved(reach):
        try:
            rules = stage_lines.solutions(stage, reach)
        except Unread as e:
            return f"none, since the stage's own lines are not solved here: {e}", []
        return "of the lines of the stage itself", [
            Choice(chosen[run].states, [x for x, _ in own], lambda j, m, own=own: stage_lines.read(*own[j], m)) for own in rules]
    return of_populations(stage.end, name, {run: stage.way() for run in runs}, chosen, solved)


def of_a_buffer_stock(runs: dict[str, Path]) -> Answers:
    """Of a buffer-stock household, which has a target."""
    held = {name: trellis_theory.read(run, run.parents[1]) for name, run in runs.items()}
    chosen = {name: choice_of([functions[CONSUMPTION]]) for name, (_, functions, *_) in held.items()}
    found, why, most = {}, {}, []

    def at_the_target(name, p, rule, corner, points):
        found[name] = tuple(buffer_stock.target_assets(p, rule, corner, points, n) for n in NODES)
        if None in found[name]:
            found[name], why[name] = (math.nan, math.nan), "there are no assets that its household expects to keep, or more than one are such"
        else:
            most.extend(float(np.max(m)) for m, *_ in buffer_stock.outcomes(p, np.array(found[name][1:]), corner, NODES[1]))

    for name, (p, functions, *_) in held.items():
        c = functions[CONSUMPTION]

        def rule(m, c=c):                                          # past the last point of one that says nothing there, as it keeps at it
            return np.where((m > c.x[-1]) & np.isnan(c(m)), m - (c.x[-1] - c.y[-1]), c(m))
        at_the_target(name, p, rule, trellis_theory.spends_all_up_to(p, c) if p.binds else -math.inf, c.x)
    p, _, nodes, *_ = next(iter(held.values()))
    own = "none, since the runs' settings hold no nodes that are recognized, or not the same ones"
    if all(n and nodes and all(alike(n[k], nodes[k]) for k in ("psi", "xi", "weights")) for _, _, n, *_ in held.values()):
        own = "none, since return impatience fails, on which its bound rests"
        if p.thorn_R < 1:
            solved = [buffer_stock.solve(p.on(nodes["psi"], nodes["xi"], nodes["weights"]), goal) for goal in GOALS]
            own = "none, since none was found that is known to be near the true one"
            if max(within for _, within in solved) <= GOALS[0]:
                own = "of the same household with the runs' own nodes"
                for name, (rule, _) in zip(TWICE, solved):
                    chosen[name] = Choice(np.array([math.nan]), [rule.x], lambda _, m, rule=rule: rule(m))
                    at_the_target(name, p, rule, rule.corner, rule.x)
    return Answers("k̄, the assets that a household expects to end a period with when it begins it with them", CONSUMPTION, found, why, chosen,
                   np.array([max(most)]) if most else None, own)


def of_perfect_foresight(runs: dict[str, Path]) -> Answers:
    """Of a household with perfect foresight, whose true solution is known exactly. It has no target, and no population of such households
    keeps its shape. So each run is set beside the closed form, up to the resources of a household that owns as much as it could owe."""
    held = {name: trellis_perfect_foresight.read(run, run.parents[1]) for name, run in runs.items()}
    chosen, p = {name: choice_of([functions[CONSUMPTION]]) for name, (_, functions, _) in held.items()}, next(iter(held.values()))[0]
    chosen |= dict.fromkeys(TWICE, Choice(np.array([math.nan]), [np.array([1 - p.h, p.top])], lambda _, m: p.consumes(m)))
    found = {name: (float(one.of(0, np.array(1.0))),) * 2 for name, one in chosen.items()}
    return Answers("what a household without assets consumes", CONSUMPTION, found,
                   {name: "it stores nothing for a household without assets" for name, (n, _) in found.items() if math.isnan(n)}, chosen,
                   np.array([p.top]), "the model's closed form", exact=True)


def answers(runs: dict[str, Path], lines: Callable[[], dict]) -> Answers:
    """What judges some stored solutions of one model, each read in the trellis folder that it is stored in. `lines` gives those of the stage,
    and is asked where the core knows no more of the model than these say. `Unread` where nothing says how its households move."""
    known_as = ((trellis_persistent.has_persistent_income, of_persistent_income), (trellis_perfect_foresight.has_perfect_foresight, of_perfect_foresight))
    try:
        return next((of for is_one, of in known_as if all(map(is_one, runs.values()))), of_a_buffer_stock)(runs)
    except Unread as e:
        why = str(e)
    try:
        return of_the_stage(runs, lines())
    except Unread as e:
        raise Unread(f"{why}; and by the stage's lines, {e}") from None


# Side by side ------------------------------------------------------------------------------------------------------------

def limit(found: list[tuple[float, float]]) -> tuple[float, float | None, bool | None]:
    """The number to which a toolkit's runs go, within what it is known, and whether they go there steadily. That is None where too few
    could show it, or where one gives no number. Where they don't, the number is the last run's, and nothing says within what."""
    numbers = np.array([again for _, again in found])
    last = float(numbers[-1])
    if len(numbers) < 3 or np.any(np.isnan(numbers)) or np.all(np.isinf(numbers)):
        return last, None, None
    with np.errstate(divide="ignore", invalid="ignore"):
        steps, cost = np.diff(numbers), max(NEAR, *(abs(again - once) for once, again in found))
        shares = steps[1:] / steps[:-1]
    if np.all(np.abs(steps) <= cost):
        return last, float(cost), True
    if not np.all((shares > 0) & (shares < 1)):
        return last, None, False
    left = float(steps[-1] * shares[-1] / (1 - shares[-1]))
    return last + left, max(abs(left), abs(float(steps[-1]))), True


def known(found: list[tuple[float, float]]) -> tuple[float, float, bool]:
    """The same of the core's own solution, which is found twice."""
    (_, once), (_, again) = found
    return again, abs(again - once), True


def same(one: tuple, other: tuple) -> dict:
    """Whether two answers are the same, each as `limit` gives it. Where the households of only one have an end, they are not."""
    apart, within = abs(one[0] - other[0]), [one[1], other[1]]
    allowed = None if None in within else sum(within)
    if math.isnan(apart) or allowed is None and math.isfinite(apart):
        return {"apart": apart, "allowed": allowed, "holds": None}
    return {"apart": apart, "allowed": allowed, "holds": math.isfinite(apart) and apart <= allowed}


def furthest(one: Choice, other: Choice, up_to: np.ndarray | None = None, absolute: bool = False) -> dict | None:
    """By how much two choices differ at most, as a share of the larger or as an `absolute` difference, and where: at the points of both
    and between them, as far as both say something and, where `up_to` is given, no further than that in each state. None where they
    are never both asked."""
    of = "difference" if absolute else "share"
    if not alike(one.states, other.states):
        return None
    largest = None
    for j, state in enumerate(one.states):
        m = np.unique(np.concatenate([one.points[j], other.points[j]]))
        m = m[(m >= max(one.points[j][0], other.points[j][0])) & (m <= (np.inf if up_to is None else up_to[j]))]
        m = np.concatenate([m, (m[1:] + m[:-1]) / 2])
        x, y = one.of(j, m), other.of(j, m)
        with np.errstate(divide="ignore", invalid="ignore"):
            off = np.where(x == y, 0.0, np.abs(x - y) / (1.0 if absolute else np.maximum(np.abs(x), np.abs(y))))
        if np.any(np.isfinite(off)) and (largest is None or np.nanmax(off) > largest[of]):
            i = int(np.nanargmax(off))
            largest = {of: float(off[i]), "at": float(m[i]), **({} if math.isnan(state) else {"given": float(state)})}
    return largest
