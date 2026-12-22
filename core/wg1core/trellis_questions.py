"""The questions `wg1core trellis-status` (trellis_status.py) asks of Bellman's package, run in the image of the
package's step. It imports nothing of the core, which that image does not hold.

    python trellis_questions.py <trellis folder>     the questions on the standard input, the answers on the output

It asks one function of the package, `bellman.trellis.trellis_status`, and applies no part of its rule. The questions
are one JSON object: `parameterizations`, the names under which the status of the trellis is asked, and `runs`, each
stored run by its `kind` (`solutions` or `simulations`), its `name` and the `parameterization` its record names. A
run is asked about on a view of the folder that holds that run alone, a simulation beside every stored solution, since
it starts from one: so whether the trellis is solved by one run, and why it is not, is the package's answer too.
"""

import json
import shutil
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

from bellman.trellis import trellis_status

SOLUTIONS, SIMULATIONS = "solutions", "simulations"


def answer(folder, parameterization):
    """What the package says of a folder under a parameterization: its status, or its refusal where it does not read
    the trellis file. Paths are written from the trellis folder."""
    def plain(text):
        return str(text).replace(f"{folder}/", "")

    try:
        found = trellis_status(folder, parameterization)
    except Exception as refusal:  # the package's refusals are of several classes
        return {"refusal": plain(refusal)}
    return {"status": found.status, "solution": found.solution, "simulation": found.simulation,
            "convergence": found.convergence and found.convergence._asdict(), "reasons": [plain(r) for r in found.reasons]}


def view(folder, kind, name, at):
    """A copy of the folder without its runs and its adapters, in which one run stands, by a link to it. The trellis
    file and what it names are copied, not linked, since the package refuses a path that leaves the folder."""
    left_out = {SOLUTIONS, SIMULATIONS, "adapters"}
    shutil.copytree(folder, at, symlinks=True, ignore=lambda where, names: left_out if Path(where) == folder else ())
    runs = [(kind, name)]
    if kind == SIMULATIONS and (folder / SOLUTIONS).is_dir():
        runs += [(SOLUTIONS, p.name) for p in (folder / SOLUTIONS).iterdir() if p.is_dir()]
    for k, n in runs:
        (at / k).mkdir(exist_ok=True)
        (at / k / n).symlink_to(folder / k / n, target_is_directory=True)
    return at


def main():
    folder, questions = Path(sys.argv[1]), json.load(sys.stdin)
    out, sys.stdout = sys.stdout, sys.stderr  # what the package prints is no part of the answers
    with tempfile.TemporaryDirectory() as scratch:
        answers = {
            "package_version": version("bellman"),
            "parameterizations": [answer(folder, p) for p in questions["parameterizations"]],
            "runs": [answer(view(folder, r["kind"], r["name"], Path(scratch) / str(i)), r["parameterization"])
                     for i, r in enumerate(questions["runs"])],
        }
    json.dump(answers, out, ensure_ascii=False)


if __name__ == "__main__":
    main()
