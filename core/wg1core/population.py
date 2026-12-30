"""The population of households that all follow one rule, once it no longer changes, and what they hold on average. A TRIAL:
`wg1core trellis-experiment` judges two toolkits by it where the model has no target.

**One program for every toolkit's rule.** Each toolkit's own program for a population has errors of its own, and two of them can lie
further apart than two solutions do. Here only the rules differ. The households move as the model says, their state along one finite
chain, and their assets stand on the same points for every rule. What a household keeps between two points goes to both, in the shares
that keep the mean. So what the points cost is nearly the same for all, and leaves the difference of two.

**What the points cost is taken off the mean.** Households that are put on two points, and not between them, are spread a little. They keep
more of each further unit of resources, so on average they then keep a little too much. That falls with the square of the points' distance.
So everything is found on half of the points too, which changes the mean by three times what it is off (`mean_twice`).

**The points are where the households are.** A first pass, on few points that reach far, says how far up anybody comes under any of the
rules, and the points end there. They are closer together toward the least assets, where a rule changes most.

**Two things are said and never hidden.** Where the households save without end, no population stays as it is, and there is none here.
And where a household has more than the last point of a rule that says nothing of such resources, it keeps what the rule keeps at the
highest that it speaks of. That is no answer of the rule, so the share of such households is given, and the asker can refuse the mean.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import NamedTuple

import numpy as np

from .persistent_income import stationary

POINTS = 2001                  # on which assets stand, and every other one of them for the measure of what they cost
FEW = 500                      # and those of the first pass
NOBODY = 1e-12                 # a share of the households that counts as none; the points go on until there is a hundredth of that
PERIODS = 200_000
STILL = 1e-13                  # what all later periods would still move, as a share of the households

Rule = Callable[[int, np.ndarray], np.ndarray]                    # a state, and resources there: what is chosen


class Way(NamedTuple):
    """How a household of a model moves in a period: it brings assets and a state, which the chain moves, has resources, chooses, and
    keeps the rest. Arrays go by the state before, the state now and the assets; where the state before changes nothing of a
    household's resources, one row stands for all."""
    least: float                                                  # that may be brought, and kept
    chain: np.ndarray                                             # in each row, the probabilities of the states that can follow
    resources: Callable[[np.ndarray], np.ndarray]                 # of the assets brought
    kept: Callable[[np.ndarray, np.ndarray], np.ndarray]          # of the resources and the choice


class Settled(NamedTuple):
    """A population that no longer changes, and what its households do."""
    assets: np.ndarray                                            # the points
    share: np.ndarray                                             # of the households that bring them, by the state they bring
    comes: np.ndarray                                             # and of those that have each of the `resources`
    resources: np.ndarray
    choice: np.ndarray                                            # which is no number where the rule says nothing

    @property
    def mean(self) -> float:
        """Of the assets, which every period hands on as it found them."""
        return float(self.share.sum(0) @ self.assets)

    @property
    def untold(self) -> float:
        """The share of the households of whose resources the rule says nothing."""
        return float(self.comes[~np.isfinite(self.choice)].sum())


def settled(way: Way, rule: Rule, assets: np.ndarray, nobody: float = NOBODY) -> Settled | None:
    """The population that a rule leaves as it is, on these points; none where more than `nobody` of the households come to the last of
    them, where they would keep more and can't. All begin with the least assets, so that they rise toward it."""
    states, n = len(way.chain), len(assets)
    m = way.resources(assets)
    choice = np.stack([rule(j, m[:, j]) for j in range(states)], axis=1)
    keeps = way.kept(m, choice)
    keeps = np.where(np.isfinite(choice), keeps, np.fmax.accumulate(np.where(np.isfinite(choice), keeps, -np.inf), axis=-1))
    keeps = np.clip(keeps, assets[0], assets[-1])
    low = np.clip(np.searchsorted(assets, keeps, side="right") - 1, 0, n - 2)
    up = (keeps - assets[low]) / (assets[low + 1] - assets[low])
    to, down = (np.arange(states)[:, None] * n + low).ravel(), 1 - up
    share, change = np.zeros((states, n)), np.inf
    share[:, 0] = stationary(way.chain)
    for _ in range(PERIODS):
        comes = (way.chain.T @ share)[None] if len(m) == 1 else way.chain[:, :, None] * share[:, None]
        then = (np.bincount(to, (comes * down).ravel(), states * n) + np.bincount(to + 1, (comes * up).ravel(), states * n)).reshape(states, n)
        if then[:, -1].sum() > nobody:
            return None
        before, change = change, float(np.abs(then - share).sum())
        share = then
        if change < STILL / 100 or change < before < np.inf and change * change / (before - change) < STILL:
            return Settled(assets, share, comes, m, choice)        # what is still to come, if every later change falls as this one did
    return None


def reach(way: Way, rule: Rule, far: float) -> float | None:
    """The highest assets that anybody comes to who follows a rule; none where households come as far as `far`."""
    top = far
    for spread in (np.append(0.0, np.geomspace(1e-9, 1, FEW - 1)), np.linspace(0, 1, FEW) ** 2):
        found = settled(way, rule, way.least + (top - way.least) * spread)
        if found is None:
            return top if top < far else None
        there = np.flatnonzero(found.share.sum(0) > NOBODY / 100)[-1]
        top = float(found.assets[min(there + 2, FEW - 1)])
    return top


def mean_twice(half: Settled, whole: Settled) -> tuple[float, float]:
    """The mean assets on all of the points, and that less what they cost, by what halving them changes. The second is taken to be known
    within what was taken off. That is an estimate and no bound: in 52 populations it was off by at most 0.4 of that."""
    return whole.mean, whole.mean - (half.mean - whole.mean) / 3


def side_by_side(ways: list[tuple[Way, Rule]], tops: list[float | None]) -> list[tuple[Settled, Settled] | None]:
    """The populations of several rules, all on the same points, up to the highest of `tops`, which says of each how far its households
    come: each on half of the points and on all, or none where they have no end."""
    known = [top for top in tops if top is not None]
    if not known:
        return [None] * len(ways)
    least = min(way.least for way, _ in ways)
    assets = least + (max(known) - least) * np.linspace(0, 1, POINTS) ** 2
    out = []
    for (way, rule), top in zip(ways, tops):
        found = () if top is None else tuple(settled(way, rule, points) for points in (assets[::2], assets))
        out.append(found if found and None not in found else None)
    return out
