"""The third contract's commands, `wg1core trellis-solve` and `wg1core trellis-simulate` (trellis.py): what can be checked
without docker. A run end to end needs docker, Bellman's checkout and a trellis folder with an adapter, and is checked by
hand."""

from __future__ import annotations

import argparse
import copy
import json
import subprocess

import pytest
import yaml

from wg1core import identity, records, trellis, trellis_status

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


def test_a_simulation_s_key_moves_with_the_stored_solution_and_a_solution_s_is_as_it_was():
    """The arguments give the stored solution's name alone. The solution's key here is the one the core's 0.10.0 gave."""
    of = [SHA, SHA, IMAGE, {"parameterization": "p", "settings": {"tolerance": 1.0e-08, "count": 300}}]
    key = trellis.run_key(*of)
    assert key == "8809c7445b5b3f3a565b9212ee69d1696f9cf14d1322963f5d36840248ea013b"
    assert len({key, trellis.run_key(*of, SHA), trellis.run_key(*of, "1" * 64)}) == 3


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
    args = argparse.Namespace(trellis=str(tmp_path), run="s", adapter="a", package_step=str(tmp_path), out=None,
                              arguments=None, replace=False, cpus=2.0, memory="4g", threads=2, wall_seconds=None)
    with pytest.raises(SystemExit, match="no trellis.yml"):
        trellis.cmd_trellis_solve(args)


def test_what_the_steps_wrote_leaves_out_the_command_s_own_files(tmp_path):
    for name in ("arguments.yml", "problem.json", "problem.log", "solve.log", "build-problem.log", "record.yml",
                 "solution.json", "report.yml"):
        (tmp_path / name).write_text("x")
    assert [o["path"] for o in trellis.results_of(tmp_path)] == ["report.yml", "solution.json"]


PROBLEM_SHA = "5" * 64
WHEN = {"started": "2026-12-19T21:00:00-05:00", "ended": "2026-12-19T21:00:01-05:00", "duration_seconds": 1.0}
OF = {"solve": trellis.SOLUTION, "simulate": trellis.SIMULATION}


class Stand:
    """A trellis folder in a repository of its own, with an adapter of each kind and a stored solution, `first`, of the
    problem it states; and in place of docker, one image for all and steps that do what `does` says of each."""

    def __init__(self, tmp_path, monkeypatch):
        from wg1core import runner

        self.main, self.tmp, self.started = runner.main, tmp_path, []
        self.folder, self.bellman = tmp_path / "repository/trellis", tmp_path / "bellman"
        self.write({"trellis.yml": "x", "stages/x/x.bl": "x", "prompts/solution.md": "Solve.", "prompts/simulation.md": "Simulate.",
                    "adapters/solves/Dockerfile": "x", "adapters/solves/adapter.py": "x",
                    "adapters/solves/adapter.yml": "{kind: solution, toolkit: t, command: [python, adapter.py]}",
                    "adapters/simulates/Dockerfile": "x", "adapters/simulates/adapter.py": "x",
                    "adapters/simulates/adapter.yml": "{kind: simulation, toolkit: t, command: [python, adapter.py]}",
                    "solutions/first/solution.json": "{}"})
        self.record_of_the_first({"trellis": {"problem_sha256": PROBLEM_SHA, "parameterization": "p"}, "run_key": SHA})
        for path in ("adapters/package-step/Dockerfile", "packages/bellman/x"):
            (self.bellman / path).parent.mkdir(parents=True, exist_ok=True)
            (self.bellman / path).write_text("x")
        for words in (["init", "-q"], ["remote", "add", "origin", "https://github.com/llorracc/wg1-buffer-stock"],
                      ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-qm", "t"]):
            subprocess.run(["git", *words], cwd=self.folder.parent, check=True)
        self.does = {"problem": self.states, "solve": self.stores("solution.json"), "simulate": self.stores("simulation.json")}

        root, environment = trellis.git_root, {"path": "adapters/package-step", "kind": "dockerfile", "sha256": SHA,
                                               "git_tree": "b" * 40}
        for name, stands_in in {
                "git_root": lambda path: self.bellman if path == self.bellman else root(path),
                "checkout_state": lambda path: {"commit": "d" * 40, "dirty": False},
                "build_package_step": lambda *a: (IMAGE, by_content(build_record("adapters/package-step")), environment, "c" * 40),
                "build": lambda *a, **k: (IMAGE, build_record("adapters/a"), {}),
                "package_version": lambda image: "0.1.7", "interpreter": lambda image: "3.12.0"}.items():
            monkeypatch.setattr(trellis, name, stands_in)
        monkeypatch.setattr(records, "docker_runtime", lambda: "docker 29")
        monkeypatch.setattr(runner, "execute", self.execute)

    def write(self, files):
        for path, text in files.items():
            (self.folder / path).parent.mkdir(parents=True, exist_ok=True)
            (self.folder / path).write_text(text)

    def record_of_the_first(self, record):
        self.write({"solutions/first/record.yml": yaml.safe_dump(record)})

    def states(self, out):
        (out / "problem.json").write_text(json.dumps({"digests": {"problem_sha256": PROBLEM_SHA}}))

    def stores(self, name):
        def step(out):
            (out / name).write_text("{}")
            (out / "report.yml").write_text("status: ran\n")
        return step

    def execute(self, command, threads, ctx, log, name):
        step = name.rsplit("-", 1)[1]
        self.started.append((step, command[command.index(IMAGE) + 1:]))
        log.write_text("")
        ended = self.does[step](log.parent) or (0, "exited")
        return (*ended, None, WHEN)

    def runs(self, kind, name="x", arguments="{parameterization: p, solution: first}", adapter=None, *more):
        """One run of a kind, with what it printed left to the test; returns the command's exit status."""
        (self.tmp / "arguments.yml").write_text(arguments)
        return self.main([f"trellis-{kind}", str(self.folder), name, "--adapter", adapter or f"{kind}s",
                          "--package-step", str(self.bellman), "--arguments", str(self.tmp / "arguments.yml"), *more])

    def record(self, kind, name="x"):
        """The record of a run, valid, and what the status table reads of it: its notes and its problems."""
        record = yaml.safe_load((self.folder / OF[kind].runs / name / "record.yml").read_text(encoding="utf-8"))
        records.validate(record, trellis.SCHEMA_ID)
        row, problems = trellis_status.read_run(self.folder, OF[kind].runs, name)
        return record, row["notes"], problems


@pytest.fixture
def stand(tmp_path, monkeypatch):
    return Stand(tmp_path, monkeypatch)


@KINDS
def test_a_run_s_record_names_what_it_was_given_and_what_it_wrote(stand, kind, capsys):
    assert stand.runs(kind) == 0
    record, notes, problems = stand.record(kind)
    assert notes == [] and problems == [] and "ran: " in capsys.readouterr().out
    folder, out, sha = stand.folder, stand.folder / OF[kind].runs / "x", trellis.sha256_file
    result = f"{OF[kind].name}.json"
    held = record["extensions"]["trellis"]
    assert (held["problem_sha256"], held["parameterization"]) == (PROBLEM_SHA, "p")
    assert held["digests"] == {
        "trellis.yml": sha(folder / "trellis.yml"), "stages": {"stages/x/x.bl": sha(folder / "stages/x/x.bl")},
        "prompt": sha(folder / f"prompts/{OF[kind].name}.md"),
        "adapter": {f"adapters/{kind}s/{n}": sha(folder / f"adapters/{kind}s/{n}") for n in ("Dockerfile", "adapter.py", "adapter.yml")},
        "arguments.yml": sha(stand.tmp / "arguments.yml"), "problem.json": sha(out / "problem.json"),
        "results": {name: sha(out / name) for name in ("report.yml", result)},
        **({"solution.json": sha(folder / "solutions/first/solution.json")} if kind == "simulate" else {})}
    step = record["steps"][kind]
    assert {o["path"]: o["sha256"] for o in step["outcome"]["outputs"]} == held["digests"]["results"]
    assert step["script"] == f"trellis/adapters/{kind}s/adapter.py" and step["outcome"]["log"] == f"{kind}.log"
    own = step["extensions"]["trellis"]
    assert own["report"] == {"status": "ran"} and own["adapter"]["name"] == f"{kind}s" and list(record["builds"]) == ["problem", kind]
    if kind == "solve":
        assert own["solution"] == "x" and "simulation" not in own
    else:
        assert (own["simulation"], own["solution"], own["solution_run_key"]) == ("x", "first", SHA)
    assert record["run_key"] == trellis.run_key(PROBLEM_SHA, own["adapter"]["sha256"], IMAGE, own["arguments"],
                                                held["digests"].get("solution.json"))


def test_a_simulation_s_adapter_is_given_the_stored_solution_s_folder(stand):
    """The contract gives a simulation's adapter one argument more than a solution's."""
    assert stand.runs("solve") == 0 and stand.runs("simulate") == 0
    (_, solve), (_, simulate) = [s for s in stand.started if s[0] != "problem"]
    given = ["--trellis", "/trellis", "--problem", "/out/problem.json", "--arguments", "/out/arguments.yml", "--out", "/out"]
    assert solve == ["python", "/trellis/adapters/solves/adapter.py", *given]
    assert simulate == ["python", "/trellis/adapters/simulates/adapter.py", *given, "--solution", "/trellis/solutions/first"]


@pytest.mark.parametrize("record, said", [
    ({"trellis": {"problem_sha256": "6" * 64}}, "names another problem, 666666666666,"),
    ({"extensions": {"trellis": {"problem_sha256": "6" * 64}}}, "names another problem, 666666666666,"),
    ({"form": "another"}, "names no problem,"), ("no mapping", "names no problem,")])
def test_a_simulation_starts_only_from_a_solution_of_the_problem_it_simulates(stand, capsys, record, said):
    stand.record_of_the_first(record)
    assert stand.runs("simulate") == 1
    assert f"the adapter's step was not run: the record of solutions/first {said}" in capsys.readouterr().out
    assert [step for step, _ in stand.started] == ["problem"]
    record, notes, problems = stand.record("simulate")
    assert list(record["steps"]) == ["problem"] and record["run_key"] is None
    assert notes == ["the adapter's step was not run"] + ["run from a tree with uncommitted changes"] and problems == []


@pytest.mark.parametrize("kind, change, said", [
    ("solve", {"adapter": "simulates"}, "its `kind` is 'simulation', and trellis-solve runs an adapter whose kind is 'solution'"),
    ("simulate", {"adapter": "solves"}, "its `kind` is 'solution', and trellis-simulate runs an adapter whose kind is 'simulation'"),
    ("simulate", {"arguments": "{parameterization: p}"}, "it names no stored solution under `solution`.* holds first"),
    ("simulate", {"arguments": "{parameterization: p, solution: second}"}, "it names 'second' under `solution`, and the trellis has no such stored solution"),
    ("simulate", {"arguments": "{parameterization: p, solution: ../solutions/first}"}, "the trellis has no such stored solution"),
    ("simulate", {"arguments": "{solution: first}"}, "it names the parameterization under `parameterization`"),
    ("solve", {"arguments": "{solution: first}"}, "it names the parameterization under `parameterization`")])
def test_a_refused_command_leaves_an_earlier_run_as_it_was(stand, kind, change, said):
    """Even with --replace, which empties the run's folder, a command is refused before it touches it."""
    assert stand.runs(kind) == 0
    out = stand.folder / OF[kind].runs / "x"
    before = {p.name: p.read_bytes() for p in out.iterdir()}
    with pytest.raises(SystemExit, match=said):
        stand.runs(kind, "x", change.get("arguments", "{parameterization: p, solution: first}"), change.get("adapter"), "--replace")
    assert {p.name: p.read_bytes() for p in out.iterdir()} == before


@KINDS
def test_an_earlier_run_is_replaced_only_when_told(stand, kind):
    """Without --replace the earlier run stays whole, its arguments too, whatever arguments the command is given."""
    assert stand.runs(kind) == 0
    out = stand.folder / OF[kind].runs / "x"
    before = {p.name: p.read_bytes() for p in out.iterdir()}
    another = "{parameterization: p, solution: first, settings: {count: 3}}"
    with pytest.raises(SystemExit, match="holds an earlier run .* give --replace"):
        stand.runs(kind, "x", another)
    assert {p.name: p.read_bytes() for p in out.iterdir()} == before
    assert stand.runs(kind, "x", another, None, "--replace") == 0
    assert stand.record(kind)[0]["steps"][kind]["extensions"]["trellis"]["arguments"]["settings"] == {"count": 3}


@pytest.mark.parametrize("out, said", [
    (".", "is no run's folder"), ("..", "is no run's folder"), ("adapters/simulates", "is no run's folder"),
    ("solutions/first", "it starts from")])
def test_replace_empties_no_folder_but_a_run_s_own(stand, out, said):
    """--out may name any folder: one that holds no run, or the stored solution a simulation starts from, is not emptied."""
    files = {p: p.read_bytes() for p in stand.folder.parent.rglob("*") if p.is_file()}
    with pytest.raises(SystemExit, match=said):
        stand.runs("simulate", "x", "{parameterization: p, solution: first}", None, "--replace", "--out", str(stand.folder / out))
    assert {p: p.read_bytes() for p in stand.folder.parent.rglob("*") if p.is_file()} == files


@KINDS
def test_the_record_names_the_files_the_run_was_given_and_not_what_a_step_made_of_them(stand, kind):
    """The run's folder is writable to the adapter: arguments or a stated problem it changed are not those it was given."""
    def careless(out):
        stand.stores("solution.json" if kind == "solve" else "simulation.json")(out)
        (out / "arguments.yml").write_text("parameterization: another\n")
        (out / "problem.json").write_text("{}")
        (out / "report.yml").write_text("- no mapping\n")
        return 1, "exited"

    stand.does[kind] = careless
    assert stand.runs(kind) == 1
    record, notes, problems = stand.record(kind)
    assert notes == ["the adapter's step did not end cleanly (exit code 1)"]
    assert problems == ["its arguments.yml is not the file its record names", "its problem.json is not the file its record names"]
    assert record["steps"][kind]["extensions"]["trellis"]["report"] is None


@KINDS
def test_a_package_s_step_stopped_while_it_wrote_leaves_the_run_s_record(stand, kind, capsys):
    """The wall-time cap can stop the package's step in the middle of `problem.json`: the run ends as failed, with its
    record, and not with an error of the command's own."""
    def stopped(out):
        (out / "problem.json").write_text('{"form": ')
        return 124, "timeout"

    stand.does["problem"] = stopped
    assert stand.runs(kind) == 1
    assert "the package's step failed (timeout, exit 124)" in capsys.readouterr().out
    record, notes, problems = stand.record(kind)
    assert list(record["steps"]) == ["problem"] and record["run_key"] is None
    assert record["steps"]["problem"]["outcome"]["termination"] == "timeout"
    assert notes == ["the package's step did not end cleanly (timeout)"] and problems == []
