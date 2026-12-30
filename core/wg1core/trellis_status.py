"""The statuses of trellis folders: the `wg1core trellis-status` command.

    wg1core trellis-status <folder> ... --bellman <checkout of Bellman> [--convergence <file>] [--json]

Each folder is a trellis folder, one that holds a `trellis.yml`, or a folder whose own folders are trellis folders.

**A status is read from what a folder holds; nobody sets one.** The rule is Bellman's (its adapters/README.md), and no
part of it is applied here: every status below, and whether the trellis is solved by one stored run, is the answer of
the package's own function, `bellman.trellis.trellis_status`. It is asked in the image of Bellman's package, built from
the checkout given as `trellis-solve` builds it, with no network and the folder read-only (trellis_questions.py).
`solvable`, `settingized`, `solved`, `simulable` and `simulated` are said of a trellis under one of its
parameterizations, and under one name of each kind of methods files to which the trellis file gives names, those of a solution
and those of a simulation: the furthest it has reached. `converged` is said of a period, by the test `--convergence` gives, without it by the trellis folder's own for
those methods files, stationary-period.<name>.yml, or for all, stationary-period.yml, and where it keeps none by the test each
run's record holds.

**What the core adds** is what each stored run's record says, never as a status: the adapter, the executor and the
toolkit, the identifier of what the adapter made, the repository's commit, when the run started, whether the record is
valid under the draft of the schema it names, and whether the folder still holds the files the record names. It says too
what came of the check against the theory, or that none was asked: a run that is solved need not be right, and no verdict of
that check changes a status. Bellman's
package holds a run of the present form to those files too, and then does not count it; one of the form of 19 December
2026 it holds by the problem's hash and the parameterization's name alone. The hashes are read from the record's one
block of them, `digests`, in the layout of Bellman's working proposal, so a run is held to them whoever wrote its
record. A record in another form than the core's is itself reported as unchecked, never as invalid.

Two things are kept apart, as `wg1core status` keeps them. A problem is something wrong with what a folder states: a
trellis file the package does not read, results without a record, a record that does not validate, or a file that is not
the one its record names, the stored solution a simulation started from among them. A note is a fact a reader should
weigh: why the trellis is not solved by a run, a step that did not end cleanly, a run from a tree with uncommitted
changes, or an adapter or an executor changed since the run. The command exits nonzero on a problem and never on a note.
Nothing here is a score, a rank or a duration.
"""

from __future__ import annotations

import collections
import itertools
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

from . import records, trellis
from .status import _cell, counted, schema_draft
from .trellis import parameterizations

TRELLIS = trellis.TRELLIS
KINDS = {k.runs: k.name for k in (trellis.SOLUTION, trellis.SIMULATION)}  # a folder of runs, and the answer's entry for one
SOLVED = ("solved", "simulable", "simulated")  # the statuses that rest on a stored solution under which it is solved
CAPS = {"cpus": 2.0, "memory": "4g", "threads": 2}
UNCOMMITTED = "run from a tree with uncommitted changes"


# What a folder holds ---------------------------------------------------------------------------------------------------

def trellis_folders(paths: list[str]) -> list[Path]:
    """The trellis folders some paths name: each path itself, or its own folders that hold a trellis file."""
    out = []
    for path in (Path(p).resolve() for p in paths):
        here = [path] if (path / TRELLIS).is_file() else sorted(p.parent for p in path.glob(f"*/{TRELLIS}"))
        if not here:
            raise SystemExit(f"{path}: no {TRELLIS} in it or in its own folders")
        out += [folder for folder in here if folder not in out]
    return out


def named(folder: Path) -> str:
    """A folder as the table names it, by its path in its repository, or its own name where it is in none: nothing of
    the machine is printed."""
    done = subprocess.run(["git", "rev-parse", "--show-prefix"], cwd=folder, capture_output=True, text=True)
    return done.stdout.strip().rstrip("/") or folder.name


def toolkit_of(run: Path) -> str | None:
    """The toolkit as the run's report gives it: its name, its version, and its commit where it gives one."""
    try:
        toolkit = yaml.safe_load((run / trellis.REPORT).read_text(encoding="utf-8"))["toolkit"]
        words = [str(toolkit[k]) for k in ("name", "version") if toolkit.get(k)]
        return " ".join(words + ([f"({toolkit['commit'][:10]})"] if toolkit.get("commit") else [])) or None
    except (OSError, yaml.YAMLError, KeyError, TypeError, AttributeError):
        return None


def checked(record: dict) -> tuple[str, str | None]:
    """Whether a record is valid under the draft of the schema it names, where the core holds that draft, and the first
    thing wrong with it."""
    name = record.get("$schema")
    if not isinstance(name, str):
        return "in another form, unchecked", None
    if "/trellis-record/" not in name or name not in records.held():
        return f"unchecked ({schema_draft(record)})", None
    try:
        records.validate(record, name)
    except ValueError as e:
        return f"invalid ({schema_draft(record)})", str(e).splitlines()[1].strip()
    return f"valid ({schema_draft(record)})", None


def digests_in(extension: dict) -> dict:
    """A record's block of hashes, `digests`: its entries in the layout's shape, a file's hash or a mapping from paths to
    hashes. A record in another form may hold anything there, and an entry of another shape is left out."""
    def shaped(name, entry) -> bool:
        if name in ("results", "adapter", "executor", "stages"):
            return isinstance(entry, dict) and all(isinstance(text, str) for pair in entry.items() for text in pair)
        return isinstance(entry, str)

    held = extension.get("digests")
    return {name: entry for name, entry in held.items() if shaped(name, entry)} if isinstance(held, dict) else {}


def held_to(folder: Path, run: Path, digests: dict, programs: dict, solution: str | None) -> tuple[list[str], list[str]]:
    """The files whose hashes a record gives, held against those the trellis folder holds now: the problems, which are
    the run's own files and the stored solution a simulation started from, and the notes, its adapter and its executor."""
    def now(path: Path) -> str | None:
        return trellis.sha256_file(path) if path.is_file() else None

    problems, notes = [], []
    own = {name: digests[name] for name in (trellis.ARGUMENTS, trellis.PROBLEM) if name in digests}
    for name, digest in sorted({**own, **digests.get("results", {})}.items()):
        held = now(run / name)
        if held is None:
            problems.append(f"its record names {name}, which its folder does not hold")
        elif held != digest:
            problems.append(f"its {name} is not the file its record names")
    started = digests.get("solution", digests.get(trellis.SOLVED))  # the second in a record of 19 to 22 December 2026
    if started and solution:
        start = f"{trellis.SOLUTION.runs}/{solution}/{trellis.SOLVED}"
        held = now(folder / start)
        if held is None:
            problems.append(f"it started from {start}, which the folder does not hold")
        elif held != started:
            problems.append(f"it started from {start}, which is not the file its record names")
    for which, name in programs.items():
        listed = digests.get(which)
        if name and listed:
            copy = trellis.files_under(folder / f"{which}s" / name, folder)
            if not copy:
                notes.append(f"the folder no longer holds its {which}")
            elif set(copy) - set(listed) or any(now(folder / path) != digest for path, digest in listed.items()):
                notes.append(f"its {which} has changed since the run")
    return problems, notes


def read_run(folder: Path, kind: str, name: str) -> tuple[dict, list[str]]:
    """What a stored run's folder and its record say, with the notes, and the problems with them."""
    run = folder / kind / name
    row = {"kind": kind, "run": name, "parameterization": None, **dict.fromkeys(trellis.METHODS), **trellis.methods_in(run),
           "adapter": None, "executor": None, "toolkit": toolkit_of(run),
           "identifier": None, "record": None, "run_key": None, "commit": None, "started": None, "solution": None, "theory": None, "notes": []}
    if not (run / trellis.RECORD).is_file():
        return row, [f"it holds no {trellis.RECORD}"]
    try:
        record = yaml.safe_load((run / trellis.RECORD).read_text(encoding="utf-8"))
        extension = (record.get("extensions") or {}).get("trellis") or {}
        said = trellis.problem_in(record)
        row.update(parameterization=said.get("parameterization"), identifier=said.get("settingized_sha256"))
        # the first runs of the form of 22 December hold these at their records' top, beside `trellis`
        extension = extension if "digests" in extension else {**record, **extension}
    except (yaml.YAMLError, AttributeError) as e:
        return row, [f"its {trellis.RECORD} is not read ({type(e).__name__})"]
    row["record"], wrong = checked(record)
    if wrong:
        return row, [f"its record does not validate: {wrong}"]
    digests, solution = digests_in(extension), extension.get("solution")
    row["solution"] = solution if isinstance(solution, str) and kind == trellis.SIMULATION.runs else None
    for which in ("adapter", "executor"):
        named = {path.split("/")[1] for path in digests.get(which, {}) if path.startswith(f"{which}s/")}
        row[which] = extension[which] if isinstance(extension.get(which), str) else min(named, default=None)

    if row["record"].startswith("valid"):
        steps = record["steps"]
        repository = steps["adapter"]["repository"]
        row.update(run_key=record["run_key"], commit=repository["commit"], started=steps["adapter"]["when"]["started"],
                   theory=extension.get("theory"))
        for step in steps:
            ended = steps[step]["outcome"]
            if (ended["termination"], ended["exit_code"]) != ("exited", 0):
                how = f"exit code {ended['exit_code']}" if ended["termination"] == "exited" else ended["termination"]
                row["notes"].append(f"the {step} did not end cleanly ({how})")
        changed = (extension["check"] or {}).get("differences")
        if changed:
            row["notes"].append(f"the adapter changed what it may not: {', '.join(changed)}")
        if "executor" not in steps and not row["notes"]:
            row["notes"].append("the executor was not started, or the run was interrupted in it")
        if repository["dirty"]:
            row["notes"].append(UNCOMMITTED)
    problems, notes = held_to(folder, run, digests, {w: row[w] for w in ("adapter", "executor")}, row["solution"])
    row["notes"] += notes
    return row, problems


# What the package answers ----------------------------------------------------------------------------------------------

def report(folders: list[Path], answers_of, test_of=lambda folder, methods_sol: None) -> dict:
    """What some trellis folders hold, as data: a row for each trellis under each of its parameterizations and each of the names that it
    gives to methods files, a row for each stored run, and the problems. `answers_of` takes a folder and the questions and gives
    the package's answers, and `test_of` a folder and a name of the solution's methods files, and gives the test of a stationary
    period that is asked."""
    def rests_on(row, answer) -> bool:
        """Whether an answer of solved, or of simulated, rests on a run. It was asked about alone, so it does or none does."""
        reached = SOLVED if row["kind"] == trellis.SOLUTION.runs else SOLVED[-1:]
        return answer.get("status") in reached and answer.get(KINDS[row["kind"]]) == row["run"]

    shown, trellises, runs, problems, version = [], [], [], [], None
    for folder in folders:
        name, names, held = named(folder), parameterizations(folder), []
        under = [{"parameterization": p, "methods_sol": sol, "methods_sim": sim, "test": test_of(folder, sol)} for p, sol, sim in itertools.product(
            names, *(trellis.named_in(folder, kind) or [None] for kind in trellis.METHODS))]
        shown.append(name)
        for kind in KINDS:
            for path in sorted(p for p in (folder / kind).glob("*") if p.is_dir()):
                row, wrong = read_run(folder, kind, path.name)
                held.append({"folder": name, **row, "status": None, "reached": False, "convergence": None, "from_solution": None})
                problems += [f"{name}/{kind}/{path.name}: {w}" for w in wrong]
        # a run is asked about under the parameterization its record names, where the trellis file holds it
        recorded = [r for r in held if r["record"]]
        asked = [r for r in recorded if r["parameterization"] in names]
        answers = answers_of(folder, {"parameterizations": under, "runs": [
            {"kind": r["kind"], "name": r["run"], "parameterization": r["parameterization"], **{key: r[key] for key in trellis.METHODS},
             "test": test_of(folder, r["methods_sol"])} for r in asked]})
        version = answers["package_version"]
        for question, answer in zip(under, answers["parameterizations"], strict=True):
            if "refusal" in answer:
                problems.append(f"{name}: the package does not read the trellis"
                                + (f" under {names_text(question)}" if names_text(question) else "")
                                + f": {answer['refusal']}")
            trellises.append({"folder": name, **question, "read": "refusal" not in answer,
                              **{k: answer.get(k) for k in ("status", "solution", "simulation", "convergence")},
                              "reasons": answer.get("reasons", [])})
        for r, answer in zip(asked, answers["runs"], strict=True):
            r["status"], r["reached"] = answer.get("status"), rests_on(r, answer)
            if r["reached"]:
                r["convergence"] = answer["convergence"]
                r["from_solution"] = answer["solution"] if r["kind"] == trellis.SIMULATION.runs else None
            else:
                own = f"{r['kind']}/{r['run']}: "
                reasons = answer.get("reasons", ["the package does not read the trellis"])
                r["notes"] += [w.removeprefix(own) for w in reasons if w.startswith(own)] or reasons
        for r in recorded:
            if r["parameterization"] not in names:
                r["notes"].append("the trellis file holds no parameterization of the name its record gives")
        runs += held
    return {"package_version": version, "folders": shown, "trellises": trellises, "runs": runs, "problems": problems}


# The table -------------------------------------------------------------------------------------------------------------

def _row(cells) -> str:
    return "| " + " | ".join(_cell("" if c is None else c) for c in cells) + " |"


def names_text(row: dict) -> str:
    """The parameterization of a trellis or of a run, and the names of its methods files where it has any."""
    return ", ".join([*filter(None, [row["parameterization"]]), *(f"{key} {row[key]}" for key in trellis.METHODS if row.get(key))])


def period_text(convergence: dict | None) -> str:
    """What the package says of the earliest period."""
    if convergence is None:
        return ""
    word = "converged" if convergence["converged"] else "not converged"
    if convergence["largest_difference"] is None:
        return f"{word}: {convergence['ground']}"
    return f"{word}: {convergence['largest_difference']:.2g} against {convergence['tolerance']:.2g}"


def theory_text(run: dict) -> str:
    """What a run's record says of the check against the theory: nothing where the record itself is not read."""
    if not (run["record"] or "").startswith("valid"):
        return ""
    said = run["theory"]
    return f"{trellis.theory_in_words(said)}, by {said['checked_by']['program']} {said['checked_by']['version']}" if said else "not asked"


def as_markdown(data: dict) -> str:
    """One line of summary, the trellises, the stored runs, what read the statuses, and the problems."""
    reached = collections.Counter(t["status"] or ("not solvable" if t["read"] else "not read") for t in data["trellises"])
    lines = [f"{counted(len(data['folders']), 'trellis folder')}, "
             f"{counted(len(data['trellises']), 'parameterization')}: "
             + ", ".join(f"{n} {word}" for word, n in reached.items())
             + f"; {counted(len(data['runs']), 'stored run')}"
             + (f"; {counted(len(data['problems']), 'problem')}" if data["problems"] else ""), "",
             _row(["trellis folder", "parameterization", "status", "by the stored run", "its earliest period",
                   "no further because"]), "|" + "---|" * 6]
    for t in data["trellises"]:
        by = [f"{kind}/{t[entry]}" for kind, entry in KINDS.items() if t[entry]]
        lines.append(_row([t["folder"], names_text(t), t["status"] or ("not solvable" if t["read"] else "not read"),
                           ", ".join(by), period_text(t["convergence"]), "; ".join(t["reasons"])]))
    if data["runs"]:
        lines += ["", _row(["stored run", "parameterization", "solved, or simulated, by it", "the earliest period",
                            "held to the theory", "adapter", "executor", "toolkit", "identifier", "record",
                            "repository's commit", "started", "notes"]), "|" + "---|" * 13]
        for r in data["runs"]:
            by_it = "yes" if r["reached"] else "no"
            if r["from_solution"]:
                by_it += f", from solutions/{r['from_solution']}"
            lines.append(_row([f"{r['folder']}/{r['kind']}/{r['run']}", names_text(r), by_it,
                               period_text(r["convergence"]), theory_text(r), r["adapter"], r["executor"], r["toolkit"],
                               r["identifier"] and str(r["identifier"])[:12], r["record"] or "none",
                               r["commit"] and r["commit"][:10], r["started"], "; ".join(r["notes"])]))
    by = data["read_by"]
    lines += ["", "Every status, and whether the trellis is solved or simulated by one stored run, taken alone, is the "
                  "answer of Bellman's own `bellman.trellis.trellis_status`, read from what the folder holds; nobody sets "
                  f"one, and no part of its rule is applied here. Bellman's package: version {by['package_version']}, tree "
                  f"{(by['package_tree'] or 'unknown')[:10]}, from a checkout at commit {by['commit'][:10]}"
                  + (" with uncommitted changes" if by["dirty"] else "") + ". What is said of the theory is the core's own "
                  "check, as each run's record holds it, and changes no status."]
    if data["problems"]:
        lines += ["", "Problems:", ""] + [f"- {p}" for p in data["problems"]]
    return "\n".join(lines) + "\n"


def built(checkout: str) -> dict:
    """The build record of the image of Bellman's package, made from a checkout to be asked."""
    bellman, runtime = trellis.checkout_of_bellman(checkout), records.docker_runtime()
    if runtime is None:
        raise SystemExit("docker does not answer: Bellman's package is asked in its image")
    root = trellis.git_root(bellman)
    logs = Path(tempfile.mkdtemp(prefix="wg1-status-"))  # kept where the build fails, whose message names its log
    package = trellis.build_package(bellman, root, trellis.checkout_state(root), logs, {"runtime": runtime})
    shutil.rmtree(logs)
    return package


def asked(folders: list[Path], checkout: str, convergence: str | None) -> dict:
    """What Bellman's package, in the image built from a checkout, and the records say of some trellis folders."""
    for folder in folders:
        trellis.test_for(folder, convergence)                         # refused before an image is built, where it is no test
    package = built(checkout)
    data = report(folders, lambda folder, questions: trellis.ask(folder, package["image"]["id"], questions, CAPS),
                  lambda folder, methods_sol: trellis.test_for(folder, convergence, methods_sol))
    return {"read_by": {**package["source"], "package_version": data.pop("package_version"),
                        "image": package["image"]["id"]}, **data}


def command(args) -> int:
    data = asked(trellis_folders(args.folders), args.bellman, args.convergence)
    print(json.dumps(data, ensure_ascii=False, indent=1) + "\n" if args.json else as_markdown(data), end="")
    return 1 if data["problems"] else 0
