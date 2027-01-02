"""A stored population of a buffer-stock household held to the theory: `wg1core trellis-theory` on a run of `trellis-simulate` whose
toolkit computed the population and drew nobody.

    wg1core trellis-theory <trellis folder>/simulations/<simulation> ... [--equations-within 1e-6]

Such a run stores points of resources m, the share of the households that have the resources of each, and what one of them consumes and
keeps. That is the histogram method: what falls between two points goes to both, in the shares that keep its mean. All follow the rule of a
stored solution, which another toolkit can have found. There is no chance in these numbers, so the method can be carried out again, and the
run held to what it gives. The check asks two things, and nothing of the toolkit's beside the numbers.

**Are each point's numbers right?** The stage's equations hold wherever there are households, all but the transition, since a point does not
say what assets its households brought; the constraint holds; and the shares sum to one.

**Is it the population that the method gives?** That one is found here, for the stored rule and the values of the shocks that the run
gave its households, with periods until nothing changes, in the ways that programs go about it: on the points of assets that the run's
settings state, on its own points of resources, and on as many points of assets. The run's is held to the nearest. One that is none of
these can have been found in another way that is right too, or with a mistake. The numbers do not say which, so it is not judged.

**How near that is to the truth is another question, and no verdict rests on it.** The points cost something, and what they do shows beside
the run's numbers: the mean of the assets that the households keep, and the share of them left with the least, for the stored rule without
any points, for the core's own solution, and for the true one. The arguments are in schemas/theory-check.md, under "A population on points
of resources".
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import numpy as np

from . import VERSION, trellis, trellis_population, trellis_sample, trellis_theory
from .buffer_stock import Problem, Unread, at_rest, onto
from .population import NOBODY
from .trellis_sample import ENTERING, LEAST, LEFT, MEASURES, RESOURCES, SAMPLED, SPENT, WITHIN, Sample, kept, passes
from .trellis_theory import FAILS, HOLDS, OPEN, verdict

__all__ = ["hold", "passes", "table"]

FORM = "stored population of a buffer-stock household held to the theory, third provisional form of 1 January 2027"
GRID = {"min", "max", "n"}                                        # the names by which a setting states so many points evenly spaced, n or N
SAYS = {HOLDS: "Every line that applies was judged and holds: this is what the histogram method gives, on these points, for households who follow "
               "the stored rule. How near that is to the same households without points is no part of the verdict, and the numbers above show it. How "
               "near the rule is to the true one is what the check of the solution is for.",
        FAILS: "Its shares are not those of all households, or some of its households do what the stage or the stored rule does not let them.",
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


def grids_in(settings) -> Iterator[np.ndarray]:
    """The evenly spaced points that settings state anywhere among them: `min`, `max` and `n` by these names, with nothing beside them."""
    if isinstance(settings, dict):
        of = {str(name).lower(): value for name, value in settings.items()}
        if len(of) == len(settings) == 3 and set(of) == GRID:
            low, high, n = (of[name] for name in ("min", "max", "n"))
            if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (low, high, n)) and \
                    -np.inf < low < high < np.inf and 1 < n < np.inf and n == int(n):
                yield np.linspace(low, high, int(n))
        settings = list(settings.values())
    for held in settings if isinstance(settings, list) else []:
        yield from grids_in(held)


def ways(p: Problem, points: np.ndarray, settings: list) -> Iterator[tuple[str, np.ndarray | None]]:
    """The points of assets that the households can have been put on in every period, with what the answer calls them: those that the run's
    settings state, which begin at the least assets, where another quantity's do not; none, for the run's own points of resources; and as
    many as these are, from the least assets to the last of them."""
    for stated in grids_in(settings):
        if abs(stated[0] - p.a_min) <= 1e-12 * max(1, abs(p.a_min)):
            yield "the points of assets that its settings state", stated
    yield "its own points of resources", None
    yield "as many points of assets", np.linspace(p.a_min, points[-1], len(points))


def by_the_method(p: Problem, rule, points: np.ndarray, likely: np.ndarray, assets: np.ndarray | None) -> np.ndarray | None:
    """The shares of the households on these points of resources, once no period changes them. In each period they are put on these points; or,
    where there are points of `assets`, on those, and on these once, to store them."""
    psi, xi, _ = p.pairs

    def follows(kept):
        return p.R / p.G * kept[:, None] / psi + xi

    def keeps(m):
        left = np.maximum(m - rule(m), p.a_min)
        return np.where(np.isfinite(left), left, np.nanmax(left))   # hardly anybody is where the rule says nothing
    if assets is None:
        return at_rest(onto(points, follows(keeps(points)), likely))
    share = at_rest(onto(assets, keeps(follows(assets)), likely))
    return None if share is None else onto(points, follows(assets), likely) @ share


# What is asked -----------------------------------------------------------------------------------------------------------

def equations(p: Problem, rule, held: Sample, spent: float, most: float) -> list[dict]:
    """By how much the numbers of a point where there are households miss each of the stage's equations and its constraint at most, as a share
    of what all consume on average. On the lowest point one can have nothing to consume, so its own consumption would be no measure."""
    of, there = held.of, held.weights > NOBODY
    m, c = of[RESOURCES], of[SPENT]

    def missed(equation, entry, off, why="", applies=True):
        said = trellis_sample.missed(equation, entry, None if off is None else off[there], np.full(there.sum(), spent), most, why, applies)
        return said if "at" not in said else {**said, "at": {RESOURCES: float(m[there][said["at"]["the agent"]])}}
    return [missed("c = the stored rule at m", "BSM_0000052", c - rule(m), "a household's resources are where the rule is not stored"),
            missed("a = m − c", "BSM_0000059", of[LEFT] - (m - c) if LEFT in of else None, f"the run stores no {LEFT}", LEFT in of),
            missed("c ≤ m − a_min", "BSM_0000014", np.maximum(c - (m - p.a_min), 0))]


def the_method_s(p: Problem, rule, held: Sample, likely: np.ndarray, spent: float, most: float, without_points: bool,
                 settings: list) -> tuple[dict, np.ndarray | None]:
    """The line on whether the run's population is the one that the method gives, and the shares of the nearest of those that are found here."""
    says, invariant, why = "it is the population that the histogram method gives for the stored rule", MEASURES[held.measure][2], []
    points, found = held.of[RESOURCES], []
    for way, assets in ways(p, points, settings):
        share = by_the_method(p, rule, points, likely, assets)
        if share is not None:                                     # what one's households would have to gain or lose on average to be the other's
            found.append((float(np.abs(np.cumsum(held.weights - share))[:-1] @ np.diff(points)) / spent, way, share))
            if found[-1][0] <= most:
                break
    if not found:
        return line(says, None, most, "", invariant, not_asked="no population was found that no longer changes"), None
    off, way, share = min(found, key=lambda one: one[0])
    if off > most:
        why.append("the ways of going about it that are known here give others: this one was found in another way, or before it had come to rest, or "
                   "with a mistake, and its numbers do not say which")
    if not without_points:
        why.append("without points no population was found: some households save without end, or a few go too far, and then the last of the points holds them")
    out = line(says, off, most, f"of mean consumption off in what a household has, beside the one found on {way}", invariant)
    return ({**out, "not_judged": "; and ".join(why), "holds": None} if why else out), share


def line(statement: str, off: float | None, most: float, held_to: str, entry: str | None = None, **more) -> dict:
    """One line about the population, from how far off it is, or `not_asked` and the reason."""
    return {**trellis_population.line(statement, off, most, held_to, **more), "entry": entry, "argument": "A population on points of resources"}


# The answer --------------------------------------------------------------------------------------------------------------

def hold(run: Path, most: float | None = None, folder: Path | None = None) -> dict:
    """A stored population held to the theory: what theory.yml says of it. The arguments are those of trellis_sample.hold."""
    folder, most = folder or run.parents[1], WITHIN if most is None else most
    p, rule, nodes, amiss, held, what = trellis_sample.read(run, folder)
    m, c, share, neutral = held.of[RESOURCES], held.of[SPENT], held.weights, held.measure != "probability"
    if not (spent := float(share @ c)) > 0:
        raise Unread(f"its households consume {spent:g} on average, and every household of this model consumes something")
    corner = trellis_theory.spends_all_up_to(p, rule) if p.binds else -np.inf
    untold, own, beside = float(share[~np.isfinite(rule(m))].sum()), None, {}
    why = ("the stage does not say who takes the place of those who die" if not p.immortal else
           amiss or "neither its settings nor the solution's hold values of the shocks that are recognized" if not nodes else
           f"the stored rule says nothing of the resources that {untold:.2g} of the households have" if untold > most else None)
    if why:
        said = line("it is the population that the histogram method gives for the stored rule", None, most, "", MEASURES[held.measure][2], not_asked=why)
    if p.immortal and nodes:
        facing = p.on(nodes["psi"], nodes["xi"], nodes["weights"])
        likely = nodes["weights"] * (nodes["psi"] if neutral else 1)
        beside = {"under_the_stored_rule": kept(trellis_sample.means_of, facing, rule, corner, neutral),
                  "under_the_core_s_own": trellis_sample.on_the_solution_s(p, facing, nodes, neutral),
                  "under_the_true_solution": kept(trellis_sample.of_the_core_s_own, p, neutral)}
        if not why:
            settings = [row.get("settings") for row in json.loads((run / trellis.PROBLEM).read_text(encoding="utf-8")).get("attached") or []]
            said, own = the_method_s(facing, rule, held, likely / likely.sum(), spent, most, beside["under_the_stored_rule"] is not None, settings)

    def numbers(of, in_the_run):
        return {"in_the_run": float(share @ in_the_run), "on_its_own_points": None if own is None else float(own @ in_the_run),
                **{name: {"mean": one.of[of], "known_to": one.known_to[of]} for name, one in beside.items() if one}}
    asked, lines = equations(p, rule, held, spent, most), [line(trellis_population.WHOLE, abs(held.total - 1), most, "off"), said]
    found = verdict([*asked, *lines])
    return {"form": FORM, "core_version": VERSION, "simulation": run.name, **what, "verdict": found,
            "population": {"points": len(share), "pairs_of_shocks": len(nodes["weights"]) if nodes else None, "period": held.time, "measure": held.measure},
            "nodes": trellis_sample.said_of(p, nodes), "equations_asked_within": most, "equations": asked, "statements": lines,
            "mean_assets": numbers(LEFT, held.of.get(LEFT, m - c)),
            **({"share_left_with_the_least": numbers(LEAST, m <= corner + 1e-12 * max(1, abs(corner)))} if p.binds else {}), "says": SAYS[found]}


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    what, (name, entry, _) = answer["population"], MEASURES[answer["population"]["measure"]]
    faces = f", each facing {what['pairs_of_shocks']} pairs of shocks" if what["pairs_of_shocks"] else ""
    first, *others = trellis_population.printed(
        answer, f"{what['points']} points of resources in period {what['period']}, under {name}  [{entry}]{faces}", "what they consume on average",
        {"mean_assets": "The mean of the assets that they keep", "share_left_with_the_least": "The share of them left with the least assets"},
        {"under_the_stored_rule": "without points, under the stored rule", "under_the_core_s_own": "under the core's own solution, on the solution's values of the shocks",
         "under_the_true_solution": "under the true solution, with the shocks' own distributions"})
    return [first, *trellis_sample.node_lines(answer["nodes"]), *others]
