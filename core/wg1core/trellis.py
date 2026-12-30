"""A run of a trellis folder: the third contract, the commands `wg1core trellis-solve` and `wg1core trellis-simulate`.

    wg1core trellis-solve <trellis folder> <solution> --adapter <name> --bellman <checkout of Bellman>
        [--executor <name>] [--parameterization <name>] [--methods-sol <name>] [--convergence <file>] [--out <run folder>]
        [--replace] [--cpus 2] [--memory 4g] [--threads 2] [--wall-seconds <seconds>]
    wg1core trellis-simulate <trellis folder> <simulation> --solution <stored solution> --adapter <name>
        --bellman <checkout of Bellman> [--methods-sim <name>] [...]

A trellis folder holds a model's trellis file, its stage files, its prompts, and a copy of each adapter and of each
executor that was used, in the form of Bellman's working proposal of 22 December 2026 (its adapters/README.md). One run
solves the trellis under one of its parameterizations, or simulates it from a stored solution, in three steps, each in a
container of its own:

- **the adapter,** the copy in `<trellis folder>/adapters/<name>/`, translates the model for a toolkit's routine: it
  attaches to the trellis everything the routine is given, the model in the toolkit's own language among it, and writes
  `problem.json`. It is given the trellis folder, the parameterization, the run's folder and, in a simulation, the
  stored solution's name. It runs in the image of Bellman's package or, where its folder holds a Dockerfile, in the one
  built from that, which is given the package's image as the build argument `PACKAGE_IMAGE`;
- **the check:** Bellman's package reads the trellis folder again, attaches what `problem.json` attaches, and holds the
  file to the result, byte for byte, by its own script `adapters/package-step/check_problem.py`. An adapter so attaches
  what it sees fit and changes nothing else;
- **the executor,** the copy in `<trellis folder>/executors/<name>/`, has the toolkit compute what `problem.json` says,
  and writes the results and `report.yml`. It is given `--problem /out/problem.json --out /out` and, in a simulation,
  `--solution /solution`, the stored solution's folder: neither the prompt, nor the adapter, nor the trellis folder. It
  runs in the image built from its own Dockerfile, in which neither the core nor Bellman need be installed.

A step that fails is the last. After the executor the command asks Bellman's package to read the run back, as a status
does, and prints what keeps the run from counting, if anything does; and, where the trellis folder keeps a test of its
stationary period, stationary-period.yml, or `--convergence` names another, whether the stored solution passes it.

**A trellis file may give its methods files names,** at its top: under `methods_sol` those of a solution, and under
`methods_sim` those of a simulation, each name with the file of every stage. A run is made under one, which the command is
told only where the file has several. An adapter is written for one, and names it in its own code. The check is told the
command's, as `--methods-sol <name>` or `--methods-sim <name>` after its other words, and fails where the adapter took another.
A simulation has the name of the solution that it starts from. The run's own problem.json states the names, and no hash covers a
name. The test of a stationary period may differ by the methods, whose functions it names, so a folder can keep one for each:
stationary-period.<name>.yml goes before stationary-period.yml.

Where the trellis folder keeps theory-check.yml, the command then holds the run's numbers to the theory, as `trellis-theory`
does (trellis_theory.py). That file has one entry, `equations_within`: the most that the numbers of a solution, or of a
simulation, may miss an equation of the stage by, as a share of consumption, such as 1.0e-06; and the most that the shares and
the means of a population may be off by, where a toolkit computed one. The record holds the verdict and what it rests on, and
theory.yml beside it the whole answer. It is asked only of a run that Bellman's package counts, and it knows the theory of
buffer-stock models, and of a household with persistent income, alone.

Each of the two is a question asked of stored numbers, no setting: the record holds it with its answer, and neither the
run's key nor its identifier covers it. An answer of no is an answer, and the command exits with zero; where a question is
refused it exits nonzero.

**What is refused** before anything is run: an adapter or an executor whose description states another `kind` than the
command's, another `name` than its folder's or another toolkit than the other's, a parameterization the trellis file does
not hold, and a stored solution the folder does not hold. The executor of a simulation is not started where the stored
solution's record gives another problem's hash than the package has just stated, or none.

Each image is built from what git records of its folder in the tree the record names, and from no file git ignores.
Every container has no network, runs as the calling user with `--init`, the thread variables set to `--threads`, the
CPU, memory and wall-time caps given, and a scratch /tmp; only the run's folder is writable, at /out, and not for the
check.

The run's folder is `<trellis folder>/solutions/<solution>/` or `<trellis folder>/simulations/<simulation>/` unless
`--out` names another. A folder that holds anything is refused unless `--replace` is given, which empties it first. A
command that is refused leaves the folder as it was, and `--replace` empties a run's own folder only: never one that
holds none of the files below, nor the folder of the stored solution a simulation starts from. The command writes there,
beside what the steps write, each step's log and each build's, and `record.yml` (`schemas/trellis-record.schema.json`):

- at the top, under `extensions.trellis`, what Bellman's reader holds a run by: the problem's hash and the
  parameterization, the identifier of what the adapter made (`settingized_sha256`), the adapter and the executor, the
  check's answer, and under `digests` the hash of each file: of those the run was given, as they stood before anything
  was built, and of those its steps wrote, after each step;
- the run's key, the build record of each image, and the execution record of each step, each in the form of the core's
  execution record, with what is the step's own under its `extensions.trellis`.

The repository's state is read before anything is built or written. Bellman's code is named by its content, never by the
remote of the checkout given.

The run's key is the canonical hash of the identifier, the hash of the executor's folder (the core's hash of an
environment: each file's SHA-256, then the sorted listing of type, mode, hash and path), the executor's image ID and, for
a simulation, the hash of the stored solution's `solution.json`. The identifier covers the model, every setting, the
adapter's files and its prompt.
"""

from __future__ import annotations

import contextlib
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple

import yaml

from . import VERSION, canonical, identity, records

SCHEMA = records.SCHEMAS / "trellis-record.schema.json"
SCHEMA_ID = json.loads(SCHEMA.read_text(encoding="utf-8"))["$id"]
CORE_ID = json.loads(records.CORE_SCHEMA.read_text(encoding="utf-8"))["$id"]
THREAD_VARIABLES = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
IMAGE_PREFIX = "sce-wg-1"
PACKAGE_STEP = "adapters/package-step"     # in a checkout of Bellman: the Dockerfile and the check's script
PACKAGE_CONTEXT = "packages/bellman"       # in a checkout of Bellman: the package, the image's build context
CHECK_SCRIPT, CHECK_THERE = "check_problem.py", "/opt/step/check_problem.py"
DIFFERS = "problem.json differs from the package's statement in: "  # what that script prints before each key
QUESTIONS, QUESTIONS_THERE = Path(__file__).with_name("trellis_questions.py"), "/opt/step/trellis_questions.py"
TRELLIS = "trellis.yml"
METHODS = ("methods_sol", "methods_sim")   # what a trellis file's top gives the names of a solution's methods files under, and a simulation's
PROBLEM, RECORD, REPORT = "problem.json", "record.yml", "report.yml"
ARGUMENTS = "arguments.yml"                # of a run in the form of 19 December 2026, and of no run made here
SOLVED = "solution.json"                   # what a stored solution holds, and a simulation starts from
TEST = "stationary-period.yml"             # the test of its stationary period that a trellis folder keeps
THEORY_TEST = "theory-check.yml"           # what a trellis folder asks of its runs' numbers, held to the theory
THEORY = "theory.yml"                      # what trellis-theory writes beside a stored solution or simulation
STEPS = ("adapter", "check", "executor")
LOGS = {step: f"{step}.log" for step in STEPS}
BUILD_LOGS = {image: f"build-{image}.log" for image in ("package", "adapter", "executor")}
EXECUTOR_THERE, SOLUTION_THERE = "/executor", "/solution"  # where a run's container has its executor, and what it starts from
OWN = {RECORD, THEORY, *LOGS.values(), *BUILD_LOGS.values()}  # the commands' own files in a run's folder, never a result


class Kind(NamedTuple):
    """One of the two kinds of run of a trellis folder."""
    name: str  # the `kind` of its adapters and its executors, and what a run of it is called
    runs: str  # the folder of its stored runs
    verb: str  # its command, trellis-<verb>


SOLUTION, SIMULATION = Kind("solution", "solutions", "solve"), Kind("simulation", "simulations", "simulate")


class Program(NamedTuple):
    """An adapter's or an executor's copy in a trellis folder."""
    which: str           # adapter or executor
    name: str
    folder: Path
    said: dict           # what its adapter.yml or executor.yml states
    words: list[str]     # its command in its container
    script: str | None   # the first file of its folder the command names, which the record names as the script


# What a run is given ---------------------------------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_root(path: Path) -> Path:
    done = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=path, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"{path} is not in a git checkout: a record names the repository a run read")
    return Path(done.stdout.strip()).resolve()


def repository(root: Path) -> dict:
    """The repository block, refused where there is no origin or no commit, or the origin is no remote a record may name."""
    try:
        repo = records.repository(root)
    except RuntimeError as e:
        raise SystemExit(f"{root}: a record names the repository by its remote `origin` and its commit: {e}") from None
    if not records.remote_is_named(repo["remote"]):
        raise SystemExit(f"{root}: its origin, {repo['remote']}, is not a remote a record can name")
    return repo


def placed(command: list[str], folder: Path, there: str) -> list[str]:
    """The words of a program's command, each that names a file of its folder rewritten to that file's place in the container, `there`."""
    return [f"{there}/{w}" if (folder / w).is_file() else w for w in command]


def given_to_an_executor(kind: Kind) -> list[str]:
    """The arguments with which an executor is started, after the words of its command."""
    return ["--problem", f"/out/{PROBLEM}", "--out", "/out", *(["--solution", SOLUTION_THERE] if kind is SIMULATION else [])]


def program(folder: Path, which: str, name: str, kind: Kind, there: str) -> Program:
    """An adapter's or an executor's copy in a trellis folder, refused where it is none for a run of this kind. The words of
    its command are those for its container, where its folder is `there`."""
    copy, file = folder / f"{which}s" / name, f"{which}s/{name}/{which}.yml"
    if Path(name).name != name or not (copy / f"{which}.yml").is_file():
        raise SystemExit(f"{folder}: it holds no {file}")
    said = yaml.safe_load((copy / f"{which}.yml").read_text(encoding="utf-8"))
    said = said if isinstance(said, dict) else {}
    if said.get("name") != name:
        raise SystemExit(f"{file}: its `name` is {said.get('name')!r}, and its folder's is {name!r}")
    if said.get("kind") != kind.name:
        raise SystemExit(f"{file}: its `kind` is {said.get('kind')!r}, and trellis-{kind.verb} runs an {which} whose kind "
                         f"is {kind.name!r}")
    command = said.get("command")
    if not (isinstance(command, list) and command and all(isinstance(w, str) for w in command)):
        raise SystemExit(f"{file}: `command` must be a list of words")
    return Program(which, name, copy, said, placed(command, copy, there), next((w for w in command if (copy / w).is_file()), None))


def executor_of(folder: Path, adapter: Program, kind: Kind, named: str | None = None) -> Program:
    """The executor whose settings an adapter attaches, or the one named instead, refused where it can't take them."""
    named = named or adapter.said.get("executor")
    if not isinstance(named, str):
        raise SystemExit(f"adapters/{adapter.name}/adapter.yml: it names no executor under `executor`, the one whose settings "
                         "it attaches, and --executor names none")
    executor = program(folder, "executor", named, kind, EXECUTOR_THERE)
    if not (executor.folder / "Dockerfile").is_file():
        raise SystemExit(f"executors/{executor.name}: it holds no Dockerfile, its container's")
    if adapter.said.get("toolkit") != executor.said.get("toolkit"):
        raise SystemExit(f"the adapter {adapter.name} is for the toolkit {adapter.said.get('toolkit')!r}, and the executor "
                         f"{executor.name} for {executor.said.get('toolkit')!r}")
    return executor


class _AnyTag(yaml.SafeLoader):
    """Reads a trellis file whatever tags its mappings carry, for the names of its parameterizations alone."""


_AnyTag.add_multi_constructor("!", lambda loader, tag, node: loader.construct_mapping(node, deep=True)
                              if isinstance(node, yaml.MappingNode) else None)


def named_in(folder: Path, what: str) -> list[str]:
    """The names that a trellis file gives at its top, of its `parameterizations` or of the methods files of one of the two
    kinds, in its order: none where it holds none, or is not read here, for then the package says what is wrong with it."""
    try:
        return list(yaml.load((folder / TRELLIS).read_text(encoding="utf-8"), _AnyTag)[what])
    except (yaml.YAMLError, KeyError, TypeError):
        return []


def parameterizations(folder: Path) -> list:
    """The names of a trellis file's parameterizations. Where there are none, the one question without a name, which the package
    answers or refuses."""
    return named_in(folder, "parameterizations") or [None]


def parameterization_of(folder: Path, given: str | None) -> str:
    """The parameterization a run is under: the one given, or the only one the trellis file holds."""
    names = [n for n in parameterizations(folder) if isinstance(n, str)]
    if given in names or (given is None and len(names) == 1):
        return given or names[0]
    raise SystemExit(f"{folder / TRELLIS} holds " + (f"no parameterization {given!r}" if given else "more than one"
                     if names else "no parameterization") + f"; it holds {', '.join(names) or 'none'}"
                     + ("" if given else "; --parameterization names one"))


def methods_in(run: Path) -> dict[str, str]:
    """The names of the methods files that a stored run was made under, by the trellis file's keys, as its problem.json states
    them."""
    try:
        problem = json.loads((run / PROBLEM).read_text(encoding="utf-8"))
        return {key: problem[key] for key in METHODS if isinstance(problem.get(key), str)}
    except (OSError, ValueError, AttributeError):
        return {}


def methods_of(folder: Path, args, start: Path | None) -> dict[str, str | None]:
    """The names of the methods files that a run is made under, by the trellis file's keys: the one given, or the only one, and none
    where the file has no names of that kind. A simulation has the name of the solution that it starts from, and one of its own."""
    out = {}
    for key in METHODS if start else METHODS[:1]:
        names, inherited = named_in(folder, key), start and key == METHODS[0]
        name = methods_in(start).get(key) if inherited else getattr(args, key)
        if name not in names and (name or len(names) > (0 if inherited else 1)):
            raise SystemExit((f"{start.relative_to(folder)} was made under {repr(name) if name else 'no name'} of {key}, and {TRELLIS} has " if inherited else
                              f"{folder / TRELLIS} has " + (f"no {name!r}" if name else "more than one name") + f" under {key}; it has ")
                             + (", ".join(names) or "none") + ("" if name or inherited else f"; --{key.replace('_', '-')} names one"))
        out[key] = name or (names[0] if names else None)
    return out


def stored_solution(folder: Path, name: str) -> Path:
    """The folder of the stored solution a simulation starts from."""
    stored = sorted(p.parent.name for p in (folder / SOLUTION.runs).glob(f"*/{SOLVED}"))
    if name not in stored:
        raise SystemExit(f"--solution {name}: the trellis has no such stored solution; {folder / SOLUTION.runs} holds "
                         f"{', '.join(stored) or 'none'}")
    return folder / SOLUTION.runs / name


def asked_in(path: Path):
    """What a file that asks something of a run holds, in the strict YAML subset."""
    try:
        return canonical.load_strict(path.read_text(encoding="utf-8"), booleans=True)
    except (ValueError, yaml.YAMLError) as e:
        raise SystemExit(f"{path}: {e}") from None


def test_for(folder: Path, named: str | None, methods_sol: str | None = None) -> dict | None:
    """The test of a stationary period that is asked of a trellis folder's stored solutions: the one `--convergence`
    names, or else the folder's own where it keeps one, for the methods files of this name before the one for all. What a
    test must hold is Bellman's package's to say."""
    of_these = folder / TEST.replace(".", f".{methods_sol}.")
    path = Path(named) if named else of_these if of_these.is_file() else folder / TEST
    if not path.is_file():
        if named:
            raise SystemExit(f"--convergence {named}: no such file")
        return None
    test = asked_in(path)
    if not isinstance(test, dict):
        raise SystemExit(f"{path}: it holds no test of convergence, a mapping")
    return test


def theory_test_for(folder: Path) -> dict | None:
    """What a trellis folder asks of its runs' numbers, where it asks that they be held to the theory: the most they may miss
    an equation of the stage by, as a share of consumption."""
    path = folder / THEORY_TEST
    if not path.is_file():
        return None
    asked = asked_in(path)
    within = asked.get("equations_within") if isinstance(asked, dict) and len(asked) == 1 else None
    if isinstance(within, bool) or not isinstance(within, (int, float)) or within <= 0:
        raise SystemExit(f"{path}: it holds one entry, `equations_within`, a share of consumption above zero; YAML reads 1e-06 as "
                         "text, and 1.0e-06 as a number")
    return {"equations_within": float(within)}


def theory_in_words(said: dict) -> str:
    """What a run's record says of the check against the theory, in a line."""
    if said["verdict"] is None:
        return f"refused: {said['refused']}"
    within, far = said["test"]["equations_within"], said.get("distance")
    missed = [f"{e['equation']}, missed by {e['missed_by']:.2g}" for e in said["equations"] if (e["missed_by"] or 0) > within]
    lines = missed + said["fails"] or said["not_judged"]
    return (f"{said['verdict']} (an equation may be missed by {within:.2g})" + (f": {'; '.join(lines)}" if lines else "")
            + (f"; consumption is at most {far['above']:.2g} above the true solution's and {far['below']:.2g} below it" if far else ""))


def problem_in(record: dict) -> dict:
    """The entries of a record that Bellman's reader holds a run by: under `trellis` at the record's top, as in the
    records of the first stored runs, or under its `extensions`."""
    return record.get("trellis") or (record.get("extensions") or {}).get("trellis") or {}


def said_of(solution: Path) -> tuple[str | None, str | None]:
    """The problem's hash and the run's key in a stored solution's record, each None where it gives none."""
    try:
        record = yaml.safe_load((solution / RECORD).read_text(encoding="utf-8"))
        said = problem_in(record).get("problem_sha256"), record.get("run_key")
    except (OSError, UnicodeDecodeError, yaml.YAMLError, AttributeError):
        return None, None
    return tuple(x if isinstance(x, str) and re.fullmatch("[0-9a-f]{64}", x) else None for x in said)


def files_under(folder: Path, base: Path) -> dict[str, str]:
    """Each file of an adapter's or an executor's copy, by its path from `base`, with its SHA-256. A folder
    `__pycache__` and a name that begins with a dot are left out, as Bellman's package leaves them out."""
    return {str(p.relative_to(base)): sha256_file(p) for p in sorted(folder.rglob("*"))
            if p.is_file() and not any(part == "__pycache__" or part.startswith(".") for part in p.relative_to(folder).parts)}


def run_key(settingized_sha256: str, executor_sha256: str, executor_image: str, solution_sha256: str | None = None) -> str:
    """The key of a run, and of a simulation where the hash of the stored solution it starts from is given."""
    made_of = {"settingized_sha256": settingized_sha256, "executor_sha256": executor_sha256, "executor_image": executor_image}
    return canonical.model_hash(made_of if solution_sha256 is None else {**made_of, "solution_sha256": solution_sha256})


# What its steps wrote ---------------------------------------------------------------------------------------------------

def written(out: Path) -> list[dict]:
    """Every file of the run's folder that the steps wrote, all but the command's own, as an outcome lists outputs."""
    return records.outputs(out, tuple(str(p.relative_to(out)) for p in sorted(out.rglob("*"))
                                      if p.is_file() and str(p.relative_to(out)) not in OWN))


def report_of(out: Path) -> dict | None:
    """The executor's report, or None where it wrote none or one that is no mapping, as a step stopped while it wrote."""
    try:
        report = yaml.safe_load((out / REPORT).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return None
    return report if isinstance(report, dict) else None


def settingized(out: Path) -> dict:
    """The adapter's `problem.json`, or nothing where it wrote none that holds an identifier, as a step stopped while it
    wrote."""
    try:
        problem = json.loads((out / PROBLEM).read_text(encoding="utf-8"))
        held = isinstance(problem["toolkit"], str) and all(
            isinstance(problem["digests"][k], str) for k in ("problem_sha256", "settingized_sha256"))
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    return problem if held else {}


# Images and containers -------------------------------------------------------------------------------------------------

def docker(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    done = subprocess.run(["docker", *args], capture_output=True, text=True)
    if check and done.returncode:
        raise SystemExit(f"docker {' '.join(args[:2])}: {done.stderr.strip()[:400]}")
    return done


@contextlib.contextmanager
def alone(tag: str):
    """One build of an image at a time, on this machine and for this user: of two at once docker fails one, and where
    neither comes from its cache they give one image two IDs, and so one run two keys."""
    import fcntl  # not on Windows, where nothing here is run

    locks = Path(tempfile.gettempdir()) / f"wg1core-{os.getuid()}"
    locks.mkdir(mode=0o700, exist_ok=True)
    with open(locks / re.sub(r"[^A-Za-z0-9._-]", "-", tag), "w", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # let go when the file is closed
        yield


def docker_build(words: list[str], log, cwd: Path | None = None) -> int:
    """Docker's exit code for a build. The image gets no provenance attestation, which carries the build's times: with one,
    every build of an unchanged image has a new ID, and a run on it another key. A variable says so, and not the option
    `--provenance=false`, which docker's older builder refuses, the one it uses where its buildx plugin is missing."""
    return subprocess.run(["docker", "build", *words], cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                          env={**os.environ, "BUILDX_NO_DEFAULT_ATTESTATIONS": "1"}).returncode


def named_by_its_id(tag: str) -> tuple[str, str]:
    """The ID of the image that a name stands for now, and a second name for that image, of its own ID, which no other
    build moves: docker drops an image when its last name moves to another, and then a run in progress has lost it."""
    image_id = docker("image", "inspect", "--format", "{{.Id}}", tag).stdout.strip()
    own = f"{tag.rpartition(':')[0]}:id-{image_id.removeprefix('sha256:')[:12]}"
    docker("tag", tag, own)
    return image_id, own


def build(image: str, tag: str, dockerfile: Path, context: Path, root: Path, repo: dict, env_path: str, out: Path,
          where: dict, arguments: dict | None = None) -> tuple[str, dict, dict]:
    """Builds an image, the package's, the adapter's or the executor's, and returns its ID, its build record and its
    environment block. The log is `build-<image>.log` in the run's folder.

    It is built from what git records of the two folders in the tree the record names, and from no file git ignores, such
    as compiled modules or an old build. With those, two checkouts of one commit gave one tag two images by turns. And it
    gets a second name (`named_by_its_id`)."""
    environment = records.environment(root, repo, env_path, "dockerfile", where["runtime"])
    log_name, tree = BUILD_LOGS[image], records.tree_that_ran(repo)
    with alone(tag), tempfile.TemporaryDirectory(prefix="wg1core-build-") as scratch, \
            open(out / log_name, "w", encoding="utf-8") as log:
        started, clock = records.now(), time.perf_counter()
        file, files = (records.write_tree(root, tree, str(folder.resolve().relative_to(root)), Path(scratch) / name)
                       for name, folder in (("dockerfile", dockerfile.parent), ("context", context)))
        code = docker_build(["--file", str(file / dockerfile.name), "--tag", tag,
                             *[w for k, v in (arguments or {}).items() for w in ("--build-arg", f"{k}={v}")], str(files)], log)
        duration, ended = time.perf_counter() - clock, records.now()
        if code:
            raise SystemExit(f"the {image}'s image did not build; see {out / log_name}")
        image_id, own = named_by_its_id(tag)
    record = {"$schema": CORE_ID, "record_version": records.RECORD_VERSION, "kind": "build", "recorder": identity(),
              "repository": repo, "environment": environment, "image": {"name": own, "id": image_id},
              "where": where, "conditions": {"network": True},
              "when": {"started": started, "ended": ended, "duration_seconds": round(duration, 3)},
              "outcome": {"exit_code": code, "termination": "exited", "log": log_name}}
    return image_id, record, environment


def tag_of(what: str, *made_of: str | None) -> str:
    """An image's name and tag, the tag a hash of what it is built from."""
    return f"{IMAGE_PREFIX}/{re.sub(r'[^a-z0-9_.-]', '-', what.lower())}:{canonical.model_hash(list(made_of))[:12]}"


def checkout_of_bellman(path: str) -> Path:
    """A checkout of Bellman that holds the package and the check's script."""
    bellman = Path(path).resolve()
    needed = [bellman / PACKAGE_STEP / "Dockerfile", bellman / PACKAGE_STEP / CHECK_SCRIPT, bellman / PACKAGE_CONTEXT]
    if not all(p.exists() for p in needed):
        raise SystemExit(f"{bellman}: not a checkout of Bellman with {PACKAGE_CONTEXT}/, {PACKAGE_STEP}/Dockerfile and "
                         f"{PACKAGE_STEP}/{CHECK_SCRIPT}")
    return bellman


def checkout_state(root: Path) -> dict:
    """A checkout's state without its remote: the commit, whether the working tree was dirty, and when it was, the
    working tree's tree, as the core's repository block has them."""
    out = {"commit": records.git("rev-parse", "HEAD", cwd=root), "dirty": bool(records.git("status", "--porcelain", cwd=root))}
    if out["dirty"]:
        out["worktree_tree"] = records.worktree_tree(root)
    return out


def build_package(bellman: Path, root: Path, state: dict, out: Path, where: dict, remote: str | None = None) -> dict:
    """The build record of the image of Bellman's package, built from a checkout in the state given (`checkout_state`).
    It names no repository, and is the trellis schema's `BuildByContent` rather than the core's build record: what was
    built is named by its content, under `source`, since a record may be kept where the checkout's own remote must not be
    named. A public repository is named only where `--bellman-remote` gives one, and then marked unchecked, since whether
    the trees are in its history is not looked up."""
    path = str((bellman / PACKAGE_STEP).relative_to(root))
    environment = records.environment(root, state, path, "dockerfile", where["runtime"])
    tree = subprocess.run(["git", "rev-parse", f"{records.tree_that_ran(state)}:{(bellman / PACKAGE_CONTEXT).relative_to(root)}"],
                          cwd=root, capture_output=True, text=True).stdout.strip() or None
    image, record, _ = build("package", tag_of("bellman-package", environment["sha256"], tree),
                             bellman / PACKAGE_STEP / "Dockerfile", bellman / PACKAGE_CONTEXT, root, state, path, out, where)
    source = {"package_tree": tree, "package_version": package_version(image), **state}
    if remote:
        source["public"] = {"repository": remote, "tree_in_its_history": "not checked"}
    return {("source" if k == "repository" else k): (source if k == "repository" else v)
            for k, v in {**record, "$schema": f"{SCHEMA_ID}#/$defs/BuildByContent"}.items()}


def variables(threads: int | str | None) -> dict[str, str]:
    """The environment variables of every container: the number of threads, where one is given, and folders that the calling user can write."""
    return {**(dict.fromkeys(THREAD_VARIABLES, str(threads)) if threads else {}),
            "HOME": "/tmp", "NUMBA_CACHE_DIR": "/tmp/numba", "MPLCONFIGDIR": "/tmp/mpl"}


def container(name: str, image: str, mounts: list[tuple[Path, str, bool]], words: list[str], caps: dict) -> list[str]:
    cmd = ["docker", "run", "--init", "--name", name, "--user", f"{os.getuid()}:{os.getgid()}",
           "--network", "none", "--cpus", str(caps["cpus"]), "--tmpfs", "/tmp"]
    if caps.get("memory"):
        cmd += ["--memory", caps["memory"]]
    for variable, value in variables(caps["threads"]).items():
        cmd += ["--env", f"{variable}={value}"]
    for source, target, readonly in mounts:
        cmd += ["--mount", f"type=bind,source={source.resolve()},target={target}" + (",readonly" if readonly else "")]
    return cmd + [image] + words


def shown(folder: Path) -> list[tuple[Path, str, bool]]:
    """The mounts that show a container a trellis folder at /trellis, to be read alone. A folder of links to what stands elsewhere
    (trellis_experiment.py) is shown link by link, since in a container a link leads nowhere."""
    if not (folder / TRELLIS).is_symlink():
        return [(folder, "/trellis", True)]
    links = [p for top in sorted(folder.iterdir()) for p in ([top] if top.is_symlink() else sorted(top.iterdir()))]
    return [(link, f"/trellis/{link.relative_to(folder)}", True) for link in links]


def ask(folder: Path, image: str, questions: dict, caps: dict, run: Path | None = None) -> dict:
    """The answers of Bellman's package, in its image, to questions on one trellis folder (trellis_questions.py), with
    no network and everything read-only. `run` is a run's folder the questions are about, wherever it is."""
    name = re.sub(r"[^A-Za-z0-9_.-]", "-", f"wg1-ask-{os.getpid()}-{time.monotonic_ns()}")
    command = container(name, image, [*shown(folder), (QUESTIONS, QUESTIONS_THERE, True),
                                      *([(run, "/run", True)] if run else [])], ["python", QUESTIONS_THERE, "/trellis"], caps)
    command[2:2] = ["--rm", "--interactive"]
    done = subprocess.run(command, input=json.dumps(questions, ensure_ascii=False), capture_output=True, text=True)
    if done.returncode:
        said = done.stderr.strip().splitlines() or [f"exit {done.returncode}"]
        raise SystemExit(f"{folder}: Bellman's package gave no answer: {said[-1][:400]}")
    return json.loads(done.stdout)


def package_version(image: str) -> str | None:
    """The version of the package `bellman` installed in an image, asked with no network."""
    done = docker("run", "--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}", image, "python", "-c",
                  "from importlib.metadata import version; print(version('bellman'))", check=False)
    return (done.stdout.strip() or None) if done.returncode == 0 else None


def interpreter(image: str) -> str | None:
    """The Python version in an image, asked with no network; None where the image has no `python`."""
    done = docker("run", "--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}", image, "python", "-c",
                  "import platform; print(platform.python_version())", check=False)
    return done.stdout.strip() or None if done.returncode == 0 else None


# The record -------------------------------------------------------------------------------------------------------------

def conditions(caps: dict) -> dict:
    out = {"thread_variables": {v: str(caps["threads"]) for v in THREAD_VARIABLES}, "jit_cache": "cold",
           "cpus": caps["cpus"], "network": False}
    if caps.get("memory_bytes"):
        out["memory_bytes"] = caps["memory_bytes"]
    if caps.get("wall_seconds"):
        out["wall_seconds"] = caps["wall_seconds"]
    return out


def execution(script: str, arguments: list[str], environment: dict, image_id: str, repo: dict, where: dict,
              caps: dict, when: dict, outcome: dict, run_id: str, trellis_fields: dict) -> dict:
    return {"$schema": CORE_ID, "record_version": records.RECORD_VERSION, "kind": "execution", "recorder": identity(),
            "run": {"id": run_id}, "repository": repo, "script": script, "arguments": arguments,
            "environment": environment, "image": {"id": image_id}, "where": where, "conditions": conditions(caps),
            "when": when, "outcome": outcome, "extensions": {"trellis": trellis_fields}}


def outcome_of(code: int, termination: str, signal: str | None, outputs: list[dict], log: str) -> dict:
    out = {"exit_code": code, "termination": termination, "output_dir": ".", "outputs": outputs, "log": log}
    if signal:
        out["signal"] = signal
    return out


def write(record: dict, path: Path) -> None:
    """The record, valid, and each block written out where it stands: the strict YAML subset has no anchors."""
    records.validate(record, SCHEMA_ID)
    apart = json.loads(json.dumps(record))
    path.write_text(yaml.safe_dump(apart, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")


def prepare(out: Path, replace: bool) -> None:
    """The run's folder, empty. A folder that is refused is left as it was, and only a run's own folder is emptied, one
    that holds a file a run's folder has, in this form or in the one of 19 December 2026."""
    held = sorted(out.iterdir()) if out.is_dir() else []
    some = ", ".join(p.name for p in held[:4])
    if held and not any(p.name in OWN | {PROBLEM, ARGUMENTS} for p in held):
        raise SystemExit(f"{out} is no run's folder: it holds {some}, and none of the files a run's folder has")
    if held and not replace:
        raise SystemExit(f"{out} holds an earlier run ({some}); give --replace to empty it first")
    out.mkdir(parents=True, exist_ok=True)
    for p in held:
        if p.is_dir() and not p.is_symlink():
            shutil.rmtree(p)
        else:
            p.unlink()


# The commands -----------------------------------------------------------------------------------------------------------

def cmd_trellis_solve(args) -> int:
    return run(SOLUTION, args)


def cmd_trellis_simulate(args) -> int:
    return run(SIMULATION, args)


def run(kind: Kind, args) -> int:
    """One run of a trellis folder, of either kind (the module's text above)."""
    from .runner import container_name, execute, memory_bytes  # the runner's: the wall cap, how a container ended, its removal

    # What the run is of, refused before anything is built or written.
    folder = Path(args.trellis).resolve()
    if not (folder / TRELLIS).is_file():
        raise SystemExit(f"{folder}: no {TRELLIS}")
    adapter = program(folder, "adapter", args.adapter, kind, f"/trellis/adapters/{args.adapter}")
    executor = executor_of(folder, adapter, kind, args.executor)
    parameterization = parameterization_of(folder, args.parameterization)
    start = stored_solution(folder, args.solution) if kind is SIMULATION else None
    methods = methods_of(folder, args, start)
    test = test_for(folder, args.convergence, methods["methods_sol"]) if kind is SOLUTION else None
    theory = theory_test_for(folder)
    bellman = checkout_of_bellman(args.bellman)
    if args.bellman_remote and not records.remote_is_named(records.https_remote(args.bellman_remote)):
        raise SystemExit(f"--bellman-remote {args.bellman_remote}: not an https address a record can name")
    runtime = records.docker_runtime()
    if runtime is None:
        raise SystemExit("docker does not answer: a run of a trellis folder runs only in containers")
    out = Path(args.out).resolve() if args.out else folder / kind.runs / args.run
    if out == start:
        raise SystemExit(f"{out} is the folder of the stored solution it starts from; --out names the simulation's own")

    # The states of the two repositories, read before anything is built or written.
    root, bellman_root = git_root((folder / TRELLIS).resolve().parent), git_root(bellman)
    repo, bellman_state = repository(root), checkout_state(bellman_root)
    prepare(out, args.replace)
    caps = {"cpus": args.cpus, "memory": args.memory, "memory_bytes": memory_bytes(args.memory),
            "wall_seconds": args.wall_seconds, "threads": args.threads}
    # What the run is given, each file hashed as it stands now; what its steps write is added after each.
    digests = {p.which: files_under(p.folder, folder) for p in (adapter, executor)}
    if start:
        digests["solution"] = sha256_file(start / SOLVED)
    its_problem, its_key = said_of(start) if start else (None, None)
    where = records.machine(runtime)
    run_id = f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H-%M-%S}_{args.run}"
    rel = lambda p: str(Path(p).resolve().relative_to(root))  # noqa: E731

    # The images: the package's, the adapter's where its folder holds a Dockerfile, and the executor's.
    package = build_package(bellman, bellman_root, bellman_state, out, where, args.bellman_remote)
    builds, package_id = {"package": package}, package["image"]["id"]
    adapter_image, adapter_env = package_id, package["environment"]
    adapter_sha256 = records.environment(root, repo, rel(adapter.folder), "dockerfile", runtime)["sha256"]
    if (adapter.folder / "Dockerfile").is_file():
        adapter_image, builds["adapter"], adapter_env = build(
            "adapter", tag_of(f"adapter-{adapter.name}", adapter_sha256, package_id), adapter.folder / "Dockerfile",
            adapter.folder, root, repo, rel(adapter.folder), out, where, {"PACKAGE_IMAGE": package["image"]["name"]})
    executor_sha256 = records.environment(root, repo, rel(executor.folder), "dockerfile", runtime)["sha256"]
    executor_image, builds["executor"], executor_env = build(
        "executor", tag_of(f"executor-{executor.name}", executor_sha256), executor.folder / "Dockerfile", executor.folder,
        root, repo, rel(executor.folder), out, where)

    steps, held = {}, {"problem_sha256": None, "toolkit": None, "settingized_sha256": None}
    answers = {"check": None}
    record = {"$schema": SCHEMA_ID, "run_key": None, "extensions": None, "builds": builds, "steps": steps}
    place = out.relative_to(root) if out.is_relative_to(root) else out

    def step(name, image, environment, script, words, arguments, mounts, own=None) -> bool:
        """Runs one step and records it; whether it ended cleanly."""
        log, called = LOGS[name], container_name(name, run_id)
        before = written(out)
        code, termination, signal, when = execute(container(called, image, mounts, words + arguments, caps), caps["threads"],
                                                  {"model": SimpleNamespace(root=root), "caps": caps}, out / log, called)
        outputs = [o for o in written(out) if o not in before]
        steps[name] = execution(script, arguments, environment, image, repo, where, caps, when,
                                outcome_of(code, termination, signal, outputs, log), run_id,
                                {"step": name, "core_version": VERSION, "log_sha256": sha256_file(out / log),
                                 "interpreter": interpreter(image), **(own or {})})
        if code:
            print(f"the {name}'s step failed ({termination}, exit {code}); see {place / log}")
        return code == 0

    def described(which: Program, sha256: str, *states: str) -> dict:
        return {which.which: {"path": rel(which.folder), "sha256": sha256, **{k: which.said.get(k) for k in ("command", *states)}}}

    def keep() -> None:
        """Writes the record as it stands."""
        record["extensions"] = {"trellis": {
            "kind": kind.name, "name": args.run, "parameterization": parameterization, **held, "adapter": adapter.name,
            "executor": executor.name, **({"solution": start.name} if start else {}), **answers, "digests": digests}}
        write(record, out / RECORD)

    def script_of(which: Program) -> str:
        return rel(which.folder / which.script) if which.script else rel(which.folder)

    # The adapter.
    trellis, writable = shown(folder), (out, "/out", False)
    ran = step("adapter", adapter_image, adapter_env, script_of(adapter), adapter.words,
               ["/trellis", parameterization, "/out", *([start.name] if start else [])], [*trellis, writable],
               described(adapter, adapter_sha256, "toolkit", "method", "executor"))
    problem = settingized(out) if ran else {}
    if (out / PROBLEM).is_file():
        digests = {PROBLEM: sha256_file(out / PROBLEM), **digests}
    if problem:
        held = {"problem_sha256": problem["digests"]["problem_sha256"], "toolkit": problem["toolkit"],
                "settingized_sha256": problem["digests"]["settingized_sha256"]}
    if not problem:
        keep()
        if ran:
            print(f"the adapter wrote no settingized {PROBLEM}; see {place}")
        return 1

    # The check of what it wrote.
    by_name = [word for key, name in methods.items() if len(named_in(folder, key)) > 1 for word in (f"--{key.replace('_', '-')}", name)]
    passed = step("check", package_id, package["environment"], f"{PACKAGE_STEP}/{CHECK_SCRIPT}", ["python", CHECK_THERE],
                  ["/trellis", parameterization, f"/out/{PROBLEM}", f"/trellis/adapters/{adapter.name}", *by_name],
                  [*trellis, (out, "/out", True), (bellman / PACKAGE_STEP / CHECK_SCRIPT, CHECK_THERE, True)])
    differences = [line.removeprefix(DIFFERS) for line in (out / LOGS["check"]).read_text(encoding="utf-8").splitlines()
                   if line.startswith(DIFFERS)]
    if passed or differences:
        answers["check"] = {"differences": differences}
    keep()
    if not passed:
        if differences:
            print(f"the adapter changed more than it may attach: {PROBLEM} differs from the package's statement in "
                  f"{', '.join(differences)}")
        return 1
    if start:
        from_, stated = (problem.get("solution") or {}).get("name"), held["problem_sha256"]
        refusal = (f"{PROBLEM} starts from {from_!r}, and the command was given {start.name!r}" if from_ != start.name else
                   None if its_problem == stated else
                   f"the record of {start.relative_to(folder)} names "
                   + (f"another problem, {its_problem[:12]}" if its_problem else "no problem")
                   + f", and the trellis states {stated[:12]} under {parameterization}")
        if refusal:
            print(f"the executor was not started: {refusal}")
            return 1

    # The executor.
    ran = step("executor", executor_image, executor_env, script_of(executor), executor.words, given_to_an_executor(kind),
               [(executor.folder, EXECUTOR_THERE, True), writable, *([(start, SOLUTION_THERE, True)] if start else [])],
               {**described(executor, executor_sha256, "toolkit", "routine", "method"), "report": None,
                **({"solution_run_key": its_key} if start else {})})
    steps["executor"]["extensions"]["trellis"]["report"] = report_of(out)
    digests["results"] = {o["path"]: o["sha256"] for o in written(out) if o["path"] != PROBLEM}
    key = record["run_key"] = run_key(held["settingized_sha256"], executor_sha256, executor_image, digests.get("solution"))
    keep()
    if not ran:
        return 1
    # not "solved", which is a status of the trellis, read from what its folder holds (trellis_status.py)
    print(f"ran: {place}; identifier {held['settingized_sha256'][:12]}; run key {key[:12]}; {RECORD} written")

    # The run read back by Bellman's package.
    said = ask(folder, package_id, {"read_back": {"kind": kind.runs, "name": args.run, "parameterization": parameterization,
                                                  **methods, "test": test}}, caps, out)["read_back"]
    if test is not None and "refusal" not in said:
        answer = said["convergence"]
        answers["convergence"] = {"test": test, "converged": answer.get("converged"),
                                  "largest_difference": answer.get("largest_difference"),
                                  **({"refused": answer["refusal"]} if "refusal" in answer else {})}
        keep()
        print("the test of convergence: " + (f"refused by the package: {answer['refusal']}" if "refusal" in answer else
              ("" if answer["converged"] else "not ") + f"converged, the largest difference {answer['largest_difference']:.3g} "
              f"against {answer['tolerance']:.3g}"))
    if said.get("refusal") or said.get("differences"):
        print("Bellman's package does not count the run: " + (said.get("refusal") or
              f"it differs from the trellis, or from its record, in {', '.join(said['differences'])}"))
        return 1
    print("Bellman's package reads it back with no difference")

    # The run's numbers held to the theory, where the trellis folder asks for that.
    if theory is not None:
        from . import trellis_theory  # it needs the numerical libraries, which nothing else here does

        answers["theory"] = trellis_theory.recorded(out, kind, theory, folder)
        keep()
        print(f"the check against the theory: {theory_in_words(answers['theory'])}")
    return 1 if any("refused" in answers.get(asked, {}) for asked in ("convergence", "theory")) else 0


def add_parser(sub) -> None:
    """The parsers of the commands on trellis folders: this module's two, and those of trellis_status.py, trellis_theory.py,
    trellis_accuracy.py and trellis_experiment.py."""
    test = ("a file that holds a test of a stationary period, in the form of Bellman's working proposal: a question asked "
            f"of a stored solution, and no setting. Without it, the trellis folder's own, {TEST}, where it keeps one")
    q = sub.add_parser("trellis-status", help="the statuses of trellis folders, as Bellman's package reads them, and "
                                              "what their stored runs' records say")
    q.add_argument("folders", nargs="+", help="a trellis folder, or a folder whose own folders are trellis folders")
    q.add_argument("--bellman", required=True, help="a checkout of Bellman, whose package reads the statuses")
    q.add_argument("--convergence", help=f"{test}; and where it keeps none, each run answers by the test it holds")
    q.add_argument("--json", action="store_true", help="print the same as data")
    y = sub.add_parser("trellis-theory", help="a stored solution or simulation held to what the theory says of every right one")
    y.add_argument("runs", nargs="+", help="a run of trellis-solve, <trellis folder>/solutions/<solution>, or of trellis-simulate, "
                                           "<trellis folder>/simulations/<simulation>, or one of an experiment, "
                                           "experiments/<experiment>/runs/<run>/solution or .../simulation")
    y.add_argument("--equations-within", type=float, metavar="SHARE",
                   help="the most the stored numbers may miss an equation of the stage by, as a share of consumption, such "
                        "as 1e-6: one missed by more, or that cannot be asked, makes the exit status 1 (default: what the trellis "
                        f"folder's own {THEORY_TEST} asks, where it keeps one; otherwise not judged for a solution, and 1e-6 for a "
                        "simulation, which has no iteration to leave anything over)")
    z = sub.add_parser("trellis-accuracy", help="stored solutions side by side, by their Euler-equation errors at the same points: "
                                                "a trial")
    z.add_argument("runs", nargs="+", help="a run of trellis-solve, <trellis folder>/solutions/<solution>")
    z.add_argument("--points", type=int, default=1000, help="how many points to ask at (default: 1000)")
    z.add_argument("--lognormal", nargs=3, type=float, metavar=("MEAN", "DEVIATION", "TOP"),
                   help="where to ask: the mean and the standard deviation of the logarithm of resources, and the most resources "
                        "(default: those of the model's own population)")
    z.add_argument("--json", action="store_true", help="print the same as data")
    for kind, what in ((SOLUTION, "one run that solves a trellis: an adapter, the check of what it wrote, an executor"),
                       (SIMULATION, "one run that simulates a trellis from a stored solution, in the same three steps")):
        t = sub.add_parser(f"trellis-{kind.verb}", help=what)
        t.add_argument("trellis", help="the trellis folder")
        t.add_argument("run", metavar=kind.name, help=f"the {kind.name}'s name, the folder {kind.runs}/<{kind.name}>/ by default")
        if kind is SIMULATION:
            t.add_argument("--solution", required=True, help="the stored solution it starts from, by its name")
        t.add_argument("--adapter", required=True, help="the adapter's copy in <trellis folder>/adapters/<name>/")
        t.add_argument("--executor", help="the executor's copy in <trellis folder>/executors/<name>/ (default: the one the "
                                          "adapter's adapter.yml names)")
        t.add_argument("--parameterization", help="the parameterization's name in trellis.yml (default: its only one)")
        t.add_argument(f"--methods-{kind.name[:3]}", help=f"the name in trellis.yml of the methods files by which it is {kind.verb}d "
                                                          "(default: the only one, where the file gives them names)")
        _package(t, required=True)
        if kind is SOLUTION:
            t.add_argument("--convergence", help=f"{test}. The record holds it with its answer")
        t.add_argument("--out", help=f"the run's folder (default: <trellis folder>/{kind.runs}/<{kind.name}>/)")
        t.add_argument("--replace", action="store_true", help="empty the run's folder first, where it holds an earlier run")
        _caps(t)
    e = sub.add_parser("trellis-experiment", help="the runs that an experiment's table lists, made where they are missing, and what they "
                                                  "show side by side: a trial")
    e.add_argument("experiment", help="the experiment's folder, whose experiment.yml lists the runs and whose adapters/ make them")
    _package(e, required=False)
    e.add_argument("--again", metavar="FOLDER", help="make every stored run anew under this folder, and say how nearly its numbers "
                                                     "came out again")
    e.add_argument("--bring-back", action="store_true", help="start each executor that the experiment keeps on each stored run's problem.json "
                                                             "alone, with no adapter and no --bellman, and compare what it writes with "
                                                             "what is stored")
    e.add_argument("--json", action="store_true", help="print the same as data")
    _caps(e)


def _package(parser, required: bool) -> None:
    parser.add_argument("--bellman", required=required, help="a checkout of Bellman: its package states and checks the problem, in the "
                                                             "image built from its adapters/package-step/")
    parser.add_argument("--bellman-remote", help="a public repository of Bellman to name in the record, beside the trees "
                                                 "that were built; whether they are in its history is not checked")


def _caps(parser) -> None:
    parser.add_argument("--cpus", type=float, default=2.0, help="the CPU cap of each container")
    parser.add_argument("--memory", default="4g", help="the memory cap of each container, such as 4g")
    parser.add_argument("--threads", type=int, default=2, help="the thread variables' value in each container")
    parser.add_argument("--wall-seconds", type=float, help="the wall-time cap of each step; a step past it is a timeout")
