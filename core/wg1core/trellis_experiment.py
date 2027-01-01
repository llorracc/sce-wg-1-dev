"""An experiment: a table of runs of one model, made where they are missing, and what they show side by side. A TRIAL, the `wg1core
trellis-experiment` command.

    wg1core trellis-experiment <the experiment's folder> [--bellman <checkout>] [--again <folder>] [--json]
    wg1core trellis-experiment <the experiment's folder> --bring-back [--json]

**What stands where.** A model is stated once, a toolkit's executor is kept once, and each experiment has a folder of its own:

    model/                      trellis.yml, with the stage files and the methods files that it names, and what is asked of every run:
                                the test of a stationary period, and theory-check.yml
    executors/<name>/
    experiments/<experiment>/   experiment.yml, which is its table, and adapters/<name>/; and what the command writes: runs/<run>/solution/,
                                runs/<run>/simulation/, report.md, and what brings the runs back, executors/<name>/ and Dockerfile

A repository with more than one model keeps each in models/<name>/, and has no model/. An experiment's table names its model by a path.

Bellman's package reads a trellis folder, which holds all of these in places of its own. The command shows it one that is made of links to
them, for as long as it takes, so that nothing is copied and no file says the same twice.

**Each run has a name and five columns:** the parameterization under which the model is solved; the methods file and the adapter by which it
is solved; and, where the run simulates too, the methods file and the adapter by which it does that. A column that is the same for every run
stands once, under `fixed`, so that the runs show what is tried:

    name: who-solves-and-who-simulates                 # the folder's name
    asks: Does it matter which toolkit solves, and which simulates?
    model: ../../model                                 # from this file
    executors: ../../executors
    fixed:
      parameterization: baseline                       # a name in trellis.yml
      methods_sol: egm                                 # another, where trellis.yml gives its methods files names
    runs:
      one-few: {adapter_sol: one-100-points}           # it solves, and simulates nothing
      one-more: {adapter_sol: one-200-points, made_from: one-few}
      one-many: {adapter_sol: one-400-points, made_from: one-more}
      one-then-other: {adapter_sol: one-400-points, adapter_sim: other-panel}
    ladders:                                           # runs whose solutions differ by the number of points alone, the coarsest first
      one: [one-few, one-more, one-many]

Every column that a run has is stated, so what an experiment holds fixed can be read in its file. **It names programs and never a
setting:** an adapter holds its settings in its own code, and another setting is another adapter. A run may say too which one it was
`made_from`. No run's identifier covers that. Where it is a run of this experiment, the command says in what the two differ: in their
programs, in their routines, and, of a routine that both used, in the settings.

**The runs that are missing are made** where --bellman is given, as `trellis-solve` and `trellis-simulate` make them: first the solutions,
and then the simulations, all outside the repository, and moved into it at the end. So no record says that the tree held uncommitted changes
when those were only the runs before it. Runs with the same first three columns share one solution, which stands in the folder of the first,
and each simulation starts from such a one: its record names it by its hash. A run that failed is kept, and is made again once its folder is
moved away. With --again every stored run is made anew in another folder, and the command says how nearly the stored numbers came out again.

**Each experiment keeps what brings its runs back** (trellis_kept.py): a copy of every executor that made one, as it ran, and a Dockerfile with a
stage for each. The command writes them beside the runs when it has made these. From then on the runs are held to that copy, whatever becomes of
the executor in the repository, and a run by one that is no longer the same is refused. With --bring-back the command starts each executor from
there on each run's problem.json alone, with no adapter and no package of Bellman's, and says whether the stored files come out again.

**Bellman's package is asked of each run** whether it is of the model as it stands now, and what status it gives the trellis. Without --bellman
the command reads what is stored, and says that it did not ask. It writes report.md, which holds what it prints, only where it did.

**What is judged;** the exit status says whether all of it holds:
- a run is stored whole: its files are those that its record names, its programs are as they were, and it is what its columns say. Its
  solution converged, by its record, where the model's folder asks for that. And what brings it back is there;
- what runs are said to have in common is the same, by the hashes of what they were made of: the model, the values of a parameterization, the
  methods files of a name, and an adapter with its executor. The report lists these hashes;
- a run holds against the theory, asked again now, where the model's folder asks for that. Of a run from which a ladder goes on, what its
  numbers fail is said and not held against it: a limit on accuracy is for the last one to meet. Of a simulation, a line that the check
  can't judge is no fault either, as where its households have weights of their own. In the table a run that passed reads `holds`, one of
  which something is not known `?`, and one of which no theory was asked `whole`;
- each ladder goes steadily to a limit, which is its toolkit's answer, and any two answers are the same, by the rule of trellis_answers.py.
  What is compared is one number that the model gives a meaning, found from each solution by one program: the assets that a household
  expects to keep where the model has such a target, and else what its population holds on average at the given prices. The core's own
  solution is one of the answers where the core can find it, so a mistake that every toolkit makes shows too, as in a file that their
  adapters share.
So give each toolkit three runs or more, each with twice the points of the one before it. With fewer, nothing shows how far they still
have to go, and the answer is `?`, which is no fault and no agreement.

**Where the core knows the true solution exactly,** as of a household with perfect foresight, each run is set beside that and beside no
other run, and nothing is asked of the ladders. The report says how far each is from the truth, and that judges nothing.

**Three things are printed and judge nothing.** By how much two solutions differ at most says where to look. What the households of a run's
own simulation hold on average has the same number beside it for three other populations, found by one program without the run's points or
draws: of those who follow the run's stored rule, of those who follow the core's own solution, and, where the core knows it, of those who
follow the true one and face the shocks' own distributions. A household counts in them as it does in the run. So each step from one number
to the next has one cause: the simulation, the solution, and how few values the shocks have. And how many periods a run's routine solved
until it stopped is the executor's to say, in its report, under `run`: `periods_solved`, and `periods_beyond` where it then solved more and
stored the last of them. Of a run whose report has no `periods_solved` it is not known.

**A model that the core knows only by the lines of its stage** (stage_lines.py) needs these from Bellman's package. The command asks for
them where it is given --bellman, and keeps them in the experiment's folder, in `stage-lines.json`, under the hash of the problem that they
are of. So whoever has the stored runs, and no Bellman, can judge them too. Of a model that the core can't read, the command says why, and
prints by how much each stored function differs.
"""

from __future__ import annotations

import contextlib
import itertools
import json
import math
import re
import shutil
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple

import numpy as np
import yaml

from . import VERSION, canonical, trellis, trellis_answers, trellis_kept, trellis_sample, trellis_status, trellis_theory
from .status import counted
from .trellis import SIMULATION, SOLUTION
from .trellis_answers import OWN, TWICE
from .trellis_kept import DOCKERFILE, EXECUTORS, RESULTS, difference
from .trellis_theory import FAILS, HOLDS, OPEN, Unread

FILE, RUNS, REPORT = "experiment.yml", "runs", "report.md"
LINES = "stage-lines.json"                         # the lines of the model's stage, by the hash of the problem that they are of
ENTRIES = {"name": str, "asks": str, "model": str, "executors": str, "fixed": dict, "runs": dict, "ladders": dict}
MAY_LACK = {"fixed", "ladders"}
COLUMNS = ("parameterization", "methods_sol", "adapter_sol", "methods_sim", "adapter_sim")
PARTS = {SOLUTION: ("methods_sol", "adapter_sol", "executor_sol"), SIMULATION: ("methods_sim", "adapter_sim", "executor_sim")}
MEANS = ("mean", "rule_mean", "own_mean", "true_mean")   # of a simulation: in the run; and by one program under its rule, the core's own, and the true one
BY_INCOME = "permanent-income-neutral"             # the measure under which a household counts by its permanent income, and not as one
NO_MODEL = {"adapters", EXECUTORS, SOLUTION.runs, SIMULATION.runs}       # what a trellis folder holds beside its model
LACKING, CHANGED = "not stored", "its executor has changed since the run"


class Refused(ValueError):
    """What is wrong with an experiment's file."""


class Run(NamedTuple):
    """A run as the table lists it."""
    name: str
    parameterization: str
    methods_sol: str | None
    adapter_sol: str
    methods_sim: str | None
    adapter_sim: str | None
    made_from: str | None


class Experiment(NamedTuple):
    said: dict
    folder: Path
    model: Path
    executors: Path
    runs: dict[str, Run]
    ladders: dict[str, list[str]]
    coarser: set[str]                              # the runs from which a ladder goes on, and with which none ends

    def place(self, kind: trellis.Kind, name: str) -> Path:
        return self.folder / RUNS / name / kind.name

    def start(self, run: Run) -> str:
        """The run in whose folder the solution of this one is: of those with the same first three columns the first that holds one,
        and otherwise the first."""
        alike = [other.name for other in self.runs.values() if other[1:4] == run[1:4]]
        return next((name for name in alike if self.place(SOLUTION, name).is_dir()), alike[0])

    def parts(self) -> list[tuple[trellis.Kind, Run]]:
        """What the listed runs are made of, each once: their solutions, and then their simulations."""
        return [*((SOLUTION, self.runs[name]) for name in dict.fromkeys(map(self.start, self.runs.values()))),
                *((SIMULATION, run) for run in self.runs.values() if run.adapter_sim)]


# What is asked ---------------------------------------------------------------------------------------------------------

def read(path: Path) -> Experiment:
    """An experiment, refused where its file holds another entry, leaves a column out, or names what is not there."""
    folder = path if path.is_dir() else path.parent
    if not (folder / FILE).is_file():
        raise SystemExit(f"{path}: no experiment is here, since it holds no {FILE}")
    said = trellis.asked_in(folder / FILE)
    try:
        if isinstance(said, dict) and {"trellis", "solutions"} & set(said):
            raise Refused("this is the form of before core 0.28.0. Now an experiment has a folder of its own, with its adapters and its runs, says "
                          "where its `model` and its `executors` are, and lists each run under `runs`, by a name and with its columns")
        if not isinstance(said, dict) or set(said) - set(ENTRIES) or any(
                not isinstance(said.get(k), kind) or not said[k] for k, kind in ENTRIES.items() if k in said or k not in MAY_LACK):
            raise Refused("an experiment has a name, what it asks, and its model and its executors, which are folders (all text), and runs (a mapping); "
                          "it can have fixed and ladders (mappings), and has no other entry")
        if said["name"] != folder.name:
            raise Refused(f"its name is {said['name']}, and its folder's {folder.name}")
        model, executors = ((folder / said[k]).resolve() for k in ("model", "executors"))
        if not (model / trellis.TRELLIS).is_file():
            raise Refused(f"its model, {said['model']}, holds no {trellis.TRELLIS}")
        if not executors.is_dir():
            raise Refused(f"its executors, {said['executors']}, are no folder")
        runs = {name: run_of(name, own, said.get("fixed", {}), folder, model) for name, own in said["runs"].items()}
        for one, other in itertools.combinations(runs.values(), 2):
            if one[1:-1] == other[1:-1]:
                raise Refused(f"the runs {one.name} and {other.name} have the same columns")
        ladders = said.get("ladders", {})
        for ladder, names in ladders.items():
            look_at(ladder, names, runs)
        for one, other in itertools.combinations(ladders, 2):
            if [runs[n][1:4] for n in ladders[one]] == [runs[n][1:4] for n in ladders[other]]:
                raise Refused(f"the ladders {one} and {other} have the same solutions, and a ladder compares nothing else")
    except Refused as e:
        raise SystemExit(f"{folder / FILE}: {e}") from None
    return Experiment(said, folder, model, executors, runs, ladders,
                      {n for names in ladders.values() for n in names[:-1]} - {names[-1] for names in ladders.values()})


def run_of(name, own, fixed: dict, folder: Path, model: Path) -> Run:
    """A run as its own columns and the fixed ones say it."""
    if not isinstance(name, str) or not re.fullmatch(r"\w[\w.-]*", name):
        raise Refused(f"the run {name}: its name is that of its folder too, and has letters, digits, and _ . - alone")
    if not isinstance(own, dict) or not all(isinstance(v, str) and v for v in (*own.values(), *fixed.values())):
        raise Refused(f"the run {name}: each column holds text, and nothing else")
    if others := [k for k in (*own, *fixed) if k not in COLUMNS and (k != "made_from" or k in fixed)]:
        raise Refused(f"the run {name} has {', '.join(others)}, which is none of its columns, {', '.join(COLUMNS)}. A setting stands in an adapter's own code")
    if twice := [k for k in own if k in fixed]:
        raise Refused(f"the run {name} gives {', '.join(twice)}, which is fixed for every run")
    has = {**fixed, **own}
    for needed in ("parameterization", "adapter_sol"):
        if needed not in has:
            raise Refused(f"the run {name} says nothing of its {needed}")
    trellis.parameterization_of(model, has["parameterization"])
    for kind, (methods, adapter, _) in PARTS.items():
        names = trellis.named_in(model, methods)
        if adapter not in has:
            if methods in has:
                raise Refused(f"the run {name} has a {methods} and no {adapter}, so nothing in it {kind.verb}s")
            continue
        if has.get(methods) not in (names or [None]):
            given = f"has the {methods} {has[methods]}" if methods in has else f"says nothing of its {methods}"
            raise Refused(f"the run {name} {given}, and what {trellis.TRELLIS} names under {methods} is {', '.join(names) or 'nothing'}")
        trellis.program(folder, "adapter", has[adapter], kind, "")
    return Run(name, *map(has.get, COLUMNS), own.get("made_from"))


def look_at(ladder, names, runs: dict[str, Run]) -> None:
    """Refuses a ladder whose solutions differ in more than the adapters that made them, or in less."""
    if not isinstance(names, list) or not names:
        raise Refused(f"the ladder {ladder} is no list of runs")
    if unknown := [str(name) for name in names if not isinstance(name, str) or name not in runs]:
        raise Refused(f"the ladder {ladder} lists {', '.join(unknown)}, which is no run")
    its = [runs[name] for name in names]
    if len({run[1:3] for run in its}) > 1:
        raise Refused(f"the runs of the ladder {ladder} differ in more than their adapters")
    if len({run.adapter_sol for run in its}) < len(its):
        raise Refused(f"two runs of the ladder {ladder} have the same solution")


# As one trellis folder -------------------------------------------------------------------------------------------------

@contextlib.contextmanager
def laid_out(asked: Experiment, kept: bool = True) -> Iterator[Path]:
    """The model, the executors, and the experiment's adapters and stored runs as one trellis folder, made of links, for as long as it is
    needed. Each run is in the folder of its kind, under its name. An executor that the experiment keeps is its own copy, unless `kept` is
    false: a new run is made by the repository's, which its record then names."""
    with tempfile.TemporaryDirectory(prefix="wg1-experiment-") as at:
        folder = Path(at).resolve() / asked.folder.name
        links = {path.name: path for path in asked.model.iterdir() if path.name not in NO_MODEL and not path.name.startswith(".")}
        links |= {"adapters": asked.folder / "adapters"}
        links |= {f"{EXECUTORS}/{path.name}": path for place in (asked.executors, *([asked.folder / EXECUTORS] if kept else [])) if place.is_dir()
                  for path in place.iterdir() if path.is_dir()}
        links |= {f"{kind.runs}/{run.name}": asked.place(kind, run.name) for kind, run in asked.parts() if asked.place(kind, run.name).is_dir()}
        for name in (EXECUTORS, *(kind.runs for kind in PARTS)):
            (folder / name).mkdir(parents=True)
        for name, path in links.items():
            (folder / name).symlink_to(path)
        yield folder


@contextlib.contextmanager
def around(run: Path) -> Iterator[tuple[trellis.Kind, Path, Path]]:
    """What kind of run a stored one is, and itself in its trellis folder, and that folder: laid out for it where it is an experiment's."""
    kind = next((kind for kind in PARTS if kind.name == run.name), None)
    if kind and (run.parents[2] / FILE).is_file():
        with laid_out(read(run.parents[2])) as folder:
            place = folder / kind.runs / run.parent.name
            if not place.is_dir():
                raise SystemExit(f"{run}: {FILE} lists no such run")
            yield kind, place, folder
    else:
        yield SIMULATION if run.parent.name == SIMULATION.runs else SOLUTION, run, run.parents[1]


# The runs it makes -----------------------------------------------------------------------------------------------------

def made(args, kind: trellis.Kind, run: Run, start: str, folder: Path, out: Path) -> int:
    """Makes a run in the folder `out`, as `trellis-solve` or `trellis-simulate` makes it from a trellis folder."""
    given = SimpleNamespace(trellis=folder, run=run.name, adapter=run.adapter_sol if kind is SOLUTION else run.adapter_sim, executor=None,
                            parameterization=run.parameterization, methods_sol=run.methods_sol, methods_sim=run.methods_sim, solution=start,
                            convergence=None, out=out, replace=False, bellman=args.bellman, bellman_remote=args.bellman_remote, cpus=args.cpus,
                            memory=args.memory, threads=args.threads, wall_seconds=args.wall_seconds)
    return (trellis.cmd_trellis_solve if kind is SOLUTION else trellis.cmd_trellis_simulate)(given)


def make(args, asked: Experiment) -> None:
    """Makes the runs that are missing, and moves them into the experiment's folder when all have been made."""
    missing = [(kind, run) for kind, run in asked.parts() if not asked.place(kind, run.name).is_dir()]
    if missing and len({trellis.git_root(path) for path in (asked.folder, asked.model, asked.executors)}) > 1:
        raise SystemExit(f"{asked.folder}: its model, its executors and its own folder are not all in one git repository, and a run's record names one")
    apart, places = Path(tempfile.mkdtemp(prefix="wg1-experiment-")), []
    try:
        with laid_out(asked, kept=False) as folder:
            adapters = [(trellis.program(folder, "adapter", getattr(run, PARTS[kind][1]), kind, ""), kind) for kind, run in missing]
            trellis_kept.refuse_another(asked.folder, [trellis.executor_of(folder, adapter, kind) for adapter, kind in adapters])
            for kind, run in missing:
                start = asked.start(run)
                if kind is SIMULATION and not (folder / SOLUTION.runs / start / trellis.SOLVED).is_file():
                    continue                                       # its solution failed, and its row says so
                out = apart / run.name / kind.name
                places.append((out, asked.place(kind, run.name)))
                made(args, kind, run, start, folder, out)
                if kind is SOLUTION and (out / trellis.SOLVED).is_file():
                    (folder / kind.runs / run.name).symlink_to(out)
    finally:
        for out, place in places:
            if (out / trellis.RECORD).is_file():
                place.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(out, place)
        if not any(out.exists() for out, _ in places):             # one that ended before its record is left there, and its message names its log
            shutil.rmtree(apart)


# The stored runs -------------------------------------------------------------------------------------------------------

def stage_files(folder: Path) -> set[str]:
    """The files that state the model's stages, by its trellis file. What else a run's hashes name are its methods files."""
    periods = yaml.load((folder / trellis.TRELLIS).read_text(encoding="utf-8"), trellis._AnyTag).get("periods") or []
    return {stage["stage"] for period in periods for stage in period["stages"].values() if isinstance(stage, dict) and "stage" in stage}


def standing(kind: trellis.Kind, run: Run, start: str, folder: Path, stages: set[str], by_bellman: dict | None, theory: bool = True) -> dict:
    """What a stored solution or simulation says with its record, what the theory and Bellman's package say of it, and everything that is
    wrong with it. One that is `whole` can be set beside others. The theory is not asked where `theory` is false."""
    place, result, (methods, adapter, executor) = folder / kind.runs / run.name, RESULTS[kind], PARTS[kind]
    row = {"run": None, "whole": False, "status": None, "theory": None, "says": None, "items": {}, "wrong": [],
           **(dict.fromkeys((*MEANS, "measure")) if kind is SIMULATION else {"periods": None})}
    if not place.is_dir():
        return row | {"wrong": [LACKING]}
    row["run"], (said, wrong) = place, trellis_status.read_run(folder, kind.runs, run.name)
    if wrong or not (place / result).is_file() or not said["record"].startswith("valid"):
        return row | {"wrong": [*wrong, *said["notes"], *reason(place)] or [f"it holds no {result} under a valid record"]}
    if kind is SOLUTION:
        row["periods"] = periods_in(trellis.report_of(place))
        try:
            trellis_answers.functions_of(place)
        except Unread as e:
            return row | {"wrong": [str(e)]}
    record = yaml.safe_load((place / trellis.RECORD).read_text(encoding="utf-8"))
    held, ran = trellis.problem_in(record), record["steps"]["executor"]["environment"]
    digests, asked = json.loads((place / trellis.PROBLEM).read_text(encoding="utf-8"))["digests"], trellis.theory_test_for(folder) if theory else None
    listed = {"parameterization": run.parameterization, "methods_sol": run.methods_sol, **({"solution": start} if kind is SIMULATION else {}),
              methods: getattr(run, methods), adapter: getattr(run, adapter)}
    stated = {**{column: said.get(column) for column in listed}, adapter: said["adapter"]}
    wrong = [f"its {column} was {stated[column] or 'none'}, and is {name or 'none'} in the table" for column, name in listed.items() if stated[column] != name]
    wrong += [note for note in said["notes"] if note != trellis_status.UNCOMMITTED]
    if (held.get("convergence") or {}).get("converged") is False:
        wrong.append("it did not converge")
    counts = by_bellman is None or by_bellman["reached"]
    if not counts:
        wrong.append(f"by Bellman's package it does not {kind.verb} the trellis as it stands now: {'; '.join(by_bellman['notes'])}")
    files = digests.get("files", {})
    of_the_model = {"model": (None, canonical.model_hash([digests.get("stationary_sha256"), {f: sha for f, sha in files.items() if f in stages}])),
                    "parameterization": (run.parameterization, digests.get("values_sha256")),
                    methods: (run.methods_sol, canonical.model_hash({f: sha for f, sha in files.items() if f not in stages}))}
    return {**row, **(against_the_theory(place, kind, asked, folder) if asked else {}), "whole": counts and stated == listed, "wrong": wrong,
            "status": by_bellman and by_bellman["status"], "identifier": said["identifier"], "toolkit": said["toolkit"],
            "problem": digests["problem_sha256"], "settings": digests.get("settings_sha256"),
            "items": {**(of_the_model if kind is SOLUTION else {methods: (run.methods_sim, digests.get("methods_sim_sha256"))}),
                      adapter: (getattr(run, adapter), digests.get("adapter_sha256")),
                      executor: (said["executor"], ran["sha256"])}}


def reason(run: Path) -> list[str]:
    """Why a run failed, in its executor's words, where that wrote a report of it."""
    said = trellis.report_of(run) or {}
    return [str(said["error"])] if "error" in said else []


def periods_in(report: dict | None) -> dict | None:
    """How many periods a run's routine solved until it stopped, and how many more its executor then solved, as its report says."""
    said = (report or {}).get("run")
    solved, beyond = (said.get(k) if isinstance(said, dict) else None for k in ("periods_solved", "periods_beyond"))
    return {"solved": solved, "beyond": beyond if type(beyond) is int else None} if type(solved) is int else None


def against_the_theory(run: Path, kind: trellis.Kind, test: dict, folder: Path) -> dict:
    """The verdict of the check as it stands today, and what it says where that is not that the run holds. Of a simulation also what its
    households hold on average, the numbers beside that, and the measure by which a household counts in them. Nothing is written."""
    try:
        answer = trellis_theory.asked_of(kind, run).hold(run, test["equations_within"], folder)
    except Unread as e:
        return {"says": f"refused: {e}"}
    short = trellis_theory.in_short(answer, kind)
    said = {"theory": answer["verdict"], "says": None if answer["verdict"] == HOLDS else trellis.theory_in_words({"test": test, **short})}
    if kind is SIMULATION:
        said |= means_in(answer) | {"measure": (answer.get("population") or answer.get("sample") or {}).get("measure")}
        if answer["verdict"] == OPEN:
            left = short["not_judged"]
            said["says"] = f"nothing fails, and {counted(len(left), 'line')} {f'is not judged: {left[0]}' if len(left) == 1 else 'are not judged'}"
    return said


def means_in(answer: dict) -> dict[str, float | None]:
    """What the households of a simulation hold on average, and the numbers beside that, by the check's answer: of a population that a
    toolkit computed, or of households that were drawn. The second and the third are for households who face the run's own values of the
    shocks, as those of its stored rule and of the core's own solution on the values that this was found with."""
    of_all, of_a_sample = answer.get("mean_assets"), (answer.get("means") or {}).get(trellis_sample.LEFT, {})
    if of_all:
        return dict(zip(MEANS, (of_all["in_the_run"], *(of_all.get(f"under_the_{of}", {}).get("mean") for of in ("stored_rule", "core_s_own", "true_solution")))))
    on_its_values = "core_s_own_rule" in of_a_sample              # else the check knows them not, and took the shocks' own distributions
    return dict(zip(MEANS, (of_a_sample.get("sample"), of_a_sample.get("stored_rule") if on_its_values else None,
                            *(of_a_sample.get(f"{of}_rule") for of in ("core_s_own", "true")))))


def mean_of(run: Path, assets: str) -> float | None:
    """What the households of a stored simulation hold on average of these assets, by their weights, where it stores that."""
    held = json.loads((run / trellis_sample.SAMPLED).read_text(encoding="utf-8"))
    samples = [stage["samples"][assets] for period in held["periods"] for stage in period["stages"].values() if assets in stage["samples"]]
    if len(samples) != 1 or samples[0]["measure"] != "probability":
        return None
    return float(np.average(samples[0]["values"], weights=None if samples[0]["weights"] == "equal" else samples[0]["weights"]))


# The listed runs -------------------------------------------------------------------------------------------------------

def as_stored(asked: Experiment) -> tuple[dict[str, dict], dict[tuple[trellis.Kind, str], tuple[dict, list[str]]]]:
    """The listed runs by what is stored of them, for `wg1core status`: each with everything that is wrong with it that shows without a
    computation, and what each stored solution and simulation says by itself, with the problems of its files. So the theory is not asked,
    nor Bellman's package, and no ladder is judged."""
    with laid_out(asked) as folder:
        stages, its = stage_files(folder), asked.parts()
        parts = {(kind, run.name): standing(kind, run, asked.start(run), folder, stages, None, theory=False) for kind, run in its}
        rows = {name: row_of(asked, run, parts) for name, run in asked.runs.items()}
        said = {(kind, run.name): trellis_status.read_run(folder, kind.runs, run.name) for kind, run in its if parts[kind, run.name]["run"]}
    beside_each_other([*rows.values()])
    with_the_same_settings(asked.ladders, rows)
    return rows, said


def not_listed(asked: Experiment) -> list[str]:
    """The runs that the folder holds and the table does not name."""
    return sorted(p.name for p in (asked.folder / RUNS).glob("*") if p.is_dir() and p.name not in asked.runs)


def row_of(asked: Experiment, run: Run, parts: dict) -> dict:
    """A listed run with what is found of its solution and of its simulation. What the theory says of one from which a ladder goes on is a note."""
    start = asked.start(run)
    solution, simulation = parts[SOLUTION, start], parts.get((SIMULATION, run.name))
    row = {"name": run.name, **{column: getattr(run, column) for column in COLUMNS}, "made_from": run.made_from, "differs_from_it": None,
           "solution": solution, "simulation": simulation, "whole": solution["whole"], "found": None, "off": None, "notes": [], "wrong": []}
    if start != run.name and asked.place(SOLUTION, run.name).is_dir():
        row["wrong"].append(f"its solution is stored in its own folder and in that of {start}, which has the same: move one away")
    for (kind, held), of_it in zip(((SOLUTION, solution), (SIMULATION, simulation)), ("", "its simulation")):
        if held:
            name, ran = held["items"].get(PARTS[kind][2], (None, None))
            copy = asked.folder / EXECUTORS / str(name)
            changed = [CHANGED] if copy.is_dir() and CHANGED not in held["wrong"] and trellis_kept.hash_of(copy) != ran else []
            row["wrong"] += [f"{of_it}: {w}" if of_it else w for w in held["wrong"] + changed]
            if held["says"]:
                fault = run.name not in asked.coarser and (held is solution or held["theory"] != OPEN)
                row["wrong" if fault else "notes"].append(f"{of_it}{', ' if of_it else ''}against the theory: {held['says']}")
    return row


def items(row: dict) -> dict[str, tuple[str | None, str | None]]:
    """What a run was made of: the name of each thing, and its hash."""
    return {**row["solution"]["items"], **(row["simulation"] or {}).get("items", {})}


def beside_each_other(rows: list[dict]) -> None:
    """What is wrong with a run beside those before it: what they are said to have in common must be the same, and not only be called so. And where
    two names stand for the same, the runs show no difference between them."""
    first: dict[tuple, tuple] = {}
    for row in rows:
        for item, (name, sha) in items(row).items():
            called = f"its {item}{f' {name}' if name else ''}"
            before, its = first.setdefault((item, "of the name", name), (row["name"], sha))
            if its != sha:
                row["wrong"].append(f"{called} is not that of {before}")
                row["whole"] = False
            before, its = first.setdefault((item, "of the hash", sha), (row["name"], name))
            if its != name and sha:
                row["notes"].append(f"{called} is the same as the {its} of {before}")


def with_the_same_settings(ladders: dict[str, list[str]], rows: dict[str, dict]) -> None:
    """A run that was given the same settings as one before it, as where an adapter was copied and its number stayed, shows nothing. In a ladder
    it shows nothing of where that goes, and is left out."""
    given: dict[str, tuple[str, str]] = {}
    for names in (*ladders.values(), rows):
        along: dict[str, str] = {}
        for row in (rows[name] for name in names if rows[name]["whole"]):
            settings, adapter = row["solution"]["settings"], row["adapter_sol"]
            if names is rows:
                before, its = given.setdefault(settings, (row["name"], adapter))
                if its != adapter and not row["wrong"]:
                    row["notes"].append(f"it was given the same settings as {before}")
            elif (before := along.setdefault(settings, row["name"])) != row["name"]:
                row["wrong"].append(f"it was given the same settings as {before}")
                row["whole"] = False


def attached_in(run: Path) -> dict[str, dict[str, object]]:
    """What a run was given at each place of the trellis: the routine, and each setting by its name."""
    out: dict[str, dict[str, object]] = {}

    def walk(given, name, held):
        if isinstance(held, dict) and held:
            for k, v in held.items():
                walk(given, f"{name}.{k}" if name else k, v)
        else:
            given[name] = held
    for each in json.loads((run / trellis.PROBLEM).read_text(encoding="utf-8")).get("attached", []):
        place = ".".join(map(str, (each.get("at") or {}).values())) or "the trellis"                  # whose address is empty
        walk(out.setdefault(place, {}), "", {"routine": each.get("handler"), **each.get("settings", {})})
    return out


def settings_of(run: Path) -> dict[str, object]:
    """The routine and the settings that a run was given, each by its name, and by its place too where the run was given some at more than one."""
    places = attached_in(run)
    return {f"{place}.{name}" if len(places) > 1 else name: held for place, given in places.items() for name, held in given.items()}


def from_it(row: dict, before: dict) -> dict:
    """In what a run differs from the one that it was made from, where both are stored: what they were made of, by its hash; the routines, each as it
    was there and is here; and the settings of a routine that both used. Two routines name their settings each in its own way, so none are compared."""
    its, here, routines, settings = items(before), items(row), {}, {}
    for kind in PARTS:
        one, other = ((r[kind.name] or {}).get("run") for r in (before, row))
        if one and other and (one / trellis.PROBLEM).is_file() and (other / trellis.PROBLEM).is_file():
            there, now = attached_in(one), attached_in(other)
            for place in (both := {**there, **now}):
                part, was, given = kind.name if len(both) == 1 else f"{kind.name} at {place}", there.get(place, {}), now.get(place, {})
                if was.get("routine") != given.get("routine"):
                    routines[part] = [was.get("routine"), given.get("routine")]
                else:
                    settings[part] = {name: [was.get(name), given.get(name)] for name in {**was, **given} if was.get(name) != given.get(name)}
    return {"in": [item for item in {**its, **here} if its.get(item, (None, None))[1] != here.get(item, (None, None))[1]],
            "routines": routines, "settings": settings}


# Side by side ----------------------------------------------------------------------------------------------------------

def lines_of(asked: Experiment, folder: Path, run: Run, problem: str, checkout: str | None) -> dict:
    """The lines of the model's stage, as Bellman's package reads them: asked for where there is a checkout, and kept, and else those that
    are kept of this problem."""
    kept = asked.folder / LINES
    held = json.loads(kept.read_text(encoding="utf-8")) if kept.is_file() else {}
    if checkout:
        question = {"lines": [{"parameterization": run.parameterization, "methods_sol": run.methods_sol}]}
        [now] = trellis.ask(folder, trellis_status.built(checkout)["image"]["id"], question, trellis_status.CAPS)["lines"]
        if held.get(problem) != now:
            held[problem] = now
            kept.write_text(json.dumps(held, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    if problem not in held:
        raise Unread(f"{LINES} holds none of this problem, and there is no --bellman to ask for them")
    return held[problem]


def compared(asked: Experiment, rows: dict[str, dict], folder: Path, checkout: str | None) -> tuple[dict, list[dict], list[dict]]:
    """Under each parameterization what judges, or why nothing does; where each ladder goes; and any two answers. A ladder is left out that has
    a run which can't be set beside the others. Each run's row is given what was found of it."""
    judged, ladders, pairs = {}, [], []
    for p in dict.fromkeys(run.parameterization for run in asked.runs.values()):
        its = {name: row for name, row in rows.items() if row["parameterization"] == p and row["whole"]}
        if not its:
            judged[p] = {"by": None, "why_not": "no run can be set beside others"}
            continue
        along = {ladder: names for ladder, names in asked.ladders.items() if all(name in its for name in names)}
        of: dict[Path, str] = {}                                   # each solution once, under the first run that has it
        under = {name: of.setdefault(row["solution"]["run"], name) for name, row in its.items()}
        first = next(iter(its))
        try:
            got = trellis_answers.answers({name: run for run, name in of.items()}, lambda first=first: lines_of(
                asked, folder, asked.runs[first], rows[first]["solution"]["problem"], checkout))
        except Unread as e:
            judged[p] = {"by": None, "why_not": str(e)}
            ends = {ladder: names[-1] for ladder, names in along.items()} or {name: name for name in of.values()}
            functions = {end: trellis_answers.functions_of(its[name]["solution"]["run"]) for end, name in ends.items()}
            for a, b in itertools.combinations(ends, 2):
                if along or a == next(iter(ends)):                 # without ladders, each run beside the first
                    pairs.append({"parameterization": p, "between": [a, b], "apart": None, "allowed": None, "holds": None, "furthest": {
                        name: trellis_answers.furthest(one, functions[b][name]) for name, one in functions[a].items() if name in functions[b]}})
            continue
        own = got.chosen.get(TWICE[1])
        within = [max(trellis_answers.NEAR, abs(again - once)) for once, again in got.found.values() if math.isfinite(again)]
        judged[p] = {"by": got.by, "own": got.own, "own_found": [got.found[name][1] for name in TWICE] if own else None, "exact": got.exact,
                     "within": max(within, default=None) if got.kept else None,
                     **({"up_to": float(got.up_to[0]), "ladders_not_asked": list(along)} if got.exact else {})}
        far = {name: own and trellis_answers.furthest(got.chosen[name], own, got.up_to, got.exact) for name in of.values()}
        for name, row in its.items():
            row["found"], row["off"] = got.found[under[name]][1], far[under[name]] and far[under[name]]["difference" if got.exact else "share"]
            if under[name] in got.why:                             # where households have no end, the answers beside it say whether that is so
                missing = math.isnan(row["found"]) and name not in asked.coarser and not got.exact
                row["wrong" if missing else "notes"].append(got.why[under[name]])
            simulation = row["simulation"]
            if got.kept and simulation and simulation["whole"] and simulation["mean"] is None:
                simulation |= {"mean": mean_of(simulation["run"], got.kept), "rule_mean": row["found"], "own_mean": got.found[TWICE[1]][1] if own else None}
        if got.exact:                                              # nothing is to be learned from a run beside another
            continue
        ends, last = {}, {}
        for ladder, names in along.items():
            ends[ladder], last[ladder] = trellis_answers.limit([got.found[under[name]] for name in names]), got.chosen[under[names[-1]]]
            ladders.append({"parameterization": p, "ladder": ladder, "runs": names, **dict(zip(("limit", "within", "holds"), ends[ladder]))})
        if own:
            ends[OWN], last[OWN] = trellis_answers.known([got.found[name] for name in TWICE]), own
        for a, b in itertools.combinations(ends, 2):
            pairs.append({"parameterization": p, "between": [a, b], **trellis_answers.same(ends[a], ends[b]),
                          "furthest": {got.choice: trellis_answers.furthest(last[a], last[b], got.up_to)}})
    return judged, ladders, pairs


# Again -----------------------------------------------------------------------------------------------------------------

def again(args, asked: Experiment, parts: dict, folder: Path) -> None:
    """Makes every stored run anew, each in a folder of its name under the one given, and adds to its row how nearly its numbers came out
    again: a simulation from the stored solution. They are asked to within the tolerance of the test of convergence, where the model's folder
    keeps one."""
    for (kind, name), row in ((part, row) for part, row in parts.items() if row["run"]):
        run, out, result = asked.runs[name], Path(args.again).resolve() / name / kind.name, RESULTS[kind]
        code, tolerance = made(args, kind, run, asked.start(run), folder, out), (trellis.test_for(folder, None, run.methods_sol) or {}).get("tolerance")
        numbers = [json.loads((run / result).read_text(encoding="utf-8")) for run in (row["run"], out) if (run / result).is_file()]
        row["again"], at = trellis_kept.furthest(*numbers) if len(numbers) == 2 else (None, None)
        if code or row["again"] is None or (tolerance is not None and row["again"] > tolerance):
            row["wrong"].append("made again, it did not run through" if code or row["again"] is None else
                                f"made again, its numbers differ by {row['again']:.1e}, in {at}")


# What it prints --------------------------------------------------------------------------------------------------------

def plain(x):
    """An answer as JSON holds it: a run by its folder's name, and no number for one that is infinite or none."""
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return x.name if isinstance(x, Path) else None if isinstance(x, float) and not math.isfinite(x) else x


def number(x: float | None, digits: int = 2) -> str:
    return "?" if x is None else f"{x:.{digits}g}"


def value(x) -> str:
    """A setting in few words."""
    if isinstance(x, (list, dict)) and len(x) > 4:
        return counted(len(x), "entry", "entries")
    text = json.dumps(x, ensure_ascii=False)
    return text if len(text) <= 60 else f"a text of {len(x)} characters" if isinstance(x, str) else counted(len(x), "entry", "entries")


def places(furthest: dict) -> str:
    return "; ".join(f"{name} differs by at most {far['share']:.2g} of it, at {far['at']:.4g}" + (f" given {far['given']:.4g}" if "given" in far else "")
                     if far else f"{name} is nowhere asked of both" for name, far in furthest.items())


def table(head: list[str], rows: list[list[str]]) -> list[str]:
    """A table that reads in a terminal as well as on a page."""
    cells = [head, *([str(cell).replace("|", "\\|") for cell in row] for row in rows)]
    wide = [max(3, *map(len, column)) for column in zip(*cells)]
    lines = ["| " + " | ".join(f"{cell:{w}s}" for cell, w in zip(row, wide)) + " |" for row in cells]
    return [lines[0], "|" + "|".join("-" * (w + 2) for w in wide) + "|", *lines[1:], ""]


def periods(said: dict | None) -> str:
    return "?" if said is None else f"{said['solved']} + {said['beyond']}" if said["beyond"] else str(said["solved"])


def run_table(answer: dict) -> list[str]:
    """The runs under their columns. One that is fixed is left out, and so is one that no run has."""
    rows, means = answer["runs"], means_shown(answer)
    told = any(row["solution"]["periods"] for row in rows)
    shown = [column for column in COLUMNS if column not in answer["fixed"] and any(row[column] for row in rows)]
    asked = answer["asked_of_bellman"]
    lines = []
    for row in rows:
        solution, simulation = row["solution"], row["simulation"] or {}
        stands = "FAILS" if row["wrong"] else "?" if row["notes"] else "holds" if solution["theory"] else "whole"
        lines.append([row["name"], *(row[column] or "" for column in shown), solution.get("toolkit") or "?",
                      *([periods(solution["periods"])] if told else []), number(row["found"], 7), number(row["off"]),
                      *([simulation.get("toolkit") or "?", *(number(simulation[mean], 7) for mean in means)] if simulation else
                        [""] * (len(means) + 1) if means else []), *([(simulation or solution)["status"] or "?"] if asked else []), stands])
    return table(["run", *shown, "solved by", *(["periods"] if told else []), "number", "differs",
                  *(["simulated by", *means.values()] if means else []), *(["status"] if asked else []), "stands"], lines)


def means_shown(answer: dict) -> dict[str, str]:
    """The means that the table shows where a run simulates, each with its head: the true one only where it is known of some run."""
    held = [row["simulation"] for row in answer["runs"] if row["simulation"]]
    heads = dict(zip(MEANS, ("mean", "its rule's", "the core's", "true")))
    return {mean: head for mean, head in heads.items() if held and (mean != MEANS[-1] or any(one[mean] is not None for one in held))}


def item_table(answer: dict) -> list[str]:
    """What each run was made of, by its hashes."""
    rows = [(row["name"], items(row), [(row[kind.name] or {}).get("identifier") for kind in PARTS]) for row in answer["runs"] if items(row)]
    if not rows:
        return []
    shown = list(dict.fromkeys(item for _, held, _ in rows for item in held))
    shown = [item for item in shown if any(held.get(item, (None, None))[1] for _, held, _ in rows)]
    simulate = any(identifiers[1] for *_, identifiers in rows)
    return ["What each run was made of, by the first eight characters of each hash, and the identifiers that Bellman's package gave them. The same name has the "
            "same hash wherever it stands, or the run fails.", "",
            *table(["run", *shown, "solution", *(["simulation"] if simulate else [])], [
                [name, *((held.get(item, (None, None))[1] or "")[:8] for item in shown), *((i or "")[:12] for i in identifiers[:1 + simulate])]
                for name, held, identifiers in rows])]


def run_lines(rows: list[dict]) -> list[str]:
    """What is wrong with the runs and what else is said of them, each once with all the runs of which it is. Then how nearly each came out
    again, and in what it differs from the one that it was made from."""
    said: dict[tuple[str, str], list[str]] = {}
    for row in rows:
        for what in (*((" FAIL", w) for w in row["wrong"]), *(("", n) for n in row["notes"])):
            said.setdefault(what, []).append(row["name"])
    out = [f"- {', '.join(names)}{fail + 'S' * (len(names) == 1) if fail else ''}: {what}" for (fail, what), names in said.items()]
    for row in rows:
        out += [f"- {row['name']}, {what} again: its numbers came out within {number(held['again'])}" for what, held in (
            ("solved", row["solution"]), ("simulated", row["simulation"] or {})) if "again" in held]
        out += [made_from(row)] if row["made_from"] else []
    return out


def made_from(row: dict) -> str:
    said, from_ = f"- {row['name']} was made from {row['made_from']}", row["differs_from_it"]
    if not from_:
        return f"{said}."
    said += f", and differs from it in {', '.join(from_['in']) or 'nothing that a hash shows'}."
    said += "".join(f" Its {part} is by {now or 'no routine'}, and was by {there or 'none'}." for part, (there, now) in from_["routines"].items())
    for part, changed in from_["settings"].items():
        if changed:
            said += f" Of the settings of its {part}, {counted(len(changed), 'differs', 'differ')}: " + "; ".join(
                f"{name} is {value(now)}, and was {value(there)}" for name, (there, now) in changed.items()) + "."
    if same := [part for part, changed in from_["settings"].items() if not changed]:
        said += f" The settings of its {' and of its '.join(same)} are the same."
    return said


def text(answer: dict) -> str:
    word, out = {True: "holds", False: "FAILS", None: "?"}, [f"# {answer['name']}", "", answer["asks"], ""]
    if answer["fixed"]:
        out += [f"In every run: {', '.join(f'{column} {value}' for column, value in answer['fixed'].items())}.", ""]
    out += run_table(answer)
    if lines := run_lines(answer["runs"]):
        out += [*lines, ""]
    if told := [held for row in answer["runs"] if (held := row["solution"]["periods"])]:
        more = " After a + stands how many more the executor then solved. It stored the last of them." if any(held["beyond"] for held in told) else ""
        out += [f"`periods` is how many periods a run's routine solved until it stopped, by its executor's report.{more} No verdict rests on it.", ""]
    for p, judged in answer["judged"].items():
        under = "" if "parameterization" in answer["fixed"] else f" under {p}"
        if judged["by"] and judged["exact"]:
            out += [f"The true solution{under} is known exactly: it is {judged['own']}, and each run is set beside it. The `number` of a run is "
                    f"{judged['by']}, and in truth that is {number(judged['own_found'][1], 7)}. `differs` is the largest difference in consumption from the true "
                    "solution, in the model's units and not as a share. It is taken from the least resources at which the run has a rule up to m = "
                    f"{number(judged['up_to'], 4)}, where a household begins with as much as it could have owed at most. No verdict rests on it, since the theory "
                    "sets no tolerance." + (
                        f" So nothing is asked of the ladders: {', '.join(judged['ladders_not_asked'])}." if judged["ladders_not_asked"] else ""), ""]
            continue
        known = "" if judged.get("within") is None else (f" and known within {number(judged['within'])}. What it can still be off is nearly the same for every run, so the "
                                                     "difference of two is known more closely")
        out += [f"What judges{under}: {judged['by']}. That is the `number` of each run, found from its solution by one program{known}. `differs` is by how much at "
                f"most what it chooses is off {OWN}, as a share of it, where the households are.", ""] if judged["by"] else [
                f"Nothing judges the runs{under} beside each other: {judged['why_not']}.", ""]
        lines = []
        if judged["by"]:
            lines.append(f"- {OWN}: {judged['own']}" + (f", {number(judged['own_found'][0], 7)}, and found more exactly {number(judged['own_found'][1], 7)}"
                                                         if judged["own_found"] else ""))
        for x in (x for x in answer["ladders"] if x["parameterization"] == p):
            lines.append(f"- {word[x['holds']]}: {x['ladder']} " + (
                f"goes to {number(x['limit'], 7)}, within {number(x['within'])}" if x["holds"] else
                "does not go steadily to a limit" if x["holds"] is False else "has too few runs that give such a number to show a limit"))
        for x in (x for x in answer["pairs"] if x["parameterization"] == p):
            apart = ("" if not judged["by"] else f"apart by {number(x['apart'])}, and {number(x['allowed'])} is allowed; " if x["apart"] is not None else
                     "not both give such a number; " if x["holds"] is None else "the households of one alone save without end; ")
            lines.append(f"- {word[x['holds']]}: {' and '.join(x['between'])}: {apart}{places(x['furthest'])}")
        out += [*lines, ""] if lines else []
    if means := means_shown(answer):
        true = MEANS[-1] in means
        held = {row["name"]: row["simulation"]["measure"] for row in answer["runs"] if row["simulation"] and row["simulation"]["mean"] is not None}
        by_income = [name for name, measure in held.items() if measure == BY_INCOME]
        some = len(by_income) < len(held)
        counts = (" Each household counts by its permanent income" + f" in {', '.join(by_income)}" * some + ", in the mean and in the numbers beside it"
                  + ", and as one in the others" * some + ".") if by_income else ""
        out += ["Where a run simulates, `mean` is what its own households hold on average. The numbers beside it are found by one program for all runs, without "
                "their points or draws. `its rule's` is what households hold who follow the run's stored rule and face its values of the shocks, "
                f"{'' if true else 'and '}`the core's` what those of the core's own solution hold who face the same values"
                + (", and `true` what those of the true solution hold, who face the shocks' own distributions" * true) + ". So the first of these steps is what "
                f"the simulation costs, {'' if true else 'and '}the second what the solution does" + (", and the third what it costs that the shocks have so few "
                                                                                                       "values" * true) + f". None of this judges.{counts}", ""]
    out += item_table(answer)
    if answer["kept"] or answer["lacking"]:
        out += [f"What brings a run back from its {trellis.PROBLEM} alone is kept beside it: {DOCKERFILE}, and in {EXECUTORS}/ each executor as it ran, "
                f"{', '.join(answer['kept'])}. `--bring-back` tries it.", ""] if not answer["lacking"] else [*(f"- FAILS: {w}" for w in answer["lacking"]), ""]
    if answer["not_listed"]:
        out += [f"Stored, and not in the table: {', '.join(answer['not_listed'])}.", ""]
    by = answer["asked_of_bellman"]
    out.append(f"By the core {answer['core_version']}. " + (
        f"Whether each run is of the model as it stands now, and its status, is the answer of Bellman's package, version {by['package_version']}, tree "
        f"{(by['package_tree'] or 'unknown')[:10]}." if by else "Whether each run is of the model as it stands now was not asked, which takes --bellman."))
    return "\n".join(out) + "\n"


# The command -----------------------------------------------------------------------------------------------------------

def stored(folder: Path) -> list[Path]:
    """Every run that an experiment's folder holds, its solutions first, whether its table names it or not."""
    return [run for kind in PARTS for run in sorted((folder / RUNS).glob(f"*/{kind.name}"))]


def bring_back(args) -> int:
    """The stored runs, each from its problem.json alone. The table is not read, nor any adapter, so none of them need be there."""
    if args.bellman or args.again:
        raise SystemExit("--bring-back takes neither --bellman nor --again: it needs no package of Bellman's, and starts from no adapter")
    folder = Path(args.experiment).resolve()
    rows = trellis_kept.bring_back(folder, stored(folder))
    print(json.dumps(plain(rows), ensure_ascii=False, indent=1) if args.json else "\n".join(map(trellis_kept.in_words, rows)))
    return int(any(row["wrong"] for row in rows))


def command(args) -> int:
    if args.bring_back:
        return bring_back(args)
    asked = read(Path(args.experiment).resolve())
    if args.again and not args.bellman:
        raise SystemExit("--again makes runs, which takes --bellman, a checkout of Bellman")
    with contextlib.redirect_stdout(sys.stderr):                   # what the runs say of themselves is no part of the answer
        if args.bellman:
            make(args, asked)
        held = stored(asked.folder)
        if args.bellman and held:
            trellis_kept.keep(asked.folder, asked.executors, held)
        with laid_out(asked) as folder:
            said = trellis_status.asked([folder], args.bellman, None) if args.bellman else {}
            counted_ = {(r["kind"], r["run"]): r for r in said.get("runs", [])}
            stages = stage_files(folder)
            parts = {(kind, run.name): standing(kind, run, asked.start(run), folder, stages, counted_.get((kind.runs, run.name)) if args.bellman else None)
                     for kind, run in asked.parts()}
            if args.again:
                again(args, asked, parts, folder)
            rows = {name: row_of(asked, run, parts) for name, run in asked.runs.items()}
            beside_each_other([*rows.values()])
            with_the_same_settings(asked.ladders, rows)
            for row in rows.values():
                before = rows.get(row["made_from"])
                row["differs_from_it"] = from_it(row, before) if before and items(before) and items(row) else None
            judged, ladders, pairs = compared(asked, rows, folder, args.bellman)
    answer = plain({**{k: asked.said.get(k, {}) for k in ("name", "asks", "model", "executors", "fixed")}, "core_version": VERSION,
                    "asked_of_bellman": said.get("read_by"), "judged": judged, "runs": list(rows.values()), "ladders": ladders, "pairs": pairs,
                    "kept": sorted(p.name for p in (asked.folder / EXECUTORS).glob("*") if p.is_dir()), "lacking": trellis_kept.lacking(asked.folder, held),
                    "not_listed": not_listed(asked)})
    if args.bellman and not args.again:
        (asked.folder / REPORT).write_text(text(answer), encoding="utf-8")
    print(json.dumps(answer, ensure_ascii=False, indent=1) if args.json else text(answer), end="")
    return int(any(row["wrong"] for row in rows.values()) or any(x["holds"] is False for x in ladders + pairs) or bool(answer["lacking"]))
