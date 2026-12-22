"""The statuses of trellis folders, `wg1core trellis-status` (trellis_status.py, trellis_questions.py): what can be
checked without docker and without Bellman. A stand-in for its package answers from what the folder it is given
holds, so the views of a folder are checked; that Bellman's own answers come through is checked by hand."""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest
import yaml
from test_trellis import SHA, a_record, without_the_adapter_s_step

from wg1core import trellis, trellis_status

RUN, SIMULATION = "solutions/first", "simulations/next"
CONVERGED = {"converged": True, "ground": "the test of a stationary period", "largest_difference": 2.8e-13,
             "tolerance": 1e-06}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def folder(tmp_path):
    """A trellis folder with two parameterizations, an adapter, a prompt, and one run whose record, in the core's form,
    names the files the folder holds."""
    f = tmp_path / "consumer"
    write(f / "trellis.yml", "!trellis\nname: consumer\nperiods: []\nparameterizations:\n  p: {x: {β: 0.96}}\n"
                             "  another: {x: {β: 0.9}}\n")
    write(f / "stages/x/x.bl", "x\n")
    write(f / "adapters/a/adapter.py", "print()\n")
    write(f / "prompts/solution.md", "Find or build an adapter.\n")
    a_run(f, RUN, "solution.json", a_record())
    return f


def a_run(folder, run, result, record):
    """A run's folder with its files, and a record that names them, and the folder's adapter and prompt, as they stand."""
    here = folder / run
    write(here / "arguments.yml", "parameterization: p\n")
    write(here / "problem.json", "{}")
    write(here / result, "{}")
    write(here / "report.yml", yaml.safe_dump({"toolkit": {"name": "dolo", "version": "0.4.9.20", "commit": "e" * 40}}))
    prompt = folder / "prompts" / ("solution.md" if result == "solution.json" else "simulation.md")
    record["extensions"]["trellis"]["digests"].update(
        {"prompt": trellis.sha256_file(prompt), "adapter": trellis.files_under(folder / "adapters/a", folder),
         **{name: trellis.sha256_file(here / name) for name in ("arguments.yml", "problem.json")},
         "results": {name: trellis.sha256_file(here / name) for name in (result, "report.yml")}})
    save(folder, record, run)


def a_simulation(folder):
    """The folder with a second run, a simulation that started from the first."""
    write(folder / "prompts/simulation.md", "Find or build an adapter that simulates.\n")
    r = a_record("simulate")
    r["steps"]["simulate"]["extensions"]["trellis"].update(simulation="next", solution="first")
    r["extensions"]["trellis"]["digests"]["solution.json"] = trellis.sha256_file(folder / RUN / "solution.json")
    a_run(folder, SIMULATION, "simulation.json", r)
    return folder


def save(folder, record, run=RUN):
    write(folder / run / "record.yml", yaml.safe_dump(record, allow_unicode=True, sort_keys=False))


def recorded(folder, run=RUN):
    return yaml.safe_load((folder / run / "record.yml").read_text(encoding="utf-8"))


def solved_by_all(folder, questions):
    """The answers of a package under which every run solves its trellis, or simulates it."""
    first = next((r["name"] for r in questions["runs"] if r["kind"] == "solutions"), None)
    yes = {"status": "simulable", "simulation": None, "convergence": CONVERGED, "reasons": ["no stored simulation"]}
    return {"package_version": "0",
            "parameterizations": [{**yes, "solution": first} for _ in questions["parameterizations"]],
            "runs": [{**yes, "solution": r["name"]} if r["kind"] == "solutions" else
                     {**yes, "solution": first, "simulation": r["name"]} for r in questions["runs"]]}


def solved_by_none(folder, questions):
    no = {"status": "solvable", "solution": None, "simulation": None, "convergence": None}
    return {"package_version": "0",
            "parameterizations": [{**no, "reasons": ["solutions/first: not converged"]} for _ in questions["parameterizations"]],
            "runs": [{**no, "reasons": [f"{r['kind']}/{r['name']}: not converged"]} for r in questions["runs"]]}


def test_a_run_whose_folder_holds_what_its_record_names(folder):
    data = trellis_status.report([folder], solved_by_all)
    assert data["problems"] == [] and data["folders"] == ["consumer"]
    (run,) = data["runs"]
    assert run["reached"] and run["convergence"] == CONVERGED and run["notes"] == []
    assert (run["adapter"], run["toolkit"]) == ("a", "dolo 0.4.9.20 (" + "e" * 10 + ")")
    assert run["record"] == "valid (0.1.0-draft.3)" and run["run_key"] == SHA and run["commit"] == "a" * 40


def test_a_simulation_is_held_to_its_files_and_to_the_solution_it_started_from(folder):
    """The package knows a simulation's stored solution by its name alone, so it would answer the same for another."""
    a_simulation(folder)
    data = trellis_status.report([folder], solved_by_all)
    solution, simulation = data["runs"]
    assert data["problems"] == [] and simulation["notes"] == [] and simulation["reached"]
    assert (simulation["adapter"], simulation["record"]) == ("a", "valid (0.1.0-draft.3)")
    write(folder / "prompts/solution.md", "Another.\n")  # each kind of run has a prompt of its own
    assert [r["notes"] for r in trellis_status.report([folder], solved_by_all)["runs"]] == [
        ["the prompt has changed since the run"], []]

    write(folder / RUN / "solution.json", "[]")
    problems = trellis_status.report([folder], solved_by_all)["problems"]
    assert problems == [f"consumer/{RUN}: its solution.json is not the file its record names",
                        f"consumer/{SIMULATION}: it started from {RUN}/solution.json, which is not the file its record names"]
    (folder / RUN / "solution.json").unlink()
    assert trellis_status.report([folder], solved_by_all)["problems"][1] == (
        f"consumer/{SIMULATION}: it started from {RUN}/solution.json, which the folder does not hold")
    write(folder / RUN / "solution.json", "{}")
    write(folder / SIMULATION / "simulation.json", "[]")
    assert trellis_status.report([folder], solved_by_all)["problems"] == [
        f"consumer/{SIMULATION}: its simulation.json is not the file its record names"]


def test_a_status_is_the_package_s_answer_whatever_the_folder_says_of_itself(folder):
    """Nobody sets a status: neither an adapter's report nor a file named for one changes what the table says."""
    write(folder / RUN / "report.yml", "status: solved\noutcome: solved\n")
    write(folder / "status.yml", "status: simulated\n")
    data = trellis_status.report([folder], solved_by_none)
    assert [t["status"] for t in data["trellises"]] == ["solvable", "solvable"]
    assert not data["runs"][0]["reached"] and "not converged" in data["runs"][0]["notes"]


@pytest.mark.parametrize("file", ["solution.json", "arguments.yml", "problem.json", "report.yml"])
def test_a_file_that_is_not_the_one_its_record_names_is_a_problem(folder, file):
    """The package holds a record against the trellis, not a results file against its record, so it would answer the same."""
    path = folder / RUN / file
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    data = trellis_status.report([folder], solved_by_all)
    assert data["runs"][0]["reached"]
    assert data["problems"] == [f"consumer/{RUN}: its {file} is not the file its record names"]
    path.unlink()
    assert trellis_status.report([folder], solved_by_all)["problems"] == [
        f"consumer/{RUN}: its record names {file}, which its folder does not hold"]


@pytest.mark.parametrize("change, note", [
    ("adapter", "its adapter has changed since the run"), ("no adapter", "the folder no longer holds its adapter"),
    ("prompt", "the prompt has changed since the run"), ("dirty", "run from a tree with uncommitted changes"),
    ("failed", "the adapter's step did not end cleanly (exit code 1)"),
    ("timeout", "the adapter's step did not end cleanly (timeout)")])
def test_what_a_reader_should_weigh_is_a_note_and_no_problem(folder, change, note):
    r = recorded(folder)
    if change == "adapter":
        write(folder / "adapters/a/adapter.py", "print(1)\n")
    elif change == "no adapter":
        (folder / "adapters/a/adapter.py").unlink()
    elif change == "prompt":
        write(folder / "prompts/solution.md", "Another.\n")
    elif change == "dirty":
        for step in r["steps"].values():
            step["repository"].update(dirty=True, worktree_tree="b" * 40)
    else:
        r["steps"]["solve"]["outcome"].update(exit_code=1 if change == "failed" else 124,
                                              termination="exited" if change == "failed" else "timeout")
    save(folder, r)
    data = trellis_status.report([folder], solved_by_all)
    assert data["runs"][0]["notes"] == [note] and data["problems"] == []


def test_a_run_whose_package_s_step_failed(folder):
    r = without_the_adapter_s_step(recorded(folder), "solve")
    r["steps"]["problem"]["outcome"].update(exit_code=124, termination="timeout")
    save(folder, r)
    data = trellis_status.report([folder], solved_by_none)
    assert data["problems"] == [] and data["runs"][0]["adapter"] == "a"
    assert data["runs"][0]["notes"] == ["the package's step did not end cleanly (timeout)", "not converged"]


def test_a_run_is_held_to_its_hashes_whoever_wrote_its_record(folder):
    """The block of hashes has one layout, so a record in another form that holds it is unchecked, and its files are not."""
    a_simulation(folder)
    for run in (RUN, SIMULATION):
        held = recorded(folder, run)["extensions"]["trellis"]
        save(folder, {"form": "another", "trellis": {k: held[k] for k in ("problem_sha256", "parameterization")},
                      "extensions": {"trellis": {**held, "adapter": "a", "solution": "first"}}}, run)
    data = trellis_status.report([folder], solved_by_all)
    assert data["problems"] == [] and [r["notes"] for r in data["runs"]] == [[], []]
    assert {r["record"] for r in data["runs"]} == {"in another form, unchecked"}
    write(folder / RUN / "solution.json", "[]")
    write(folder / "adapters/a/adapter.py", "print(1)\n")
    data = trellis_status.report([folder], solved_by_all)
    assert [p.split(": ")[0] for p in data["problems"]] == [f"consumer/{RUN}", f"consumer/{SIMULATION}"]
    assert [r["notes"] for r in data["runs"]] == [["its adapter has changed since the run"]] * 2


@pytest.mark.parametrize("digests", [None, "a hash", ["a hash"], {"results": "a hash", "adapter": [1], "prompt": 1},
                                     {"results": {1: "a hash"}, "adapter": {"adapter.py": "a hash"}, "solution.json": SHA}])
def test_a_block_of_another_shape_holds_a_run_to_nothing(folder, digests):
    save(folder, {"form": "another", "extensions": {"trellis": {"parameterization": "p", "digests": digests}}})
    data = trellis_status.report([folder], solved_by_all)
    assert data["problems"] == [] and data["runs"][0]["notes"] == [] and data["runs"][0]["reached"]


def test_a_record_in_another_form_is_unchecked_and_asked_about_all_the_same(folder):
    save(folder, {"form": "another", "trellis": {"problem_sha256": SHA, "parameterization": "another"},
                  "extensions": {"trellis": {"adapter": "a"}}})
    (folder / RUN / "solution.json").unlink()  # the record gives no file's hash
    data = trellis_status.report([folder], solved_by_all)
    (run,) = data["runs"]
    assert run["record"] == "in another form, unchecked" and run["adapter"] == "a" and run["reached"]
    assert run["parameterization"] == "another" and data["problems"] == []
    save(folder, {**recorded(folder), "$schema": "https://github.com/econ-ark/sce-wg-1/schemas/trellis-record/0.0.0.json"})
    assert trellis_status.report([folder], solved_by_all)["runs"][0]["record"] == "unchecked (0.0.0)"


def test_a_record_that_does_not_validate_is_a_problem(folder):
    r = recorded(folder)
    del r["run_key"]
    save(folder, r)
    data = trellis_status.report([folder], solved_by_all)
    assert data["runs"][0]["record"] == "invalid (0.1.0-draft.3)"
    assert len(data["problems"]) == 1 and "'run_key' is a required property" in data["problems"][0]


def test_results_without_a_record_are_a_problem_and_a_run_not_made_is_not(folder):
    (folder / RUN / "record.yml").unlink()
    write(folder / "solutions/next/arguments.yml", "parameterization: p\n")
    asked = []
    data = trellis_status.report([folder], lambda f, q: asked.append(q) or solved_by_all(f, q))
    assert data["problems"] == [f"consumer/{RUN}: it holds no record.yml"]
    assert [(r["run"], r["reached"], r["notes"]) for r in data["runs"]] == [("first", False, []), ("next", False, ["not run yet"])]
    assert asked[0]["runs"] == []


def test_a_run_is_asked_about_under_the_parameterization_its_record_names(folder):
    write(folder / "trellis.yml", "parameterizations: {another: {}}\n")
    asked = []
    data = trellis_status.report([folder], lambda f, q: asked.append(q) or solved_by_all(f, q))
    assert asked == [{"parameterizations": ["another"], "runs": []}] and not data["runs"][0]["reached"]
    assert data["runs"][0]["notes"] == ["the trellis file holds no parameterization of the name its record gives"]


@pytest.mark.parametrize("text, names", [
    ("!trellis\nparameterizations: !values\n  b: {}\n  a: {}\n", ["b", "a"]), ("!trellis\nperiods: []\n", [None]),
    ("periods: [\n", [None]), ("- 1\n", [None]), ("", [None])])
def test_the_names_of_the_parameterizations_come_in_the_file_s_order(tmp_path, text, names):
    """A file that holds none, or that is not read here, is one question without a name, for the package to refuse."""
    write(tmp_path / "trellis.yml", text)
    assert trellis_status.parameterizations(tmp_path) == names


def test_a_trellis_the_package_refuses_is_a_problem(folder):
    refusal = {"refusal": "trellis.yml: no list `periods`"}
    data = trellis_status.report([folder], lambda f, q: {"package_version": "0", "parameterizations": [refusal, refusal],
                                                         "runs": [refusal]})
    assert data["problems"] == [f"consumer: the package does not read the trellis under {p}: trellis.yml: no list `periods`"
                                for p in ("p", "another")]
    assert data["runs"][0]["notes"] == ["the package does not read the trellis"]


def test_the_folders_a_path_names(folder, tmp_path):
    assert trellis_status.trellis_folders([str(tmp_path), str(folder)]) == [folder]
    with pytest.raises(SystemExit, match="no trellis.yml"):
        trellis_status.trellis_folders([str(folder / "stages")])


def test_the_table(folder):
    """A row for each trellis under each parameterization and for each run, what read the statuses, and nothing of
    the machine's paths."""
    write(folder / "simulations/s/record.yml", yaml.safe_dump({"trellis": {"parameterization": "p"}}))
    data = trellis_status.report([folder], solved_by_all)
    block = {"package_version": "0.1.7", "package_tree": "c" * 40, "commit": "d" * 40, "dirty": True}
    text = trellis_status.as_markdown({"read_by": block, **data})
    assert text.startswith("1 trellis folder, 2 parameterizations: 2 simulable; 2 stored runs\n")
    assert "| consumer | p | simulable | solutions/first | converged: 2.8e-13 against 1e-06 | no stored simulation |" in text
    assert "| consumer/simulations/s | p | yes, from solutions/first |" in text
    assert "version 0.1.7, tree cccccccccc, from a checkout at commit dddddddddd with uncommitted changes" in text
    assert str(folder.parent) not in text and "Problems" not in text
    assert "Problems:\n\n- one\n" in trellis_status.as_markdown({"read_by": block, **data, "problems": ["one"]})


STAND_IN = '''
from collections import namedtuple
from pathlib import Path
Status = namedtuple("Status", "status parameterization solution convergence reasons simulation")
Convergence = namedtuple("Convergence", "converged ground largest_difference tolerance")
def trellis_status(folder, parameterization=None):
    print("a line the package prints")
    if parameterization == "refused":
        raise ValueError(f"{folder}/trellis.yml: refused")
    held = sorted(str(p.relative_to(folder)) for p in Path(folder).rglob("*") if not p.is_symlink())
    runs = sorted(str(p.relative_to(folder)) for k in ("solutions", "simulations") for p in Path(folder).glob(k + "/*"))
    read = [(Path(folder) / r / "record.yml").read_text() for r in runs]
    return Status("solvable", parameterization, None, Convergence(True, "g", 0.5, 1.0),
                  (f"{folder}/x", repr(held), repr(runs), repr(read)), None)
'''


def questions(folder, tmp_path, asked):
    """The answers of the script the container runs, given a stand-in for Bellman's package."""
    there = tmp_path / "there"
    write(there / "bellman/__init__.py", "")
    write(there / "bellman/trellis.py", STAND_IN)
    write(there / "bellman-9.9.dist-info/METADATA", "Metadata-Version: 2.1\nName: bellman\nVersion: 9.9\n")
    done = subprocess.run([sys.executable, str(trellis_status.SCRIPT), str(folder)], input=json.dumps(asked), text=True,
                          capture_output=True, env={**os.environ, "PYTHONPATH": str(there)})
    assert done.returncode == 0, done.stderr
    assert "a line the package prints" in done.stderr
    return json.loads(done.stdout)


def test_a_run_is_asked_about_on_a_view_of_the_folder_that_holds_it_alone(folder, tmp_path):
    for run in ("solutions/second", "simulations/s", "simulations/t"):
        write(folder / run / "record.yml", run)
    write(folder / RUN / "record.yml", RUN)
    answers = questions(folder, tmp_path, {"parameterizations": ["p", "refused"], "runs": [
        {"kind": "solutions", "name": "second", "parameterization": "p"},
        {"kind": "simulations", "name": "t", "parameterization": "another"}]})
    whole, refused = answers["parameterizations"]
    assert answers["package_version"] == "9.9" and refused == {"refusal": "trellis.yml: refused"}
    assert whole["status"] == "solvable" and whole["reasons"][0] == "x"  # a path written from the trellis folder
    assert whole["convergence"] == {"converged": True, "ground": "g", "largest_difference": 0.5, "tolerance": 1.0}
    assert "adapters/a/adapter.py" in whole["reasons"][1]
    solution, simulation = answers["runs"]
    assert solution["reasons"][0] == "x" and solution["reasons"][2:] == ["['solutions/second']", "['solutions/second']"]
    assert simulation["reasons"][2] == "['simulations/t', 'solutions/first', 'solutions/second']"
    for view in (solution, simulation):  # the trellis file and what it names are there, as files and not links
        assert "'stages/x/x.bl'" in view["reasons"][1] and "'trellis.yml'" in view["reasons"][1]
        assert "adapters" not in view["reasons"][1]


def test_the_command_asks_in_the_package_s_container_and_exits_nonzero_on_a_problem(folder, tmp_path, monkeypatch, capsys):
    """No network, the folder and the script read-only, and the container removed; the exit status is the problems'."""
    from wg1core import runner

    bellman, ran = tmp_path / "bellman", []
    write(bellman / "adapters/package-step/Dockerfile", "FROM x\n")
    write(bellman / "packages/bellman/x", "")
    monkeypatch.setattr(trellis_status.records, "docker_runtime", lambda: "docker 29")
    monkeypatch.setattr(trellis, "git_root", lambda path: bellman)
    monkeypatch.setattr(trellis, "checkout_state", lambda root: {"commit": "d" * 40, "dirty": False})
    monkeypatch.setattr(trellis, "build_package_step", lambda *a: (
        "sha256:1", {}, {"path": "adapters/package-step", "sha256": SHA, "git_tree": "b" * 40}, "c" * 40))
    inherited = subprocess.run

    def run(command, **kwargs):
        if command[0] != "docker":
            return inherited(command, **kwargs)
        ran.append(command)
        said = solved_by_all(folder, json.loads(kwargs["input"]))
        return subprocess.CompletedProcess(command, 0, json.dumps(said), "")

    monkeypatch.setattr(trellis_status.subprocess, "run", run)
    words = ["trellis-status", str(folder), "--package-step", str(bellman), "--json"]
    assert runner.main(words) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["read_by"]["package_tree"] == "c" * 40 and data["runs"][0]["reached"]
    (command,) = ran
    assert command[command.index("--network") + 1] == "none" and "--rm" in command
    mounts = [command[i + 1] for i, w in enumerate(command) if w == "--mount"]
    assert len(mounts) == 2 and all(m.endswith(",readonly") for m in mounts)
    write(folder / RUN / "solution.json", "[]")
    assert runner.main(words[:-1]) == 1
    assert "its solution.json is not the file its record names" in capsys.readouterr().out
