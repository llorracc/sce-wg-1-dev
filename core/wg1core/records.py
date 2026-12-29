"""The run registry's records (../../schemas/execution-record.md): what the runner writes for every build and every
job, in the format of `schemas/execution-record.schema.json`, the core every project shares, with a model
repository's fields under its namespace (`schemas/runs.registry.schema.json`). Everything here is a fact read from
git, the machine or the job; nothing is inferred.

The repository's state: the remote normalized to https, the commit, whether the working tree was dirty by
`git status --porcelain`, and when it was, the tree of the working tree written through a temporary index. An
environment's hash is taken over the files git records under its directory in the tree that ran, each blob read from
git, then a sorted listing hashed, so that untracked files and caches never enter it and two specifications compare
file by file.

A record names the draft of the schema it was written under, by the identifier in its `$schema`. The core writes
records of its own draft and holds every earlier draft a published core wrote, in `schemas/earlier/`, so that a record
written under one is checked against it and not against a draft it was never meant to match.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import platform
import re
import subprocess
import tempfile
import time
from pathlib import Path

SCHEMAS = Path(__file__).resolve().parent / "schemas"
CORE_SCHEMA = SCHEMAS / "execution-record.schema.json"
MODEL_SCHEMA = SCHEMAS / "runs.registry.schema.json"
TRELLIS_SCHEMA = SCHEMAS / "trellis-record.schema.json"  # the record of a run of a trellis folder (trellis.py)
RECORD_VERSION = "0.1.0-draft.4"
MODEL_SCHEMA_ID = json.loads(MODEL_SCHEMA.read_text(encoding="utf-8"))["$id"]
EARLIER = SCHEMAS / "earlier"


def git(*args: str, cwd: Path) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout.strip()


def now() -> str:
    """An RFC 3339 stamp with an offset, to the second, as the schema's pattern wants."""
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def https_remote(url: str) -> str:
    """A remote normalized to the https form a catalog names: ssh and git forms rewritten, `.git` dropped."""
    u = url.strip()
    if u.startswith("git@") and ":" in u:
        host, _, path = u[4:].partition(":")
        u = f"https://{host}/{path}"
    elif u.startswith("ssh://"):
        u = "https://" + u[6:].split("@", 1)[-1]
    elif u.startswith("git://"):
        u = "https://" + u[6:]
    return u[:-4] if u.endswith(".git") else u


def worktree_tree(root: Path, tries: int = 4) -> str:
    """The tree of the working tree as it is, tracked changes and untracked unignored files included, written
    through a temporary index that both commands read, so that the real index is neither read nor changed.

    git fails where a file it has listed is gone when it reads it, as when another run in the same working tree empties
    or writes its folder at that moment. The tree is then read again from the start, up to `tries` times in all."""
    index = tempfile.mktemp(prefix="wg1-index-")
    env = {**os.environ, "GIT_INDEX_FILE": index}
    try:
        for args in (["add", "-A"], ["write-tree"]):
            done = subprocess.run(["git", *args], cwd=root, env=env, capture_output=True, text=True)
            if done.returncode and tries > 1:
                time.sleep(0.5)
                return worktree_tree(root, tries - 1)
            if done.returncode:
                raise RuntimeError(f"git {' '.join(args)} on a temporary index: {done.stderr.strip()}")
        return done.stdout.strip()
    finally:
        Path(index).unlink(missing_ok=True)


def repository(root: Path) -> dict:
    """The repository block: remote, commit, dirty, and the working tree's tree when dirty."""
    out = {"remote": https_remote(git("remote", "get-url", "origin", cwd=root)), "commit": git("rev-parse", "HEAD", cwd=root),
           "dirty": bool(git("status", "--porcelain", cwd=root))}
    if out["dirty"]:
        out["worktree_tree"] = worktree_tree(root)
    return out


def tree_that_ran(repo: dict) -> str:
    return repo["worktree_tree"] if repo["dirty"] else repo["commit"]


def tree_files(root: Path, tree: str, path: str) -> list[tuple[str, bytes, bytes]]:
    """The files git records under a directory in a tree: each one's mode, its path from the directory, and its bytes, or
    a symbolic link's text.

    `git ls-tree -r -z <tree> -- <path>` lists what git records there, never the index or the files on disk; `-z` gives
    each name as it is, where without it git quotes a name with a byte outside ASCII, a quote, a backslash or a control
    character, as `core.quotePath` says, so two machines could read one tree differently."""
    done = subprocess.run(["git", "ls-tree", "-r", "-z", tree, "--", path], cwd=root, capture_output=True)
    if done.returncode:
        raise RuntimeError(f"git ls-tree -r -z {tree} -- {path}: {done.stderr.decode('utf-8', 'replace').strip()}")
    prefix = path.encode("utf-8")
    entries = []
    for entry in done.stdout.split(b"\0"):
        if not entry:
            continue
        meta, _, name = entry.partition(b"\t")
        mode, kind, obj = meta.decode("ascii").split()
        if kind == "blob":
            entries.append((mode, name[len(prefix):].lstrip(b"/") if name.startswith(prefix) else name, obj))
    if not entries:
        raise RuntimeError(f"nothing tracked under {path} in {tree[:12]}")
    held = subprocess.run(["git", "cat-file", "--batch"], cwd=root, capture_output=True,
                          input="".join(f"{obj}\n" for _, _, obj in entries).encode("ascii")).stdout
    files, at = [], 0
    for mode, name, obj in entries:                 # each answer is `<name> blob <size>`, a line, the bytes, a line's end
        end = held.find(b"\n", at)
        said = held[at:end].split()
        if end < 0 or len(said) != 3:
            raise RuntimeError(f"git cat-file: {obj}, which {tree[:12]} records under {path}, is not read")
        files.append((mode, name, held[end + 1:end + 1 + int(said[2])]))
        at = end + 2 + int(said[2])
    return files


def write_tree(root: Path, tree: str, path: str, into: Path) -> Path:
    """Writes the files git records under a directory in a tree into a new folder, and nothing else: no file git ignores,
    and each with the mode git records, so that every checkout of a tree gives the same folder."""
    for mode, name, held in tree_files(root, tree, path):
        file = into / os.fsdecode(name)
        file.parent.mkdir(parents=True, exist_ok=True)
        if mode == "120000":
            file.symlink_to(os.fsdecode(held))
        else:
            file.write_bytes(held)
            file.chmod(0o755 if mode == "100755" else 0o644)
    for folder in [into, *(p for p in into.rglob("*") if p.is_dir() and not p.is_symlink())]:
        folder.chmod(0o755)
    return into


def files_in(folder: Path) -> list[tuple[str, bytes, bytes]]:
    """The files of a folder as it stands, each as `tree_files` lists one of a tree, whether git would record it or not. A
    folder `__pycache__` is left out."""
    files = []
    for path in folder.rglob("*"):
        name = path.relative_to(folder)
        if path.is_symlink():
            files.append(("120000", os.fsencode(name.as_posix()), os.fsencode(os.readlink(path))))
        elif path.is_file() and "__pycache__" not in name.parts:
            files.append(("100755" if path.stat().st_mode & 0o100 else "100644", os.fsencode(name.as_posix()), path.read_bytes()))
    return files


def listing_hash(files: list[tuple[str, bytes, bytes]]) -> str:
    """The schema's hash of an environment directory, from its files as `tree_files` lists them. Each file's bytes, or a
    symbolic link's text, are hashed alone; then the listing `<type> <mode> <sha256> <path>` with the path relative to the
    directory, sorted bytewise on the path, is hashed."""
    lines = sorted((name, f"{'link' if mode == '120000' else 'blob'} {mode} {hashlib.sha256(held).hexdigest()} ".encode("ascii")
                    + name + b"\n") for mode, name, held in files)
    return hashlib.sha256(b"".join(text for _, text in lines)).hexdigest()


def environment_hash(root: Path, tree: str, path: str) -> tuple[str, str | None]:
    """The hash of an environment directory in a tree (`listing_hash`), and git's own name for that directory's tree."""
    digest = listing_hash(tree_files(root, tree, path))
    done = subprocess.run(["git", "rev-parse", f"{tree}:{path}"], cwd=root, capture_output=True, text=True)
    return digest, (done.stdout.strip() if done.returncode == 0 else None)


def environment(root: Path, repo: dict, path: str, kind: str, builder: str | None = None) -> dict:
    digest, git_tree = environment_hash(root, tree_that_ran(repo), path)
    out = {"path": path, "kind": kind, "sha256": digest}
    if git_tree:
        out["git_tree"] = git_tree
    if builder:
        out["builder"] = builder
    return out


def _read(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""


def ci_run() -> dict | None:
    """The continuous-integration run executing this process, as the schema's `ci` block, read from the provider's own
    variables: GitHub Actions today, its run identifier and the address of the attempt that ran. None on a workstation."""
    env = os.environ
    if env.get("GITHUB_ACTIONS") != "true" or not env.get("GITHUB_RUN_ID"):
        return None
    out = {"provider": "github-actions", "run_id": env["GITHUB_RUN_ID"]}
    if env.get("GITHUB_REPOSITORY"):
        server = env.get("GITHUB_SERVER_URL") or "https://github.com"
        attempt = f"/attempts/{env['GITHUB_RUN_ATTEMPT']}" if env.get("GITHUB_RUN_ATTEMPT") else ""
        out["url"] = f"{server}/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}{attempt}"
    return out


def remote_is_named(remote: str) -> bool:
    """Whether a remote is one a record may name: the schema's https pattern, after normalization."""
    pattern = json.loads(CORE_SCHEMA.read_text(encoding="utf-8"))["$defs"]["Https"]["pattern"]
    return re.fullmatch(pattern, remote) is not None


def _mac(name: str) -> str:
    """What a Mac says of itself under a name, where Linux has a file; empty elsewhere."""
    try:
        return subprocess.run(["/usr/sbin/sysctl", "-n", name], capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def machine(runtime: str) -> dict:
    """The `where` block: the machine's facts, the runtime, and the continuous-integration run when there is one;
    nothing of the run's settings."""
    cpu = next((ln.split(":", 1)[1].strip() for ln in _read("/proc/cpuinfo").splitlines()
                if ln.startswith("model name")), "")
    cpu = cpu or _mac("machdep.cpu.brand_string") or platform.processor() or platform.machine()
    mem = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") if hasattr(os, "sysconf") else 0  # none on Windows
    pretty = next((ln.split("=", 1)[1].strip().strip('"') for ln in _read("/etc/os-release").splitlines()
                   if ln.startswith("PRETTY_NAME=")), platform.platform())
    out = {"host": platform.node(), "cpu": cpu, "cores": os.cpu_count() or 1, "memory_bytes": mem, "os": pretty,
           "kernel": platform.release(), "runtime": runtime}
    ci = ci_run()
    if ci:
        out["ci"] = ci
    return out


def docker_runtime() -> str | None:
    """'docker <server version>' when the daemon answers, else None."""
    try:
        done = subprocess.run(["docker", "version", "--format", "{{.Server.Version}}"], capture_output=True, text=True)
    except OSError:
        return None
    return f"docker {done.stdout.strip()}" if done.returncode == 0 and done.stdout.strip() else None


def outputs(folder: Path, names: tuple[str, ...]) -> list[dict]:
    out = []
    for n in names:
        p = folder / n
        if p.is_file():
            data = p.read_bytes()
            out.append({"path": n, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
    return out


def results_record(job_dir: Path) -> Path:
    """The record that carries a job's results file, and so its verdict and comparison: its measure step's,
    `measure.json`, for an adapter on contract 2; the job's own, `record.json`, otherwise."""
    measure = Path(job_dir) / "measure.json"
    return measure if measure.is_file() else Path(job_dir) / "record.json"


def held() -> dict[str, dict]:
    """Every schema this core holds, by its identifier: its own drafts, and the earlier ones in `schemas/earlier/`."""
    out = {}
    for path in [CORE_SCHEMA, MODEL_SCHEMA, TRELLIS_SCHEMA, *sorted(EARLIER.glob("*.json"))]:
        schema = json.loads(path.read_text(encoding="utf-8"))
        if schema["$id"] in out:
            raise ValueError(f"two schemas held under one identifier: {schema['$id']}")
        out[schema["$id"]] = schema
    return out


def validate(record: dict, schema_id: str = MODEL_SCHEMA_ID) -> None:
    """Refuses a record that does not match a registry schema this core holds, which covers builds and executions: by
    default the core's own draft, which every record it writes must match; an earlier draft, named by its identifier,
    for a record written under it."""
    import jsonschema
    from referencing import Registry, Resource

    schemas = held()
    if schema_id not in schemas:
        raise ValueError(f"this core does not hold the schema {schema_id}")
    registry = Registry().with_resources([(i, Resource.from_contents(s)) for i, s in schemas.items()])
    errors = list(jsonschema.Draft202012Validator(schemas[schema_id], registry=registry).iter_errors(record))
    if errors:
        name = "runs.registry.schema.json" if schema_id == MODEL_SCHEMA_ID else f"the draft it names, {schema_id}"
        raise ValueError(f"the record does not match {name}:\n  "
                         + "\n  ".join(f"{e.json_path}: {e.message}" for e in errors[:5]))


def write(record: dict, path: Path) -> None:
    validate(record)
    Path(path).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
