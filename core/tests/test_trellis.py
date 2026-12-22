"""The third contract's command, `wg1core trellis-solve` (trellis.py): what can be checked without docker. A run end to
end needs docker, Bellman's checkout and a trellis folder with an adapter, and is checked by hand."""

from __future__ import annotations

import argparse
import copy
import subprocess

import pytest
import yaml

from wg1core import identity, records, trellis

SHA = "0" * 64
IMAGE = "sha256:" + "1" * 64


def repo():
    return {"remote": "https://github.com/llorracc/wg1-buffer-stock", "commit": "a" * 40, "dirty": False}


def where():
    return {"host": "h", "cpu": "c", "cores": 2, "memory_bytes": 1, "os": "o", "kernel": "k", "runtime": "docker 29"}


def build_record(path):
    return {"$schema": trellis.CORE_ID, "record_version": records.RECORD_VERSION, "kind": "build",
            "recorder": identity(), "repository": repo(),
            "environment": {"path": path, "kind": "dockerfile", "sha256": SHA}, "image": {"name": "n", "id": IMAGE},
            "where": where(), "conditions": {"network": True},
            "when": {"started": "2026-12-19T21:00:00-05:00", "ended": "2026-12-19T21:00:01-05:00",
                     "duration_seconds": 1.0},
            "outcome": {"exit_code": 0, "termination": "exited", "log": "build.log"}}


def by_content(build):
    """A build record without its repository, as the package's step's image is recorded."""
    del build["repository"]
    build["$schema"] = trellis.SCHEMA_ID + "#/$defs/BuildByContent"
    return build


def step(fields):
    caps = {"cpus": 2.0, "threads": 2, "memory_bytes": 4 * 1024 ** 3, "wall_seconds": 900.0}
    return trellis.execution("adapter.py", ["--trellis", "/trellis"], {"path": "a", "kind": "dockerfile", "sha256": SHA},
                             IMAGE, repo(), where(), caps,
                             {"started": "2026-12-19T21:00:00-05:00", "ended": "2026-12-19T21:00:01-05:00",
                              "duration_seconds": 1.0},
                             trellis.outcome_of(0, "exited", None, [], "solve.log"), "run", fields)


def a_record(kind="solve"):
    """The record of a run of a solution adapter, or of a simulation adapter where `kind` is `simulate`."""
    common = {"core_version": "0", "log_sha256": SHA}
    problem = {**common, "step": "problem",
               "package_step": {"path": "adapters/package-step", "step_tree": "b" * 40, "step_sha256": SHA,
                                "package_tree": "c" * 40, "package_version": "0.1.7", "image": IMAGE,
                                "commit": "d" * 40, "dirty": False}}
    own = {"solve": {"solution": "s"}, "simulate": {"simulation": "x", "solution": "s", "solution_run_key": None}}[kind]
    adapter = {**common, "step": kind, **own, "arguments_sha256": SHA, "arguments": {"parameterization": "p"}, "report": None,
               "adapter": {"name": "a", "path": "adapters/a", "sha256": SHA, "command": ["python", "adapter.py"],
                           "toolkit": "t", "method": None}}
    digests = {"trellis.yml": SHA, "stages": {"stages/x/x.bl": SHA}, "prompt": None,
               "adapter": {"adapters/a/adapter.py": SHA}, "arguments.yml": SHA, "problem.json": SHA, "results": {}}
    if kind == "simulate":
        digests["solution.json"] = SHA
    return {"$schema": trellis.SCHEMA_ID, "run_key": SHA,
            "extensions": {"trellis": {"problem_sha256": SHA, "parameterization": "p", "digests": digests}},
            "builds": {"problem": by_content(build_record("adapters/package-step")), kind: build_record("adapters/a")},
            "steps": {"problem": step(problem), kind: step(adapter)}}


KINDS = pytest.mark.parametrize("kind", ["solve", "simulate"])


@KINDS
def test_a_record_of_both_steps_is_valid(kind):
    records.validate(a_record(kind), trellis.SCHEMA_ID)


def without_the_adapter_s_step(record, kind):
    """The record of a run whose package's step failed, in which it stands alone."""
    del record["steps"][kind]
    record["run_key"] = None
    held = record["extensions"]["trellis"]
    held["problem_sha256"] = None
    del held["digests"]["problem.json"], held["digests"]["results"]
    return record


@KINDS
def test_a_record_of_a_failed_package_step_is_valid(kind):
    """When the package's step fails, the record holds it alone, and the run has no key."""
    records.validate(without_the_adapter_s_step(a_record(kind), kind), trellis.SCHEMA_ID)


def test_bellman_s_code_is_named_by_content_and_a_public_repository_only_when_told():
    r = a_record()
    r["steps"]["problem"]["extensions"]["trellis"]["package_step"]["public"] = {
        "repository": "https://github.com/econ-ark/bellman", "tree_in_its_history": "not checked"}
    records.validate(r, trellis.SCHEMA_ID)


@pytest.mark.parametrize("where", ["package step", "build"])
def test_a_record_that_names_the_checkout_s_remote_is_refused(where):
    """Neither the package's step nor its image's build may name the remote of the checkout of Bellman it was given."""
    r = a_record()
    if where == "package step":
        r["steps"]["problem"]["extensions"]["trellis"]["package_step"]["remote"] = "https://example.org/bellman"
    else:
        r["builds"]["problem"]["repository"] = repo()
    with pytest.raises(ValueError):
        records.validate(r, trellis.SCHEMA_ID)


@pytest.mark.parametrize("change", ["no run key", "network", "no image", "foreign key", "no results", "no problem",
                                    "a hash in a step", "a step's own parameterization", "a file's hash of another shape"])
def test_a_record_that_breaks_the_form_is_refused(change):
    r = a_record()
    held, solve = r["extensions"]["trellis"], r["steps"]["solve"]["extensions"]["trellis"]
    if change == "no run key":
        r["run_key"] = None
    elif change == "network":
        r["steps"]["problem"]["conditions"]["network"] = True
    elif change == "no image":
        del r["steps"]["solve"]["image"]
    elif change == "foreign key":
        r["state"] = "solved"
    elif change == "no results":
        del held["digests"]["results"]
    elif change == "no problem":
        held["problem_sha256"] = None
    elif change == "a hash in a step":  # the files' hashes stand once, at the record's top
        solve["digests"] = {"arguments.yml": SHA}
    elif change == "a step's own parameterization":
        solve["parameterization"] = "p"
    else:
        held["digests"]["arguments.yml"] = {"sha256": SHA}
    with pytest.raises(ValueError):
        records.validate(r, trellis.SCHEMA_ID)


@pytest.mark.parametrize("change", ["both", "no start", "a start in a solution's", "a run's key without a run", "results without a run"])
def test_a_simulation_s_record_and_a_solution_s_are_kept_apart(change):
    """A simulation's record names the solution.json it started from, a solution's has none, and none is of both kinds."""
    r = a_record("simulate")
    if change == "both":
        r["steps"]["solve"] = a_record()["steps"]["solve"]
    elif change == "no start":
        del r["extensions"]["trellis"]["digests"]["solution.json"]
    elif change == "a start in a solution's":
        r = a_record()
        r["extensions"]["trellis"]["digests"]["solution.json"] = SHA
    elif change == "a run's key without a run":
        r = {**without_the_adapter_s_step(r, "simulate"), "run_key": SHA}
    else:
        r = without_the_adapter_s_step(r, "simulate")
        r["extensions"]["trellis"]["digests"]["results"] = {}
    with pytest.raises(ValueError):
        records.validate(r, trellis.SCHEMA_ID)


@KINDS
def test_each_step_is_an_execution_record_of_the_core(kind):
    """Each step, taken alone, is valid under the core's own schema of an execution record."""
    for s in a_record(kind)["steps"].values():
        records.validate(copy.deepcopy(s), trellis.CORE_ID)


def test_the_adapter_s_program_is_run_from_its_copy_in_the_trellis_folder(tmp_path):
    (tmp_path / "adapter.py").write_text("")
    words, script = trellis.adapter_command({"command": ["python", "adapter.py", "-u"]}, tmp_path, "dolo")
    assert words == ["python", "/trellis/adapters/dolo/adapter.py", "-u"]
    assert script == "adapter.py"
    with pytest.raises(SystemExit):
        trellis.adapter_command({"command": "python adapter.py"}, tmp_path, "dolo")


def test_the_run_key_ignores_how_a_number_is_written():
    one = trellis.run_key(SHA, SHA, IMAGE, {"parameterization": "p", "settings": {"least": 1.0e-06, "count": 300}})
    two = trellis.run_key(SHA, SHA, IMAGE, {"settings": {"count": 300.0, "least": 0.000001}, "parameterization": "p"})
    three = trellis.run_key(SHA, SHA, IMAGE, {"parameterization": "p", "settings": {"least": 1.0e-07, "count": 300}})
    assert one == two != three


def test_the_run_s_folder_holds_its_arguments_and_nothing_else(tmp_path):
    out, arguments = tmp_path / "run", tmp_path / "arguments.yml"
    arguments.write_text("parameterization: p\n")
    trellis.prepare(out, str(arguments), replace=False)
    assert sorted(p.name for p in out.iterdir()) == ["arguments.yml"]
    (out / "solution.json").write_text("{}")
    with pytest.raises(SystemExit):
        trellis.prepare(out, None, replace=False)
    trellis.prepare(out, None, replace=True)
    assert sorted(p.name for p in out.iterdir()) == ["arguments.yml"]
    with pytest.raises(SystemExit):
        trellis.prepare(tmp_path / "empty", None, replace=False)


def test_the_command_refuses_a_folder_without_a_trellis_file(tmp_path):
    args = argparse.Namespace(trellis=str(tmp_path), solution="s", adapter="a", package_step=str(tmp_path), out=None,
                              arguments=None, replace=False, cpus=2.0, memory="4g", threads=2, wall_seconds=None)
    with pytest.raises(SystemExit, match="no trellis.yml"):
        trellis.cmd_trellis_solve(args)


def test_what_the_steps_wrote_leaves_out_the_command_s_own_files(tmp_path):
    for name in ("arguments.yml", "problem.json", "problem.log", "solve.log", "build-problem.log", "record.yml",
                 "solution.json", "report.yml"):
        (tmp_path / name).write_text("x")
    assert [o["path"] for o in trellis.results_of(tmp_path)] == ["report.yml", "solution.json"]


def test_a_package_s_step_stopped_while_it_wrote_leaves_the_run_s_record(tmp_path, monkeypatch, capsys):
    """The wall-time cap can stop the package's step in the middle of `problem.json`: the run ends as failed, with its
    record, and not with an error of the command's own."""
    from wg1core import runner

    folder, bellman = tmp_path / "repository/trellis", tmp_path / "bellman"
    for path in (folder / "trellis.yml", folder / "adapters/a/Dockerfile", folder / "stages/x/x.bl",
                 bellman / "adapters/package-step/Dockerfile", bellman / "packages/bellman/x"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x\n")
    (folder / "adapters/a/adapter.yml").write_text("command: [python, adapter.py]\n")
    (tmp_path / "arguments.yml").write_text("parameterization: p\n")
    for words in (["init", "-q"], ["remote", "add", "origin", "https://github.com/llorracc/wg1-buffer-stock"], ["add", "-A"],
                  ["-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-qm", "t"]):
        subprocess.run(["git", *words], cwd=folder.parent, check=True)
    monkeypatch.setattr(records, "docker_runtime", lambda: "docker 29")
    root = trellis.git_root
    monkeypatch.setattr(trellis, "git_root", lambda path: bellman if path == bellman else root(path))
    monkeypatch.setattr(trellis, "checkout_state", lambda path: {"commit": "d" * 40, "dirty": False})
    environment = {"path": "adapters/package-step", "kind": "dockerfile", "sha256": SHA, "git_tree": "b" * 40}
    monkeypatch.setattr(trellis, "build_package_step", lambda *a: (
        IMAGE, by_content(build_record("adapters/package-step")), environment, "c" * 40))
    monkeypatch.setattr(trellis, "build", lambda *a, **k: (IMAGE, build_record("adapters/a"), {}))
    monkeypatch.setattr(trellis, "package_version", lambda image: "0.1.7")
    monkeypatch.setattr(trellis, "interpreter", lambda image: "3.12.0")

    def stopped(command, threads, ctx, log, name):
        log.write_text("")
        (log.parent / "problem.json").write_text('{"form": ')
        return 124, "timeout", None, {"started": "2026-12-19T21:00:00-05:00", "ended": "2026-12-19T21:00:01-05:00",
                                      "duration_seconds": 1.0}

    monkeypatch.setattr(runner, "execute", stopped)
    assert runner.main(["trellis-solve", str(folder), "s", "--adapter", "a", "--package-step", str(bellman),
                        "--arguments", str(tmp_path / "arguments.yml"), "--wall-seconds", "1"]) == 1
    assert "the package's step failed (timeout, exit 124)" in capsys.readouterr().out
    record = yaml.safe_load((folder / "solutions/s/record.yml").read_text(encoding="utf-8"))
    records.validate(record, trellis.SCHEMA_ID)
    assert list(record["steps"]) == ["problem"] and record["run_key"] is None
    assert record["steps"]["problem"]["outcome"]["termination"] == "timeout"
