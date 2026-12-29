"""The third contract's commands, `wg1core trellis-solve` and `wg1core trellis-simulate` (trellis.py): what can be checked
without docker. A run end to end needs docker, Bellman's checkout and a trellis folder with an adapter and an executor,
and is checked by hand."""

from __future__ import annotations

import copy
import json
import os
import re
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
import yaml

from test_trellis_sample import a_simulation, edited, simulated
from test_trellis_theory import a_problem, a_run, changed, egm, pairs_of

from wg1core import VERSION, canonical, identity, records, trellis, trellis_status, trellis_theory

SHA, OTHER = "0" * 64, "6" * 64
PROBLEM_SHA, IDENTIFIER, ITS_IDENTIFIER = "5" * 64, "7" * 64, "8" * 64
IMAGES = {name: "sha256:" + digit * 64 for name, digit in (("package", "1"), ("adapter", "2"), ("executor", "3"))}
WHEN = {"started": "2026-12-23T01:00:00-05:00", "ended": "2026-12-23T01:00:01-05:00", "duration_seconds": 1.0}
TEST = {"received": "D_{a}V[>]", "computed": "D_{k}V[<]", "tolerance": 1.0e-06, "points": {"least": 0.0, "top": 20.0, "count": 3}}
OF = {"solve": trellis.SOLUTION, "simulate": trellis.SIMULATION}
VERBS = pytest.mark.parametrize("verb", ["solve", "simulate"])


def repo():
    return {"remote": "https://github.com/llorracc/wg1-buffer-stock", "commit": "a" * 40, "dirty": False}


def where():
    return {"host": "h", "cpu": "c", "cores": 2, "memory_bytes": 1, "os": "o", "kernel": "k", "runtime": "docker 29"}


def environment(path):
    return {"path": path, "kind": "dockerfile", "sha256": SHA}


def built(image, path):
    """The build record of an adapter's or an executor's image."""
    return {"$schema": trellis.CORE_ID, "record_version": records.RECORD_VERSION, "kind": "build",
            "recorder": identity(), "repository": repo(), "environment": environment(path),
            "image": {"name": "n", "id": IMAGES[image]}, "where": where(), "conditions": {"network": True},
            "when": WHEN, "outcome": {"exit_code": 0, "termination": "exited", "log": f"build-{image}.log"}}


def the_package():
    """The build record of the package's image, which names what was built by its content."""
    build = built("package", trellis.PACKAGE_STEP)
    del build["repository"]
    return {**build, "$schema": trellis.SCHEMA_ID + "#/$defs/BuildByContent",
            "source": {"package_tree": "c" * 40, "package_version": "0.1.7", "commit": "d" * 40, "dirty": False}}


def step(name, own=None):
    caps = {"cpus": 2.0, "threads": 2, "memory_bytes": 4 * 1024 ** 3, "wall_seconds": 900.0}
    fields = {"step": name, "core_version": "0", "log_sha256": SHA, "interpreter": "3.12.0", **(own or {})}
    return trellis.execution(f"{name}.py", ["/trellis"], environment("a"), IMAGES["package"], repo(), where(), caps, WHEN,
                             trellis.outcome_of(0, "exited", None, [], f"{name}.log"), "run", fields)


def a_record(verb="solve", steps=3):
    """The record of a run that solves, or simulates, whose first `steps` steps ran, each cleanly."""
    a = {"adapter": {"path": "adapters/a", "sha256": SHA, "command": ["python", "adapter.py"], "toolkit": "t", "method": None,
                     "executor": "e"}}
    e = {"executor": {"path": "executors/e", "sha256": SHA, "command": ["python", "executor.py"], "toolkit": "t",
                      "routine": "t.r", "method": None}, "report": None}
    digests = {"problem.json": SHA, "adapter": {"adapters/a/adapter.py": SHA}, "executor": {"executors/e/executor.py": SHA}}
    held = {"kind": OF[verb].name, "name": "x", "parameterization": "p", "problem_sha256": PROBLEM_SHA, "toolkit": "t",
            "settingized_sha256": IDENTIFIER, "adapter": "a", "executor": "e"}
    if verb == "simulate":
        held["solution"], digests["solution"], e["solution_run_key"] = "s", SHA, None
    if steps == 3:
        digests["results"] = {}
    held.update(check={"differences": []} if steps > 1 else None, digests=digests)
    return {"$schema": trellis.SCHEMA_ID, "run_key": SHA if steps == 3 else None, "extensions": {"trellis": held},
            "builds": {"package": the_package(), "adapter": built("adapter", "adapters/a"), "executor": built("executor", "executors/e")},
            "steps": dict([("adapter", step("adapter", a)), ("check", step("check")), ("executor", step("executor", e))][:steps])}


# The record's form ------------------------------------------------------------------------------------------------------

@VERBS
@pytest.mark.parametrize("steps", [1, 2, 3])
def test_a_record_of_a_run_is_valid_wherever_the_run_stopped(verb, steps):
    record = a_record(verb, steps)
    records.validate(record, trellis.SCHEMA_ID)
    del record["builds"]["adapter"]  # an adapter that needs no library of its own runs in the package's image
    if steps == 1:  # and an adapter that failed may have written nothing
        held = record["extensions"]["trellis"]
        held.update(problem_sha256=None, toolkit=None, settingized_sha256=None)
        del held["digests"]["problem.json"]
    records.validate(record, trellis.SCHEMA_ID)


def test_the_test_of_convergence_stands_in_the_record_with_its_answer_or_the_package_s_refusal():
    record = a_record()
    for answer in ({"converged": True, "largest_difference": 2.8e-13},
                   {"converged": None, "largest_difference": None, "refused": "not defined at 3 of the points"}):
        record["extensions"]["trellis"]["convergence"] = {"test": TEST, **answer}
        records.validate(record, trellis.SCHEMA_ID)


CHECKER = {"program": "p", "version": "0"}
HOLDING = {"test": {"equations_within": 1.0e-06}, "checked_by": CHECKER, "verdict": "holds",
           "equations": [{"equation": "a = m - c", "missed_by": 0.0}], "fails": [], "not_judged": []}
FAR = {"above": 0.004, "below": 0.0, "known_within": 1.0e-06}
REFUSING = {"test": {"equations_within": 1.0e-06}, "checked_by": CHECKER, "verdict": None, "refused": "another model"}


@VERBS
def test_what_came_of_the_check_against_the_theory_stands_in_the_record(verb):
    """A distance is a solution's, or none where its bound's condition fails; and a refused check has a reason and no answer."""
    record, of_its_own = a_record(verb), {"distance": FAR} if verb == "solve" else {}
    held = record["extensions"]["trellis"]
    unasked = {**HOLDING, "verdict": "not judged", "equations": [{"equation": "a = m - c", "missed_by": None}], "not_judged": ["a = m - c: why"]}
    good = [{**HOLDING, **of_its_own}, {**HOLDING, "verdict": "fails", "fails": ["a line"], **of_its_own}, {**unasked, **of_its_own}, REFUSING]
    bad = [{**HOLDING, **of_its_own, "refused": "why"}, {**HOLDING, **of_its_own, "verdict": "solved"}, {**REFUSING, "fails": []},
           {k: v for k, v in REFUSING.items() if k != "refused"}, {**HOLDING, **of_its_own, "test": {"equations_within": 0.0}},
           {**HOLDING, **({} if verb == "solve" else {"distance": FAR})}, {**HOLDING, **of_its_own, "status": "solved"},
           {**HOLDING, **of_its_own, "checked_by": {"program": "p"}}]
    for entry in [*good, *([{**HOLDING, "distance": None}] if verb == "solve" else [])]:
        held["theory"] = entry
        records.validate(record, trellis.SCHEMA_ID)
    for entry in bad:
        held["theory"] = entry
        with pytest.raises(ValueError):
            records.validate(record, trellis.SCHEMA_ID)
    stopped = a_record(verb, 2)
    stopped["extensions"]["trellis"]["theory"] = REFUSING                       # a run whose executor did not start has no numbers
    with pytest.raises(ValueError):
        records.validate(stopped, trellis.SCHEMA_ID)


def test_bellman_s_code_is_named_by_content_and_a_public_repository_only_when_told():
    record = a_record()
    record["builds"]["package"]["source"]["public"] = {
        "repository": "https://github.com/econ-ark/bellman", "tree_in_its_history": "not checked"}
    records.validate(record, trellis.SCHEMA_ID)


@pytest.mark.parametrize("change", [
    "the checkout's remote", "the package's repository", "no source", "no run key", "network", "no image", "foreign key",
    "no results", "no identifier", "a difference and an executor", "an executor and no check", "a check and no file",
    "a check that did not run answers", "a hash in a step", "a file's hash of another shape", "a prompt's hash"])
def test_a_record_that_breaks_the_form_is_refused(change):
    record = a_record()
    held, package = record["extensions"]["trellis"], record["builds"]["package"]
    if change == "the checkout's remote":  # a record may be kept where that repository must not be named
        package["source"]["remote"] = "https://example.org/bellman"
    elif change == "the package's repository":
        package["repository"] = repo()
    elif change == "no source":
        del package["source"]
    elif change == "no run key":
        record["run_key"] = None
    elif change == "network":
        record["steps"]["check"]["conditions"]["network"] = True
    elif change == "no image":
        del record["steps"]["executor"]["image"]
    elif change == "foreign key":
        record["state"] = "solved"
    elif change == "no results":
        del held["digests"]["results"]
    elif change == "no identifier":
        held["settingized_sha256"] = None
    elif change == "a difference and an executor":
        held["check"] = {"differences": ["periods"]}
    elif change == "an executor and no check":
        del record["steps"]["check"]
    elif change == "a check and no file":
        record = a_record(steps=2)
        del record["extensions"]["trellis"]["digests"]["problem.json"]
    elif change == "a check that did not run answers":
        record = a_record(steps=1)
        record["extensions"]["trellis"]["check"] = {"differences": []}
    elif change == "a hash in a step":  # the files' hashes stand once, at the record's top
        record["steps"]["adapter"]["extensions"]["trellis"]["digests"] = {"problem.json": SHA}
    elif change == "a file's hash of another shape":
        held["digests"]["problem.json"] = {"sha256": SHA}
    else:  # the prompt stands in the adapter's adapter.yml
        held["digests"]["prompt"] = SHA
    with pytest.raises(ValueError):
        records.validate(record, trellis.SCHEMA_ID)


@pytest.mark.parametrize("change", ["no name of its solution", "no hash of its solution", "no key of its solution",
                                    "a test of convergence", "a solution's names one", "a solution's hashes one",
                                    "a solution's gives its key", "a key without an executor", "results without an executor"])
def test_a_simulation_s_record_and_a_solution_s_are_kept_apart(change):
    """A simulation's record names the stored solution it started from, and a solution's names none."""
    record = a_record("simulate")
    held = record["extensions"]["trellis"]
    if change == "no name of its solution":
        del held["solution"]
    elif change == "no hash of its solution":
        del held["digests"]["solution"]
    elif change == "no key of its solution":
        del record["steps"]["executor"]["extensions"]["trellis"]["solution_run_key"]
    elif change == "a test of convergence":
        held["convergence"] = {"test": TEST, "converged": True, "largest_difference": 0.0}
    elif change == "a key without an executor":
        record = {**a_record("simulate", steps=2), "run_key": SHA}
    elif change == "results without an executor":
        record = a_record("simulate", steps=2)
        record["extensions"]["trellis"]["digests"]["results"] = {}
    else:
        record = a_record("solve")
        held = record["extensions"]["trellis"]
        if change == "a solution's names one":
            held["solution"] = "s"
        elif change == "a solution's hashes one":
            held["digests"]["solution"] = SHA
        else:
            record["steps"]["executor"]["extensions"]["trellis"]["solution_run_key"] = None
    with pytest.raises(ValueError):
        records.validate(record, trellis.SCHEMA_ID)


@VERBS
def test_each_step_is_an_execution_record_of_the_core(verb):
    """Each step, taken alone, is valid under the core's own schema of an execution record."""
    for s in a_record(verb)["steps"].values():
        records.validate(copy.deepcopy(s), trellis.CORE_ID)


# What a run is given ----------------------------------------------------------------------------------------------------

def test_the_run_key_is_of_the_identifier_the_executor_and_its_image_and_of_a_simulation_s_solution():
    of = [IDENTIFIER, SHA, IMAGES["executor"]]
    keys = [trellis.run_key(*of), trellis.run_key(OTHER, *of[1:]), trellis.run_key(of[0], OTHER, of[2]),
            trellis.run_key(*of[:2], IMAGES["package"]), trellis.run_key(*of, SHA), trellis.run_key(*of, OTHER)]
    assert len(set(keys)) == len(keys)
    assert keys[0] == "7f0faf1e82574e41633b9cfe81abcfa7f0464a6e137d8ef6d33ef8e06a09edb6"  # by hand, from its parts


def test_a_program_s_files_leave_out_caches_and_names_that_begin_with_a_dot(tmp_path):
    """As Bellman's package leaves them out, so that a file a machine adds by itself changes nothing."""
    folder = tmp_path / "adapters/a"
    for path in ("adapter.py", "more/x.txt", "__pycache__/adapter.pyc", ".DS_Store", ".hidden/x", "more/.y"):
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_text(path)
    assert list(trellis.files_under(folder, tmp_path)) == ["adapters/a/adapter.py", "adapters/a/more/x.txt"]


@pytest.mark.parametrize("text, given, said", [
    ("{p: {}, q: {}}", None, "more than one; it holds p, q; --parameterization names one"),
    ("{p: {}, q: {}}", "r", "no parameterization 'r'; it holds p, q"), ("{}", None, "no parameterization; it holds none")])
def test_a_parameterization_is_named_where_the_trellis_file_does_not_hold_just_one(tmp_path, text, given, said):
    (tmp_path / "trellis.yml").write_text(f"!trellis\nparameterizations: {text}\n")
    with pytest.raises(SystemExit, match=said):
        trellis.parameterization_of(tmp_path, given)
    (tmp_path / "trellis.yml").write_text("parameterizations: {p: {}}\n")
    assert trellis.parameterization_of(tmp_path, None) == trellis.parameterization_of(tmp_path, "p") == "p"


def test_a_run_s_folder_is_emptied_only_when_told_and_only_where_it_is_one(tmp_path):
    out = tmp_path / "run"
    trellis.prepare(out, replace=False)
    assert list(out.iterdir()) == []
    (out / "arguments.yml").write_text("a run of the form of 19 December 2026 holds its arguments")
    (out / "problem.json").write_text("{}")
    with pytest.raises(SystemExit, match="holds an earlier run"):
        trellis.prepare(out, replace=False)
    trellis.prepare(out, replace=True)
    assert list(out.iterdir()) == []
    (out / "notes.md").write_text("no run's")
    with pytest.raises(SystemExit, match="is no run's folder"):
        trellis.prepare(out, replace=True)
    assert (out / "notes.md").is_file()


# A run, with docker's part played ---------------------------------------------------------------------------------------

class Stand:
    """A trellis folder in a repository of its own, with an adapter and an executor of each kind and a stored solution,
    `first`, of the problem it states; and in place of docker, an image for each program and steps that do what `does`
    says of each. `answer` is what Bellman's package says when it reads the run back."""

    def __init__(self, tmp_path, monkeypatch):
        from wg1core import runner

        self.main, self.tmp, self.started, self.asked, self.built = runner.main, tmp_path, [], [], []
        self.folder, self.bellman = tmp_path / "repository/trellis", tmp_path / "bellman"
        files = {"trellis.yml": "parameterizations: {p: {}}", "stages/x/x.bl": "x", "solutions/first/solution.json": "{}"}
        for verb, kind in OF.items():
            files.update({f"adapters/{verb}s/adapter.py": "x", f"executors/{verb}r/executor.py": "x",
                          f"executors/{verb}r/Dockerfile": "x",
                          f"adapters/{verb}s/adapter.yml": f"{{name: {verb}s, kind: {kind.name}, toolkit: t, executor: {verb}r, "
                                                           "command: [python, adapter.py]}",
                          f"executors/{verb}r/executor.yml": f"{{name: {verb}r, kind: {kind.name}, toolkit: t, routine: t.r, "
                                                             "command: [python, executor.py, -u]}"})
        self.write(files)
        self.record_of_the_first({"extensions": {"trellis": {"problem_sha256": PROBLEM_SHA}}, "run_key": SHA})
        for path in ("adapters/package-step/Dockerfile", "adapters/package-step/check_problem.py", "packages/bellman/x"):
            (self.bellman / path).parent.mkdir(parents=True, exist_ok=True)
            (self.bellman / path).write_text("x")
        for words in (["init", "-q"], ["remote", "add", "origin", "https://github.com/llorracc/wg1-buffer-stock"]):
            subprocess.run(["git", *words], cwd=self.folder.parent, check=True)
        self.commit()
        self.does = {"adapter": self.attaches(), "check": lambda out: None, "executor": self.stores()}
        self.answer = {"differences": [], "convergence": {"converged": True, "largest_difference": 2.8e-13, "tolerance": 1.0e-06}}

        root = trellis.git_root
        for name, stands_in in {
                "git_root": lambda path: self.bellman if path == self.bellman else root(path),
                "checkout_state": lambda path: {"commit": "d" * 40, "dirty": False},
                "build_package": lambda *a: the_package(), "build": self.build, "ask": self.ask,
                "interpreter": lambda image: "3.12.0"}.items():
            monkeypatch.setattr(trellis, name, stands_in)
        monkeypatch.setattr(records, "docker_runtime", lambda: "docker 29")
        monkeypatch.setattr(runner, "execute", self.execute)

    def write(self, files):
        for path, text in files.items():
            (self.folder / path).parent.mkdir(parents=True, exist_ok=True)
            (self.folder / path).write_text(text)

    def commit(self):
        for words in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-qm", "t"]):
            subprocess.run(["git", *words], cwd=self.folder.parent, check=True)

    def record_of_the_first(self, record):
        self.write({"solutions/first/record.yml": yaml.safe_dump(record)})

    def attaches(self, starts_from="first"):
        def step(out):
            (out / "problem.json").write_text(json.dumps({
                "toolkit": "t", **({"solution": {"name": starts_from}} if out.parent.name == "simulations" else {}),
                "digests": {"problem_sha256": PROBLEM_SHA, "settingized_sha256": IDENTIFIER}}))
        return step

    def stores(self):
        def step(out):
            (out / f"{out.parent.name.removesuffix('s')}.json").write_text("{}")
            (out / "report.yml").write_text("status: ran\n")
        return step

    def build(self, image, tag, dockerfile, context, root, repository, path, out, where, arguments=None):
        self.built.append((image, arguments))
        return IMAGES[image], built(image, path), environment(path)

    def execute(self, command, threads, ctx, log, name):
        step = name.split("-")[2]
        image = next(i for i, word in enumerate(command) if word in IMAGES.values())
        mounts = {m.split("target=")[1]: m.split("source=")[1].split(",")[0]
                  for i, m in enumerate(command) if command[i - 1] == "--mount"}
        self.started.append({"step": step, "image": command[image], "words": command[image + 1:], "mounts": mounts, "name": name})
        assert command[command.index("--name") + 1] == name
        ended = self.does[step](log.parent) or (0, "exited", "")
        log.write_text(ended[2])
        return ended[0], ended[1], None, WHEN

    def ask(self, folder, image, questions, caps, run=None):
        assert image == IMAGES["package"] and (run / "record.yml").is_file()  # the package reads a run with its record
        self.asked.append(questions["read_back"])
        return {"read_back": dict(self.answer)}

    def solves(self, functions):
        """From here on its trellis is the restrained consumer's of test_trellis_theory.py, its solutions hold these functions,
        and its simulations start from `first`, which does too."""
        run = a_run(self.folder, "restrained", functions)
        edited(run, "problem.json", lambda p: p.update(
            toolkit="t", digests={**p["digests"], "problem_sha256": PROBLEM_SHA, "settingized_sha256": IDENTIFIER}))
        problem, solution = ((run / name).read_text(encoding="utf-8") for name in ("problem.json", "solution.json"))

        def attaches(out):
            (out / "problem.json").write_text(problem, encoding="utf-8")
            if out.parent.name == "simulations":
                edited(out, "problem.json", lambda p: p.update(solution={"name": "first", "settingized_sha256": IDENTIFIER}))

        def stores(out):
            if out.parent.name == "simulations":
                sample = simulated(a_problem(), functions["c[~]"], pairs_of("restrained"), agents=5000)
                text = (a_simulation(self.folder, sample, name="made") / "simulation.json").read_text(encoding="utf-8")
                (out / "simulation.json").write_text(text, encoding="utf-8")
            else:
                (out / "solution.json").write_text(solution, encoding="utf-8")
        self.does.update(adapter=attaches, executor=stores)

    def runs(self, verb, name="x", *more, adapter=None):
        """One run of a kind, with what it printed left to the test; returns the command's exit status."""
        start = ["--solution", "first"] if verb == "simulate" and "--solution" not in more else []
        return self.main([f"trellis-{verb}", str(self.folder), name, "--adapter", adapter or f"{verb}s",
                          "--bellman", str(self.bellman), *start, *more])

    def out(self, verb, name="x"):
        return self.folder / OF[verb].runs / name

    def record(self, verb, name="x"):
        """The record of a run, valid and in the strict YAML subset, and what the status table reads of it: its notes
        and its problems."""
        record = canonical.load_strict((self.out(verb, name) / "record.yml").read_text(encoding="utf-8"), booleans=True)
        records.validate(record, trellis.SCHEMA_ID)
        row, problems = trellis_status.read_run(self.folder, OF[verb].runs, name)
        return record, row["notes"], problems


@pytest.fixture
def stand(tmp_path, monkeypatch):
    return Stand(tmp_path, monkeypatch)


@VERBS
def test_a_run_s_record_names_what_it_was_given_and_what_it_wrote(stand, verb, capsys):
    assert stand.runs(verb) == 0
    record, notes, problems = stand.record(verb)
    printed = capsys.readouterr().out
    assert notes == [] and problems == [] and "ran: " in printed and "reads it back with no difference" in printed
    folder, out, sha = stand.folder, stand.out(verb), trellis.sha256_file
    held, result = record["extensions"]["trellis"], f"{OF[verb].name}.json"
    assert {k: v for k, v in held.items() if k != "digests"} == {
        "kind": OF[verb].name, "name": "x", "parameterization": "p", "problem_sha256": PROBLEM_SHA, "toolkit": "t",
        "settingized_sha256": IDENTIFIER, "adapter": f"{verb}s", "executor": f"{verb}r", "check": {"differences": []},
        **({"solution": "first"} if verb == "simulate" else {})}
    assert held["digests"] == {
        "problem.json": sha(out / "problem.json"),
        "adapter": {f"adapters/{verb}s/{n}": sha(folder / f"adapters/{verb}s/{n}") for n in ("adapter.py", "adapter.yml")},
        "executor": {f"executors/{verb}r/{n}": sha(folder / f"executors/{verb}r/{n}")
                     for n in ("Dockerfile", "executor.py", "executor.yml")},
        "results": {name: sha(out / name) for name in sorted(("report.yml", result))},
        **({"solution": sha(folder / "solutions/first/solution.json")} if verb == "simulate" else {})}
    steps = record["steps"]
    wrote = {name: {o["path"] for o in s["outcome"]["outputs"]} for name, s in steps.items()}
    assert wrote == {"adapter": {"problem.json"}, "check": set(), "executor": {"report.yml", result}}
    assert steps["adapter"]["script"] == f"trellis/adapters/{verb}s/adapter.py"
    assert steps["executor"]["script"] == f"trellis/executors/{verb}r/executor.py"
    own = {name: s["extensions"]["trellis"] for name, s in steps.items()}
    assert own["executor"]["report"] == {"status": "ran"} and own["executor"]["executor"]["routine"] == "t.r"
    assert own["executor"].get("solution_run_key") == (SHA if verb == "simulate" else None)
    assert record["run_key"] == trellis.run_key(IDENTIFIER, own["executor"]["executor"]["sha256"], IMAGES["executor"],
                                                held["digests"].get("solution"))


@VERBS
def test_each_step_is_given_what_the_contract_gives_it(stand, verb):
    """The adapter and the check see the trellis folder, and the executor sees its own copy, the run's folder and, in a
    simulation, the stored solution: neither the adapter, nor the prompt, nor the trellis folder."""
    assert stand.runs(verb) == 0
    adapter, check, executor = stand.started
    folder, out, simulates = str(stand.folder), str(stand.out(verb)), verb == "simulate"
    readonly = lambda path: f"{path},readonly"  # noqa: E731
    assert adapter["words"] == ["python", f"/trellis/adapters/{verb}s/adapter.py", "/trellis", "p", "/out"] + ["first"] * simulates
    assert adapter["mounts"] == {readonly("/trellis"): folder, "/out": out}
    assert check["words"] == ["python", trellis.CHECK_THERE, "/trellis", "p", "/out/problem.json", f"/trellis/adapters/{verb}s"]
    assert check["mounts"] == {readonly("/trellis"): folder, readonly("/out"): out,
                               readonly(trellis.CHECK_THERE): str(stand.bellman / "adapters/package-step/check_problem.py")}
    assert executor["words"] == (["python", "/executor/executor.py", "-u", "--problem", "/out/problem.json", "--out", "/out"]
                                 + ["--solution", "/solution"] * simulates)
    assert executor["mounts"] == {readonly("/executor"): f"{folder}/executors/{verb}r", "/out": out,
                                  **({readonly("/solution"): f"{folder}/solutions/first"} if simulates else {})}
    assert [s["image"] for s in stand.started] == [IMAGES["package"], IMAGES["package"], IMAGES["executor"]]


@VERBS
def test_a_folder_of_links_is_shown_to_each_step_link_by_link(stand, verb, tmp_path):
    """In a container a link leads nowhere. An experiment's runs are made from such a folder (trellis_experiment.py), and their records
    name the programs by their places in the repository that holds them."""
    held, stand.folder, out = stand.folder, tmp_path / "laid-out", tmp_path / f"apart/{OF[verb].runs}/x"
    links = ("trellis.yml", "stages", "adapters", "executors", "solutions/first")
    for path in links:
        (stand.folder / path).parent.mkdir(parents=True, exist_ok=True)
        (stand.folder / path).symlink_to(held / path)
    assert stand.runs(verb, "x", "--out", str(out)) == 0
    adapter, check, executor = stand.started
    its = {f"/trellis/{path},readonly": str(held / path) for path in links}
    assert adapter["mounts"] == {**its, "/out": str(out)} and its.items() < check["mounts"].items() and "/trellis,readonly" not in check["mounts"]
    assert executor["mounts"]["/executor,readonly"] == f"{held}/executors/{verb}r"
    assert executor["mounts"].get("/solution,readonly") == (f"{held}/solutions/first" if verb == "simulate" else None)
    record = canonical.load_strict((out / "record.yml").read_text(encoding="utf-8"), booleans=True)
    records.validate(record, trellis.SCHEMA_ID)
    assert record["steps"]["adapter"]["script"] == f"trellis/adapters/{verb}s/adapter.py"
    assert [*record["extensions"]["trellis"]["digests"]["adapter"]] == [f"adapters/{verb}s/adapter.py", f"adapters/{verb}s/adapter.yml"]


# The names that a trellis file gives its methods files ------------------------------------------------------------------

SEVERAL = ("parameterizations: {p: {}}\nmethods_sol: {egm: {x: stages/x/egm.bl}, vfi: {x: stages/x/vfi.bl}}\n"
           "methods_sim: {panel: {x: stages/x/panel.bl}, grid: {x: stages/x/grid.bl}}\n")


def test_a_run_is_made_under_one_name_of_methods_files_and_the_check_is_told_it(stand):
    """So is the package where it reads the run back. No adapter is told: it names in its own code the one that it is written for."""
    stand.write({"trellis.yml": SEVERAL, "solutions/first/problem.json": '{"methods_sol": "vfi"}'})
    assert stand.runs("solve", "x", "--methods-sol", "vfi") == stand.runs("simulate", "x", "--methods-sim", "grid") == 0
    words = [s["words"] for s in stand.started if s["step"] == "check"]
    assert [w[6:] for w in words] == [["--methods-sol", "vfi"], ["--methods-sol", "vfi", "--methods-sim", "grid"]]
    assert not any("--methods" in word for s in stand.started if s["step"] != "check" for word in s["words"])
    under = [{key: asked[key] for key in trellis.METHODS if key in asked} for asked in stand.asked]
    assert under == [{"methods_sol": "vfi"}, {"methods_sol": "vfi", "methods_sim": "grid"}]


def test_the_only_name_of_its_kind_need_not_be_given(stand):
    stand.write({"trellis.yml": SEVERAL.replace(", vfi: {x: stages/x/vfi.bl}", "").replace(", grid: {x: stages/x/grid.bl}", ""),
                 "solutions/first/problem.json": '{"methods_sol": "egm"}'})
    assert stand.runs("solve") == stand.runs("simulate") == 0
    assert all(len(s["words"]) == 6 for s in stand.started if s["step"] == "check")
    assert [stand.asked[1][key] for key in trellis.METHODS] == ["egm", "panel"]


@pytest.mark.parametrize("verb, file, first, more, said", [
    ("solve", SEVERAL, "{}", [], "has more than one name under methods_sol; it has egm, vfi; --methods-sol names one"),
    ("solve", SEVERAL, "{}", ["--methods-sol", "grid"], "has no 'grid' under methods_sol; it has egm, vfi"),
    ("solve", "parameterizations: {p: {}}\n", "{}", ["--methods-sol", "egm"], "has no 'egm' under methods_sol; it has none"),
    ("simulate", SEVERAL, '{"methods_sol": "vfi"}', [], "has more than one name under methods_sim; it has panel, grid; --methods-sim names one"),
    ("simulate", SEVERAL, "{}", ["--methods-sim", "grid"], "solutions/first was made under no name of methods_sol, and trellis.yml has egm, vfi"),
    ("simulate", SEVERAL, '{"methods_sol": "old"}', ["--methods-sim", "grid"], "solutions/first was made under 'old' of methods_sol, and trellis.yml has egm, vfi")])
def test_a_name_that_the_trellis_file_does_not_give_is_refused_before_anything_runs(stand, verb, file, first, more, said):
    stand.write({"trellis.yml": file, "solutions/first/problem.json": first})
    with pytest.raises(SystemExit, match=re.escape(said)):
        stand.runs(verb, "x", *more)
    assert stand.started == [] and not stand.out(verb).exists()


def test_the_test_of_a_stationary_period_for_these_methods_goes_before_the_one_for_all(stand):
    """A test names functions, and two methods files may define different ones."""
    stand.write({"trellis.yml": SEVERAL, "stationary-period.yml": yaml.safe_dump(TEST, allow_unicode=True),
                 "stationary-period.vfi.yml": yaml.safe_dump({**TEST, "tolerance": 1.0e-03}, allow_unicode=True)})
    assert [stand.runs("solve", name, "--methods-sol", name) for name in ("egm", "vfi")] == [0, 0]
    assert [asked["test"]["tolerance"] for asked in stand.asked] == [1.0e-06, 1.0e-03]
    assert stand.record("solve", "vfi")[0]["extensions"]["trellis"]["convergence"]["test"]["tolerance"] == 1.0e-03


def test_the_containers_of_two_runs_at_once_have_different_names(stand):
    """A container is asked how it ended, and removed, by its name. Two runs of one name that started in the same second, from
    two trellis folders, once had one name between them: the one could not start, and removed the other's. So the name begins
    with the process, however long the rest is."""
    from wg1core import runner

    mine = f"wg1-{os.getpid()}-"
    assert stand.runs("solve") == 0 and stand.runs("solve", "x" * 200) == 0
    names = [s["name"] for s in stand.started]
    assert all(name.startswith(mine) for name in names) and [s["step"] for s in stand.started[:3]] == ["adapter", "check", "executor"]
    assert len(set(names)) == 6 and names[0].endswith("_x") and {len(name) for name in names[3:]} == {120}
    assert runner.container_name("adapter", "2026-12-23T15-12-26_a b") == f"{mine}adapter-2026-12-23T15-12-26_a-b"


def test_an_adapter_with_a_dockerfile_runs_in_an_image_of_its_own_built_from_the_package_s(stand):
    assert stand.runs("solve") == 0
    assert stand.built == [("executor", None)] and list(stand.record("solve")[0]["builds"]) == ["package", "executor"]
    stand.write({"adapters/solves/Dockerfile": "ARG PACKAGE_IMAGE\nFROM ${PACKAGE_IMAGE}\n"})
    stand.commit()
    assert stand.runs("solve", "y") == 0
    assert stand.built[1:] == [("adapter", {"PACKAGE_IMAGE": "n"}), ("executor", None)]
    assert [s["image"] for s in stand.started[3:]] == [IMAGES["adapter"], IMAGES["package"], IMAGES["executor"]]
    assert list(stand.record("solve", "y")[0]["builds"]) == ["package", "adapter", "executor"]


def checkouts(tmp_path, names, files):
    """Checkouts of one commit, which holds an executor's folder with these files, each with its state."""
    first = tmp_path / names[0]
    for path, text in files.items():
        (first / path).parent.mkdir(parents=True, exist_ok=True)
        (first / path).write_text(text)
    for words in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-qm", "t"]):
        subprocess.run(["git", *words], cwd=first, check=True)
    for name in names[1:]:
        subprocess.run(["git", "clone", "-q", str(first), str(tmp_path / name)], check=True)
    return [(tmp_path / name, trellis.checkout_state(tmp_path / name)) for name in names]


def test_a_repository_a_record_cannot_name_is_refused_in_words(tmp_path):
    (tmp_path / "x").mkdir()
    subprocess.run(["git", "init", "-q"], cwd=tmp_path / "x", check=True)
    with pytest.raises(SystemExit, match="by its remote `origin` and its commit: .*remote"):
        trellis.repository(tmp_path / "x")
    subprocess.run(["git", "remote", "add", "origin", str(tmp_path / "elsewhere")], cwd=tmp_path / "x", check=True)
    with pytest.raises(SystemExit, match="by its remote `origin` and its commit: git rev-parse HEAD"):
        trellis.repository(tmp_path / "x")
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-q", "--allow-empty", "-m", "t"],
                   cwd=tmp_path / "x", check=True)
    with pytest.raises(SystemExit, match="is not a remote a record can name"):
        trellis.repository(tmp_path / "x")


def test_an_image_is_built_from_what_git_records_and_is_named_by_its_own_id(tmp_path, monkeypatch):
    """Two checkouts of one commit, one with what earlier builds left there and git ignores: docker is given one context
    for both. Each image is also named by its ID, so that a run keeps its image whatever is built after it."""
    roots = checkouts(tmp_path, ["a", "b"], {".gitignore": "build/\n__pycache__/\n", "x/Dockerfile": "FROM scratch\n",
                                             "x/run.py": "1\n", "x/sub/data": "2\n"})
    for path in ("build/lib/old.py", "x/build/lib/old.py", "x/__pycache__/run.pyc"):
        (roots[1][0] / path).parent.mkdir(parents=True, exist_ok=True)
        (roots[1][0] / path).write_text("old")
    given, named, inherited = [], [], subprocess.run

    def docker(command, **kwargs):
        if command[0] != "docker":
            return inherited(command, **kwargs)
        if command[1] == "build":
            assert kwargs["env"]["BUILDX_NO_DEFAULT_ATTESTATIONS"] == "1"
            context, file = Path(command[-1]), Path(command[command.index("--file") + 1])
            given.append((file.read_text(), {str(p.relative_to(context)): (p.stat().st_mode & 0o777, p.is_file() and p.read_text())
                                             for p in context.rglob("*")}))
        if command[1] == "tag":
            named.append(command[2:])
        return subprocess.CompletedProcess(command, 0, f"sha256:{len(given):064x}\n", "")

    monkeypatch.setattr(trellis.subprocess, "run", docker)
    records_of = []
    for root, state in roots:
        assert state["dirty"] is False
        (root / "out").mkdir()
        records_of.append(trellis.build("executor", "n/x:1", root / "x/Dockerfile", root / "x", root, {**repo(), **state}, "x",
                                        root / "out", where())[1])
    assert given[0] == given[1] == ("FROM scratch\n", {"Dockerfile": (0o644, "FROM scratch\n"), "run.py": (0o644, "1\n"),
                                                       "sub": (0o755, False), "sub/data": (0o644, "2\n")})
    names = [r["image"]["name"] for r in records_of]
    assert names == ["n/x:id-000000000000", "n/x:id-000000000000"] and named == [["n/x:1", n] for n in names]
    assert [r["image"]["id"][-1] for r in records_of] == ["1", "2"]


@pytest.mark.parametrize("tags, most", [(("n:1", "n:1", "n:1"), 1), (("n:1", "n:2"), 2)])
def test_one_image_is_built_once_at_a_time(tmp_path, monkeypatch, tags, most):
    """Runs started together build their images together. Two builds of one image wait for each other, and two of
    different images do not: here each of those waits for the other to have begun."""
    begun, at_once, together, inherited = [], [], threading.Barrier(most, timeout=20), subprocess.run
    ((root, state),) = checkouts(tmp_path, ["a"], {"x/Dockerfile": "FROM scratch\n"})

    def docker(command, **kwargs):
        if command[0] != "docker":
            return inherited(command, **kwargs)
        if command[1] == "build":
            begun.append(command)
            together.wait()
            at_once.append(len(begun))
            time.sleep(0.02)
            begun.remove(command)
        return subprocess.CompletedProcess(command, 0, "sha256:x", "")

    monkeypatch.setattr(trellis.subprocess, "run", docker)
    monkeypatch.setattr(trellis.tempfile, "gettempdir", lambda: str(tmp_path))
    outs = [tmp_path / str(i) for i in range(len(tags))]
    for out in outs:
        out.mkdir()
    with ThreadPoolExecutor() as pool:
        built = list(pool.map(lambda tag, out: trellis.build("executor", tag, root / "x/Dockerfile", root / "x", root,
                                                             {**repo(), **state}, "x", out, where()), tags, outs))
    assert max(at_once) == most and len(built) == len(tags)


def test_the_command_names_another_executor_where_told(stand):
    stand.write({"executors/other/Dockerfile": "x", "executors/other/executor.py": "x",
                 "executors/other/executor.yml": "{name: other, kind: solution, toolkit: t, command: [python, executor.py]}"})
    stand.commit()
    assert stand.runs("solve", "x", "--executor", "other") == 0
    record, notes, problems = stand.record("solve")
    assert record["extensions"]["trellis"]["executor"] == "other" and notes == [] and problems == []
    assert record["steps"]["adapter"]["extensions"]["trellis"]["adapter"]["executor"] == "solver"


# Where a run stops ------------------------------------------------------------------------------------------------------

@VERBS
@pytest.mark.parametrize("wrote, ended, said", [
    (None, (2, "exited", "no such parameter\n"), "the adapter's step failed (exited, exit 2)"),
    ('{"form": ', (124, "timeout", ""), "the adapter's step failed (timeout, exit 124)"),
    (None, None, "the adapter wrote no settingized problem.json"),
    ('{"digests": {"problem_sha256": "5"}}', None, "the adapter wrote no settingized problem.json")])
def test_an_adapter_that_writes_no_settingized_trellis_is_the_run_s_last_step(stand, verb, capsys, wrote, ended, said):
    """Whether it failed, was stopped while it wrote, or wrote another thing: the run ends with its record, not with an
    error of the command's own."""
    def adapts(out):
        if wrote is not None:
            (out / "problem.json").write_text(wrote)
        return ended

    stand.does["adapter"] = adapts
    assert stand.runs(verb) == 1
    assert said in capsys.readouterr().out
    record, notes, problems = stand.record(verb)
    held = record["extensions"]["trellis"]
    assert list(record["steps"]) == ["adapter"] and problems == [] and record["run_key"] is None
    assert held["settingized_sha256"] is None and ("problem.json" in held["digests"]) == (wrote is not None)
    assert notes == [{2: "the adapter did not end cleanly (exit code 2)", 124: "the adapter did not end cleanly (timeout)",
                      0: "the executor was not started, or the run was interrupted in it"}[(ended or [0])[0]]]


@VERBS
def test_an_adapter_that_changed_the_model_is_found_and_the_executor_not_started(stand, verb, capsys):
    stand.does["check"] = lambda out: (1, "exited", f"a warning\n{trellis.DIFFERS}periods\n{trellis.DIFFERS}digests\n")
    assert stand.runs(verb) == 1
    assert "the adapter changed more than it may attach: problem.json differs" in capsys.readouterr().out
    assert [s["step"] for s in stand.started] == ["adapter", "check"]
    record, notes, problems = stand.record(verb)
    assert record["extensions"]["trellis"]["check"] == {"differences": ["periods", "digests"]} and problems == []
    assert notes == ["the check did not end cleanly (exit code 1)", "the adapter changed what it may not: periods, digests"]


def test_a_check_that_fails_without_an_answer_is_no_answer(stand):
    stand.does["check"] = lambda out: (1, "exited", "Traceback\nValueError: no attachment\n")
    assert stand.runs("solve") == 1
    record, notes, problems = stand.record("solve")
    assert record["extensions"]["trellis"]["check"] is None and list(record["steps"]) == ["adapter", "check"]
    assert notes == ["the check did not end cleanly (exit code 1)"] and problems == []


@pytest.mark.parametrize("record, said", [
    ({"trellis": {"problem_sha256": OTHER}}, "names another problem, 666666666666,"),
    ({"extensions": {"trellis": {"problem_sha256": OTHER}}}, "names another problem, 666666666666,"),
    ({"form": "another"}, "names no problem,"), ("no mapping", "names no problem,")])
def test_a_simulation_starts_only_from_a_solution_of_the_problem_it_simulates(stand, capsys, record, said):
    stand.record_of_the_first(record)
    assert stand.runs("simulate") == 1
    assert f"the executor was not started: the record of solutions/first {said}" in capsys.readouterr().out
    assert [s["step"] for s in stand.started] == ["adapter", "check"]
    record, notes, problems = stand.record("simulate")
    assert record["run_key"] is None and problems == []
    assert notes == ["the executor was not started, or the run was interrupted in it", "run from a tree with uncommitted changes"]


def test_a_simulation_s_adapter_starts_from_the_solution_the_command_was_given(stand, capsys):
    stand.does["adapter"] = stand.attaches(starts_from="second")
    assert stand.runs("simulate") == 1
    assert "problem.json starts from 'second', and the command was given 'first'" in capsys.readouterr().out
    assert [s["step"] for s in stand.started] == ["adapter", "check"]


@VERBS
def test_an_executor_that_refuses_what_it_was_given_leaves_the_run_s_record(stand, verb, capsys):
    def refuses(out):
        (out / "report.yml").write_text("- no mapping\n")
        return 3, "exited", "the setting `maxit` is missing\n"

    stand.does["executor"] = refuses
    assert stand.runs(verb) == 1
    assert "the executor's step failed (exited, exit 3)" in capsys.readouterr().out and stand.asked == []
    record, notes, problems = stand.record(verb)
    assert notes == ["the executor did not end cleanly (exit code 3)"] and problems == []
    assert record["run_key"] and record["steps"]["executor"]["extensions"]["trellis"]["report"] is None


# What Bellman's package says of the run ---------------------------------------------------------------------------------

def test_the_test_of_convergence_is_asked_of_the_stored_solution_and_stands_in_the_record(stand, capsys):
    (stand.tmp / "test.yml").write_text(yaml.safe_dump(TEST))
    assert stand.runs("solve", "x", "--convergence", str(stand.tmp / "test.yml")) == 0
    assert stand.asked == [{"kind": "solutions", "name": "x", "parameterization": "p", "methods_sol": None, "test": TEST}]
    assert "the test of convergence: converged, the largest difference 2.8e-13 against 1e-06" in capsys.readouterr().out
    with_it, notes, problems = stand.record("solve")
    assert with_it["extensions"]["trellis"]["convergence"] == {"test": TEST, "converged": True, "largest_difference": 2.8e-13}
    assert notes == [] and problems == []
    assert stand.runs("solve", "y") == 0  # a question and no setting: the run's key does not cover it
    without, _, _ = stand.record("solve", "y")
    assert without["run_key"] == with_it["run_key"] and "convergence" not in without["extensions"]["trellis"]

    stand.answer["convergence"] = {"converged": False, "largest_difference": 0.2, "tolerance": 1.0e-06}
    assert stand.runs("solve", "z", "--convergence", str(stand.tmp / "test.yml")) == 0  # the answer is no; the run ran
    assert "not converged, the largest difference 0.2" in capsys.readouterr().out


def test_the_folder_s_own_test_is_asked_where_no_other_is_named(stand):
    other = {**TEST, "tolerance": 1.0e-03}
    (stand.tmp / "other.yml").write_text(yaml.safe_dump(other))
    stand.write({trellis.TEST: yaml.safe_dump(TEST)})
    assert stand.runs("solve", "x") == 0 and stand.runs("solve", "y", "--convergence", str(stand.tmp / "other.yml")) == 0
    assert [q["test"] for q in stand.asked] == [TEST, other]
    assert [stand.record("solve", name)[0]["extensions"]["trellis"]["convergence"]["test"] for name in "xy"] == [TEST, other]
    assert stand.runs("simulate", "z", "--solution", "first") == 0 and stand.asked[-1]["test"] is None
    stand.write({trellis.TEST: "[1]"})
    with pytest.raises(SystemExit, match="stationary-period.yml: it holds no test"):
        stand.runs("solve", "w")


def test_a_test_the_package_refuses_fails_the_command_and_its_words_are_kept(stand, capsys):
    (stand.tmp / "test.yml").write_text(yaml.safe_dump(TEST))
    stand.answer["convergence"] = {"refusal": "not defined at 3 of the points"}
    assert stand.runs("solve", "x", "--convergence", str(stand.tmp / "test.yml")) == 1
    assert "refused by the package: not defined at 3 of the points" in capsys.readouterr().out
    record, _, problems = stand.record("solve")
    assert problems == [] and record["extensions"]["trellis"]["convergence"] == {
        "test": TEST, "converged": None, "largest_difference": None, "refused": "not defined at 3 of the points"}


# What the theory says of the run's numbers ------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def right():
    """What the endogenous grid method of test_trellis_theory.py gives, and nobody changes it."""
    return egm(a_problem(), pairs_of("restrained"))


ASKS = "# far above rounding\nequations_within: 1.0e-06\n"


@VERBS
def test_a_run_s_numbers_are_held_to_the_theory_where_its_folder_asks(stand, right, verb, capsys):
    stand.solves(right)
    assert stand.runs(verb, "unasked") == 0 and "against the theory" not in capsys.readouterr().out
    unasked = stand.record(verb, "unasked")[0]
    assert "theory" not in unasked["extensions"]["trellis"] and not (stand.out(verb, "unasked") / "theory.yml").exists()

    stand.write({"theory-check.yml": ASKS})
    assert stand.runs(verb) == 0
    assert "the check against the theory: holds (an equation may be missed by 1e-06)" in capsys.readouterr().out
    record, notes, problems = stand.record(verb)
    held = record["extensions"]["trellis"]
    said, whole = held["theory"], canonical.load_strict((stand.out(verb) / "theory.yml").read_text(encoding="utf-8"), booleans=True)
    assert (said["test"], said["verdict"]) == ({"equations_within": 1.0e-06}, "holds")
    assert said["checked_by"] == {"program": "wg1core trellis-theory", "version": VERSION}
    assert said["equations"] == [{k: e[k] for k in ("equation", "missed_by")} for e in whole["equations"]]
    assert len(said["equations"]) == (3 if verb == "solve" else 4)
    assert max(e["missed_by"] for e in said["equations"]) < 1.0e-06 and said["fails"] == said["not_judged"] == []
    assert whole["verdict"] == "holds" and whole["equations_asked_within"] == 1.0e-06
    if verb == "solve":
        assert 0.002 < said["distance"]["above"] < 0.03 and said["distance"]["known_within"] <= 1e-6
        assert str(said["distance"]["below"]) == "0.0"                     # its nodes stand for less risk, and no zero has a sign
    else:
        assert "distance" not in said
    # a question and no setting: neither the run's key nor a digest covers it, and a status reads no problem in it
    assert record["run_key"] == unasked["run_key"] and "theory.yml" not in held["digests"]["results"] and problems == []
    assert not any("theory" in note for note in notes)


def test_a_run_that_fails_the_theory_ran_all_the_same_and_its_record_says_what_fails(stand, right, capsys):
    stand.write({"theory-check.yml": ASKS})
    stand.solves(changed(right, "D_{a}V[>]", lambda x, y: (x, 0.96 * y)))                 # the discount factor in it
    assert stand.runs("solve") == 0
    said = stand.record("solve")[0]["extensions"]["trellis"]["theory"]
    assert said["verdict"] == "fails" and said["fails"] == [] and [e["missed_by"] > 0.01 for e in said["equations"]] == [True, False, True]
    assert "the check against the theory: fails (an equation may be missed by 1e-06): u′(c) = β̊ D_{a}V[>]" in capsys.readouterr().out
    stand.solves({"c[~]": (right["c[~]"][0], 1.01 * right["c[~]"][1])})
    assert stand.runs("solve", "y") == 0
    said = stand.record("solve", "y")[0]["extensions"]["trellis"]["theory"]
    assert "consumption leaves the least assets allowed, or more" in said["fails"] and [e["missed_by"] for e in said["equations"]] == [None] * 3
    assert "the run stores no D_{a}V[>]" in said["not_judged"][0]


def test_a_run_kept_outside_its_trellis_folder_is_held_to_the_theory_too(stand, right):
    stand.write({"theory-check.yml": ASKS})
    stand.solves(right)
    for verb in ("solve", "simulate"):
        out = stand.tmp / "elsewhere" / OF[verb].runs / verb
        assert stand.runs(verb, "x", "--out", str(out)) == 0
        assert yaml.safe_load((out / "record.yml").read_text(encoding="utf-8"))["extensions"]["trellis"]["theory"]["verdict"] == "holds"


@VERBS
def test_a_check_that_refuses_the_run_fails_the_command_and_its_words_are_kept(stand, verb, capsys):
    stand.write({"theory-check.yml": ASKS})
    assert stand.runs(verb) == 1                                                # the stand's files are of no model it knows
    assert "the check against the theory: refused: problem.json is in the form None" in capsys.readouterr().out
    record, _, problems = stand.record(verb)
    said = record["extensions"]["trellis"]["theory"]
    assert problems == [] and record["run_key"] and set(said) == {"test", "checked_by", "verdict", "refused"} and said["verdict"] is None


def test_a_check_that_ends_in_an_error_is_recorded_as_no_answer(stand, monkeypatch, capsys):
    """And nothing of the machine's paths comes into the record with it."""
    def fails(run, most, folder):
        raise ValueError(f"{run}/solution.json and {folder}/trellis.yml")
    monkeypatch.setattr(trellis_theory, "hold", fails)
    stand.write({"theory-check.yml": ASKS})
    assert stand.runs("solve") == 1
    said = stand.record("solve")[0]["extensions"]["trellis"]["theory"]
    assert said["verdict"] is None and said["refused"] == "the check ended in an error, ValueError: solution.json and trellis.yml"
    assert "Traceback" in capsys.readouterr().err


def test_a_run_the_package_does_not_count_is_not_held_to_the_theory(stand):
    stand.write({"theory-check.yml": ASKS})
    stand.answer = {"differences": ["digests.problem.json"]}
    assert stand.runs("solve") == 1
    assert "theory" not in stand.record("solve")[0]["extensions"]["trellis"] and not (stand.out("solve") / "theory.yml").exists()


@pytest.mark.parametrize("text", ["[1]", "equations_within: 1e-06", "equations_within: 0", "equations_within: true",
                                  "equations_within:", "tolerance: 1.0e-06", "{equations_within: 1.0e-06, points: 3}"])
def test_a_folder_that_asks_in_another_form_is_refused_before_anything_runs(stand, text):
    stand.write({"theory-check.yml": text})
    with pytest.raises(SystemExit, match="theory-check.yml: it holds one entry, `equations_within`"):
        stand.runs("solve")
    assert stand.started == [] and not stand.out("solve").exists()


@pytest.mark.parametrize("name", ["theory-check.yml", "stationary-period.yml"])
@pytest.mark.parametrize("text, said", [("equations_within: .inf", "an infinite or undefined number at /equations_within"),
                                        ("{a: &x 1, b: *x}", "anchor at line 1"), ("a: [", "while parsing a flow")])
def test_a_question_in_a_file_that_cannot_be_read_is_refused_with_the_file_s_name(stand, name, text, said):
    stand.write({name: text})
    with pytest.raises(SystemExit, match=f"{name}: {said}"):
        stand.runs("solve")
    assert stand.started == [] and not stand.out("solve").exists()


@VERBS
@pytest.mark.parametrize("answer, said", [
    ({"differences": ["digests.problem.json"]}, "it differs from the trellis, or from its record, in digests.problem.json"),
    ({"refusal": "solutions/x/solution.json: the file is not in the form read here"}, "the file is not in the form read here")])
def test_a_run_the_package_does_not_count_fails_the_command(stand, verb, capsys, answer, said):
    stand.answer = answer
    assert stand.runs(verb) == 1
    out = capsys.readouterr().out
    assert "Bellman's package does not count the run: " in out and said in out and stand.record(verb)[0]["run_key"]


@VERBS
def test_the_record_names_the_problem_the_check_read_and_not_what_the_executor_made_of_it(stand, verb):
    """The run's folder is writable to the executor: a file it changed is not the one it was given."""
    def careless(out):
        stand.stores()(out)
        (out / "problem.json").write_text("{}")

    stand.does["executor"] = careless
    stand.runs(verb)
    record, notes, problems = stand.record(verb)
    assert notes == [] and problems == ["its problem.json is not the file its record names"]
    assert "problem.json" not in record["extensions"]["trellis"]["digests"]["results"]


# What is refused, and what stays ----------------------------------------------------------------------------------------

REFUSED = [
    ("solve", {"adapter": "simulates"}, [], "its `kind` is 'simulation', and trellis-solve runs an adapter whose kind is 'solution'"),
    ("simulate", {"adapter": "solves"}, [], "its `kind` is 'solution', and trellis-simulate runs an adapter whose kind is 'simulation'"),
    ("solve", {}, ["--executor", "simulater"], "its `kind` is 'simulation', and trellis-solve runs an executor whose kind"),
    ("solve", {}, ["--executor", "none"], "it holds no executors/none/executor.yml"),
    ("solve", {"adapter": "../adapters/solves"}, [], "it holds no adapters/../adapters/solves/adapter.yml"),
    ("solve", {}, ["--parameterization", "q"], "no parameterization 'q'; it holds p"),
    ("solve", {}, ["--convergence", "none.yml"], "none.yml: no such file"),
    ("simulate", {}, ["--solution", "second"], "--solution second: the trellis has no such stored solution; .* holds first"),
    ("simulate", {}, ["--solution", "../solutions/first"], "the trellis has no such stored solution")]


@pytest.mark.parametrize("verb, change, more, said", REFUSED)
def test_a_refused_command_leaves_an_earlier_run_as_it_was(stand, verb, change, more, said):
    """Even with --replace, which empties the run's folder, a command is refused before it touches it."""
    assert stand.runs(verb) == 0
    before = {p.name: p.read_bytes() for p in stand.out(verb).iterdir()}
    with pytest.raises(SystemExit, match=said):
        stand.runs(verb, "x", "--replace", *more, **change)
    assert {p.name: p.read_bytes() for p in stand.out(verb).iterdir()} == before


@pytest.mark.parametrize("file, text, said", [
    ("adapters/solves/adapter.yml", "{name: another, kind: solution}", "its `name` is 'another', and its folder's is 'solves'"),
    ("adapters/solves/adapter.yml", "{name: solves, kind: solution, toolkit: t, command: [python]}", "it names no executor"),
    ("adapters/solves/adapter.yml", "{name: solves, kind: solution, toolkit: t, executor: solver, command: python adapter.py}",
     "`command` must be a list of words"),
    ("adapters/solves/adapter.yml", "- no mapping", "its `name` is None"),
    ("executors/solver/executor.yml", "{name: solver, kind: solution, toolkit: u, command: [python]}",
     "the adapter solves is for the toolkit 't', and the executor solver for 'u'"),
    ("executors/solver/executor.yml", "{name: other, kind: solution, toolkit: t, command: [python]}", "its folder's is 'solver'")])
def test_a_program_whose_description_does_not_fit_is_refused(stand, file, text, said):
    stand.write({file: text})
    with pytest.raises(SystemExit, match=said):
        stand.runs("solve")
    assert stand.started == [] and not stand.out("solve").exists()


def test_an_executor_without_a_container_of_its_own_and_a_folder_without_a_trellis_file_are_refused(stand):
    (stand.folder / "executors/solver/Dockerfile").unlink()
    with pytest.raises(SystemExit, match="executors/solver: it holds no Dockerfile"):
        stand.runs("solve")
    (stand.folder / "trellis.yml").unlink()
    with pytest.raises(SystemExit, match="no trellis.yml"):
        stand.runs("solve")


@VERBS
def test_an_earlier_run_is_replaced_only_when_told(stand, verb):
    assert stand.runs(verb) == 0
    before = {p.name: p.read_bytes() for p in stand.out(verb).iterdir()}
    with pytest.raises(SystemExit, match="holds an earlier run .* give --replace"):
        stand.runs(verb)
    assert {p.name: p.read_bytes() for p in stand.out(verb).iterdir()} == before
    (stand.out(verb) / "left.txt").write_text("by an earlier executor")
    assert stand.runs(verb, "x", "--replace") == 0
    assert "left.txt" not in stand.record(verb)[0]["extensions"]["trellis"]["digests"]["results"]


@pytest.mark.parametrize("out, said", [
    (".", "is no run's folder"), ("..", "is no run's folder"), ("adapters/simulates", "is no run's folder"),
    ("solutions/first", "it starts from")])
def test_replace_empties_no_folder_but_a_run_s_own(stand, out, said):
    """--out may name any folder: one that holds no run, or the stored solution a simulation starts from, is not emptied."""
    files = {p: p.read_bytes() for p in stand.folder.parent.rglob("*") if p.is_file()}
    with pytest.raises(SystemExit, match=said):
        stand.runs("simulate", "x", "--replace", "--out", str(stand.folder / out))
    assert {p: p.read_bytes() for p in stand.folder.parent.rglob("*") if p.is_file()} == files
