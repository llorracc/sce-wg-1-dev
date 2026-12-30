"""A stored population of a household with persistent income held to the theory: `wg1core trellis-theory` on a run of `trellis-simulate`
whose toolkit computed the population and drew nobody.

    wg1core trellis-theory <trellis folder>/simulations/<simulation> ... [--equations-within 1e-6]

Such a run stores a weight for each pair of a log labor endowment z and a point of assets k: the share of the households that earn that
income in the period, and brought those assets into it. All follow the rule of a stored solution, which another toolkit can have found.
The check asks five things, and nothing of the toolkit's beside the numbers.

**Do the stage's equations hold for each of them, and the constraint?** The run's chain stands in the place of the AR(1), as in the check
of the solution (trellis_persistent.py). That is asked where there are households, as a share of what they consume.

**Do they live on the chain that the solution was found on?** On another they would be households whose rule is not this one.

**Do the points reach as far as they do?** What a household would keep past the last point is lost, in this period and in every later one,
and the few who are that rich hold much of all there is. So the points are continued as far as anybody goes under the stored rule, and
the line says how far that moves the households.

**Does the population stand still?** Each state has the share of the households that the chain leaves it. And those in a state bring on
average what those who came to it kept, on any points, as long as what falls between two of them goes to both in the shares that keep
the mean.

**Is it the one that the rule leaves as it is?** A toolkit stops once the shares move by little, and what is still to come can be
hundreds of times that, since the richest change their assets slowly. So the population that no longer changes is found here, on the
run's own points (population.py), and the run's is held to it: how its households are spread, and what they bring on average.

What the points themselves cost is no mistake. So no verdict rests on it: the mean of the assets is printed beside those without points,
under the stored rule and under the core's own. The arguments are in schemas/theory-check.md, under "A population on a chain".
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from . import VERSION, population, trellis_answers, trellis_persistent, trellis_sample, trellis_theory
from .persistent_income import stationary
from .trellis_persistent import SAME
from .trellis_sample import ENTERING, LEFT, RESOURCES, SPENT, WITHIN, passes
from .trellis_theory import CONSUMPTION, FAILS, HOLDS, OPEN, Unread, verdict

__all__ = ["hold", "passes", "table"]

FORM = "stored population of a household with persistent income held to the theory, second provisional form of 30 December 2026"
STATE = "z"
NEEDED = (ENTERING, STATE, RESOURCES, SPENT)
WHOLE = "its shares sum to one"
MORE = 500                                                        # points between the last of a run's and as far as its households go
SAYS = {HOLDS: "Every line that applies was judged and holds: this is the population that the stored rule leaves as it is, on the run's own "
               "points. How near it is to the true one rests on these points, whose cost the means show, and on that solution, which the check "
               "of the solution is for.",
        FAILS: "This is not the population that the stored rule leaves as it is, or its points end where some would keep more, or some of its "
               "households do what the stage does not let them.",
        OPEN: "No line fails, and one or more could not be judged. So this neither passes the population nor fails it."}


def hold(run: Path, most: float | None = None, folder: Path | None = None) -> dict:
    """A stored population held to the theory: what theory.yml says of it. The arguments are those of trellis_sample.hold."""
    folder, most = folder or run.parents[1], WITHIN if most is None else most
    problem, held, solution = trellis_sample.documents(run, folder)
    solved = trellis_persistent.Run(solution, folder)
    way, h = solved.way(), solved.chain["household"]
    of, weights, first = trellis_sample.agents(problem, held, solution, (*NEEDED, LEFT), NEEDED)
    trellis_sample.all_consume(of, weights)
    if first["measure"] != "probability":
        raise Unread(f"a population under the measure {first['measure']!r}: here nothing grows, so each household counts by its share alone")
    points, of, share = by_state_and_point(of, weights, solved.z)
    stored = trellis_answers.choice_of(solved.functions[CONSUMPTION], solved.z)
    own = population.settled(way, stored.of, points, nobody=math.inf)
    asked = equations(of, share, points, stored.of, h, solved.z, most)
    said = [on_the_chain(problem, solved), line(WHOLE, abs(first["total"] - 1), most, "off"), *stands(of, share, points, h, own, solved.z, most)]
    said.insert(3, reaches(way, stored, points, own, float((share * of[SPENT]).sum()), most))
    found = verdict([*asked, *said])
    return {"form": FORM, "core_version": VERSION, "simulation": run.name, **trellis_sample.what_was_read(run, solution, solved.what["digests"]),
            "verdict": found, "population": {"states": len(solved.z), "points": len(points), "period": first["time"], "measure": first["measure"]},
            "equations_asked_within": most, "equations": asked, "statements": said,
            "mean_assets": {"in_the_run": float(share.sum(0) @ points), "on_its_own_points": own and own.mean, **without_points(solution)},
            "says": SAYS[found]}


def by_state_and_point(of: dict[str, np.ndarray], weights: np.ndarray, z: np.ndarray) -> tuple[np.ndarray, dict[str, np.ndarray], np.ndarray]:
    """The run's points of assets, and by the state and the point what a household has there and the share of all that are there."""
    state = np.abs(of[STATE][:, None] - z).argmin(axis=1)
    off = np.abs(of[STATE] - z[state])
    if off.max() > SAME:
        raise Unread(f"a household has {STATE} = {of[STATE][off.argmax()]:.6g}, which the chain of the solution does not have")
    points, point = np.unique(of[ENTERING], return_inverse=True)
    place = state * len(points) + point
    order = np.argsort(place)
    if not np.array_equal(place[order], np.arange(len(z) * len(points))):
        raise Unread(f"it stores no share for each pair of a value of {STATE} and a point of {ENTERING}, as where a toolkit computes the "
                     "population. Of households that were drawn this check can't say what chance allows them")
    return points, {name: values[order].reshape(len(z), -1) for name, values in of.items()}, weights[order].reshape(len(z), -1)


def equations(of, share, points, rule, h, z, most: float) -> list[dict]:
    """By how much a household's numbers miss each of the stage's equations and its constraint at most, as a share of its consumption."""
    m, c, there = of[RESOURCES], of[SPENT], share > population.NOBODY
    due, where = np.stack([rule(i, row) for i, row in enumerate(m)]), np.argwhere(there)

    def missed(equation, off, why="", applies=True):
        said = trellis_sample.missed(equation, None, None if off is None else off[there], c[there], most, why, applies)
        if "at" not in said:
            return said
        i, j = where[said["at"]["the agent"]]
        return {**said, "at": {ENTERING: float(points[j]), STATE: float(z[i])}}
    return [missed("c = the stored rule at m, in the state z", c - due, "a household's resources are where the rule is not stored"),
            missed("a = m − c", of[LEFT] - (m - c) if LEFT in of else None, f"the run stores no {LEFT}", LEFT in of),
            missed("c ≤ m − a_min", np.maximum(c - (m - h.a_min), 0)),
            missed("m = (1 + r) k + w ℓ(z), with the run's chain in the place of the AR(1)", m - (h.R * points + h.income[:, None]))]


def line(statement: str, off: float | None, most: float, held_to: str, **more) -> dict:
    """One line about the population, from how far off it is, or `not_asked` and the reason."""
    return {"statement": statement, **({} if off is None else {"found": off, "held_to": f"at most {most:g} {held_to}"}), **more,
            "holds": None if off is None else bool(off <= most), "entry": None, "argument": "A population on a chain"}


def on_the_chain(problem: dict, solved: trellis_persistent.Run) -> dict:
    """Whether the chain that the simulation was given is the solution's. Where its settings show none, the lines after this one still ask
    whether its households live on that chain."""
    says, chain, theirs = "its chain is the one that the solution was found on", trellis_persistent.own_chain(problem.get("attached") or []), solved.chain
    if not chain:
        return line(says, None, SAME, "", not_asked="the simulation's settings hold no chain that is recognized", applies=False)
    off = (abs(len(chain["z"]) - len(theirs["z"])) or max(np.abs(chain[part] - theirs[part]).max() for part in ("z", "labor", "moves")))
    return line(says, float(off), SAME, "off in any of its numbers, that of its states among them")


def stands(of, share, points, h, own: population.Settled | None, z, most: float) -> list[dict]:
    """The lines on where the households are, and on what they bring and keep: that in shares of what all consume."""
    keeps, spent = of[RESOURCES] - of[SPENT], float((share * of[SPENT]).sum())
    kept = np.clip(keeps, points[0], points[-1])
    in_a_state = np.abs(share.sum(1) - stationary(h.moves))
    brought = np.abs(share @ points - h.moves.T @ (share * kept).sum(1)) / spent
    i, j, of_all, of_mean = int(in_a_state.argmax()), int(brought.argmax()), "of all households off", "of mean consumption off"
    out = [line("each state has the share of the households that the chain leaves it", float(in_a_state[i]), most, of_all, at={STATE: float(z[i])}),
           line("those in each state bring on average what those who came to it kept", float(brought[j]), most, of_mean, at={STATE: float(z[j])})]
    spread, mean = ("its households are spread as those that the stored rule leaves as they are, on its own points",
                    "they bring as much on average as those do")
    if why := unknown(own, most):
        return [*out, *(line(says, None, most, "", not_asked=why) for says in (spread, mean))]
    off = np.abs(np.cumsum(share - own.comes.sum(0), axis=1))              # both by the state of the period itself, and not of the one before
    i, j = np.unravel_index(off.argmax(), off.shape)
    return [*out, line(spread, float(off[i, j]), most, f"{of_all}, up to any point of a state", at={ENTERING: float(points[j]), STATE: float(z[i])}),
            line(mean, abs(float(share.sum(0) @ points) - own.mean) / spent, most, of_mean)]


def unknown(own: population.Settled | None, most: float) -> str | None:
    """Why the population that the stored rule leaves as it is can judge nothing, where it can't."""
    return ("no population was found that no longer changes" if own is None else
            f"the stored rule says nothing of the resources that {own.untold:.2g} of the households have" if own.untold > most else None)


def reaches(way: population.Way, stored: trellis_answers.Choice, points: np.ndarray, own: population.Settled | None, spent: float, most: float) -> dict:
    """The line on where the points end: how far the households would move if they went on as far as anybody does who follows the stored rule,
    down to the least assets that are allowed and up to the most that anybody comes to. A mean would not do, since what some would gain and
    others lose can cancel in it."""
    says = "its points reach as far as its households do"
    if why := unknown(own, most):
        return line(says, None, most, "", not_asked=why)
    top = population.reach(way, stored.of, way.least + trellis_answers.FAR * (max(float(x[-1]) for x in stored.points) - way.least))
    if top is None:
        lost = np.nansum(own.comes * np.maximum(way.kept(own.resources, own.choice) - points[-1], 0)) / spent
        return {**line(says, float(lost), most, "", at={ENTERING: float(points[-1])}), "holds": False,
                "held_to": "of mean consumption kept past it in one period, by households who save without end"}
    all_of_them = np.unique(np.concatenate([np.linspace(min(way.least, points[0]), points[0], MORE), points, np.linspace(points[-1], max(top, points[-1]), MORE)]))
    whole = own if len(all_of_them) == len(points) else population.settled(way, stored.of, all_of_them)
    if whole is None:
        return line(says, None, most, "", not_asked="no population was found on points that go further")
    there, here = whole.comes.sum(0), np.zeros((len(way.chain), len(all_of_them)))
    here[:, np.searchsorted(all_of_them, points)] = own.comes.sum(0)
    return line(says, float((np.abs(np.cumsum(there - here, axis=1))[:, :-1] @ np.diff(all_of_them)).sum()) / spent, most,
                "of mean consumption off in what a household brings, beside points that go as far as they do")


def without_points(solution: Path) -> dict:
    """The mean of the assets without points, as nearly as many of them tell it, under the stored rule and under the core's own: what the
    run's points cost, and what the solution does besides. Nothing is judged by them."""
    found, out = trellis_answers.of_persistent_income({None: solution}).found, {}
    for name, runs in (("under_the_stored_rule", (None,)), ("under_the_core_s_own", trellis_answers.TWICE)):
        if all(run in found and math.isfinite(found[run][1]) for run in runs):
            once, again = found[runs[-1]]
            out[name] = {"mean": again, "known_to": abs(again - once) + abs(again - found[runs[0]][1])}
    return out


def table(answer: dict) -> list[str]:
    """The answer as the command prints it."""
    what = answer["population"]
    return printed(answer, f"{what['points']} points of assets in {what['states']} states, in period {what['period']}", "its consumption",
                   {"mean_assets": "The mean of the assets that they bring"}, {
        "under_the_stored_rule": "without points, under the stored rule", "under_the_core_s_own": "under the core's own solution on that chain"})


def printed(answer: dict, what: str, consumed: str, quantities: dict[str, str], called: dict[str, str]) -> list[str]:
    """An answer about a population as the command prints it: `what` the population is, whose consumption its equations are measured in, and by
    their names in the answer the `quantities` that no verdict rests on, with what each is beside the run's `called`."""
    lines = [f"    {trellis_theory.JUDGED[None]}  not asked  {s['statement']}: {s['not_asked']}  [{trellis_theory.source(s['entry'])}]" if "not_asked" in s else
             trellis_theory.statement_lines([s])[0] for s in answer["statements"]]
    return [f"  The population {answer['verdict'].upper() if answer['verdict'] == FAILS else answer['verdict']}: {what}; its households follow the "
            f"stored solution {answer['solution']}",
            f"  The stage's equations and its constraint for each of them: the most one is missed by, as a share of {consumed}",
            *trellis_theory.equation_lines(answer), "  Where the households are", *lines,
            *(f"  {says}: {beside(answer[quantity], called, quantity == 'mean_assets')}" for quantity, says in quantities.items() if quantity in answer)]


def beside(of: dict, called: dict[str, str], in_percent: bool) -> str:
    """A number of the run's in words, and then what it is on the run's own points and elsewhere: `in_percent` also by how much the run's is
    above or below the first of the numbers elsewhere, where that is above zero."""
    out, first = f"{of['in_the_run']:.7g} in the run", of.get(next(iter(called)))
    if in_percent and first and first["mean"] > 0:
        off = 100 * (of["in_the_run"] / first["mean"] - 1)
        out += f", {abs(off):.2g}% {'above' if off > 0 else 'below'} the {first['mean']:.7g}"
    if of["on_its_own_points"] is not None:
        out += f"; {of['on_its_own_points']:.7g} on its own points, once nothing changes"
    return out + "".join(f"; {of[name]['mean']:.7g} ± {of[name]['known_to']:.0e} {words}" for name, words in called.items() if name in of)
