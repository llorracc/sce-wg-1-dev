"""The statuses of trellis folders, `wg1core trellis-status` (trellis_status.py), and the script that asks Bellman's
package its questions (trellis_questions.py): what can be checked without docker and without Bellman. A stand-in for its
package answers from what the folder it is given holds, so the views of a folder are checked; that Bellman's own answers
come through is checked by hand."""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest
import yaml
from test_trellis import FAR, HOLDING, IDENTIFIER, REFUSING, SHA, TEST, a_record, the_package

from wg1core import trellis, trellis_status

RUN, SIMULATION = "solutions/first", "simulations/next"
CONVERGED = {"converged": True, "ground": "the test of a stationary period", "largest_difference": 2.8e-13,
             "tolerance": 1e-06}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def folder(tmp_path):
    """A trellis folder with two parameterizations, an adapter, an executor, and one run whose record, in the core's
    form, names the files the folder holds."""
    f = tmp_path / "consumer"
    write(f / "trellis.yml", "!trellis\nname: consumer\nperiods: []\nparameterizations:\n  p: {x: {β: 0.96}}\n"
                             "  another: {x: {β: 0.9}}\n")
    write(f / "stages/x/x.bl", "x\n")
    write(f / "adapters/a/adapter.py", "print()\n")
    write(f / "executors/e/executor.py", "print()\n")
    a_run(f, RUN, "solution.json", a_record())
    return f


def a_run(folder, run, result, record):
    """A run's folder with its files, and a record that names them, and the folder's adapter and executor, as they stand."""
    here = folder / run
    write(here / "problem.json", "{}")
    write(here / result, "{}")
    write(here / "report.yml", yaml.safe_dump({"toolkit": {"name": "dolo", "version": "0.4.9.20", "commit": "e" * 40}}))
    record["extensions"]["trellis"]["digests"].update(
        {"problem.json": trellis.sha256_file(here / "problem.json"),
         "adapter": trellis.files_under(folder / "adapters/a", folder),
         "executor": trellis.files_under(folder / "executors/e", folder),
         "results": {name: trellis.sha256_file(here / name) for name in (result, "report.yml")}})
    save(folder, record, run)


def a_simulation(folder):
    """The folder with a second run, a simulation that started from the first."""
    record = a_record("simulate")
    held = record["extensions"]["trellis"]
    held["solution"], held["digests"]["solution"] = "first", trellis.sha256_file(folder / RUN / "solution.json")
    a_run(folder, SIMULATION, "simulation.json", record)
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
                     {**yes, "status": "simulated", "solution": first, "simulation": r["name"]} for r in questions["runs"]]}


def solved_by_none(folder, questions):
    """Of a package under which each run is settingized, named as such, and none solves its trellis."""
    no = {"status": "settingized", "simulation": None, "convergence": None}
    return {"package_version": "0",
            "parameterizations": [{**no, "solution": "first", "reasons": ["solutions/first: not converged"]}
                                  for _ in questions["parameterizations"]],
            "runs": [{**no, "solution": r["name"], "reasons": [f"{r['kind']}/{r['name']}: not converged"]}
                     for r in questions["runs"]]}


def test_a_run_whose_folder_holds_what_its_record_names(folder):
    data = trellis_status.report([folder], solved_by_all)
    assert data["problems"] == [] and data["folders"] == ["consumer"]
    (run,) = data["runs"]
    assert run["reached"] and run["convergence"] == CONVERGED and run["notes"] == []
    assert (run["adapter"], run["executor"], run["toolkit"]) == ("a", "e", "dolo 0.4.9.20 (" + "e" * 10 + ")")
    assert run["record"] == "valid (0.1.0-draft.5)" and run["run_key"] == SHA and run["commit"] == "a" * 40
    assert run["identifier"] == IDENTIFIER


def test_a_simulation_is_held_to_its_files_and_to_the_solution_it_started_from(folder):
    a_simulation(folder)
    data = trellis_status.report([folder], solved_by_all)
    solution, simulation = data["runs"]
    assert data["problems"] == [] and simulation["notes"] == [] and simulation["reached"]
    assert (simulation["adapter"], simulation["record"], simulation["from_solution"]) == ("a", "valid (0.1.0-draft.5)", "first")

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
    """Nobody sets a status: neither an executor's report nor a file named for one changes what the table says."""
    write(folder / RUN / "report.yml", "status: solved\noutcome: solved\n")
    write(folder / "status.yml", "status: simulated\n")
    data = trellis_status.report([folder], solved_by_none)
    assert [t["status"] for t in data["trellises"]] == ["settingized", "settingized"]
    assert not data["runs"][0]["reached"] and "not converged" in data["runs"][0]["notes"]


def test_a_run_the_package_names_only_as_settingized_does_not_solve_the_trellis(folder):
    """The package names a run beside each of these statuses; that it settles the trellis's settings solves nothing."""
    a_simulation(folder)
    for status, solves, simulates in (("settingized", False, False), ("solved", True, False), ("simulated", True, True)):
        def answers(folder, questions):
            one = {"status": status, "solution": "first", "simulation": "next", "convergence": None, "reasons": ["r"]}
            return {"package_version": "0", "parameterizations": [one] * 2, "runs": [one] * 2}
        assert [r["reached"] for r in trellis_status.report([folder], answers)["runs"]] == [solves, simulates]


@pytest.mark.parametrize("file", ["solution.json", "problem.json", "report.yml"])
def test_a_file_that_is_not_the_one_its_record_names_is_a_problem(folder, file):
    path = folder / RUN / file
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    data = trellis_status.report([folder], solved_by_all)
    assert data["problems"] == [f"consumer/{RUN}: its {file} is not the file its record names"]
    path.unlink()
    assert trellis_status.report([folder], solved_by_all)["problems"] == [
        f"consumer/{RUN}: its record names {file}, which its folder does not hold"]


@pytest.mark.parametrize("change, note", [
    ("adapter", "its adapter has changed since the run"), ("executor", "its executor has changed since the run"),
    ("a file more", "its executor has changed since the run"), ("a file less", "its executor has changed since the run"),
    ("no adapter", "the folder no longer holds its adapter"), ("no executor", "the folder no longer holds its executor"),
    ("dirty", "run from a tree with uncommitted changes"),
    ("failed", "the executor did not end cleanly (exit code 1)"), ("timeout", "the executor did not end cleanly (timeout)")])
def test_what_a_reader_should_weigh_is_a_note_and_no_problem(folder, change, note):
    record = recorded(folder)
    if change in ("adapter", "executor"):
        write(folder / f"{change}s/{change[0]}/{change}.py", "print(1)\n")
    elif change in ("no adapter", "no executor"):
        which = change.split()[1]
        (folder / f"{which}s/{which[0]}/{which}.py").unlink()
    elif change == "a file more":
        write(folder / "executors/e/more.py", "print()\n")
    elif change == "a file less":
        write(folder / "executors/e/more.py", "print()\n")
        record["extensions"]["trellis"]["digests"]["executor"]["executors/e/less.py"] = SHA
        (folder / "executors/e/more.py").unlink()
    elif change == "dirty":
        for step in record["steps"].values():
            step["repository"].update(dirty=True, worktree_tree="b" * 40)
    else:
        record["steps"]["executor"]["outcome"].update(exit_code=1 if change == "failed" else 124,
                                                      termination="exited" if change == "failed" else "timeout")
    save(folder, record)
    data = trellis_status.report([folder], solved_by_all)
    assert data["runs"][0]["notes"] == [note] and data["problems"] == []


def test_a_file_a_machine_adds_by_itself_changes_no_adapter_and_no_executor(folder):
    for path in ("adapters/a/__pycache__/adapter.pyc", "adapters/a/.DS_Store", "executors/e/.DS_Store"):
        write(folder / path, "x")
    record = recorded(folder)  # a record of 19 to 22 December 2026 names such a file, and is held to it
    record["extensions"]["trellis"]["digests"]["adapter"]["adapters/a/.DS_Store"] = trellis.sha256_file(folder / "adapters/a/.DS_Store")
    save(folder, record)
    assert trellis_status.report([folder], solved_by_all)["runs"][0]["notes"] == []
    write(folder / "adapters/a/.DS_Store", "y")
    assert trellis_status.report([folder], solved_by_all)["runs"][0]["notes"] == ["its adapter has changed since the run"]


@pytest.mark.parametrize("steps, note", [(1, "the adapter did not end cleanly (timeout)"), (2, "the executor was not started, or the run was interrupted in it")])
def test_a_run_whose_executor_was_not_started(folder, steps, note):
    record = a_record(steps=steps)
    if steps == 1:
        record["steps"]["adapter"]["outcome"].update(exit_code=124, termination="timeout")
    digests = recorded(folder)["extensions"]["trellis"]["digests"]
    del digests["results"]
    record["extensions"]["trellis"]["digests"] = digests
    save(folder, record)
    data = trellis_status.report([folder], solved_by_none)
    assert data["problems"] == [] and (data["runs"][0]["adapter"], data["runs"][0]["executor"]) == ("a", "e")
    assert data["runs"][0]["notes"] == [note, "not converged"]


@pytest.mark.parametrize("at_the_top", [True, False])
def test_a_run_is_held_to_its_hashes_whoever_wrote_its_record(folder, at_the_top):
    """The block of hashes has one layout, so a record in another form that holds it is unchecked, and its files are
    not: under `extensions`, or at the record's top beside `trellis`, as the first runs of 22 December have it."""
    a_simulation(folder)
    for run in (RUN, SIMULATION):
        held = recorded(folder, run)["extensions"]["trellis"]
        said = {k: held[k] for k in ("problem_sha256", "parameterization", "settingized_sha256")}
        rest = {"adapter": "a", "executor": "e", "solution": "first", "digests": held["digests"]}
        save(folder, {"form": "another", "trellis": said, **(rest if at_the_top else {"extensions": {"trellis": {**said, **rest}}})}, run)
    data = trellis_status.report([folder], solved_by_all)
    assert data["problems"] == [] and [r["notes"] for r in data["runs"]] == [[], []]
    assert {r["record"] for r in data["runs"]} == {"in another form, unchecked"} and data["runs"][0]["identifier"] == IDENTIFIER
    write(folder / RUN / "solution.json", "[]")
    write(folder / "adapters/a/adapter.py", "print(1)\n")
    data = trellis_status.report([folder], solved_by_all)
    assert [p.split(": ")[0] for p in data["problems"]] == [f"consumer/{RUN}", f"consumer/{SIMULATION}"]
    assert [r["notes"] for r in data["runs"]] == [["its adapter has changed since the run"]] * 2


def test_a_run_of_19_december_is_held_to_its_arguments_and_its_solution_too(folder):
    """In that form one program did the work of both, and a run's folder held its arguments."""
    write(folder / RUN / "arguments.yml", "parameterization: p\n")
    sha = trellis.sha256_file
    digests = {"arguments.yml": sha(folder / RUN / "arguments.yml"), "adapter": trellis.files_under(folder / "adapters/a", folder)}
    save(folder, {"form": "another", "extensions": {"trellis": {"parameterization": "p", "adapter": "a", "digests": digests}}})
    write(folder / SIMULATION / "simulation.json", "{}")
    save(folder, {"form": "another", "extensions": {"trellis": {
        "parameterization": "p", "solution": "first", "digests": {"solution.json": sha(folder / RUN / "solution.json")}}}}, SIMULATION)
    data = trellis_status.report([folder], solved_by_all)
    assert data["problems"] == [] and [(r["adapter"], r["executor"]) for r in data["runs"]] == [("a", None), (None, None)]
    write(folder / RUN / "arguments.yml", "parameterization: another\n")
    write(folder / RUN / "solution.json", "[]")
    assert trellis_status.report([folder], solved_by_all)["problems"] == [
        f"consumer/{RUN}: its arguments.yml is not the file its record names",
        f"consumer/{SIMULATION}: it started from {RUN}/solution.json, which is not the file its record names"]


@pytest.mark.parametrize("digests", [None, "a hash", ["a hash"], {"results": "a hash", "adapter": [1], "executor": 1},
                                     {"results": {1: "a hash"}, "adapter": {"adapter.py": "a hash"}, "solution": SHA}])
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
    record = recorded(folder)
    del record["run_key"]
    save(folder, record)
    data = trellis_status.report([folder], solved_by_all)
    assert data["runs"][0]["record"] == "invalid (0.1.0-draft.5)"
    assert len(data["problems"]) == 1 and "'run_key' is a required property" in data["problems"][0]


def test_a_record_of_the_draft_before_is_checked_against_that_draft(folder):
    """Draft 4 had no entry for the check against the theory: a run recorded in it was not asked, and one that holds the entry
    is in no draft."""
    fourth = json.loads(json.dumps(recorded(folder)).replace("/trellis-record/0.1.0-draft.5.json", "/trellis-record/0.1.0-draft.4.json"))
    save(folder, fourth)
    data = trellis_status.report([folder], solved_by_all)
    assert data["problems"] == [] and data["runs"][0]["record"] == "valid (0.1.0-draft.4)" and data["runs"][0]["theory"] is None
    assert trellis_status.theory_text(data["runs"][0]) == "not asked"
    fourth["extensions"]["trellis"]["theory"] = {**HOLDING, "distance": FAR}
    save(folder, fourth)
    (problem,) = trellis_status.report([folder], solved_by_all)["problems"]
    assert "'theory' was unexpected" in problem


@pytest.mark.parametrize("entry, says", [
    ({**HOLDING, "distance": FAR}, "holds (an equation may be missed by 1e-06); consumption is at most 0.004 above the true solution's "
                                   "and 0 below it, by p 0"),
    ({**HOLDING, "verdict": "fails", "equations": [{"equation": "a = m - c", "missed_by": 0.02}, {"equation": "b", "missed_by": None}],
      "fails": ["the MPC is at most one"], "not_judged": ["b: why"], "distance": None},
     "fails (an equation may be missed by 1e-06): a = m - c, missed by 0.02; the MPC is at most one, by p 0"),
    ({**HOLDING, "verdict": "not judged", "not_judged": ["b: why"], "distance": None},
     "not judged (an equation may be missed by 1e-06): b: why, by p 0"),
    (REFUSING, "refused: another model, by p 0"), (None, "not asked")])
def test_what_came_of_the_check_against_the_theory_is_said_of_a_run_and_changes_no_status(folder, entry, says):
    record = recorded(folder)
    if entry:
        record["extensions"]["trellis"]["theory"] = entry
    save(folder, record)
    data = trellis_status.report([folder], solved_by_all)
    (run,) = data["runs"]
    assert run["theory"] == entry and trellis_status.theory_text(run) == says
    assert run["reached"] and run["notes"] == [] and data["problems"] == []
    assert f"| {says} | a | e |" in trellis_status.as_markdown({"read_by": the_package()["source"], **data})


def test_results_without_a_record_are_a_problem(folder):
    (folder / RUN / "record.yml").unlink()
    asked = []
    data = trellis_status.report([folder], lambda f, q: asked.append(q) or solved_by_all(f, q))
    assert data["problems"] == [f"consumer/{RUN}: it holds no record.yml"] and trellis_status.theory_text(data["runs"][0]) == ""
    assert [(r["run"], r["reached"], r["notes"]) for r in data["runs"]] == [("first", False, [])] and asked[0]["runs"] == []


def test_a_run_is_asked_about_under_the_parameterization_its_record_names(folder):
    write(folder / "trellis.yml", "parameterizations: {another: {}}\n")
    asked = []
    data = trellis_status.report([folder], lambda f, q: asked.append(q) or solved_by_all(f, q))
    assert asked == [{"parameterizations": [{"parameterization": "another", "methods_sol": None, "methods_sim": None, "test": None}], "runs": []}]
    assert not data["runs"][0]["reached"]
    assert data["runs"][0]["notes"] == ["the trellis file holds no parameterization of the name its record gives"]


NAMED = {"methods_sol": ["egm", "vfi"], "methods_sim": ["panel", "grid"]}


def test_a_trellis_is_asked_about_under_the_names_of_its_methods_files_and_a_run_under_its_own(folder):
    """Each with the test of a stationary period that the folder keeps for these methods, since a test names their functions."""
    a_simulation(folder)
    write(folder / "trellis.yml", yaml.safe_dump({"parameterizations": {"p": {}}, **{k: {n: {"x": f"{n}.bl"} for n in v} for k, v in NAMED.items()}}, sort_keys=False))
    for run, held in ((RUN, {"methods_sol": "vfi"}), (SIMULATION, {"methods_sol": "vfi", "methods_sim": "panel"})):
        write(folder / run / "problem.json", json.dumps(held))
        record = recorded(folder, run)
        record["extensions"]["trellis"]["digests"]["problem.json"] = trellis.sha256_file(folder / run / "problem.json")
        save(folder, record, run)
    asked = []
    data = trellis_status.report([folder], lambda f, q: asked.append(q) or solved_by_all(f, q), lambda f, methods_sol: f"for {methods_sol}")
    under = {"parameterization": "p", "methods_sol": "vfi", "test": "for vfi"}
    assert asked == [{"parameterizations": [{**under, "methods_sol": sol, "methods_sim": sim, "test": f"for {sol}"} for sol, sim in (
        ("egm", "panel"), ("egm", "grid"), ("vfi", "panel"), ("vfi", "grid"))], "runs": [
        {"kind": "solutions", "name": "first", **under, "methods_sim": None}, {"kind": "simulations", "name": "next", **under, "methods_sim": "panel"}]}]
    assert [trellis_status.names_text(t) for t in data["trellises"]][::3] == ["p, methods_sol egm, methods_sim panel", "p, methods_sol vfi, methods_sim grid"]
    assert [(r["status"], r["methods_sol"], r["methods_sim"]) for r in data["runs"]] == [("simulable", "vfi", None), ("simulated", "vfi", "panel")]
    text = trellis_status.as_markdown({"read_by": the_package()["source"], **data})
    assert "| consumer | p, methods_sol egm, methods_sim grid | simulable |" in text and f"| consumer/{SIMULATION} | p, methods_sol vfi, methods_sim panel | yes," in text


@pytest.mark.parametrize("text, names", [
    ("!trellis\nparameterizations: !values\n  b: {}\n  a: {}\n", ["b", "a"]), ("!trellis\nperiods: []\n", [None]),
    ("periods: [\n", [None]), ("- 1\n", [None]), ("", [None])])
def test_the_names_of_the_parameterizations_come_in_the_file_s_order(tmp_path, text, names):
    """A file that holds none, or that is not read here, is one question without a name, for the package to refuse."""
    write(tmp_path / "trellis.yml", text)
    assert trellis.parameterizations(tmp_path) == names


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
    a_simulation(folder)
    data = trellis_status.report([folder], solved_by_all)
    block = {**the_package()["source"], "dirty": True}
    text = trellis_status.as_markdown({"read_by": block, **data})
    assert text.startswith("1 trellis folder, 2 parameterizations: 2 simulable; 2 stored runs\n")
    assert "| consumer | p | simulable | solutions/first | converged: 2.8e-13 against 1e-06 | no stored simulation |" in text
    assert "| consumer/simulations/next | p | yes, from solutions/first |" in text
    assert "| a | e | dolo 0.4.9.20 (eeeeeeeeee) | 777777777777 | valid (0.1.0-draft.5) | aaaaaaaaaa |" in text
    assert "version 0.1.7, tree cccccccccc, from a checkout at commit dddddddddd with uncommitted changes" in text
    assert str(folder.parent) not in text and "Problems" not in text
    assert "Problems:\n\n- one\n" in trellis_status.as_markdown({"read_by": block, **data, "problems": ["one"]})


STAND_IN = '''
from collections import namedtuple
from pathlib import Path
Status = namedtuple("Status", "status parameterization solution convergence reasons simulation")
Convergence = namedtuple("Convergence", "converged ground largest_difference tolerance")
Run = namedtuple("Run", "name differences")
def inside(folder):  # as the package refuses a path that leaves the folder
    outside = [p for p in Path(folder).rglob("*") if Path(folder).resolve() not in p.resolve().parents]
    if outside:
        raise ValueError(f"{outside[0]} is not inside the trellis folder")
def trellis_status(folder, parameterization=None, convergence=None):
    print("a line the package prints")
    inside(folder)
    if parameterization == "refused":
        raise ValueError(f"{folder}/trellis.yml: refused")
    held = sorted(str(p.relative_to(folder)) for p in Path(folder).rglob("*") if not p.is_symlink())
    runs = sorted(str(p.relative_to(folder)) for k in ("solutions", "simulations") for p in Path(folder).glob(k + "/*"))
    read = [(Path(folder) / r / "record.yml").read_text() for r in runs]
    return Status("solvable", parameterization, None, Convergence(True, "g", 0.5, 1.0),
                  (f"{folder}/x", repr(held), repr(runs), repr(read), repr(convergence)), None)
def read_trellis_folder(folder, parameterization=None):
    inside(folder)
    return Path(folder)
def stored_solution(read, name):
    return Run(name, ((read / "solutions" / name / "record.yml").read_text(), f"{read}/executors"))
def stored_simulation(read, name):
    if name == "refused":
        raise ValueError(f"{read}/simulations/{name}: refused")
    return Run(name, tuple(sorted(p.name for p in (read / "solutions").iterdir())))
def period_converged(read, run, test):
    if "points" not in test:
        raise ValueError(f"{read}/trellis.yml: no points")
    return Convergence(True, "g", 0.5, test["tolerance"])
'''


WITH_LINES = STAND_IN + '''
from types import SimpleNamespace as S
class Array(list):
    def tolist(self):
        return list(self)
def piece(key, text=None, takes=(), gives=(), values=()):
    return S(key=key, python=text, arguments=takes, outputs=gives, parameter_values=values)
def perch(**ways):
    return S(builder=S(**{way: S(kernels=lambda pieces=pieces: S(pieces=pieces)) for way, pieces in ways.items()}))
def argmax(feasible):
    return S(lhs="c", rhs=S(head="argmax", subs=(S(var="x", set=feasible),), args=("u(x) + V[>]",)))
def interval(lower, upper):
    return S(bounds=S(lower=lower, upper=upper))
def line(*equations):
    return S(record=S(kind="line", equations=equations))
STAGE = S(
    arvl=perch(fwd=[piece("ShockDraw:e"), piece("Pushforward", "a text", ["k", "e"], ["m", "e_d"], [1.03, Array([0.5, 2.0])])],
               bwd=[piece("value:Expectation:1"), piece("Aggregation", "another", ["w", "k"], ["V\u227a"])]),
    dcsn=perch(fwd=[piece("Pushforward", "a third", ["m", "c"], ["a"])], bwd=[piece("Aggregation", None, ["V\u227b", "c"], ["V\u223c"])]),
    cntn={"a": S(math="a : A")},
    definitions={"s:correspondence:C": S(record=S(kind="correspondence", equations=(S(name="C", params=(S(stem="y"),), body=interval(0, "y - b")),))),
                 "s:function:u": S(record=S(kind="function", equations=(S(name="u", params=()),))),
                 "policy.best": line(argmax(S(fun="C", args=("m",)))), "policy.again": line(argmax(interval(0, "m"))),
                 "policy.other": line(argmax("a set of its own")), "cntn_to_dcsn.value": line(S(lhs="V", rhs="u(c) + V[>]"))})
def stated_problem(read):
    return {"periods": [{"stationary": {"a": "k"}, "stages": {"s": {"sets": 1, "parameters": 2, "distributions": 3, "methods": 4}}}]}
def specify_trellis(syntactic):
    return {"periods": [{"stages": {"s": STAGE}}]}
def read_trellis_folder(folder, parameterization=None):
    if parameterization == "refused":
        raise ValueError(f"{folder}/trellis.yml: refused")
    return S(syntactic=None)
'''


def questions(folder, tmp_path, asked, run=None, package=STAND_IN):
    """The answers of the script the container runs, given a stand-in for Bellman's package. The folder a run read back
    is mounted at, /run in the container, is `run` here."""
    there = tmp_path / "there"
    write(there / "bellman/__init__.py", "")
    write(there / "bellman/stage.py", "to_source = str\n")
    write(there / "bellman/trellis.py", package)
    write(there / "bellman-9.9.dist-info/METADATA", "Metadata-Version: 2.1\nName: bellman\nVersion: 9.9\n")
    script = trellis.QUESTIONS.read_text(encoding="utf-8")
    assert 'RUN = Path("/run")\n' in script
    write(there / "script.py", script.replace('RUN = Path("/run")\n', f"RUN = Path({str(run)!r})\n"))
    done = subprocess.run([sys.executable, str(there / "script.py"), str(folder)], input=json.dumps(asked), text=True,
                          capture_output=True, env={**os.environ, "PYTHONPATH": str(there)})
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout), done.stderr


def test_a_run_is_asked_about_on_a_view_of_the_folder_that_holds_it_alone(folder, tmp_path):
    for run in ("solutions/second", "simulations/s", "simulations/t"):
        write(folder / run / "record.yml", run)
    write(folder / RUN / "record.yml", RUN)
    answers, printed = questions(folder, tmp_path, {"parameterizations": [{"parameterization": p, "test": TEST} for p in ("p", "refused")], "runs": [
        {"kind": "solutions", "name": "second", "parameterization": "p", "test": TEST},
        {"kind": "simulations", "name": "t", "parameterization": "another", "test": TEST}]})
    whole, refused = answers["parameterizations"]
    assert "a line the package prints" in printed  # and none of it among the answers
    assert answers["package_version"] == "9.9" and refused == {"refusal": "trellis.yml: refused"}
    assert whole["status"] == "solvable" and whole["reasons"][0] == "x"  # a path written from the trellis folder
    assert whole["convergence"] == {"converged": True, "ground": "g", "largest_difference": 0.5, "tolerance": 1.0}
    solution, simulation = answers["runs"]
    assert solution["reasons"][0] == "x" and solution["reasons"][2:4] == ["['solutions/second']", "['solutions/second']"]
    assert simulation["reasons"][2] == "['simulations/t', 'solutions/first', 'solutions/second']"
    for view in (whole, solution, simulation):
        assert view["reasons"][4] == repr(TEST)  # each is asked with the test the question gives
        for held in ("trellis.yml", "stages/x/x.bl", "adapters/a/adapter.py", "executors/e/executor.py"):
            assert f"'{held}'" in view["reasons"][1]  # as files and not links, which the package would refuse


def test_a_run_just_made_is_read_back_from_its_own_folder_wherever_it_is(folder, tmp_path):
    elsewhere = tmp_path / "elsewhere"
    write(elsewhere / "record.yml", "the run just made")
    write(folder / "solutions/again/record.yml", "an earlier run of that name")
    one = {"kind": "solutions", "name": "again", "parameterization": "p", "test": TEST}
    answers, _ = questions(folder, tmp_path, {"read_back": one}, elsewhere)
    assert answers["read_back"] == {"differences": ["the run just made", "executors"], "convergence": {
        "converged": True, "ground": "g", "largest_difference": 0.5, "tolerance": 1.0e-06}}
    assert answers["parameterizations"] == answers["runs"] == []
    ask = lambda **change: questions(folder, tmp_path, {"read_back": {**one, **change}}, elsewhere)[0]["read_back"]  # noqa: E731
    assert "convergence" not in ask(test=None)
    assert ask(test={"tolerance": 1})["convergence"] == {"refusal": "trellis.yml: no points"}
    assert ask(kind="simulations", test=None)["differences"] == ["again", "first"]  # beside every stored solution
    assert ask(kind="simulations", name="refused", test=None) == {"refusal": "simulations/refused: refused"}


def test_the_lines_of_a_stage_come_as_the_package_compiles_them(folder, tmp_path):
    """Each with the names it takes and gives, without the marks of their perches, and beside them what the stage writes of its choice."""
    given, refused = questions(folder, tmp_path, {"lines": [{"parameterization": p} for p in ("p", "refused")]}, package=WITH_LINES)[0]["lines"]
    assert refused == {"refusal": "trellis.yml: refused"}
    [period] = given["periods"]
    stage = period["stages"]["s"]
    assert period["stationary"] == {"a": "k"} and [stage[k] for k in ("sets", "parameters", "distributions")] == [1, 2, 3]
    assert stage["lines"] == {
        "arrive": {"python": "a text", "takes": ["k", "e"], "gives": ["m", "e_d"], "values": [1.03, [0.5, 2.0]]},
        "leave": {"python": "a third", "takes": ["m", "c"], "gives": ["a"], "values": []},
        "worth": {"python": None, "takes": ["V", "c"], "gives": ["V"], "values": []}, "inside": None,
        "around": {"python": "another", "takes": ["w", "k"], "gives": ["V"], "values": []}}
    assert stage["steps"] == ["value:Expectation:1", "Aggregation"] and stage["kept_in"] == {"a": "a : A"}
    said = {"choice": "c", "called": "x", "of": "u(x) + V[>]"}
    assert stage["written"] == {"worth": [["V", "u(c) + V[>]"]], "chosen": [
        {**said, "lower": "0", "upper": "y - b", "at": {"y": "m"}}, {**said, "lower": "0", "upper": "m", "at": {}}, {**said, "at": {}}]}


def test_a_version_of_the_package_that_lacks_what_one_question_needs_answers_the_others(folder, tmp_path):
    p = [{"parameterization": "p", "methods_sol": None, "test": None}]
    answers = questions(folder, tmp_path, {"parameterizations": p, "lines": p})[0]
    assert answers["parameterizations"][0]["status"] == "solvable" and "cannot import name" in answers["lines"][0]["refusal"]
    assert "lines" not in questions(folder, tmp_path, {"parameterizations": p})[0]


def test_a_name_of_methods_files_is_given_to_the_package_only_where_there_is_one(folder, tmp_path):
    """The stand-in, as a version of the package from before there were such names, knows none of the words."""
    for key in ("methods_sol", "methods_sim"):
        p = {"parameterization": "p", key: "a name", "test": None}
        named = questions(folder, tmp_path, {"parameterizations": [p], "runs": [{"kind": "solutions", "name": "first", **p}], "lines": [p],
                                             "read_back": {"kind": "solutions", "name": "first", **p}}, folder / RUN, package=WITH_LINES)[0]
        for answer in (named["parameterizations"][0], named["runs"][0], named["read_back"], named["lines"][0]):
            assert f"unexpected keyword argument '{key}'" in answer["refusal"]


def test_the_command_asks_in_the_package_s_container_and_exits_nonzero_on_a_problem(folder, tmp_path, monkeypatch, capsys):
    """No network, the folder and the script read-only, and the container removed; the exit status is the problems'."""
    from wg1core import runner

    bellman, ran, given = tmp_path / "bellman", [], []
    for path in ("adapters/package-step/Dockerfile", "adapters/package-step/check_problem.py", "packages/bellman/x"):
        write(bellman / path, "x\n")
    monkeypatch.setattr(trellis_status.records, "docker_runtime", lambda: "docker 29")
    monkeypatch.setattr(trellis, "git_root", lambda path: bellman)
    monkeypatch.setattr(trellis, "checkout_state", lambda root: {"commit": "d" * 40, "dirty": False})
    monkeypatch.setattr(trellis, "build_package", lambda *a: the_package())
    inherited = subprocess.run

    def run(command, **kwargs):
        if command[0] != "docker":
            return inherited(command, **kwargs)
        ran.append(command)
        given.append(json.loads(kwargs["input"]))
        return subprocess.CompletedProcess(command, 0, json.dumps(solved_by_all(folder, given[-1])), "")

    monkeypatch.setattr(trellis.subprocess, "run", run)
    write(tmp_path / "test.yml", yaml.safe_dump(TEST))
    words = ["trellis-status", str(folder), "--bellman", str(bellman)]
    assert runner.main([*words, "--convergence", str(tmp_path / "test.yml"), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["read_by"]["package_tree"] == "c" * 40 and data["runs"][0]["reached"]
    assert [t["test"] for t in data["trellises"]] == [TEST, TEST]
    (command,) = ran
    assert command[command.index("--network") + 1] == "none" and "--rm" in command
    mounts = [command[i + 1] for i, w in enumerate(command) if w == "--mount"]
    assert len(mounts) == 2 and all(m.endswith(",readonly") for m in mounts)
    write(folder / RUN / "solution.json", "[]")
    test_in = lambda q: q["runs"][0]["test"]  # noqa: E731
    assert runner.main(words) == 1 and [test_in(q) for q in given] == [TEST, None]
    assert "its solution.json is not the file its record names" in capsys.readouterr().out
    own = {**TEST, "tolerance": 1.0e-03}
    write(folder / trellis.TEST, yaml.safe_dump(own))              # the folder's own, asked where no other is named
    assert runner.main(words) == 1 and test_in(given[-1]) == own
    assert runner.main([*words, "--convergence", str(tmp_path / "test.yml")]) == 1 and test_in(given[-1]) == TEST
    asked = len(given)
    with pytest.raises(SystemExit, match="none.yml: no such file"):
        runner.main([*words, "--convergence", "none.yml"])
    assert len(given) == asked
