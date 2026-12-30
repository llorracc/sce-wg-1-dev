"""A stored population of a buffer-stock household held to the theory: `wg1core trellis-theory` on a run of `trellis-simulate` whose
toolkit computed the population and drew nobody.

    wg1core trellis-theory <trellis folder>/simulations/<simulation> ... [--equations-within 1e-6]

Such a run stores points of resources m, the share of the households that have the resources of each, and what one of them consumes and
keeps. That is the histogram method: what falls between two points goes to both, in the shares that keep its mean. All follow the rule of a
stored solution, which another toolkit can have found. There is no chance in these numbers, so the bounds of trellis_sample.py say nothing of
them, and none is needed: the population that the rule leaves as it is can be found on the same points. The check asks five things, and
nothing of the toolkit's beside the numbers.

**Do the stage's equations hold on each point where there are households, and the constraint?** All but the transition, since a point does not
say what assets its households brought. That one is asked of all of them together, in the third question.

**Are the shocks those that the solution was found with?** Where they have other values the households are others than those whose rule it is.

**Does the population stand still?** Then what they have on average is what the assets they kept bring, and their income.

**Do the points reach as far as the households do?** What one would have past the last point is lost, in this period and in every later one,
and who would have less than the first point is given more. So the points are continued as far as anybody goes who follows the stored rule,
and the line says how far that moves the households. A mean would not do, since the two can cancel in it.

**Is it the population that the rule leaves as it is?** That one is found here, on the run's own points, and the run's is held to it: how its
households are spread, and what they keep on average.

**What the points cost is no mistake, and it is measured.** The mean of what households keep is too high by what the points cost, and a
program that puts households on points twice in a period, once by what they bring and once by what they have, pays twice. So the run's
population may be as far from the one found here as that is from the one on every other of the points, which cost about four times as much.
No verdict rests on what they cost: the mean is printed beside those that one program finds without the run's points, for the stored rule and
for the core's own solution, both with the run's values of the shocks, and for the true solution. The arguments are in
schemas/theory-check.md, under "A population on points of resources".
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import NamedTuple

import numpy as np

from . import VERSION, trellis_population, trellis_sample, trellis_theory
from .buffer_stock import Problem, at_rest, onto
from .population import NOBODY
from .trellis_population import MORE
from .trellis_sample import ENTERING, LEFT, MEASURES, RESOURCES, SAMPLED, SPENT, WITHIN, Means, Sample, kept, passes
from .trellis_theory import FAILS, HOLDS, OPEN, verdict

__all__ = ["hold", "passes", "table"]

FORM = "stored population of a buffer-stock household held to the theory, provisional form of 30 December 2026"
SAME = 1e-9                                                       # within which two numbers that a program was given are one
SAYS = {HOLDS: "Every line that applies was judged and holds: as nearly as the run's points can tell, this is the population that the stored rule "
               "leaves as it is. How near it is to the true one rests on these points, whose cost the means show, and on that solution, which the "
               "check of the solution is for.",
        FAILS: "This is not the population that the stored rule leaves as it is, or its points end where some would have more, or some of its "
               "households do what the stage does not let them.",
        OPEN: "No line fails, and one or more could not be judged. So this neither passes the population nor fails it."}


def is_one(run: Path) -> bool:
    """Whether a simulation stored a population on points of resources: points that rise, and a share of the households for each. Households
    that were drawn come in no such order."""
    try:
        (stage,) = [stage for period in json.loads((run / SAMPLED).read_text(encoding="utf-8"))["periods"] for stage in period["stages"].values()]
        held = stage["samples"][RESOURCES]
        points, share = np.array(held["values"], dtype=float), held["weights"]
        return ENTERING not in stage["samples"] and isinstance(share, list) and len(set(share)) > 1 and bool(np.all(np.diff(points) > 0))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False                                              # trellis_sample.py says what is wrong with it


class Resting(NamedTuple):
    """The population that a rule leaves as it is, on points of resources."""
    points: np.ndarray
    share: np.ndarray                                             # of the households on each
    keeps: np.ndarray                                             # what one of them does
    untold: float                                                 # the share of those on points of which the rule says nothing

    @property
    def kept(self) -> float:
        """The assets kept, on average."""
        return float(self.share @ self.keeps)

    @property
    def has(self) -> float:
        """The resources, on average."""
        return float(self.share @ self.points)

    def on(self, points: np.ndarray) -> np.ndarray:
        """Its shares on more points, its own among them."""
        share = np.zeros(len(points))
        share[np.searchsorted(points, self.points)] = self.share
        return share


def apart(points: np.ndarray, one: np.ndarray, two: np.ndarray) -> float:
    """What the households of one population would have to gain or lose on average for it to be the other, on the same points."""
    return float(np.abs(np.cumsum(one - two))[:-1] @ np.diff(points))


def next_ones(p: Problem, keeps: np.ndarray) -> np.ndarray:
    """The resources that follow what is kept: a row for each, with one for each pair of shocks."""
    psi, xi, _ = p.pairs
    return p.R / p.G * keeps[:, None] / psi + xi


def resting(p: Problem, rule, points: np.ndarray, likely: np.ndarray) -> Resting | None:
    """The population that a rule leaves as it is, on these points. Where the rule says nothing a household keeps what it does at the last
    point where the rule speaks; none where it never comes to rest."""
    left = points - rule(points)
    told = np.isfinite(left)
    keeps = np.maximum(left if told.all() else np.where(told, left, np.fmax.accumulate(np.where(told, left, p.a_min))), p.a_min)
    share = at_rest(onto(points, next_ones(p, keeps), likely))
    return None if share is None else Resting(points, share, keeps, float(share[~told].sum()))


# What is asked -----------------------------------------------------------------------------------------------------------

def equations(p: Problem, rule, held: Sample, most: float) -> list[dict]:
    """By how much the numbers of a point where there are households miss each of the stage's equations and its constraint at most, as a share
    of what a household consumes there."""
    of, there = held.of, held.weights > NOBODY
    m, c = of[RESOURCES], of[SPENT]

    def missed(equation, entry, off, why=""):
        said = trellis_sample.missed(equation, entry, None if off is None else off[there], c[there], most, why)
        return said if "at" not in said else {**said, "at": {RESOURCES: float(m[there][said["at"]["the agent"]])}}
    return [missed("c = the stored rule at m", "BSM_0000052", c - rule(m), "a household's resources are where the rule is not stored"),
            missed("a = m − c", "BSM_0000059", of[LEFT] - (m - c) if LEFT in of else None, f"the run stores no {LEFT}"),
            missed("c ≤ m − a_min", "BSM_0000014", np.maximum(c - (m - p.a_min), 0))]


def line(statement: str, off: float | None, most: float, held_to: str, entry: str | None = None, **more) -> dict:
    """One line about the population, from how far off it is, or `not_asked` and the reason."""
    return {**trellis_population.line(statement, off, most, held_to, **more), "entry": entry, "argument": "A population on points of resources"}


def its_shocks(attached: list, p: Problem, nodes: dict | None) -> dict:
    """Whether the simulation was given the values of the shocks that the solution was found with."""
    says, own = "its shocks have the values that the solution was found with", trellis_theory.own_nodes(attached, p)
    if not nodes or not own:
        whose = "the simulation" if nodes else "the solution"
        return line(says, None, SAME, "", not_asked=f"the settings of {whose} hold no values that are recognized", applies=False)
    own = trellis_sample.each_once(own)
    same = len(own["weights"]) == len(nodes["weights"])
    off = max(float(np.abs(own[part] - nodes[part]).max()) for part in own) if same else abs(len(own["weights"]) - len(nodes["weights"]))
    return line(says, float(off), SAME, "off in any value and in any probability, and as many")


def stands(p: Problem, rule, held: Sample, neutral: bool, exact: Means | None, most: float) -> tuple[list[dict], Resting | None]:
    """The lines on where the households are, and the population that the rule leaves as it is on the run's own points: `p` has the pairs of
    shocks that they face, and `exact` is what is found without these points."""
    says = still, reach, spread, keep = (
        "what they have on average is what the assets they kept bring, and their income", "its points reach as far as its households do",
        "its households are spread as those that the stored rule leaves as they are, on its own points", "they keep as much on average as those do")
    m, c, share, invariant = held.of[RESOURCES], held.of[SPENT], held.weights, MEASURES[held.measure][2]
    psi, _, likely = p.pairs
    likely = likely * psi if neutral else likely
    likely, spent = likely / likely.sum(), float(share @ c)
    whole, other = (resting(p, rule, points, likely) for points in (m, np.union1d(m[::2], m[-1:])))
    why = ("no population was found that no longer changes" if whole is None or other is None else
           f"the stored rule says nothing of the resources that {whole.untold:.2g} of the households have" if whole.untold > most else None)
    if why:
        return [line(s, None, most, "", invariant, not_asked=why) for s in says], None

    # What every other of the points would cost besides is what a line may be off by, and not only `most`.
    allowed = {name: most + more / spent for name, more in (("has", abs(other.has - whole.has)), ("spread", apart(m, other.on(m), whole.share)),
                                                            ("kept", abs(other.kept - whole.kept)))}
    cost = "what half of its points would cost"
    brought = float(share @ (np.clip(next_ones(p, np.maximum(m - c, p.a_min)), m[0], m[-1]) @ likely))
    return [line(still, abs(float(share @ m) - brought) / spent, allowed["has"], f"of mean consumption off, {cost}", invariant),
            reaches(p, rule, whole, likely, exact and exact.between, spent, most, reach),
            line(spread, apart(m, share, whole.share) / spent, allowed["spread"], f"of mean consumption off in what a household has, {cost}", invariant),
            line(keep, abs(float(share @ (m - c)) - whole.kept) / spent, allowed["kept"], f"of mean consumption off, {cost}", invariant)], whole


def reaches(p: Problem, rule, whole: Resting, likely: np.ndarray, between: tuple[float, float] | None, spent: float, most: float, says: str) -> dict:
    """The line on where the points end: how far the households would move if the points went as far as anybody does."""
    if not between:
        return line(says, None, most, "", not_asked="how far they go was not found, as where they save without end, or where the stored rule ends about there")
    points, (least, highest) = whole.points, between
    low, high = (beyond > SAME * max(1.0, highest) for beyond in (points[0] - least, highest - points[-1]))
    if not low and not high:
        return line(says, 0.0, most, "of mean consumption off")
    further = resting(p, rule, np.concatenate([np.linspace(least, points[0], MORE)[:-1] if low else [], points,
                                               np.linspace(points[-1], highest, MORE)[1:] if high else []]), likely)
    if further is None:
        return line(says, None, most, "", not_asked="no population was found on points that go further")
    return line(says, apart(further.points, whole.on(further.points), further.share) / spent, most, "of mean consumption off in what a household has, "
                "beside points that go as far as they do", at={RESOURCES: float(points[-1] if high else points[0])})


# The answer --------------------------------------------------------------------------------------------------------------

def hold(run: Path, most: float | None = None, folder: Path | None = None) -> dict:
    """A stored population held to the theory: what theory.yml says of it. The arguments are those of trellis_sample.hold."""
    folder, most = folder or run.parents[1], WITHIN if most is None else most
    p, rule, nodes, held, what = trellis_sample.read(run, folder)
    neutral, whole, beside = held.measure != "probability", None, {}
    said = [its_shocks(trellis_sample.documents(run, folder)[0].get("attached") or [], p, nodes)]
    if not nodes or not p.immortal:
        said.append(line("it is the population that the stored rule leaves as it is", None, most, "", MEASURES[held.measure][2], not_asked=(
            "the settings of the solution hold no values of the shocks that are recognized" if p.immortal else
            "the stage does not say who takes the place of those who die")))
    else:
        facing = p.on(nodes["psi"], nodes["xi"], nodes["weights"])
        exact = kept(trellis_sample.means_of, facing, rule, trellis_theory.spends_all_up_to(p, rule) if p.binds else -np.inf, neutral)
        lines, whole = stands(facing, rule, held, neutral, exact, most)
        said += lines
        beside = {"under_the_stored_rule": exact, "under_the_core_s_own": kept(trellis_sample.of_the_core_s_own, facing, neutral),
                  "under_the_true_solution": kept(trellis_sample.of_the_core_s_own, p, neutral)}
    asked = equations(p, rule, held, most)
    found = verdict([*asked, *said])
    return {"form": FORM, "core_version": VERSION, "simulation": run.name, **what, "verdict": found,
            "population": {"points": len(held.weights), "pairs_of_shocks": len(nodes["weights"]) if nodes else None, "period": held.time,
                           "measure": held.measure},
            "equations_asked_within": most, "equations": asked, "statements": said,
            "mean_assets": {"in_the_run": float(held.weights @ (held.of[LEFT] if LEFT in held.of else held.of[RESOURCES] - held.of[SPENT])),
                            "on_its_own_points": whole and whole.kept,
                            **{name: {"mean": one.of[LEFT], "known_to": one.known_to[LEFT]} for name, one in beside.items() if one}},
            "says": SAYS[found]}


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    what, (name, entry, _) = answer["population"], MEASURES[answer["population"]["measure"]]
    faces = f", each facing {what['pairs_of_shocks']} pairs of shocks" if what["pairs_of_shocks"] else ""
    return trellis_population.printed(
        answer, f"{what['points']} points of resources in period {what['period']}, under {name}  [{entry}]{faces}", "that they keep",
        {"under_the_stored_rule": "under the stored rule, without its points", "under_the_core_s_own": "under the core's own solution, with the same values of the shocks",
         "under_the_true_solution": "under the true solution, with the shocks' own distributions"})
