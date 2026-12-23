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
  the package names as keeping the run from counting, and its answer to the test.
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


def view(folder, kind, name, at, run=None):
    """A copy of the folder without its other runs, in which one run stands, by a link to its folder, `run` where it is
    not the folder's own. The trellis file, what it names, and the adapters and the executors are copied, not linked,
    since the package refuses a path that leaves the folder."""
    left_out = {SOLUTIONS, SIMULATIONS}
    shutil.copytree(folder, at, symlinks=True, ignore=lambda where, names: left_out if Path(where) == folder else ())
    runs = {(kind, name): run or folder / kind / name}
    if kind == SIMULATIONS and (folder / SOLUTIONS).is_dir():
        runs.update({(SOLUTIONS, p.name): p for p in (folder / SOLUTIONS).iterdir() if p.is_dir()})
    for (k, n), stands in runs.items():
        (at / k).mkdir(exist_ok=True)
        (at / k / n).symlink_to(stands, target_is_directory=True)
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
                     for i, r in enumerate(questions.get("runs", []))]}
        one = questions.get("read_back")
        if one:
            there = view(folder, one["kind"], one["name"], Path(scratch) / "run", RUN)
            answers["read_back"] = read_back(there, one["kind"], one["name"], one["parameterization"], one["test"])
    json.dump(answers, out, ensure_ascii=False)


if __name__ == "__main__":
    main()
