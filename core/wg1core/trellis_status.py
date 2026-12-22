"""The statuses of trellis folders: the `wg1core trellis-status` command.

    wg1core trellis-status <folder> ... --package-step <checkout of Bellman> [--json]

Each folder is a trellis folder, one that holds a `trellis.yml`, or a folder whose own folders are trellis folders.

**A status is read from what a folder holds; nobody sets one.** The rule is Bellman's (its adapters/README.md), and no
part of it is applied here: every status below, and whether the trellis is solved by one stored run, is the answer of
the package's own function, `bellman.trellis.trellis_status`. It is asked in the image of the package's step, built
from the checkout of Bellman given as `trellis-solve` builds it, with no network and the folder read-only
(trellis_questions.py). `solvable`, `solved`, `simulable` and `simulated` are said of a trellis under one of its
parameterizations, the furthest it has reached; `converged` is said of a period.

**What the core adds** is what each stored run's record says, never as a status: the adapter and the toolkit, the
repository's commit, when the run started, whether the record is valid under the draft of the schema it names, and
whether the folder still holds the files the record names. Bellman holds a record against the trellis by the problem's
hash and the parameterization's name, so a results file or a run's arguments changed by hand would pass it, and so would
a simulation whose stored solution was replaced. The hashes are read from the record's one block of them,
`extensions.trellis.digests`, in the layout of Bellman's working proposal, so a run is held to them whoever wrote its
record. A record in another form than the core's is itself reported as unchecked, never as invalid.

Two things are kept apart, as `wg1core status` keeps them. A problem is something wrong with what a folder states: a
trellis file the package does not read, results without a record, a record that does not validate, or a file that is not
the one its record names, the stored solution a simulation started from among them. A note is a fact a reader should
weigh: why the trellis is not solved by a run, a step that did not end cleanly, a run from a tree with uncommitted
changes, or an adapter or a prompt changed since the run. The command exits nonzero on a problem and never on a note.
Nothing here is a score, a rank or a duration.
"""

from __future__ import annotations

import collections
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

from . import records, trellis
from .status import _cell, counted, schema_draft

TRELLIS = trellis.TRELLIS
KINDS = {k.runs: k.name for k in (trellis.SOLUTION, trellis.SIMULATION)}  # a folder of runs, and the answer's entry for one
SCRIPT = Path(__file__).with_name("trellis_questions.py")
SCRIPT_THERE = "/opt/step/trellis_questions.py"
CAPS = {"cpus": 2.0, "memory": "4g", "threads": 2}


# What a folder holds ---------------------------------------------------------------------------------------------------

class _AnyTag(yaml.SafeLoader):
    """Reads a trellis file whatever tags its mappings carry, for the names of its parameterizations alone."""


_AnyTag.add_multi_constructor("!", lambda loader, tag, node: loader.construct_mapping(node, deep=True)
                              if isinstance(node, yaml.MappingNode) else None)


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


def parameterizations(folder: Path) -> list:
    """The names of a trellis file's parameterizations, in its order. Where it holds none, or is not read here, the one
    question without a name, which the package answers or refuses."""
    try:
        return list(yaml.load((folder / TRELLIS).read_text(encoding="utf-8"), _AnyTag)["parameterizations"]) or [None]
    except (yaml.YAMLError, KeyError, TypeError):
        return [None]


def toolkit_of(run: Path) -> str | None:
    """The toolkit as the run's adapter reports it: its name, its version, and its commit where it gives one."""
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
        if name in ("results", "adapter", "stages"):
            return isinstance(entry, dict) and all(isinstance(text, str) for pair in entry.items() for text in pair)
        return isinstance(entry, str) or (name == "prompt" and entry is None)

    held = extension.get("digests")
    return {name: entry for name, entry in held.items() if shaped(name, entry)} if isinstance(held, dict) else {}


def held_to(folder: Path, run: Path, kind: str, digests: dict, adapter: str | None,
            solution: str | None) -> tuple[list[str], list[str]]:
    """The files whose hashes a record gives, held against those the trellis folder holds now: the problems, which are
    the run's own files and the stored solution a simulation started from, and the notes, its adapter and its prompt."""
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
    if trellis.SOLVED in digests and solution:
        start = f"solutions/{solution}/{trellis.SOLVED}"
        held = now(folder / start)
        if held is None:
            problems.append(f"it started from {start}, which the folder does not hold")
        elif held != digests[trellis.SOLVED]:
            problems.append(f"it started from {start}, which is not the file its record names")
    if adapter and digests.get("adapter"):
        copy = trellis.files_under(folder / "adapters" / adapter, folder)
        if copy != digests["adapter"]:
            notes.append("its adapter has changed since the run" if copy else "the folder no longer holds its adapter")
    if "prompt" in digests and now(folder / "prompts" / f"{KINDS[kind]}.md") != digests["prompt"]:
        notes.append("the prompt has changed since the run")
    return problems, notes


def read_run(folder: Path, kind: str, name: str) -> tuple[dict, list[str]]:
    """What a stored run's folder and its record say, with the notes, and the problems with them."""
    run = folder / kind / name
    row = {"kind": kind, "run": name, "parameterization": None, "adapter": None, "toolkit": toolkit_of(run),
           "record": None, "run_key": None, "commit": None, "started": None, "notes": []}
    if not (run / trellis.RECORD).is_file():
        if all(p.name == trellis.ARGUMENTS for p in run.iterdir()):
            row["notes"].append("not run yet")
            return row, []
        return row, [f"it holds no {trellis.RECORD}"]
    try:
        record = yaml.safe_load((run / trellis.RECORD).read_text(encoding="utf-8"))
        extension = (record.get("extensions") or {}).get("trellis") or {}
        row["parameterization"] = trellis.problem_in(record).get("parameterization")
    except (yaml.YAMLError, AttributeError) as e:
        return row, [f"its {trellis.RECORD} is not read ({type(e).__name__})"]
    row["record"], wrong = checked(record)
    if wrong:
        return row, [f"its record does not validate: {wrong}"]
    digests, solution = digests_in(extension), extension.get("solution")
    named = {path.split("/")[1] for path in digests.get("adapter", {}) if path.startswith("adapters/")}
    row["adapter"] = extension["adapter"] if isinstance(extension.get("adapter"), str) else min(named, default=None)

    if row["record"].startswith("valid"):
        steps = record["steps"]
        last = steps.get(trellis.SOLUTION.step) or steps.get(trellis.SIMULATION.step) or steps["problem"]
        repository, solution = last["repository"], last["extensions"]["trellis"].get("solution")
        row.update(run_key=record["run_key"], commit=repository["commit"], started=steps["problem"]["when"]["started"])
        for step in steps:
            ended = steps[step]["outcome"]
            if (ended["termination"], ended["exit_code"]) != ("exited", 0):
                how = f"exit code {ended['exit_code']}" if ended["termination"] == "exited" else ended["termination"]
                whose = "the package's step" if step == "problem" else "the adapter's step"
                row["notes"].append(f"{whose} did not end cleanly ({how})")
        if last is steps["problem"] and not row["notes"]:
            row["notes"].append("the adapter's step was not run")
        if repository["dirty"]:
            row["notes"].append("run from a tree with uncommitted changes")
    problems, notes = held_to(folder, run, kind, digests, row["adapter"], solution)
    row["notes"] += notes
    return row, problems


# What the package answers ----------------------------------------------------------------------------------------------

def ask(folder: Path, image: str, questions: dict) -> dict:
    """The answers of Bellman's package, in the image of the package's step, to questions on one trellis folder."""
    name = re.sub(r"[^A-Za-z0-9_.-]", "-", f"wg1-status-{os.getpid()}-{folder.name}")[:120]
    command = trellis.container(name, image, [(folder, "/trellis", True), (SCRIPT, SCRIPT_THERE, True)],
                                ["python", SCRIPT_THERE, "/trellis"], CAPS)
    command[2:2] = ["--rm", "--interactive"]
    done = subprocess.run(command, input=json.dumps(questions, ensure_ascii=False), capture_output=True, text=True)
    if done.returncode:
        said = done.stderr.strip().splitlines() or [f"exit {done.returncode}"]
        raise SystemExit(f"{folder}: Bellman's package gave no answer: {said[-1][:400]}")
    return json.loads(done.stdout)


def report(folders: list[Path], answers_of) -> dict:
    """What some trellis folders hold, as data: a row for each trellis under each of its parameterizations, a row for
    each stored run, and the problems. `answers_of` takes a folder and the questions and gives the package's answers."""
    shown, trellises, runs, problems, version = [], [], [], [], None
    for folder in folders:
        name, names, held = named(folder), parameterizations(folder), []
        shown.append(name)
        for kind in KINDS:
            for path in sorted(p for p in (folder / kind).glob("*") if p.is_dir()):
                row, wrong = read_run(folder, kind, path.name)
                held.append({"folder": name, **row, "reached": False, "convergence": None, "from_solution": None})
                problems += [f"{name}/{kind}/{path.name}: {w}" for w in wrong]
        # a run is asked about under the parameterization its record names, where the trellis file holds it
        recorded = [r for r in held if r["record"]]
        asked = [r for r in recorded if r["parameterization"] in names]
        answers = answers_of(folder, {"parameterizations": names, "runs": [
            {"kind": r["kind"], "name": r["run"], "parameterization": r["parameterization"]} for r in asked]})
        version = answers["package_version"]
        for parameterization, answer in zip(names, answers["parameterizations"], strict=True):
            if "refusal" in answer:
                problems.append(f"{name}: the package does not read the trellis"
                                + (f" under {parameterization}" if parameterization is not None else "")
                                + f": {answer['refusal']}")
            trellises.append({"folder": name, "parameterization": parameterization, "read": "refusal" not in answer,
                              **{k: answer.get(k) for k in ("status", "solution", "simulation", "convergence")},
                              "reasons": answer.get("reasons", [])})
        for r, answer in zip(asked, answers["runs"], strict=True):
            r["reached"] = answer.get(KINDS[r["kind"]]) == r["run"]  # it stood alone: the answer rests on it or on none
            if r["reached"]:
                r["convergence"] = answer["convergence"]
                r["from_solution"] = answer["solution"] if r["kind"] == "simulations" else None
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


def period_text(convergence: dict | None) -> str:
    """What the package says of the earliest period."""
    if convergence is None:
        return ""
    word = "converged" if convergence["converged"] else "not converged"
    if convergence["largest_difference"] is None:
        return f"{word}: {convergence['ground']}"
    return f"{word}: {convergence['largest_difference']:.2g} against {convergence['tolerance']:.2g}"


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
        lines.append(_row([t["folder"], t["parameterization"], t["status"] or ("not solvable" if t["read"] else "not read"),
                           ", ".join(by), period_text(t["convergence"]), "; ".join(t["reasons"])]))
    if data["runs"]:
        lines += ["", _row(["stored run", "parameterization", "solved, or simulated, by it", "the earliest period",
                            "adapter", "toolkit", "record", "repository's commit", "started", "notes"]), "|" + "---|" * 10]
        for r in data["runs"]:
            by_it = "yes" if r["reached"] else "no"
            if r["from_solution"]:
                by_it += f", from solutions/{r['from_solution']}"
            lines.append(_row([f"{r['folder']}/{r['kind']}/{r['run']}", r["parameterization"], by_it,
                               period_text(r["convergence"]), r["adapter"], r["toolkit"], r["record"] or "none",
                               r["commit"] and r["commit"][:10], r["started"], "; ".join(r["notes"])]))
    by = data["read_by"]
    lines += ["", "Every status, and whether the trellis is solved or simulated by one stored run, taken alone, is the "
                  "answer of Bellman's own `bellman.trellis.trellis_status`, read from what the folder holds; nobody sets "
                  f"one, and no part of its rule is applied here. Bellman's package: version {by['package_version']}, tree "
                  f"{(by['package_tree'] or 'unknown')[:10]}, from a checkout at commit {by['commit'][:10]}"
                  + (" with uncommitted changes" if by["dirty"] else "") + "."]
    if data["problems"]:
        lines += ["", "Problems:", ""] + [f"- {p}" for p in data["problems"]]
    return "\n".join(lines) + "\n"


def command(args) -> int:
    folders, bellman = trellis_folders(args.folders), trellis.checkout_of_bellman(args.package_step)
    runtime = records.docker_runtime()
    if runtime is None:
        raise SystemExit("docker does not answer: Bellman's package is asked in the image of the package's step")
    root = trellis.git_root(bellman)
    state = trellis.checkout_state(root)
    logs = Path(tempfile.mkdtemp(prefix="wg1-status-"))  # kept where the build fails, whose message names its log
    image, _, environment, tree = trellis.build_package_step(bellman, root, state, logs, {"runtime": runtime})
    shutil.rmtree(logs)
    data = report(folders, lambda folder, questions: ask(folder, image, questions))
    data = {"read_by": trellis.package_step(state, environment, tree, image, data.pop("package_version"), None), **data}
    print(json.dumps(data, ensure_ascii=False, indent=1) + "\n" if args.json else as_markdown(data), end="")
    return 1 if data["problems"] else 0
