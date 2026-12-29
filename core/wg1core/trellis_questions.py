"""The questions the core's commands on trellis folders (trellis.py, trellis_status.py) ask of Bellman's package, run in
the package's image. It imports nothing of the core, which that image does not hold.

    python trellis_questions.py <trellis folder>     the questions on the standard input, the answers on the output

It asks the package's own functions and applies no part of their rules. The questions are one JSON object, with any of:

- `parameterizations`, the names under which the status of the trellis is asked, and `runs`, each stored run by its `kind`
  (`solutions` or `simulations`), its `name` and the `parameterization` its record names. Both are asked of
  `bellman.trellis.trellis_status`, with `convergence`, the test of a stationary period the question asks, or none, and
  then each run answers by the test it holds. A run is asked about on a view of the folder that holds that run alone, a
  simulation beside every stored solution, since it starts from one: so whether the trellis is solved by one run, and
  why it is not, is the package's answer too;
- `read_back`, one run just made, in the same terms, with its folder at /run and the `test` to ask of it, or none: what
  the package names as keeping the run from counting, and its answer to the test;
- `lines`, parameterizations under which each stage's lines are given as the package compiles them, functions with the names
  they take and give (stage_lines.py says which line is which), beside what it states of the stage's sets, parameters and
  shocks, and what the stage writes of its choice.
"""

import json
import shutil
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

from bellman.trellis import period_converged, read_trellis_folder, stored_simulation, stored_solution, trellis_status

SOLUTIONS, SIMULATIONS = "solutions", "simulations"
RUN = Path("/run")
LINES = {"arrive": ("arvl", "fwd", "Pushforward"), "leave": ("dcsn", "fwd", "Pushforward"), "worth": ("dcsn", "bwd", "Aggregation"),
         "inside": ("arvl", "bwd", "value:Aggregation:1"), "around": ("arvl", "bwd", "Aggregation")}  # where the package keeps each
MARKS = "≺∼≻"  # of the perch at which a name stands, which each line's place says already


def plain(folder, text):
    """What the package says, with its paths written from the trellis folder."""
    return str(text).replace(f"{folder}/", "")


def status(folder, parameterization, test):
    """What the package says of a folder under a parameterization: its status, or its refusal where it does not read the
    trellis file."""
    try:
        found = trellis_status(folder, parameterization, test)
    except Exception as refusal:  # the package's refusals are of several classes
        return {"refusal": plain(folder, refusal)}
    return {"status": found.status, "solution": found.solution, "simulation": found.simulation,
            "convergence": found.convergence and found.convergence._asdict(),
            "reasons": [plain(folder, r) for r in found.reasons]}


def read_back(folder, kind, name, parameterization, test):
    """What the package says of one run: what keeps it from counting, and its answer to the test, or its refusals."""
    try:
        read = read_trellis_folder(folder, parameterization)
        run = (stored_solution if kind == SOLUTIONS else stored_simulation)(read, name)
    except Exception as refusal:
        return {"refusal": plain(folder, refusal)}
    out = {"differences": [plain(folder, d) for d in run.differences]}
    if test is not None:
        try:
            out["convergence"] = period_converged(read, run, test)._asdict()
        except Exception as refusal:
            out["convergence"] = {"refusal": plain(folder, refusal)}
    return out


def line(stage, perch, direction, key):
    """One line of a stage as the package compiles it, or none where the stage has no such line."""
    pieces = getattr(getattr(stage, perch).builder, direction).kernels().pieces
    piece = next((p for p in pieces if str(p.key) == key), None)
    if piece is None:
        return None
    names = lambda given: [str(name).rstrip(MARKS) for name in given]  # noqa: E731
    return {"python": piece.python and str(piece.python), "takes": names(piece.arguments), "gives": names(piece.outputs),
            "values": [v.tolist() if hasattr(v, "tolist") else v for v in piece.parameter_values]}


def written(stage):
    """What the stage writes, in its own grammar, of what its choice maximizes and from which set, and of what the period is
    worth."""
    from bellman.stage import to_source

    lines = [(str(name), held.record.kind, line) for name, held in stage.definitions.items() for line in held.record.equations]
    ends = lambda body: {end: to_source(getattr(body.bounds, end)) for end in ("lower", "upper")} if hasattr(body, "bounds") else {}  # noqa: E731
    sets = {line.name: ([p.stem for p in line.params], ends(line.body)) for _, kind, line in lines if kind == "correspondence"}
    chosen = []
    for *_, line in lines:
        if getattr(getattr(line, "rhs", None), "head", None) == "argmax":
            for each in line.rhs.subs:  # in a set that the stage defines, at some of its names, or in one written there
                names, bounds = sets.get(getattr(each.set, "fun", None), ([], ends(each.set)))
                chosen.append({"choice": to_source(line.lhs), "called": each.var, "of": to_source(line.rhs.args[0]), **bounds,
                               "at": {n: to_source(a) for n, a in zip(names, getattr(each.set, "args", ()))}})
    return {"chosen": chosen, "worth": [[to_source(line.lhs), to_source(line.rhs)] for name, kind, line in lines
                                        if name.startswith("cntn_to_dcsn.") and kind == "line"]}


def lines(folder, parameterization):
    """Each stage's lines as functions, and what the package states beside them, or its refusal."""
    try:
        from bellman.trellis import specify_trellis, stated_problem  # here, so that only this question needs them

        read = read_trellis_folder(folder, parameterization)
        stated, periods = stated_problem(read)["periods"], specify_trellis(read.syntactic)["periods"]
        out = []
        for said, period in zip(stated, periods):
            stages = {}
            for name, stage in period["stages"].items():
                held = {what: line(stage, *where) for what, where in LINES.items()}
                stages[name] = {"lines": held, "written": written(stage), "steps": [str(p.key) for p in stage.arvl.builder.bwd.kernels().pieces],
                                "kept_in": {n: str(stage.cntn[n].math) for n in held["leave"]["gives"]},
                                **{k: said["stages"][name][k] for k in ("sets", "parameters", "distributions")}}
            out.append({"stationary": said.get("stationary"), "stages": stages})
        return {"periods": out}
    except Exception as refusal:
        return {"refusal": plain(folder, refusal)}


def view(folder, kind, name, at, run=None):
    """A copy of the folder without its other runs, in which one run stands: `run` where that is not the folder's own.
    Everything is copied and nothing linked, since the package refuses a path that leaves the folder."""
    left_out = {SOLUTIONS, SIMULATIONS}
    shutil.copytree(folder, at, symlinks=True, ignore=lambda where, names: left_out if Path(where) == folder else ())
    runs = {(kind, name): run or folder / kind / name}
    if kind == SIMULATIONS and (folder / SOLUTIONS).is_dir():
        runs.update({(SOLUTIONS, p.name): p for p in (folder / SOLUTIONS).iterdir() if p.is_dir()})
    for (k, n), stands in runs.items():
        shutil.copytree(stands, at / k / n)
    return at


def main():
    folder, questions = Path(sys.argv[1]), json.load(sys.stdin)
    out, sys.stdout = sys.stdout, sys.stderr  # what the package prints is no part of the answers
    test = questions.get("convergence")
    with tempfile.TemporaryDirectory() as scratch:
        answers = {
            "package_version": version("bellman"),
            "parameterizations": [status(folder, p, test) for p in questions.get("parameterizations", [])],
            "runs": [status(view(folder, r["kind"], r["name"], Path(scratch) / str(i)), r["parameterization"], test)
                     for i, r in enumerate(questions.get("runs", []))],
            **({"lines": [lines(folder, p) for p in questions["lines"]]} if "lines" in questions else {})}
        one = questions.get("read_back")
        if one:
            there = view(folder, one["kind"], one["name"], Path(scratch) / "run", RUN)
            answers["read_back"] = read_back(there, one["kind"], one["name"], one["parameterization"], one["test"])
    json.dump(answers, out, ensure_ascii=False)


if __name__ == "__main__":
    main()
