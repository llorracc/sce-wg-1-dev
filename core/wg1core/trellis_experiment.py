"""An experiment on a trellis folder: the runs it lists, made where they are missing, and what they show side by side. A TRIAL, the
`wg1core trellis-experiment` command.

    wg1core trellis-experiment <experiment.yml> [--bellman <checkout>] [--again <folder>] [--json]

**The file lists programs and never a setting.** An adapter holds its settings in its own code, and another setting is another
adapter. So an experiment says which toolkits are compared, each by its adapters from the coarsest to the finest, under which of
the trellis' parameterizations, and where the stored functions are set side by side:

    name: two-ways
    asks: Do two toolkits solve the household alike?
    trellis: trellis                                  # the trellis folder, from this file
    parameterizations: [baseline]
    solutions:                                        # a toolkit, or one's own code, and its adapters, the coarsest first
      one: [one-100-points, one-400-points]
      other: [other-100-points, other-400-points]
    compare:                                          # stored functions, every run asked at the same evenly spaced points
      "c[~]": {least: 0.5, top: 50.0, count: 200}

With --bellman the command makes each run that is not stored, as `trellis-solve` makes it, and asks Bellman's package of every run
whether it solves the trellis as the folder holds it now. With --again it makes each of them anew in another folder, and says how
nearly the stored numbers came out again. Without --bellman it reads what is stored, and says that this was not asked: a run of the
model as it was before somebody changed a parameter would pass. A run is found by what its record says, its adapter and its
parameterization, so its folder may have any name. One that failed is kept, and is made again once its folder is moved away.

**What is judged,** by rules that know no model; the exit status is theirs:
- each run is stored once and whole: its files are those its record names, and its programs are as they were. It converged, by its
  record, where the trellis folder asks for that;
- each toolkit's finest run holds against the theory (trellis_theory.py), asked again now, where the trellis folder asks for that. A
  coarser one is asked too, and what it fails is said and not held against it: a limit on accuracy is for the finest to meet. In the
  table a run that passed reads `holds`, and one of which nothing was asked but the rule before this one reads `whole`;
- along a toolkit's adapters each solution lies nearer the truth than the one before, as far as the truth is known: the check's own
  solution of the same problem on the run's own nodes, or the stage's own solution, which is next. From that the finest may lie no
  further than the last steps of the two. Where there is neither, the toolkit's finest solution stands in its place, which takes
  three adapters;
- any two toolkits agree: at their finest they differ by no more than the sum of what each moved in its last step, which is
  `within_own_convergence` of schemas/experiments.md. A toolkit with one adapter moved nothing that is known, and is not judged.
So let each adapter have at least twice the points of the one before it. A shorter step says too little of the error that is left.

**The stage's own solution.** Where the trellis folder asks for no check against the theory, and --bellman is given, the household's
problem is solved here from the lines of its stage as Bellman's package reads them (stage_lines.py), and that solution stands beside the
toolkits' as one more of them, held to the same rule. No toolkit made it, so a mistake that they all share shows, as in a file that
their adapters share. It reads one class of stages; of any other the command says why it is not read, and that is no fault of a run.

A difference is |x - y| as a share of the larger of |x| and |y|, and the largest at the points counts. That an error falls says that
a toolkit's runs converge; what they converge to is the theory's to say, or the stage's, or the other toolkits'.
"""

from __future__ import annotations

import contextlib
import itertools
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple

import numpy as np
import yaml

from . import VERSION, stage_lines, trellis, trellis_status, trellis_theory
from .trellis_theory import CONSUMPTION, HOLDS, Stored, Unread

ENTRIES = {"name": str, "asks": str, "trellis": str, "parameterizations": list, "solutions": dict, "compare": dict}
POINTS = ("least", "top", "count")
RUNS = trellis.SOLUTION.runs
ITS_OWN = "from_the_solution_on_its_own_"          # nodes, or chain: the check's distance that leaves out what the nodes cost
STAGE = "the stage's own equations"                # as a toolkit is named, among those that an experiment compares


class Listed(NamedTuple):
    """A run that an experiment lists, and whether its adapter is its toolkit's finest."""
    parameterization: str
    toolkit: str
    adapter: str
    finest: bool


# What is asked ---------------------------------------------------------------------------------------------------------

def read(path: Path) -> tuple[dict, Path]:
    """An experiment and its trellis folder, refused where the file holds another entry or names what the folder does not hold."""
    said = trellis.asked_in(path)
    if not isinstance(said, dict) or set(said) != set(ENTRIES) or any(not isinstance(said[k], t) or not said[k] for k, t in ENTRIES.items()):
        raise SystemExit(f"{path}: an experiment has these entries and no other: "
                         + ", ".join(f"{k} ({'a list' if t is list else 'a mapping' if t is dict else 'text'})" for k, t in ENTRIES.items()))
    folder = (path.parent / said["trellis"]).resolve()
    if not (folder / trellis.TRELLIS).is_file():
        raise SystemExit(f"{path}: {said['trellis']} holds no {trellis.TRELLIS}")
    for name in said["parameterizations"]:
        trellis.parameterization_of(folder, name)
    adapters = list(itertools.chain(*said["solutions"].values()))
    for name in adapters:
        trellis.program(folder, "adapter", name, trellis.SOLUTION, "")
    if len(set(adapters)) < len(adapters):
        raise SystemExit(f"{path}: an adapter is listed twice")
    for name, at in said["compare"].items():
        if not isinstance(at, dict) or set(at) != set(POINTS) or not at["least"] < at["top"] or type(at["count"]) is not int or at["count"] < 2:
            raise SystemExit(f"{path}: the points of {name} are given as least, top and count, evenly spaced")
    return said, folder


def listed(said: dict) -> list[Listed]:
    return [Listed(p, toolkit, adapter, adapter == names[-1])
            for p in said["parameterizations"] for toolkit, names in said["solutions"].items() for adapter in names]


# The runs --------------------------------------------------------------------------------------------------------------

def stored(folder: Path) -> dict[tuple, list]:
    """The stored solutions, each under the parameterization and the adapter that its record names."""
    held: dict[tuple, list] = {}
    for run in sorted(p for p in (folder / RUNS).glob("*") if p.is_dir()):
        row, wrong = trellis_status.read_run(folder, RUNS, run.name)
        held.setdefault((row["parameterization"], row["adapter"]), []).append((run, row, wrong))
    return held


def solve(args, folder: Path, one: Listed, out: Path) -> int:
    return trellis.cmd_trellis_solve(SimpleNamespace(
        trellis=folder, run=out.name, adapter=one.adapter, executor=None, parameterization=one.parameterization, out=out, replace=False,
        convergence=None, bellman=args.bellman, bellman_remote=args.bellman_remote, cpus=args.cpus, memory=args.memory,
        threads=args.threads, wall_seconds=args.wall_seconds))


def make(args, folder: Path, missing: list[Listed]) -> None:
    """Makes the runs that are missing. They are made outside the repository and moved in when all have been, so that no record says
    of a run that the tree held uncommitted changes when they were only the results of the runs before it."""
    several = len(trellis.parameterizations(folder)) > 1
    with tempfile.TemporaryDirectory(prefix="wg1-experiment-") as apart:
        try:
            for one in missing:
                solve(args, folder, one, Path(apart) / (f"{one.adapter}-{one.parameterization}" if several else one.adapter))
        finally:
            for run in sorted(Path(apart).iterdir()):
                if (folder / RUNS / run.name).exists():
                    raise SystemExit(f"{folder / RUNS / run.name} is there, and no record of this run: look at it, and move it away first")
                (folder / RUNS).mkdir(exist_ok=True)
                shutil.move(run, folder / RUNS / run.name)


def not_solving(folder: Path, checkout: str) -> dict[str, list[str]]:
    """The stored solutions that Bellman's package does not count as solving the trellis as it stands now, each with the reasons."""
    rows = trellis_status.asked([folder], checkout, None)["runs"]
    return {r["run"]: r["notes"] for r in rows if r["kind"] == RUNS and not r["reached"]}


def standing(one: Listed, held: dict, folder: Path, uncounted: dict[str, list[str]]) -> dict:
    """What a listed run's folder and record say, what the theory and Bellman's package say of it, and everything that is wrong with
    it."""
    found = held.get((one.parameterization, one.adapter), [])
    row = {**one._asdict(), "run": None, "whole": False, "converged": None, "theory": None, "off": None, "known_within": None,
           "from_the_true_solution": None, "notes": [], "wrong": []}
    if len(found) != 1:
        return row | {"wrong": [f"stored {len(found)} times: {', '.join(run.name for run, *_ in found)}" if found else "not stored"]}
    [(run, said, wrong)] = found
    if wrong or not (run / trellis.SOLVED).is_file() or not said["record"].startswith("valid"):
        return row | {"run": run, "wrong": [*wrong, *said["notes"], *reason(run)] or [f"it holds no {trellis.SOLVED} under a valid record"]}
    record = trellis.problem_in(yaml.safe_load((run / trellis.RECORD).read_text(encoding="utf-8")))
    test, asked = record.get("convergence"), trellis.theory_test_for(folder)
    wrong = [note for note in said["notes"] if note != trellis_status.UNCOMMITTED]
    if test and not test["converged"]:
        wrong.append("it did not converge")
    if run.name in uncounted:
        wrong.append(f"by Bellman's package it does not solve the trellis as it stands now: {'; '.join(uncounted[run.name])}")
    theory = against_the_theory(run, asked, folder) if asked else {}
    words = theory.pop("words", None)
    notes = [f"against the theory: {words}"] if asked and theory["theory"] != HOLDS else []
    return {**row, **theory, "run": run, "whole": True, "identifier": said["identifier"], "version": said["toolkit"],
            "converged": test and test["converged"], **({"wrong": wrong + notes} if one.finest else {"wrong": wrong, "notes": notes})}


def reason(run: Path) -> list[str]:
    """Why a run failed, in its executor's words, where that wrote a report of it."""
    try:
        return [str(yaml.safe_load((run / trellis.REPORT).read_text(encoding="utf-8"))["error"])]
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        return []


def against_the_theory(run: Path, test: dict, folder: Path) -> dict:
    """The verdict of the check as it stands today, in a word and in words; how far at most the run's consumption lies from the check's
    own solution on the run's own nodes, `off`, and within what that is known; and how far from the true one. Nothing is written."""
    try:
        answer = trellis_theory.asked_of(trellis.SOLUTION, run).hold(run, test["equations_within"], folder)
    except Unread as e:
        return {"theory": None, "words": f"refused: {e}"}
    said = {"theory": answer["verdict"], "words": trellis.theory_in_words({"test": test, **trellis_theory.in_short(answer, trellis.SOLUTION)})}
    distances = answer["distances"] or {}
    own = next((entry for name, entry in distances.items() if name.startswith(ITS_OWN) and entry), None)
    off, true = (held and float(max(held["functions"][CONSUMPTION][side]["share"] for side in ("above", "below")))
                 for held in (own, distances.get("from_the_true_solution")))
    return {**said, "off": off, "known_within": own and own["known_within"] or 0.0, "from_the_true_solution": true}


def from_the_stage(folder: Path, said: dict, checkout: str) -> dict[str, dict]:
    """Under each parameterization what the lines of the stage itself make of the household's choice, or why they are not read."""
    image = trellis_status.built(checkout)["image"]["id"]
    lines = trellis.ask(folder, image, {"lines": said["parameterizations"]}, trellis_status.CAPS)["lines"]
    out, reach = {}, max(at["top"] for at in said["compare"].values())
    for parameterization, held in zip(said["parameterizations"], lines):
        try:
            out[parameterization] = stage_lines.solution(held, reach)
        except Unread as e:
            out[parameterization] = {"not_read": str(e)}
    return out


# Side by side ----------------------------------------------------------------------------------------------------------

def values(run: Path, name: str, at: dict) -> dict:
    """A stored function at the points, wherever on the trellis it stands."""
    periods = json.loads((run / trellis.SOLVED).read_text(encoding="utf-8"))["periods"]
    found = [stage["functions"][name] for period in periods for stage in period["stages"].values() if name in stage["functions"]]
    if len(found) != 1:
        raise Unread(f"{run.name} stores {name} {len(found)} times")
    return at_points(name, found[0], at)


def at_points(name: str, held: dict, at: dict) -> dict:
    """A function at the points, and the last point it has itself: a pair for each value of its second argument, if it has one."""
    points = np.linspace(at["least"], at["top"], at["count"])
    parts = {float(f"{part[held['given']]:.9g}"): part for part in held["each"]} if "given" in held else {None: held}
    functions = {given: Stored(name, part) for given, part in parts.items()}
    return {given: (f(points), float(f.x[-1])) for given, f in functions.items()}


def difference(one: dict, other: dict, at: dict) -> dict:
    """The largest difference between two runs at the points where both are defined, where it is, and whether that is beyond the last
    point that each run has, where its file says how it goes on."""
    if set(one) != set(other):
        raise Unread("the two runs store it at other values of its second argument")
    points, largest = np.linspace(at["least"], at["top"], at["count"]), {"share": -1.0}
    for given, (x, its_last) in one.items():
        y, the_other_s = other[given]
        with np.errstate(divide="ignore", invalid="ignore"):
            share = np.where(x == y, 0.0, np.abs(x - y) / np.maximum(np.abs(x), np.abs(y)))
        if not np.all(np.isnan(share)) and np.nanmax(share) > largest["share"]:
            i = int(np.nanargmax(share))
            largest = {"share": float(share[i]), "at": float(points[i]), **({} if given is None else {"given": given}),
                       "beyond": [bool(points[i] > last) for last in (its_last, the_other_s)]}
    if largest["share"] < 0:
        raise Unread("the two runs are defined together at none of the points")
    return largest


def nearer(rows: list[dict], left: float, apart, truth: str) -> dict:
    """Whether each run of a toolkit lies nearer the truth than the one before it, and the last within `left` of it. `apart` gives the
    difference of two runs."""
    off, within = [r["off"] for r in rows], [r["known_within"] for r in rows]
    if None not in off:
        falls = [later < earlier or later <= known for earlier, later, known in zip(off, off[1:], within[1:])]
        return {"from": truth, "off": off, "holds": all(falls) and bool(off[-1] <= left) if falls else None}
    off = [apart(r, rows[-1]) for r in rows[:-1]]
    return {"from": "its finest", "off": off, "holds": all(b < a for a, b in itertools.pairwise(off)) if len(off) > 1 else None}


def compared(said: dict, rows: list[dict], stage: dict[str, dict]) -> tuple[list[dict], list[dict]]:
    """Each toolkit's runs along its adapters, and each pair of toolkits at their finest, for every function the experiment compares. A
    toolkit that lacks a run, or a file of one, is left out. Where the stage's own solution is there (`stage`), it is one of the pairs,
    and each run's row is given how far it lies from that."""
    ladders, pairs = [], []
    for parameterization, (name, at) in itertools.product(said["parameterizations"], said["compare"].items()):
        held: dict[Path | str, dict] = {}

        def apart(a: dict, b: dict) -> dict:
            for run in (a["run"], b["run"]):
                if run not in held:
                    held[run] = values(run, name, at)
            return difference(held[a["run"]], held[b["run"]], at)

        whole = {}
        for toolkit in said["solutions"]:
            runs = [r for r in rows if (r["parameterization"], r["toolkit"]) == (parameterization, toolkit)]
            if all(r["whole"] for r in runs):
                whole[toolkit] = runs
        what = {"parameterization": parameterization, "function": name}
        own, moved, truth = stage.get(parameterization, {}), {}, "the same problem's solution on the run's own nodes"
        if own.get("choice") == name:
            held.update({solved: at_points(name, solution, at) for solved, solution in zip(("once", "again"), own["solutions"])})
            once, twice = {"run": "once"}, {"run": "again"}
            own["moved_last"] = moved[STAGE] = apart(once, twice)["share"]
            for row in itertools.chain(*whole.values()):
                off = apart(row, twice)["share"]
                row.update(off=off, known_within=moved[STAGE], from_the_true_solution=off)
            truth = f"the solution of {STAGE}"
        for toolkit, runs in whole.items():
            moved[toolkit] = apart(runs[-2], runs[-1])["share"] if len(runs) > 1 else None
            left = moved[toolkit] + moved[STAGE] if STAGE in moved and len(runs) > 1 else math.inf  # the check measures at its own points
            ladders.append({**what, "toolkit": toolkit, "adapters": [r["adapter"] for r in runs], "moved_last": moved[toolkit],
                            **nearer(runs, left, lambda a, b: apart(a, b)["share"], truth)})
        if STAGE in moved:
            whole[STAGE] = [once, twice]
        for a, b in itertools.combinations(whole, 2):
            largest, known = apart(whole[a][-1], whole[b][-1]), None not in (moved[a], moved[b])
            largest["beyond"] = [toolkit for toolkit, beyond in zip((a, b), largest["beyond"]) if beyond]
            pairs.append({**what, "toolkits": [a, b], **largest, "moved": [moved[a], moved[b]],
                          "holds": largest["share"] <= moved[a] + moved[b] if known else None})
    return ladders, pairs


# Again -----------------------------------------------------------------------------------------------------------------

def furthest(one, other) -> float:
    """The largest difference between two files' numbers, each list's as a share of its largest; infinite where they differ in more."""
    if isinstance(one, dict) and isinstance(other, dict) and one.keys() == other.keys():
        return max((furthest(one[k], other[k]) for k in one), default=0.0)
    if isinstance(one, list) and isinstance(other, list) and len(one) == len(other):
        if one and all(type(x) in (int, float) for x in [*one, *other]):
            x, y = np.array(one, dtype=float), np.array(other, dtype=float)
            return 0.0 if np.array_equal(x, y) else float(np.max(np.abs(x - y)) / max(np.max(np.abs(x)), np.max(np.abs(y))))
        return max(map(furthest, one, other), default=0.0)
    return 0.0 if one == other else math.inf


def again(args, folder: Path, rows: list[dict]) -> None:
    """Makes every stored run anew, each in a folder of its name under the one given, and adds to its row how nearly its numbers came out
    again. They are asked to within the tolerance of the trellis folder's own test of convergence, where it keeps one."""
    tolerance = (trellis.test_for(folder, None) or {}).get("tolerance")
    for row in (r for r in rows if r["run"]):
        out = Path(args.again).resolve() / row["run"].name
        code = solve(args, folder, Listed(*(row[k] for k in Listed._fields)), out)
        numbers = [json.loads((run / trellis.SOLVED).read_text(encoding="utf-8")) for run in (row["run"], out) if (run / trellis.SOLVED).is_file()]
        row["again"] = furthest(*numbers) if len(numbers) == 2 else None
        if code or row["again"] is None or (tolerance is not None and row["again"] > tolerance):
            row["wrong"].append("made again, it did not run through" if code or row["again"] is None else
                                f"made again, its numbers differ by {row['again']:.1e}")


# The command -----------------------------------------------------------------------------------------------------------

def table(answer: dict) -> list[str]:
    word, share = {True: "holds", False: "FAILS", None: "  ?  "}, lambda x: "?" if x is None else f"{x:.2g}"
    out, wide = [f"{answer['name']}: {answer['asks']}"], max(len(r["adapter"]) for r in answer["runs"])
    for p in answer["parameterizations"]:
        out += ["", f"{p}, of the trellis folder {answer['trellis']}: each run, and how far its consumption lies at most from the solution of the",
                "same problem on the run's own nodes, and from the true one"]
        for r in (r for r in answer["runs"] if r["parameterization"] == p):
            came = f", made again within {share(r['again'])}" if "again" in r else ""
            stands = word[False] if r["wrong"] else word[None] if r["notes"] else word[True] if r["theory"] else "whole"
            out.append("; ".join([f"  {stands}  {r['adapter']:{wide}s}  {share(r['off']):>8s}  {share(r['from_the_true_solution']):>8s}  "
                                  f"{r.get('version') or r['toolkit']}{came}", *r["wrong"], *r["notes"]]))
        if p in answer["from_the_stage"]:
            own = answer["from_the_stage"][p]
            out.append(f"  {word[None]}  {STAGE} are not solved here: {own['not_read']}" if "not_read" in own else
                       f"         {STAGE}, solved here: {own['kept']} is kept, at least {own['least']:.6g}; on twice the points, which reach "
                       f"twice as far, {own['choice']} moves by {share(own.get('moved_last'))}")
        for x in (x for x in answer["ladders"] if x["parameterization"] == p):
            out.append(f"  {word[x['holds']]}  {x['toolkit']}, {x['function']}: from {x['from']}, {', then '.join(map(share, x['off'])) or '?'}")
        for x in (x for x in answer["pairs"] if x["parameterization"] == p):
            where = (f"at {x['at']:.4g}" + (f" and {x['given']:.4g}" if "given" in x else "")
                     + (f", beyond the last point of {' and of '.join(x['beyond'])}" if x["beyond"] else ""))
            out.append(f"  {word[x['holds']]}  {' and '.join(x['toolkits'])}, {x['function']}: apart by at most {share(x['share'])}, {where}; "
                       f"their last steps moved them {' and '.join(map(share, x['moved']))}")
    return out + ([] if answer["asked_of_bellman"] else ["", "Whether each run is of the trellis as it stands now was not asked, which takes "
                                                             "--bellman."])


def command(args) -> int:
    said, folder = read(Path(args.experiment).resolve())
    if args.again and not args.bellman:
        raise SystemExit("--again makes runs, which takes --bellman, a checkout of Bellman")
    with contextlib.redirect_stdout(sys.stderr):                   # what the runs say of themselves is no part of the answer
        held = stored(folder)
        missing = [one for one in listed(said) if not held.get((one.parameterization, one.adapter))]
        if args.bellman and missing:
            make(args, folder, missing)
            held = stored(folder)
        uncounted = not_solving(folder, args.bellman) if args.bellman else {}
        rows = [standing(one, held, folder, uncounted) for one in listed(said)]
        if args.again:
            again(args, folder, rows)
        stage = from_the_stage(folder, said, args.bellman) if args.bellman and not trellis.theory_test_for(folder) else {}
        try:
            ladders, pairs = compared(said, rows, stage)
        except Unread as e:
            raise SystemExit(f"{args.experiment}: {e}") from None
    answer = {**{k: said[k] for k in ("name", "asks", "trellis", "parameterizations")}, "core_version": VERSION, "asked_of_bellman": bool(args.bellman),
              "from_the_stage": {p: {k: v for k, v in own.items() if k != "solutions"} for p, own in stage.items()},
              "runs": [{**r, "run": r["run"] and r["run"].name} for r in rows], "ladders": ladders, "pairs": pairs}
    print(json.dumps(answer, ensure_ascii=False, indent=1) if args.json else "\n".join(table(answer)))
    return int(any(r["wrong"] for r in rows) or any(x["holds"] is False for x in ladders + pairs))
