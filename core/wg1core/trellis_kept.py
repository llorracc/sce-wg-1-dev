"""What an experiment keeps so that its runs can be brought back: each executor as it ran, and a Dockerfile. A TRIAL, a part of `wg1core
trellis-experiment`.

    experiments/<experiment>/
        executors/<name>/   an executor that made runs of the experiment, with every file that git held of it when they were made
        Dockerfile          a stage for each of these executors, made from the executor's own Dockerfile

**A run comes back from its problem.json alone,** since that file holds all that the executor was given: the model's numbers, and the settings
that the adapter attached. It takes no prompt, no adapter, no file of the model and no package of Bellman's. A simulation takes the stored
solution too that it started from. The executors that the repository keeps for all its experiments may move on, to another release of a toolkit,
say. So the runs are held to the experiment's own copy, by the hash of it that their records name. The command writes the copy when it has made
the first of them, from what git recorded of the executor that ran, and never changes it. Every run is made by the repository's executor, so
where that has moved on, a further run of the experiment is refused.

**A stage is the executor's own Dockerfile,** in which each file that it copies is read from the experiment's copy. Then the whole executor is
copied to /executor, where a run's container has it. The image gets the container's environment variables, among them the number of threads that the
runs of this executor had by their records, since the last digits can depend on it, and as its command the one with which a run starts the executor.
So it needs no word more: it reads /out/problem.json and writes what the run stored. Something that holds for a whole Dockerfile can't stand in one
stage of several, and neither can what this program doesn't know how to rewrite. An executor with such a thing is refused before a run is made by
it, with what it is (`why_not`).

**`--bring-back` shows that they come back.** For each stored run it builds the stage, starts it on the run's problem.json in an empty folder,
with no network and under the caps that the run's record names, and compares each file that it writes with the stored one. The last digits of a
number are not the same in every run of every toolkit, nor on every processor. So where the bytes of a result differ the command says by how much
the numbers do, and where they differ most. Only more than the tolerance of the run's own test of convergence is a fault. A number's difference is
taken as a share of its size, and that of a list of numbers as a share of its largest. A difference in anything else is a fault, as in a count.
"""

from __future__ import annotations

import contextlib
import itertools
import json
import math
import re
import shutil
import tempfile
from collections import defaultdict
from collections.abc import Iterable, Iterator
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

from . import records, trellis, trellis_sample
from .trellis import SIMULATION, SOLUTION

EXECUTORS, DOCKERFILE, ITS_OWN = "executors", "Dockerfile", "executor.yml"
RESULTS = {SOLUTION: trellis.SOLVED, SIMULATION: trellis_sample.SAMPLED}
HEAD = """\
# Brings each run of the experiment {name} back from its problem.json alone: with no prompt, no adapter, no file of the model
# and no package of Bellman's. It has a stage for each executor that made runs of the experiment, and executors/, beside it,
# holds these as they ran. `wg1core trellis-experiment` writes both and holds the runs to them, so change neither. In this folder:
#
#   docker build --target <executor> --tag <a name> .
#   docker run --rm --network none --user "$(id -u):$(id -g)" --tmpfs /tmp \\
#       --volume <a folder that holds the run's problem.json alone>:/out <the name>
#
# This writes the run's results into that folder. A simulation is given the solution too that it started from, with
# `--volume <that solution's folder>:/solution:ro` before the name. The last digits can depend on the number of threads, so each
# stage sets the one that its runs had. `wg1core trellis-experiment . --bring-back` does all this for every stored run, and compares.
"""


class NotJoined(ValueError):
    """Why an executor's Dockerfile can't be one stage of several."""


class Lost(ValueError):
    """Why a run did not come back."""


# The Dockerfile --------------------------------------------------------------------------------------------------------

def instructions(text: str) -> Iterator[tuple[list[str], list[str]]]:
    """A Dockerfile's instructions, each as its words and as its lines. A comment or an empty line between two of them has no words."""
    words, lines, goes_on = [], [], False
    for line in text.splitlines():
        lines.append(line)
        if line.strip() and not line.lstrip().startswith("#"):
            goes_on, words = line.rstrip().endswith("\\"), words + line.rstrip().removesuffix("\\").split()
        if not goes_on:
            yield words, lines
            words, lines = [], []
    if lines:
        yield words, lines


def why_not(does: str, rest: list[str], flags: list[str], begun: bool) -> str | None:
    """What an instruction has that holds for a whole Dockerfile, or that names files in a way that is not rewritten here."""
    if does == "FROM":
        return "a second stage" if begun else None
    if not begun:
        return f"an instruction, {does}, before its FROM"
    if does in ("RUN", "COPY", "ADD") and any(re.match(r"\d*<<-?[^<]", word) for word in rest):
        return "a here-document"
    if does == "RUN" and (mounts := [f for f in flags if f.startswith("--mount=") and not re.search(r"type=(cache|tmpfs|secret|ssh)\b", f)]):
        return f"a RUN with {mounts[0]}"
    if does in ("COPY", "ADD") and not any(f.startswith("--from=") for f in flags):
        if others := [f for f in flags if not f.startswith(("--chown=", "--chmod=", "--link"))]:
            return f"a {does} with {others[0]}"
        if rest[len(flags):][:1] and rest[len(flags)].startswith("["):
            return f"a {does} whose files stand in brackets"
    return None


def stage(name: str, folder: Path, threads: Iterable[str] = ()) -> str:
    """The stage of an experiment's Dockerfile for the executor in this folder, whose runs had these numbers of threads."""
    try:
        own, said = (folder / DOCKERFILE).read_text(encoding="utf-8"), yaml.safe_load((folder / ITS_OWN).read_text(encoding="utf-8"))
        started = trellis.placed(said["command"], folder, trellis.EXECUTOR_THERE) + trellis.given_to_an_executor(
            {kind.name: kind for kind in RESULTS}[said["kind"]])
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        raise NotJoined(f"the executor {name} has no {DOCKERFILE}, or no {ITS_OWN} that states its kind and its command") from None
    there, out, begun = f"{EXECUTORS}/{name}", [], False
    has = ("a line for Docker's parser at its top" if re.match(r"\s*#\s*(syntax|escape)\s*=", own, re.IGNORECASE) else
           "a .dockerignore beside it" if (folder / ".dockerignore").exists() else None)
    for words, lines in instructions(own):
        does, rest = words[0].upper() if words else "", words[1:]
        flags = [*itertools.takewhile(lambda word: word.startswith("--"), rest)]
        if has := has or (why_not(does, rest, flags, begun) if words else None):
            raise NotJoined(f"the {DOCKERFILE} of the executor {name} has {has}, which can't stand in one stage of several")
        if does == "FROM":
            begun, lines = True, [" ".join(["FROM", *itertools.takewhile(lambda word: word.upper() != "AS", rest), "AS", name])]
        elif does in ("COPY", "ADD") and not any(f.startswith("--from=") for f in flags):
            *files, to = rest[len(flags):]
            files = [f if "://" in f else f"{there}/{f}" for f in files]
            lines = [" \\\n     ".join([" ".join([does, *flags, *files[:1]]), *files[1:]]) + f" {to}"]
        out += lines if does != "CMD" else []                      # the one below takes its place
    while not out[-1].strip():
        out.pop()
    numbers = sorted({*threads}, key=int)
    apart = [f"# Its runs had {' or '.join(numbers)} threads, so no number is set here. For a run's last digits too, give the one in its record.yml",
             f"# with --env, as {', '.join(trellis.THREAD_VARIABLES)}."] if len(numbers) > 1 else []
    given = trellis.variables(numbers[0] if len(numbers) == 1 else None)
    return "\n".join([*out, "", "# The executor where a run has it, the variables that a run sets, and the command with which it starts.", *apart,
                      f"COPY {there}/ {trellis.EXECUTOR_THERE}/", " ".join(["ENV", *(f"{variable}={value}" for variable, value in given.items())]),
                      f"CMD {json.dumps(started, ensure_ascii=False)}", ""])


def dockerfile(folder: Path, runs: list[Path]) -> str:
    """The Dockerfile of an experiment, from its own copies of executors, and from what the records of these stored runs say of them."""
    copies, threads = sorted(path for path in (folder / EXECUTORS).iterdir() if path.is_dir()), defaultdict(set)
    for name, step in filter(None, map(made_by, runs)):
        threads[name].add(threads_of(step))
    return "".join([HEAD.format(name=folder.name), *(
        f"\n# The executor {copy.name}, by its own Dockerfile.\n{stage(copy.name, copy, threads[copy.name])}" for copy in copies)])


# What is kept ----------------------------------------------------------------------------------------------------------

def hash_of(folder: Path) -> str:
    """The hash by which a record names an executor's folder, of one as it stands."""
    return records.listing_hash(records.files_in(folder))


def made_by(run: Path) -> tuple[str, dict] | None:
    """The executor that made a stored run and its step, by the run's record, or None where that names none that ended cleanly."""
    try:
        record = yaml.safe_load((run / trellis.RECORD).read_text(encoding="utf-8"))
        name, step = record["extensions"]["trellis"]["executor"], record["steps"]["executor"]
        return (name, step) if step["outcome"]["exit_code"] == 0 else None
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        return None


def threads_of(step: dict) -> str:
    """The number of threads that this step of a run had."""
    return step["conditions"]["thread_variables"][trellis.THREAD_VARIABLES[0]]


def refuse_another(folder: Path, executors: Iterable[trellis.Program]) -> None:
    """Refuses, before a run is made by it, an executor that an experiment couldn't keep, or that is not the one of its name that it keeps."""
    for executor in {executor.name: executor for executor in executors}.values():
        copy, now = folder / EXECUTORS / executor.name, executor.folder.resolve()
        try:
            stage(executor.name, now)
        except NotJoined as e:
            raise SystemExit(f"{now}: {e}") from None
        if copy.is_dir():
            root = trellis.git_root(now)
            if hash_of(copy) != records.environment_hash(root, records.tree_that_ran(trellis.repository(root)), str(now.relative_to(root)))[0]:
                raise SystemExit(f"{now} is not the executor that this experiment keeps, {copy}, which made its other runs. A run by it would differ from "
                                 "them in more than its columns say. Make another experiment, or put the executor back; or move that copy and the runs "
                                 "away, and make them all again")


def keep(folder: Path, executors: Path, runs: list[Path]) -> None:
    """Writes into an experiment's folder what brings these stored runs back: each executor that made one of them and is not kept yet, and the
    Dockerfile, written anew."""
    for name, step in filter(None, map(made_by, runs)):
        if not (folder / EXECUTORS / name).exists():
            take(folder, executors, name, step)
    if (folder / EXECUTORS).is_dir():
        with contextlib.suppress(NotJoined):                       # `lacking` says so
            (folder / DOCKERFILE).write_text(dockerfile(folder, runs), encoding="utf-8")


def take(folder: Path, executors: Path, name: str, step: dict) -> None:
    """Writes a copy of an executor into an experiment's folder, if git still has the one that this step of a run names: in the tree of files
    that ran, or in the one that there is now."""
    root = trellis.git_root(folder)
    places = [(records.tree_that_ran(step["repository"]), step["environment"]["path"])]
    places += [(records.worktree_tree(root), str((executors / name).relative_to(root)))] if executors.is_relative_to(root) else []
    for tree, path in places:
        with tempfile.TemporaryDirectory(prefix="wg1-executor-") as apart, contextlib.suppress(RuntimeError):      # git has no such tree or folder
            copy = records.write_tree(root, tree, path, Path(apart) / name)
            if hash_of(copy) == step["environment"]["sha256"]:
                (folder / EXECUTORS).mkdir(exist_ok=True)
                shutil.move(copy, folder / EXECUTORS / name)
                return


def lacking(folder: Path, runs: list[Path]) -> list[str]:
    """What an experiment's folder lacks to bring these stored runs back. Whether a copy is the executor that made a run is said of the run."""
    names = sorted({made[0] for made in map(made_by, runs) if made})
    lost = [name for name in names if not (folder / EXECUTORS / name).is_dir()]
    out = [f"the folder holds no {EXECUTORS}/{name}, a copy of the executor that made runs of it" for name in lost]
    if len(lost) == len(names):
        return out
    try:
        written = dockerfile(folder, runs)
    except NotJoined as e:
        return [*out, str(e)]
    if not (folder / DOCKERFILE).is_file():
        return [*out, f"the folder holds no {DOCKERFILE}"]
    stated, held = ([words for words, _ in instructions(text) if words] for text in (written, (folder / DOCKERFILE).read_text(encoding="utf-8")))
    return out if stated == held else [*out, f"its {DOCKERFILE} is not what the executors and the runs beside it give: --bellman writes it anew"]


# Back again ------------------------------------------------------------------------------------------------------------

def difference(one, other) -> float:
    """The largest difference between two files' numbers: of a number as a share of its size, and of a list of numbers as a share of its
    largest. It is infinite where the files differ in more, as in a count or in a value that is no number."""
    return furthest(one, other)[0]


def furthest(one, other) -> tuple[float, str | None]:
    """That difference, and where in the files it is, or nowhere where they are the same."""
    return max(differences(one, other), key=lambda found: found[0], default=(0.0, None))


def differences(one, other, at: tuple = ()) -> Iterator[tuple[float, str]]:
    """Every place where two files differ, and by how much."""
    x, y = numbers(one), numbers(other)
    if one == other:
        return
    if x is not None and y is not None and x.shape == y.shape and not type(one) is type(other) is int:
        yield float(np.max(np.abs(x - y)) / max(np.max(np.abs(x)), np.max(np.abs(y)))), "/".join(at)
    elif isinstance(one, dict) and isinstance(other, dict) and one.keys() == other.keys():
        for k in one:
            yield from differences(one[k], other[k], (*at, k))
    elif isinstance(one, list) and isinstance(other, list) and len(one) == len(other):
        for i, pair in enumerate(zip(one, other)):
            yield from differences(*pair, (*at, str(i)))
    else:
        yield math.inf, "/".join(at)


def numbers(held) -> np.ndarray | None:
    """A finite number, or a list of nothing else, as an array; none of anything else."""
    every = held if isinstance(held, list) else [held]
    return np.array(held, dtype=float) if all(type(x) in (int, float) and math.isfinite(x) for x in every) else None


def image_of(folder: Path, name: str) -> str:
    """The image of an executor, by its stage of the experiment's Dockerfile."""
    tag = trellis.tag_of(f"back-{folder.name}-{name}", trellis.sha256_file(folder / DOCKERFILE), hash_of(folder / EXECUTORS / name))
    with trellis.alone(tag), tempfile.TemporaryDirectory(prefix="wg1-back-") as at:
        with open(Path(at) / "log", "w", encoding="utf-8") as log:
            code = trellis.docker_build(["--target", name, "--tag", tag, str(folder)], log)
        if code:
            raise Lost(f"the stage {name} of its {DOCKERFILE} did not build: {last_line(Path(at) / 'log')}")
    return tag


def last_line(log: Path) -> str:
    return next((line.strip()[:300] for line in reversed(log.read_text(encoding="utf-8", errors="replace").splitlines()) if line.strip()), "it says nothing")


def tolerance_of(run: Path) -> float | None:
    """The tolerance of the test of convergence that a stored solution was asked, by its record."""
    held = yaml.safe_load((run / trellis.RECORD).read_text(encoding="utf-8"))["extensions"]["trellis"]
    return ((held.get("convergence") or {}).get("test") or {}).get("tolerance")


def again_from_its_problem(folder: Path, run: Path) -> dict:
    """What came back of a stored run: the files that have the stored bytes, those that do not, and, where the result is one of these, how far its
    numbers are from the stored ones, with how far they may be."""
    from .runner import container_name, execute

    made = made_by(run)
    if made is None:
        raise Lost("its record names no executor that ended cleanly")
    (name, step), kind = made, SOLUTION if run.name == SOLUTION.name else SIMULATION
    copy, held, its = folder / EXECUTORS / name, yaml.safe_load((run / trellis.RECORD).read_text(encoding="utf-8"))["extensions"]["trellis"], step["conditions"]
    if not copy.is_dir() or hash_of(copy) != step["environment"]["sha256"]:
        raise Lost(f"the folder holds no {EXECUTORS}/{name} that is the executor that made it")
    start = run.parents[1] / held["solution"] / SOLUTION.name if kind is SIMULATION else None
    if start and (not (start / trellis.SOLVED).is_file() or trellis.sha256_file(start / trellis.SOLVED) != held["digests"]["solution"]):
        raise Lost(f"the solution that it started from, that of {held['solution']}, is not stored")
    caps = {"cpus": its["cpus"], "threads": threads_of(step), "wall_seconds": its.get("wall_seconds"),
            "memory": str(its["memory_bytes"]) if "memory_bytes" in its else None}
    image = image_of(folder, name)
    with tempfile.TemporaryDirectory(prefix="wg1-back-") as at:
        out, log, called = Path(at) / "out", Path(at) / "log", container_name("back", run.parent.name, run.name)
        out.mkdir()
        shutil.copy(run / trellis.PROBLEM, out)
        command = trellis.container(called, image, [(out, "/out", False), *([(start, trellis.SOLUTION_THERE, True)] if start else [])], [], caps)
        code, termination, *_ = execute(command, caps["threads"], {"model": SimpleNamespace(root=folder), "caps": caps}, log, called)
        if code:
            raise Lost(f"its executor did not end cleanly ({termination}, exit code {code}): {last_line(log)}")
        names = {*held["digests"]["results"], *(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())} - {trellis.PROBLEM}
        bytes_of = {name: [(at / name).read_bytes() if (at / name).is_file() else None for at in (run, out)] for name in sorted(names)}
    said = {"executor": name, "same": [n for n, (stored, back) in bytes_of.items() if stored == back],
            "other": [n for n, (stored, back) in bytes_of.items() if stored != back], "apart": None, "at": None, "allowed": None}
    if RESULTS[kind] in said["other"]:
        stored, back = bytes_of[RESULTS[kind]]
        said["apart"], said["at"] = furthest(json.loads(stored), json.loads(back)) if stored and back else (math.inf, None)
        said["allowed"] = tolerance_of(start or run)
    return said


def bring_back(folder: Path, runs: list[Path]) -> list[dict]:
    """A row for each of these stored runs of an experiment, with what came back of it and what is wrong with that."""
    if not runs:
        raise SystemExit(f"{folder}: no run is stored")
    if records.docker_runtime() is None:
        raise SystemExit("docker does not answer: a run comes back only in a container")
    if not (folder / DOCKERFILE).is_file():
        raise SystemExit(f"{folder}: it holds no {DOCKERFILE}. `wg1core trellis-experiment` with --bellman writes it, beside the runs")
    rows = []
    for run in runs:
        row = {"run": run.parent.name, "kind": run.name, "executor": None, "same": [], "other": [], "apart": None, "at": None, "allowed": None, "wrong": None}
        try:
            row |= again_from_its_problem(folder, run)
        except Lost as e:
            row["wrong"] = str(e)
        if row["apart"] is not None and not row["apart"] <= (row["allowed"] or 0.0):
            row["wrong"] = f"its result is another{', in ' + row['at'] if row['at'] else ''}" if math.isinf(row["apart"]) else (
                f"its numbers came back {within(row)}, and " + (
                    f"{row['allowed']:.1e} is allowed" if row["allowed"] else "no test of convergence says how much is allowed"))
        rows.append(row)
    return rows


def within(row: dict) -> str:
    return f"within {row['apart']:.1e}, the furthest in {row['at']}"


def in_words(row: dict) -> str:
    """What came back of a run, in a line."""
    run = f"{row['run']}/{row['kind']}"
    if row["wrong"]:
        return f"- {run} FAILS: {row['wrong']}"
    said = f"- {run} came back from its {trellis.PROBLEM} by {row['executor']}: "
    if row["apart"] is not None:
        said += f"its numbers {within(row)}, where {row['allowed']:.1e} is allowed; " if row["apart"] else "its numbers the same; "
    return said + (f"byte for byte, {', '.join(row['same'])}" if row["same"] else "") + ("; " if row["same"] and row["other"] else "") + (
        f"with other bytes, {', '.join(row['other'])}" if row["other"] else "")
