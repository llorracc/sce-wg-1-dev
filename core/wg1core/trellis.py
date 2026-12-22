"""A run of a trellis folder: the third contract, the commands `wg1core trellis-solve` and `wg1core trellis-simulate`.

    wg1core trellis-solve <trellis folder> <solution> --adapter <name> --package-step <checkout of Bellman>
        [--out <run folder>] [--arguments <file>] [--replace] [--cpus 2] [--memory 4g] [--threads 2]
        [--wall-seconds <seconds>]
    wg1core trellis-simulate <trellis folder> <simulation> --adapter <name> --package-step <checkout of Bellman> [...]

A trellis folder holds a model's trellis file, its stage files, its prompts and a copy of each adapter, in the form of
Bellman's working proposal of 19 December 2026 (its adapters/README.md). One run solves the trellis under the
parameterization its arguments name, or simulates it from a stored solution they also name, with one adapter, in two
steps, each in a container of its own built here:

- **the package's step,** Bellman's package in the image built from `adapters/package-step/Dockerfile` of the checkout
  of Bellman given, its context that checkout's `packages/bellman`, with the script beside the Dockerfile mounted. It
  reads the trellis folder and writes `problem.json`, which holds the problem's hash, `problem_sha256`;
- **the adapter's step,** the adapter's copy in `<trellis folder>/adapters/<name>/`, in the image built from its
  Dockerfile with that folder as the context, started by the command its `adapter.yml` states, given
  `--trellis /trellis --problem /out/problem.json --arguments /out/arguments.yml --out /out`, and in a simulation
  `--solution /trellis/solutions/<name>` too, the stored solution's folder. It writes the results and `report.yml`.
  Neither the core nor Bellman need be installed in it.

Each command runs an adapter of its own kind, as `adapter.yml` states it. A simulation starts only from a stored solution
of the problem it simulates. Where the folder holds no solution of the name its arguments give under `solution`, nothing
is run; where that solution's record gives another problem's hash than the package's step wrote, or none, the adapter's
step is not run, and the record holds the package's step alone.

Both containers have no network, run as the calling user with `--init`, the thread variables set to `--threads`, the
CPU, memory and wall-time caps given, a scratch /tmp, the trellis folder read-only at /trellis and only the run's folder
writable, at /out.

The run's folder is `<trellis folder>/solutions/<solution>/` or `<trellis folder>/simulations/<simulation>/` unless
`--out` names another, and holds the run's `arguments.yml`, which `--arguments` copies there. A folder that holds
anything else is refused unless `--replace` is given, which empties it but for `arguments.yml` first. A command that is
refused leaves the folder as it was, and `--replace` empties a run's own folder only: never one that holds none of the
files below, nor the folder of the stored solution a simulation starts from. The command writes there, beside what the
steps write, each step's log, `problem.log` and `solve.log` or `simulate.log`, and `record.yml`
(`schemas/trellis-record.schema.json`):

- at the top, under `extensions.trellis`, what Bellman's reader holds a run by: the problem's hash and the
  parameterization, against the trellis, and under `digests` the hash of each file, of those the run was given, as they
  stood before anything was built, and of those its steps wrote, after each step. No step repeats them, except that its
  outcome lists its outputs, as the core's execution record does;
- the run's key, the build record of each image, and the execution record of each step, each in the form of the core's
  execution record, with what is the step's own under its `extensions.trellis`.

The repository's state is read before anything is built or written. Bellman's code is named by its content, never by the
remote of the checkout given (`package_step`).

The run's key is the canonical hash of the problem's hash, the hash of the adapter's folder (the core's hash of an
environment: each file's SHA-256, then the sorted listing of type, mode, hash and path), the adapter's image ID and the
canonical hash of the arguments, and for a simulation the hash of the stored solution's `solution.json`, since the
arguments give its name alone. The prompt's hash is in the record and not in the key: a change of a number needs no
prompt.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import subprocess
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
PACKAGE_STEP = "adapters/package-step"     # in a checkout of Bellman: the Dockerfile and the script
PACKAGE_CONTEXT = "packages/bellman"       # in a checkout of Bellman: the package, the image's build context
PACKAGE_SCRIPT = "stated_problem.py"
STEP_SCRIPT = "/opt/step/stated_problem.py"
TRELLIS = "trellis.yml"
ARGUMENTS, PROBLEM, RECORD, REPORT = "arguments.yml", "problem.json", "record.yml", "report.yml"
SOLVED = "solution.json"                   # what a stored solution holds, and a simulation starts from


class Kind(NamedTuple):
    """One of the two kinds of run of a trellis folder."""
    name: str  # its adapters' `kind`, its prompt `prompts/<name>.md`, and what a run of it is called
    runs: str  # the folder of its stored runs
    step: str  # its adapter's step, in the record and in the logs' names


SOLUTION, SIMULATION = Kind("solution", "solutions", "solve"), Kind("simulation", "simulations", "simulate")
LOGS = {step: f"{step}.log" for step in ("problem", SOLUTION.step, SIMULATION.step)}
BUILD_LOGS = {step: f"build-{step}.log" for step in LOGS}
# the commands' own files and the package's step's, never a result
OWN = {ARGUMENTS, PROBLEM, RECORD, *LOGS.values(), *BUILD_LOGS.values()}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_root(path: Path) -> Path:
    done = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=path, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"{path} is not in a git checkout: a record names the repository a run read")
    return Path(done.stdout.strip()).resolve()


def repository(root: Path) -> dict:
    """The repository block, refused where the origin is not a remote a record may name."""
    repo = records.repository(root)
    if not records.remote_is_named(repo["remote"]):
        raise SystemExit(f"{root}: its origin, {repo['remote']}, is not a remote a record can name")
    return repo


def adapter_command(spec: dict, folder: Path, name: str) -> tuple[list[str], str | None]:
    """The adapter's command in its container, each word that names a file of the adapter's folder rewritten to that
    file's place under /trellis, and the first such file, which the record names as the script."""
    command = spec.get("command")
    if not (isinstance(command, list) and command and all(isinstance(w, str) for w in command)):
        raise SystemExit(f"adapters/{name}/adapter.yml: `command` must be a list of words")
    words, script = [], None
    for w in command:
        if (folder / w).is_file():
            words.append(f"/trellis/adapters/{name}/{w}")
            script = script or w
        else:
            words.append(w)
    return words, script


def arguments_in(path: Path) -> dict:
    """A run's arguments, which name the parameterization."""
    if not path.is_file():
        raise SystemExit(f"{path}: no such file; --arguments names the run's arguments, kept in its folder as {ARGUMENTS}")
    arguments = canonical.load_strict(path.read_text(encoding="utf-8"), booleans=True)
    if not isinstance(arguments, dict) or not isinstance(arguments.get("parameterization"), str):
        raise SystemExit(f"{path}: it names the parameterization under `parameterization`")
    return arguments


def stored_solution(folder: Path, arguments: dict, where: Path) -> str:
    """The name of the stored solution a simulation starts from, which its arguments give under `solution`."""
    stored = sorted(p.parent.name for p in (folder / SOLUTION.runs).glob(f"*/{SOLVED}"))
    name = arguments.get(SOLUTION.name)
    if name not in stored:
        wrong = ("it names no stored solution under `solution`, the one a simulation starts from" if name is None else
                 f"it names {name!r} under `solution`, and the trellis has no such stored solution")
        raise SystemExit(f"{where}: {wrong}; {folder / SOLUTION.runs} holds {', '.join(stored) or 'none'}")
    return name


def problem_in(record: dict) -> dict:
    """The entries of a record that Bellman's reader holds against the trellis, `problem_sha256` and `parameterization`:
    under `trellis` at the record's top, as in a form before the core's draft 3, or under its `extensions`."""
    return record.get("trellis") or (record.get("extensions") or {}).get("trellis") or {}


def said_of(solution: Path) -> tuple[str | None, str | None]:
    """The problem's hash and the run's key in a stored solution's record, each None where it gives none."""
    try:
        record = yaml.safe_load((solution / RECORD).read_text(encoding="utf-8"))
        said = problem_in(record).get("problem_sha256"), record.get("run_key")
    except (OSError, UnicodeDecodeError, yaml.YAMLError, AttributeError):
        return None, None
    return tuple(x if isinstance(x, str) and re.fullmatch("[0-9a-f]{64}", x) else None for x in said)


def run_key(problem_sha256: str, adapter_sha256: str, adapter_image: str, arguments: dict,
            solution_sha256: str | None = None) -> str:
    """The key of a run, and of a simulation where the hash of the stored solution it starts from is given."""
    made_of = {"problem_sha256": problem_sha256, "adapter_sha256": adapter_sha256, "adapter_image": adapter_image,
               "arguments_sha256": canonical.model_hash(arguments)}
    return canonical.model_hash(made_of if solution_sha256 is None else {**made_of, "solution_sha256": solution_sha256})


def files_under(folder: Path, base: Path) -> dict[str, str]:
    """Each file under a folder, by its path from `base`, with its SHA-256; caches left out."""
    return {str(p.relative_to(base)): sha256_file(p) for p in sorted(folder.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts}


def results_of(out: Path) -> list[dict]:
    """What the adapter's step wrote: every file of the run's folder but the command's own and the package's step's."""
    names = tuple(str(p.relative_to(out)) for p in sorted(out.rglob("*"))
                  if p.is_file() and str(p.relative_to(out)) not in OWN)
    return records.outputs(out, names)


def report_of(out: Path) -> dict | None:
    """The adapter's report, or None where it wrote none or one that is no mapping, as a step stopped while it wrote."""
    try:
        report = yaml.safe_load((out / REPORT).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return None
    return report if isinstance(report, dict) else None


def docker(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    done = subprocess.run(["docker", *args], capture_output=True, text=True)
    if check and done.returncode:
        raise SystemExit(f"docker {' '.join(args[:2])}: {done.stderr.strip()[:400]}")
    return done


def build(step: str, tag: str, dockerfile: Path, context: Path, root: Path, repo: dict, env_path: str, out: Path,
          where: dict, name_repository: bool = True) -> tuple[str, dict, dict]:
    """Builds a step's image and returns its ID, its build record and its environment block. The log is
    `build-<step>.log` in the run's folder. Without `name_repository` the build record names no repository, and is
    then the trellis schema's `BuildByContent` rather than the core's build record: the package's step's image is
    named by the trees it was built from (`package_step`), never by the remote of the checkout of Bellman it was given."""
    environment = records.environment(root, repo, env_path, "dockerfile", where["runtime"])
    log_name = BUILD_LOGS[step]
    started, clock = records.now(), _clock()
    with open(out / log_name, "w", encoding="utf-8") as log:
        # Without a provenance attestation, which carries the build's times, so that a build from the cache gives the
        # same image ID, and with it the same run key; with one, every build of an unchanged image has a new ID.
        code = subprocess.run(["docker", "build", "--provenance=false", "--file", str(dockerfile), "--tag", tag,
                               str(context)],
                              stdout=log, stderr=subprocess.STDOUT).returncode
    duration, ended = _clock() - clock, records.now()
    if code:
        raise SystemExit(f"the {step} step's image did not build; see {out / log_name}")
    image_id = docker("image", "inspect", "--format", "{{.Id}}", tag).stdout.strip()
    record = {"$schema": CORE_ID, "record_version": records.RECORD_VERSION, "kind": "build", "recorder": identity(),
              "repository": repo, "environment": environment, "image": {"name": tag, "id": image_id},
              "where": where, "conditions": {"network": True},
              "when": {"started": started, "ended": ended, "duration_seconds": round(duration, 3)},
              "outcome": {"exit_code": code, "termination": "exited", "log": log_name}}
    if not name_repository:
        del record["repository"]
        record["$schema"] = f"{SCHEMA_ID}#/$defs/BuildByContent"
    return image_id, record, environment


def checkout_of_bellman(path: str) -> Path:
    """A checkout of Bellman that holds the package and the package's step."""
    bellman = Path(path).resolve()
    if not (bellman / PACKAGE_STEP / "Dockerfile").is_file() or not (bellman / PACKAGE_CONTEXT).is_dir():
        raise SystemExit(f"{bellman}: not a checkout of Bellman with {PACKAGE_STEP}/Dockerfile and {PACKAGE_CONTEXT}/")
    return bellman


def build_package_step(bellman: Path, root: Path, state: dict, out: Path, where: dict) -> tuple[str, dict, dict, str | None]:
    """The image of the package's step, built from a checkout of Bellman in the state given (`checkout_state`): its ID,
    its build record, its environment block, and the tree of the package it was built from."""
    path = str((bellman / PACKAGE_STEP).relative_to(root))
    step_env = records.environment(root, state, path, "dockerfile", where["runtime"])
    package_tree = subprocess.run(["git", "rev-parse", f"{records.tree_that_ran(state)}:"
                                   f"{(bellman / PACKAGE_CONTEXT).relative_to(root)}"],
                                  cwd=root, capture_output=True, text=True).stdout.strip() or None
    tag = f"{IMAGE_PREFIX}/package-step:{canonical.model_hash([step_env['sha256'], package_tree])[:12]}"
    return (*build("problem", tag, bellman / PACKAGE_STEP / "Dockerfile", bellman / PACKAGE_CONTEXT, root, state, path,
                   out, where, name_repository=False), package_tree)


def _clock() -> float:
    import time
    return time.perf_counter()


def container(name: str, image: str, mounts: list[tuple[Path, str, bool]], words: list[str], caps: dict) -> list[str]:
    cmd = ["docker", "run", "--init", "--name", name, "--user", f"{os.getuid()}:{os.getgid()}",
           "--network", "none", "--cpus", str(caps["cpus"])]
    if caps.get("memory"):
        cmd += ["--memory", caps["memory"]]
    for v in THREAD_VARIABLES:
        cmd += ["--env", f"{v}={caps['threads']}"]
    cmd += ["--tmpfs", "/tmp", "--env", "HOME=/tmp", "--env", "NUMBA_CACHE_DIR=/tmp/numba", "--env", "MPLCONFIGDIR=/tmp/mpl"]
    for source, target, readonly in mounts:
        cmd += ["--mount", f"type=bind,source={source},target={target}" + (",readonly" if readonly else "")]
    return cmd + [image] + words


def checkout_state(root: Path) -> dict:
    """A checkout's state without its remote: the commit, whether the working tree was dirty, and when it was, the
    working tree's tree, as the core's repository block has them."""
    out = {"commit": records.git("rev-parse", "HEAD", cwd=root), "dirty": bool(records.git("status", "--porcelain", cwd=root))}
    if out["dirty"]:
        out["worktree_tree"] = records.worktree_tree(root)
    return out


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
    records.validate(record, SCHEMA_ID)
    path.write_text(yaml.safe_dump(record, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")


def prepare(out: Path, arguments_file: str | None, replace: bool) -> None:
    """The run's folder, holding the run's arguments and nothing else. A folder that is refused is left as it was, and
    only a run's own folder is emptied, one that holds a file the commands or the package's step write there."""
    held = sorted(out.iterdir()) if out.is_dir() else []
    others = [p for p in held if p.name != ARGUMENTS]
    some = ", ".join(p.name for p in others[:4])
    if others and not any(p.name in OWN for p in held):
        raise SystemExit(f"{out} is no run's folder: it holds {some}, and none of the files a run's folder has")
    if others and not replace:
        raise SystemExit(f"{out} holds an earlier run ({some}); give --replace to empty it but for {ARGUMENTS}")
    out.mkdir(parents=True, exist_ok=True)
    if arguments_file:
        source = Path(arguments_file).resolve()
        if source != (out / ARGUMENTS).resolve():
            (out / ARGUMENTS).write_bytes(source.read_bytes())
    if not (out / ARGUMENTS).is_file():
        raise SystemExit(f"{out}: no {ARGUMENTS}; give --arguments <file>")
    for p in others:
        if p.is_dir() and not p.is_symlink():
            import shutil
            shutil.rmtree(p)
        else:
            p.unlink()


def cmd_trellis_solve(args) -> int:
    return run(SOLUTION, args)


def cmd_trellis_simulate(args) -> int:
    return run(SIMULATION, args)


def run(kind: Kind, args) -> int:
    """One run of a trellis folder, of either kind (the module's text above)."""
    from .runner import execute, memory_bytes  # the runner's own: the wall cap, how a container ended, its removal

    folder = Path(args.trellis).resolve()
    if not (folder / TRELLIS).is_file():
        raise SystemExit(f"{folder}: no {TRELLIS}")
    adapter = folder / "adapters" / args.adapter
    if not (adapter / "adapter.yml").is_file() or not (adapter / "Dockerfile").is_file():
        raise SystemExit(f"{adapter}: an adapter's copy holds adapter.yml and a Dockerfile")
    spec = yaml.safe_load((adapter / "adapter.yml").read_text(encoding="utf-8")) or {}
    if spec.get("kind") != kind.name:
        raise SystemExit(f"adapters/{args.adapter}/adapter.yml: its `kind` is {spec.get('kind')!r}, and trellis-{kind.step} "
                         f"runs an adapter whose kind is {kind.name!r}")
    words, script = adapter_command(spec, adapter, args.adapter)
    bellman = checkout_of_bellman(args.package_step)
    if args.package_remote and not records.remote_is_named(records.https_remote(args.package_remote)):
        raise SystemExit(f"--package-remote {args.package_remote}: not an https address a record can name")
    runtime = records.docker_runtime()
    if runtime is None:
        raise SystemExit("docker does not answer: a run of a trellis folder runs only in containers")
    out = Path(args.out).resolve() if args.out else folder / kind.runs / args.run
    given = Path(args.arguments) if args.arguments else out / ARGUMENTS
    arguments = arguments_in(given)
    parameterization = arguments["parameterization"]
    start = folder / SOLUTION.runs / stored_solution(folder, arguments, given) if kind is SIMULATION else None
    if out == start:
        raise SystemExit(f"{out} is the folder of the stored solution it starts from; --out names the simulation's own")

    # The states of the two repositories, read before anything is built or written.
    root, bellman_root = git_root(folder), git_root(bellman)
    # Bellman's checkout is named by its state and its trees, never by its remote: a record may be kept where its
    # development repository must not be named. `--package-remote` names a public repository, unchecked.
    repo, bellman_repo = repository(root), checkout_state(bellman_root)
    prepare(out, args.arguments, args.replace)
    caps = {"cpus": args.cpus, "memory": args.memory, "memory_bytes": memory_bytes(args.memory),
            "wall_seconds": args.wall_seconds, "threads": args.threads}
    # What the run is given, each file hashed as it stands now; what its steps write is added after each.
    prompt = folder / "prompts" / f"{kind.name}.md"
    digests = {TRELLIS: sha256_file(folder / TRELLIS), "stages": files_under(folder / "stages", folder),
               "prompt": sha256_file(prompt) if prompt.is_file() else None, "adapter": files_under(adapter, folder),
               ARGUMENTS: sha256_file(out / ARGUMENTS)}
    if start:
        digests[SOLVED] = sha256_file(start / SOLVED)
    its_problem, its_key = said_of(start) if start else (None, None)
    where = records.machine(runtime)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    run_id = f"{stamp}_{args.run}"
    rel = lambda p: str(Path(p).resolve().relative_to(root))  # noqa: E731

    # The two images.
    package_image, package_build, package_env, package_tree = build_package_step(bellman, bellman_root, bellman_repo,
                                                                                 out, where)
    adapter_env = records.environment(root, repo, rel(adapter), "dockerfile", runtime)
    adapter_tag = f"{IMAGE_PREFIX}/adapter-{re.sub(r'[^a-z0-9_.-]', '-', args.adapter.lower())}:{adapter_env['sha256'][:12]}"
    adapter_image, adapter_build, _ = build(kind.step, adapter_tag, adapter / "Dockerfile", adapter, root, repo,
                                            rel(adapter), out, where)
    ctx = {"model": SimpleNamespace(root=root), "caps": caps}
    mounts = [(folder, "/trellis", True), (out, "/out", False)]
    name = lambda step: re.sub(r"[^A-Za-z0-9_.-]", "-", f"wg1-{run_id}-{step}")[:120]  # noqa: E731

    # The package's step.
    p_words = ["python", STEP_SCRIPT, "/trellis", parameterization, f"/out/{PROBLEM}"]
    p_cmd = container(name("problem"), package_image,
                      mounts + [(bellman / PACKAGE_STEP / PACKAGE_SCRIPT, STEP_SCRIPT, True)], p_words, caps)
    code, termination, signal, when = execute(p_cmd, caps["threads"], ctx, out / LOGS["problem"], name("problem"))
    # a step stopped while it wrote, as by the wall-time cap, leaves a file that is no stated problem
    problem = json.loads((out / PROBLEM).read_text(encoding="utf-8")) if code == 0 and (out / PROBLEM).is_file() else None
    problem_sha256 = ((problem or {}).get("digests") or {}).get("problem_sha256")
    if (out / PROBLEM).is_file():
        digests[PROBLEM] = sha256_file(out / PROBLEM)
    p_fields = {"step": "problem", "core_version": VERSION,
                "package_step": package_step(bellman_repo, package_env, package_tree, package_image,
                                             package_version(package_image), args.package_remote),
                "log_sha256": sha256_file(out / LOGS["problem"]), "interpreter": interpreter(package_image)}
    steps = {"problem": execution(f"{p_fields['package_step']['path']}/{PACKAGE_SCRIPT}", p_words[2:], package_env,
                                  package_image, repo, where, caps, when,
                                  outcome_of(code, termination, signal, records.outputs(out, (PROBLEM,)), LOGS["problem"]),
                                  run_id, p_fields)}
    record = {"$schema": SCHEMA_ID, "run_key": None,
              "extensions": {"trellis": {"problem_sha256": problem_sha256, "parameterization": parameterization,
                                         "digests": digests}},
              "builds": {"problem": package_build, kind.step: adapter_build}, "steps": steps}
    if code != 0 or problem_sha256 is None:
        write(record, out / RECORD)
        print(f"the package's step failed ({termination}, exit {code}); see {out / LOGS['problem']}")
        return 1
    if start and its_problem != problem_sha256:
        write(record, out / RECORD)
        said = f"another problem, {its_problem[:12]}" if its_problem else "no problem"
        print(f"the adapter's step was not run: the record of {start.relative_to(folder)} names {said}, and the trellis "
              f"states {problem_sha256[:12]} under {parameterization}")
        return 1

    # The adapter's step.
    log, own = LOGS[kind.step], {kind.name: args.run}
    a_words = words + ["--trellis", "/trellis", "--problem", f"/out/{PROBLEM}", "--arguments", f"/out/{ARGUMENTS}",
                       "--out", "/out"]
    if start:
        a_words += ["--solution", f"/trellis/{start.relative_to(folder)}"]
        own.update({SOLUTION.name: start.name, "solution_run_key": its_key})
    a_cmd = container(name(kind.step), adapter_image, mounts, a_words, caps)
    code, termination, signal, when = execute(a_cmd, caps["threads"], ctx, out / log, name(kind.step))
    results = results_of(out)
    digests["results"] = {o["path"]: o["sha256"] for o in results}
    a_fields = {"step": kind.step, "core_version": VERSION, **own,
                "adapter": {"name": args.adapter, "path": rel(adapter), "sha256": adapter_env["sha256"],
                            **{k: spec.get(k) for k in ("command", "toolkit", "method")}},
                "arguments_sha256": canonical.model_hash(arguments), "arguments": arguments, "report": report_of(out),
                "log_sha256": sha256_file(out / log), "interpreter": interpreter(adapter_image)}
    script_path = rel(adapter / script) if script else rel(adapter)
    steps[kind.step] = execution(script_path, a_words[len(words):], adapter_env, adapter_image, repo, where, caps, when,
                                 outcome_of(code, termination, signal, results, log), run_id, a_fields)
    key = record["run_key"] = run_key(problem_sha256, adapter_env["sha256"], adapter_image, arguments, digests.get(SOLVED))
    write(record, out / RECORD)
    shown = out.relative_to(root) if out.is_relative_to(root) else out
    if code != 0:
        print(f"the adapter's step failed ({termination}, exit {code}); see {shown / log}")
        return 1
    # not "solved", which is a status of the trellis, read from what its folder holds (trellis_status.py)
    print(f"ran: {shown}; problem {problem_sha256[:12]}; run key {key[:12]}; {RECORD} written")
    return 0


def package_step(state: dict, environment: dict, package_tree: str | None, image_id: str, version: str | None,
                 remote: str | None) -> dict:
    """The package's step named by its content: the tree of Bellman's package that was built, the tree and the hash
    of the step's folder, the package's version in the image, the image, and the checkout's commit and state; a public
    repository only where `--package-remote` names one, and then marked unchecked, since whether that tree is in its
    history is not looked up."""
    out = {"path": environment["path"], "step_tree": environment.get("git_tree"), "step_sha256": environment["sha256"],
           "package_tree": package_tree, "package_version": version, "image": image_id, **state}
    if remote:
        out["public"] = {"repository": remote, "tree_in_its_history": "not checked"}
    return out


def add_parser(sub) -> None:
    """The parsers of the commands on trellis folders, this module's two and trellis_status.py's."""
    q = sub.add_parser("trellis-status", help="the statuses of trellis folders, as Bellman's package reads them, and "
                                              "what their stored runs' records say")
    q.add_argument("folders", nargs="+", help="a trellis folder, or a folder whose own folders are trellis folders")
    q.add_argument("--package-step", required=True, help="a checkout of Bellman, whose package reads the statuses")
    q.add_argument("--json", action="store_true", help="print the same as data")
    for kind, what in ((SOLUTION, "one run that solves a trellis: the package's step, then a solution adapter's"),
                       (SIMULATION, "one run that simulates a trellis from a stored solution: the package's step, then a "
                                    "simulation adapter's")):
        t = sub.add_parser(f"trellis-{kind.step}", help=what)
        t.add_argument("trellis", help="the trellis folder")
        t.add_argument("run", metavar=kind.name, help=f"the {kind.name}'s name, the folder {kind.runs}/<{kind.name}>/ by default")
        t.add_argument("--adapter", required=True, help="the adapter's copy in <trellis folder>/adapters/<name>/")
        t.add_argument("--package-step", required=True, help="a checkout of Bellman, whose adapters/package-step/ builds "
                                                             "the package's step")
        t.add_argument("--package-remote", help="a public repository of Bellman to name in the record, beside the trees "
                                                "that were built; whether they are in its history is not checked")
        t.add_argument("--out", help=f"the run's folder (default: <trellis folder>/{kind.runs}/<{kind.name}>/)")
        t.add_argument("--arguments", help="the run's arguments, copied into the run's folder as arguments.yml"
                                           + (", which name the stored solution under `solution`" if kind is SIMULATION else ""))
        t.add_argument("--replace", action="store_true", help="empty the run's folder, but for arguments.yml, first")
        t.add_argument("--cpus", type=float, default=2.0, help="the CPU cap of each container")
        t.add_argument("--memory", default="4g", help="the memory cap of each container, such as 4g")
        t.add_argument("--threads", type=int, default=2, help="the thread variables' value in each container")
        t.add_argument("--wall-seconds", type=float, help="the wall-time cap of each step; a step past it is a timeout")
