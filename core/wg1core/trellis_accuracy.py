"""Stored solutions of one model side by side, by their Euler-equation errors at the same points: a TRIAL, the
`wg1core trellis-accuracy` command.

    wg1core trellis-accuracy <trellis folder>/solutions/<solution> ... [--points 1000] [--lognormal MEAN DEVIATION TOP] [--json]

accuracy.py has the measure, which knows no model. This module says what it needs of the household that `trellis-theory`
knows, reads the runs as that command does, and prints a row for each. Beside each solution's errors stands its distance from the
true solution at the same points, which for this household is known. So the trial shows what the errors tell where nothing
else can be known, and what they leave out (schemas/accuracy.md). Nothing is written, and nothing is judged.

The points are the model's and never a toolkit's: a lognormal that has the mean and the standard deviation of log resources in
the model's own population, up to the resources that all but one in 10,000 of its members stay below. The population is the
one that the check's own solution leads to. An asker can state the three numbers, as an experiment would for a model
whose population is not known.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from . import VERSION, trellis_theory as theory
from .accuracy import COUNT, common_points, euler_errors, measures
from .buffer_stock import Problem, Unread, outcomes, solve, stationary

FORM = "Euler-equation errors at common points, a trial of 28 December 2026"
ABOVE = 1e-4                                                      # the share of the population above the highest point
NODES = 48                                                        # over each part of a shock, as buffer_stock.outcomes has them


class Asked:
    """A model as the measure needs it: its true solution, `within` a bound, and the points at which every run is asked."""

    def __init__(self, problem: Problem, count: int, lognormal: tuple[float, float, float] | None):
        self.problem = problem
        self.rule, self.within = solve(problem, 1e-6)
        self.lognormal, self.stated = lognormal or of_the_population(problem, self.rule), lognormal is not None
        self.points = problem.a_min + common_points(*self.lognormal, count)

    def errors(self, problem: Problem, rule, corner: float, points: np.ndarray, n: int) -> np.ndarray:
        """The errors of a rule for a household that faces the problem's pairs of shocks, or else its distributions."""
        p = problem

        def after(m, c):
            blocks = [(then.reshape(len(m), -1), np.broadcast_to(w * (p.G * psi) ** -p.rho, then.shape).reshape(len(m), -1))
                      for then, w, psi in outcomes(p, np.maximum(m - c, p.a_min), corner, n)]
            then, weights = (np.concatenate(part, axis=1) for part in zip(*blocks))
            return (then,), p.discount * p.R * weights

        with np.errstate(divide="ignore", invalid="ignore"):
            return euler_errors(rule, (points,), after, lambda c: c ** -p.rho, lambda v: v ** (-1 / p.rho), lambda m: m - p.a_min)


def of_the_population(p: Problem, rule) -> tuple[float, float, float]:
    """The mean and the standard deviation of the logarithm of resources above the least, in the population whose members all
    follow the rule, and the resources above the least that all but the share `ABOVE` of them stay below. They are rounded,
    so that they can be stated, and so that they are the same on any machine."""
    settled = stationary(p, rule, rule.corner if p.binds else -math.inf, neutral=False)
    if settled is None:
        raise Unread("the model's own population does not come to rest, so its points cannot be found: state them with --lognormal")
    m, share = settled.of["m"].ravel() - p.a_min, settled.share.ravel()
    m, share = m[m > 0], share[m > 0]
    order = np.argsort(m)
    m, share = m[order], share[order] / share.sum()
    mean = share @ np.log(m)
    deviation = math.sqrt(share @ (np.log(m) - mean) ** 2)
    return round(float(mean), 3), round(deviation, 3), float(f"{m[np.searchsorted(np.cumsum(share), 1 - ABOVE)]:.4g}")


def held(asked: Asked, functions: dict, nodes: dict | None) -> dict:
    """What a run's consumption function comes to at the points: its errors under the stage's distributions, on the run's own
    nodes where they are known, and its distance from the true solution."""
    p, c, m = asked.problem, functions[theory.CONSUMPTION], asked.points
    corner = theory.spends_all_up_to(p, c) if p.binds else -math.inf
    errors, some = asked.errors(p, c, corner, m, NODES), slice(None, None, 5)
    finer = asked.errors(p, c, corner, m[some], 3 * NODES // 2)
    own = None if nodes is None else asked.errors(p.on(nodes["psi"], nodes["xi"], nodes["weights"]), c, corner, m, NODES)
    said = {"under_the_distributions": measures(errors), "on_its_own_nodes": own if own is None else measures(own),
            "from_the_true_solution": measures(c(m) / asked.rule(m) - 1)}
    for what in said.values():
        if what and what["largest"]:
            what["largest"]["at"] = {"m": float(m[what["largest"].pop("point")])}
    return {**said, "expectation_known_to": float(np.nanmax(np.abs(finer - errors[some]), initial=0.0))}


def answered(runs: list[Path], count: int = COUNT, lognormal: tuple[float, float, float] | None = None) -> dict:
    """Every run's measures, under the model each is a solution of: runs of one parameterization of one trellis folder are asked
    at the same points."""
    models: dict[tuple, dict] = {}
    for run in runs:
        problem, functions, nodes, *_ = theory.read(run, run.parents[1])
        name = json.loads((run / theory.trellis.PROBLEM).read_text(encoding="utf-8"))["parameterization"]
        key = run.parents[1], name
        if key not in models:
            asked = Asked(problem, count, lognormal)
            mean, deviation, top = asked.lognormal
            models[key] = {"asked": asked, "trellis": run.parents[1].name, "parameterization": name,
                           "points": {"count": count, "mean_of_log": mean, "deviation_of_log": deviation, "below": top,
                                      "measured_above": problem.a_min,
                                      "from": "the asker" if asked.stated else "the model's own population"},
                           "true_solution_known_within": asked.within if asked.within < math.inf else None, "runs": {}}
        models[key]["runs"][run.name] = held(models[key]["asked"], functions, nodes)
    return {"form": FORM, "core_version": VERSION, "models": [{k: v for k, v in m.items() if k != "asked"} for m in models.values()]}


COLUMNS = {"under_the_distributions": "the stage's shocks", "on_its_own_nodes": "the run's own nodes",
           "from_the_true_solution": "distance from the true"}


def table(answer: dict) -> list[str]:
    out = []
    for model in answer["models"]:
        at, wide = model["points"], max(len(name) for name in [*model["runs"], "run"])
        out += [f"{model['parameterization']}, of the trellis folder {model['trellis']}",
                f"  Asked at {at['count']} points, the same for every run: equal shares of a lognormal whose logarithm has mean "
                f"{at['mean_of_log']:g} and standard deviation {at['deviation_of_log']:g}, cut off at {at['below']:g}"
                + (f", above {at['measured_above']:g}" if at["measured_above"] else "") + f". The numbers are from {at['from']}.",
                "  Each number is the base-10 logarithm of a share of consumption: −3 is 1 in 1,000.",
                "", "  " + " " * wide + "".join(f"  {name:^22}" for name in COLUMNS.values()),
                f"  {'run':{wide}}" + ("  " + f"{'largest':>8} {'mean':>8} " + " " * 4) * len(COLUMNS)]
        for name, said in model["runs"].items():
            out.append(f"  {name:{wide}}" + "".join(f"  {cell(said[column])}" for column in COLUMNS).rstrip())
        known = max(said["expectation_known_to"] for said in model["runs"].values())
        out += ["", f"  With half again as many nodes no error under the stage's shocks moves by more than {known:.0e}."]
        out += [] if (within := model["true_solution_known_within"]) is None else [f"  The true solution is known within {within:.0e}."]
        out.append("")
    return out + [SAYS]


SAYS = ("A small error does not say that a solution is near the true one, which can be many times as far. An error on the run's own "
        "nodes is the cost of its grid, or a mistake; what the stage's shocks add to it is the cost of the nodes.")


def cell(said: dict | None) -> str:
    """The logarithms of a run's largest error and of its mean one, in a column's width; or why there are none."""
    if said is None or "unread" in said:
        return f"{'nodes unknown' if said is None else 'unread at ' + str(said['unread']):^22}"
    size = ["exact" if v["log10"] is None else f"{v['log10']:.2f}".replace("-", "−") for v in (said["largest"], said["mean"])]
    return "".join(f"{one:>8} " for one in size) + " " * 4


def command(args) -> int:
    try:
        answer = answered([Path(run).resolve() for run in args.runs], args.points, tuple(args.lognormal) if args.lognormal else None)
    except (Unread, ValueError) as e:
        raise SystemExit(str(e)) from None
    print(json.dumps(answer, ensure_ascii=False, indent=1) if args.json else "\n".join(table(answer)))
    return 0
