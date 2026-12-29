"""An experiment on a trellis folder: the runs it lists, made where they are missing, and what they show side by side. A TRIAL, the
`wg1core trellis-experiment` command.

    wg1core trellis-experiment <experiment.yml> [--bellman <checkout>] [--again <folder>] [--json]

**The file lists programs and never a setting.** An adapter holds its settings in its own code, and another setting is another
adapter. So an experiment says which toolkits are compared, each by its adapters from the coarsest to the finest, and under which of
the trellis' parameterizations:

    name: two-ways
    asks: Do two toolkits solve the household alike?
    trellis: trellis                                  # the trellis folder, from this file
    parameterizations: [baseline]
    solutions:                                        # a toolkit, or one's own code, and its adapters, the coarsest first
      one: [one-100-points, one-200-points, one-400-points]
      other: [other-100-points, other-200-points, other-400-points]

With --bellman the command makes each run that is not stored, as `trellis-solve` makes it, and asks Bellman's package of every run
whether it solves the trellis as the folder holds it now. With --again it makes each of them anew in another folder, and says how
nearly the stored numbers came out again. Without --bellman it reads what is stored, and says that this was not asked: runs made
before somebody changed a parameter would pass, if all of them were. A run is found by what its record says, its adapter and its
parameterization, so its folder may have any name. One that failed is kept, and is made again once its folder is moved away.

**What is judged;** the exit status says whether all of it holds:
- each run is stored once and whole: its files are those its record names, and its programs are as they were. It solved the same problem
  as the others, with other settings than any of them, and it converged, by its record, where the trellis folder asks for that;
- each toolkit's finest run holds against the theory (trellis_theory.py), asked again now, where the trellis folder asks for that. A
  coarser one is asked too, and what it fails is said and not held against it: a limit on accuracy is for the finest to meet. In the
  table a run that passed reads `holds`, and one of which nothing was asked but the rule before this one reads `whole`;
- each toolkit's runs go steadily to a limit, which is its answer, and any two answers are the same, by the rule of trellis_answers.py.
  What is compared is one number that the model gives a meaning: the assets that a household expects to keep where the model has such a
  target, and else what its population holds on average at the given prices. The core's own solution is one of the answers where the core
  can find it, so a mistake that every toolkit makes shows too, as in a file that their adapters share.
So give each toolkit three adapters or more, each with twice the points of the one before it. With fewer, nothing shows how far they
still have to go, and the answer is `?`, which is no fault and no agreement.

**By how much two rules differ at most is printed and judges nothing.** It says where to look.

**A model that the core knows only by the lines of its stage** (stage_lines.py) needs these from Bellman's package. The command asks for
them where it is given --bellman, and keeps them in the trellis folder, in `stage-lines.json`, under the hash of the problem that they are
of. So whoever has the stored runs, and no Bellman, can judge them too. Of a model that the core can't read, the command says why, and
prints by how much each stored function differs.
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

from . import VERSION, trellis, trellis_answers, trellis_status, trellis_theory
from .trellis_answers import OWN, TWICE
from .trellis_theory import HOLDS, Unread

ENTRIES = {"name": str, "asks": str, "trellis": str, "parameterizations": list, "solutions": dict}
RUNS = trellis.SOLUTION.runs
LINES = "stage-lines.json"                         # the lines of the trellis folder's stage, by the hash of the problem that they are of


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
    it. One that is `whole` can be set beside others."""
    found = held.get((one.parameterization, one.adapter), [])
    row = {**one._asdict(), "run": None, "whole": False, "converged": None, "theory": None, "found": None, "off": None, "notes": [], "wrong": []}
    if len(found) != 1:
        return row | {"wrong": [f"stored {len(found)} times: {', '.join(run.name for run, *_ in found)}" if found else "not stored"]}
    [(run, said, wrong)] = found
    if wrong or not (run / trellis.SOLVED).is_file() or not said["record"].startswith("valid"):
        return row | {"run": run, "wrong": [*wrong, *said["notes"], *reason(run)] or [f"it holds no {trellis.SOLVED} under a valid record"]}
    try:
        trellis_answers.functions_of(run)
    except Unread as e:
        return row | {"run": run, "wrong": [str(e)]}
    record = trellis.problem_in(yaml.safe_load((run / trellis.RECORD).read_text(encoding="utf-8")))
    digests = json.loads((run / trellis.PROBLEM).read_text(encoding="utf-8"))["digests"]
    test, asked = record.get("convergence"), trellis.theory_test_for(folder)
    wrong = [note for note in said["notes"] if note != trellis_status.UNCOMMITTED]
    if test and not test["converged"]:
        wrong.append("it did not converge")
    if run.name in uncounted:
        wrong.append(f"by Bellman's package it does not solve the trellis as it stands now: {'; '.join(uncounted[run.name])}")
    word, words = against_the_theory(run, asked, folder) if asked else (None, None)
    notes = [f"against the theory: {words}"] if asked and word != HOLDS else []
    return {**row, "theory": word, "run": run, "whole": run.name not in uncounted, "identifier": said["identifier"], "version": said["toolkit"],
            "problem": digests["problem_sha256"], "settings": digests["settings_sha256"], "converged": test and test["converged"],
            **({"wrong": wrong + notes} if one.finest else {"wrong": wrong, "notes": notes})}


def beside_each_other(rows: list[dict]) -> None:
    """What is wrong with a run beside the others of its parameterization: it solved another problem than the first of them, or was given
    the same settings as one before it, as where an adapter was copied and its number stayed."""
    first, given = {}, {}
    for r in (r for r in rows if r["whole"]):
        before, same = first.setdefault(r["parameterization"], r), given.setdefault((r["parameterization"], r["settings"]), r)
        if r["problem"] != before["problem"]:
            r["wrong"].append(f"it solved another problem than {before['adapter']}")
        elif r is not same:
            r["wrong"].append(f"it was given the same settings as {same['adapter']}")
        else:
            continue
        r["whole"] = False


def reason(run: Path) -> list[str]:
    """Why a run failed, in its executor's words, where that wrote a report of it."""
    try:
        return [str(yaml.safe_load((run / trellis.REPORT).read_text(encoding="utf-8"))["error"])]
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        return []


def against_the_theory(run: Path, test: dict, folder: Path) -> tuple[str | None, str]:
    """The verdict of the check as it stands today, in a word and in words. Nothing is written."""
    try:
        answer = trellis_theory.asked_of(trellis.SOLUTION, run).hold(run, test["equations_within"], folder)
    except Unread as e:
        return None, f"refused: {e}"
    return answer["verdict"], trellis.theory_in_words({"test": test, **trellis_theory.in_short(answer, trellis.SOLUTION)})


# Side by side ----------------------------------------------------------------------------------------------------------

def lines_of(folder: Path, parameterization: str, problem: str, checkout: str | None) -> dict:
    """The lines of the folder's stage, as Bellman's package reads them: asked for where there is a checkout, and kept, and else those that
    are kept of this problem."""
    kept = folder / LINES
    held = json.loads(kept.read_text(encoding="utf-8")) if kept.is_file() else {}
    if checkout:
        [now] = trellis.ask(folder, trellis_status.built(checkout)["image"]["id"], {"lines": [parameterization]}, trellis_status.CAPS)["lines"]
        if held.get(problem) != now:
            held[problem] = now
            kept.write_text(json.dumps(held, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    if problem not in held:
        raise Unread(f"{LINES} holds none of this problem, and there is no --bellman to ask for them")
    return held[problem]


def compared(said: dict, folder: Path, rows: list[dict], checkout: str | None) -> tuple[dict, list[dict], list[dict]]:
    """Under each parameterization what judges, or why nothing does; each toolkit's runs along its adapters; and any two answers. A toolkit
    that lacks a run, or has one that can't be set beside the others, is left out. Each run's row is given what was found of it."""
    judged, ladders, pairs = {}, [], []
    for p in said["parameterizations"]:
        runs = {toolkit: [r for r in rows if (r["parameterization"], r["toolkit"]) == (p, toolkit)] for toolkit in said["solutions"]}
        whole = {toolkit: its for toolkit, its in runs.items() if all(r["whole"] for r in its)}
        if not whole:
            judged[p] = {"by": None, "why_not": "no toolkit has every run that is listed"}
            continue
        of = {r["adapter"]: r for r in itertools.chain(*whole.values())}
        try:
            got = trellis_answers.answers({name: r["run"] for name, r in of.items()}, folder,
                                          lambda p=p, r=next(iter(of.values())): lines_of(folder, p, r["problem"], checkout))
        except Unread as e:
            judged[p] = {"by": None, "why_not": str(e)}
            finest = {toolkit: trellis_answers.functions_of(its[-1]["run"]) for toolkit, its in whole.items()}
            for a, b in itertools.combinations(finest, 2):
                pairs.append({"parameterization": p, "toolkits": [a, b], "apart": None, "allowed": None, "holds": None,
                              "furthest": {name: trellis_answers.furthest(one, finest[b][name]) for name, one in finest[a].items() if name in finest[b]}})
            continue
        own = got.chosen.get(TWICE[1])
        judged[p] = {"by": got.by, "own": got.own, "own_found": [got.found[name][1] for name in TWICE] if own else None}
        for name, r in of.items():
            r["found"], far = got.found[name][1], own and trellis_answers.furthest(got.chosen[name], own, got.up_to)
            r["off"] = far and far["share"]
            if name in got.why:                                    # where households have no end, the answers beside it say whether that is so
                r["wrong" if r["finest"] and math.isnan(r["found"]) else "notes"].append(got.why[name])
        ends, last = {}, {}
        for toolkit, its in whole.items():
            ends[toolkit], last[toolkit] = trellis_answers.limit([got.found[r["adapter"]] for r in its]), got.chosen[its[-1]["adapter"]]
            ladders.append({"parameterization": p, "toolkit": toolkit, "adapters": [r["adapter"] for r in its],
                            **dict(zip(("limit", "within", "holds"), ends[toolkit]))})
        if own:
            ends[OWN], last[OWN] = trellis_answers.known([got.found[name] for name in TWICE]), own
        for a, b in itertools.combinations(ends, 2):
            pairs.append({"parameterization": p, "toolkits": [a, b], **trellis_answers.same(ends[a], ends[b]),
                          "furthest": {got.choice: trellis_answers.furthest(last[a], last[b], got.up_to)}})
    return judged, ladders, pairs


# Again -----------------------------------------------------------------------------------------------------------------

def difference(one, other) -> float:
    """The largest difference between two files' numbers, each list's as a share of its largest; infinite where they differ in more."""
    if isinstance(one, dict) and isinstance(other, dict) and one.keys() == other.keys():
        return max((difference(one[k], other[k]) for k in one), default=0.0)
    if isinstance(one, list) and isinstance(other, list) and len(one) == len(other):
        if one and all(type(x) in (int, float) for x in [*one, *other]):
            x, y = np.array(one, dtype=float), np.array(other, dtype=float)
            return 0.0 if np.array_equal(x, y) else float(np.max(np.abs(x - y)) / max(np.max(np.abs(x)), np.max(np.abs(y))))
        return max(map(difference, one, other), default=0.0)
    return 0.0 if one == other else math.inf


def again(args, folder: Path, rows: list[dict]) -> None:
    """Makes every stored run anew, each in a folder of its name under the one given, and adds to its row how nearly its numbers came out
    again. They are asked to within the tolerance of the trellis folder's own test of convergence, where it keeps one."""
    tolerance = (trellis.test_for(folder, None) or {}).get("tolerance")
    for row in (r for r in rows if r["run"]):
        out = Path(args.again).resolve() / row["run"].name
        code = solve(args, folder, Listed(*(row[k] for k in Listed._fields)), out)
        numbers = [json.loads((run / trellis.SOLVED).read_text(encoding="utf-8")) for run in (row["run"], out) if (run / trellis.SOLVED).is_file()]
        row["again"] = difference(*numbers) if len(numbers) == 2 else None
        if code or row["again"] is None or (tolerance is not None and row["again"] > tolerance):
            row["wrong"].append("made again, it did not run through" if code or row["again"] is None else
                                f"made again, its numbers differ by {row['again']:.1e}")


# The command -----------------------------------------------------------------------------------------------------------

def plain(x):
    """An answer as JSON holds it: a run by its folder's name, and no number for one that is infinite or none."""
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return x.name if isinstance(x, Path) else None if isinstance(x, float) and not math.isfinite(x) else x


def table(answer: dict) -> list[str]:
    word = {True: "holds", False: "FAILS", None: "  ?  "}
    out, wide = [f"{answer['name']}: {answer['asks']}"], max(len(r["adapter"]) for r in answer["runs"])

    def number(x, digits=2):
        return "?" if x is None else f"{x:.{digits}g}"

    def places(furthest):
        return "; ".join(f"{name} differs by at most {far['share']:.2g} of it, at {far['at']:.4g}" + (f" given {far['given']:.4g}" if "given" in far else "")
                         if far else f"{name} is nowhere asked of both" for name, far in furthest.items())
    for p in answer["parameterizations"]:
        judged = answer["judged"][p]
        out += ["", f"{p}, of the trellis folder {answer['trellis']}", *(
            [f"  What judges: {judged['by']}. Beside each run stand that number, and by how much at most",
             f"  what it chooses differs, as a share of it, from {OWN}, where the households are."] if judged["by"] else
            [f"  Nothing judges its runs beside each other: {judged['why_not']}."])]
        for r in (r for r in answer["runs"] if r["parameterization"] == p):
            came = f", made again within {number(r['again'])}" if "again" in r else ""
            stands = word[False] if r["wrong"] else word[None] if r["notes"] else word[True] if r["theory"] else "whole"
            out.append("; ".join([f"  {stands}  {r['adapter']:{wide}s}  {number(r['found'], 7):>10s}  {number(r['off']):>8s}  "
                                  f"{r.get('version') or r['toolkit']}{came}", *r["wrong"], *r["notes"]]))
        if judged["by"]:
            out.append(f"         {OWN}: {judged['own']}" + (f", {number(judged['own_found'][0], 7)}, and found more exactly "
                                                              f"{number(judged['own_found'][1], 7)}" if judged["own_found"] else ""))
        for x in (x for x in answer["ladders"] if x["parameterization"] == p):
            out.append(f"  {word[x['holds']]}  {x['toolkit']} " + (
                f"goes to {number(x['limit'], 7)}, within {number(x['within'])}" if x["holds"] else
                "does not go steadily to a limit" if x["holds"] is False else "has too few runs that give such a number to show a limit"))
        for x in (x for x in answer["pairs"] if x["parameterization"] == p):
            apart = ("" if not judged["by"] else f"apart by {number(x['apart'])}, and {number(x['allowed'])} is allowed; " if x["apart"] is not None else
                     "not both give such a number; " if x["holds"] is None else "the households of one alone save without end; ")
            out.append(f"  {word[x['holds']]}  {' and '.join(x['toolkits'])}: {apart}{places(x['furthest'])}")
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
        beside_each_other(rows)
        if args.again:
            again(args, folder, rows)
        judged, ladders, pairs = compared(said, folder, rows, args.bellman)
    answer = plain({**{k: said[k] for k in ("name", "asks", "trellis", "parameterizations")}, "core_version": VERSION,
                    "asked_of_bellman": bool(args.bellman), "judged": judged, "runs": rows, "ladders": ladders, "pairs": pairs})
    print(json.dumps(answer, ensure_ascii=False, indent=1) if args.json else "\n".join(table(answer)))
    return int(any(r["wrong"] for r in rows) or any(x["holds"] is False for x in ladders + pairs))
