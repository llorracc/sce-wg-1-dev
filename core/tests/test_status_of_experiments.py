"""The status reader's part on experiments in folders of their own (status.py), on the stand-in runs of
test_trellis_experiment.py: every listed run with what its record says and whether it still stands, what is a problem and
what a note, a repository that keeps runs in a registry too, and one that has neither. The stand-ins for the check against
the theory and for what judges two answers note what they are asked, and here they are asked nothing.
"""

from __future__ import annotations

import json
import shutil

import pytest
import yaml

from test_status import registered  # noqa: F401 (a fixture)
from test_trellis import FAR, HOLDING
from test_trellis_experiment import (  # noqa: F401 (fixtures among them)
    ALL, SAID, a_run, a_simulation, alone, folder, judge, keeps, reports, stored, the_check, write)
from wg1core import runner, status, trellis_experiment


def lists(folder, said=ALL):
    """Writes the experiment's file, and gives the root of its repository."""
    write(folder / "experiment.yml", yaml.safe_dump(json.loads(json.dumps(said)), allow_unicode=True, sort_keys=False))
    return folder.parents[1]


def the_runs(found) -> dict:
    (one,) = found["data"]["experiment_folders"]
    return {run["run"]: run for run in one["runs"]}


def row_of(found, run: str) -> list[str]:
    """A run's row of the table, by its columns."""
    (line,) = [line for line in found["table"].splitlines() if line.startswith(f"| two-ways | {run} |")]
    return [text.strip() for text in line.strip("|").split("|")]


def in_the_record(run, change) -> None:
    """Changes a stored run's record in place."""
    record = yaml.safe_load((run / "record.yml").read_text(encoding="utf-8"))
    change(record)
    write(run / "record.yml", yaml.safe_dump(record, allow_unicode=True, sort_keys=False))


def test_every_listed_run_has_a_row_with_its_toolkits_its_commit_and_whether_it_stands(stored, the_check, judge, monkeypatch, capsys):
    root = lists(stored)
    reports(stored / "runs/one-3/solution")
    found = status.read(root)
    assert found["summary"] == "1 experiment in a folder of its own: 8 of 8 runs stand" and not found["data"]["problems"]
    runs = the_runs(found)
    assert list(runs) == [*ALL["runs"]] and all(run["stands"] is True and not run["wrong"] and not run["notes"] for run in runs.values())
    commit = yaml.safe_load((stored / "runs/one-1/solution/record.yml").read_text())["steps"]["adapter"]["repository"]["commit"]
    assert runs["one-1"]["solution"]["commit"] == commit and runs["one-1"]["solution"]["stored_in"] == "experiments/two-ways/runs/one-1/solution"
    assert runs["one-1"]["simulation"] is None and runs["one-1"]["solution"]["record"].startswith("valid")
    # a run that shares a solution has its row too, with where that is stored, and names what simulated it
    assert runs["by-panel"]["solution"]["stored_in"] == "experiments/two-ways/runs/one-3/solution"
    assert runs["by-panel"]["simulation"]["stored_in"] == "experiments/two-ways/runs/by-panel/simulation"
    # the toolkit is as the run's report names it, and the executor stands for it where there is none
    assert row_of(found, "by-panel") == ["two-ways", "by-panel", "t 1", "the executor s", commit[:10], "not asked", "yes", ""]
    assert the_check == [] and judge.asked == []                           # nothing was computed
    monkeypatch.chdir(root)
    assert runner.main(["status"]) == 0
    assert capsys.readouterr().out == f"{found['summary']}\n\n{found['table']}"


def test_what_a_record_says_of_the_theory_is_shown_as_it_is(stored):
    for run, said in (("one-3/solution", {**HOLDING, "distance": FAR}), ("by-panel/simulation", {**HOLDING, "verdict": "not judged"}),
                      ("by-grid/simulation", HOLDING)):
        in_the_record(stored / "runs" / run, lambda record: record["extensions"]["trellis"].update(theory=json.loads(json.dumps(said))))
    found = status.read(lists(stored))
    assert not found["data"]["problems"]                                   # so each record is valid as it was changed
    assert [row_of(found, run)[5] for run in ("by-panel", "by-grid", "one-1")] == ["holds (solution), not judged (simulation)", "holds", "not asked"]
    assert all(run["stands"] for run in the_runs(found).values())          # a verdict is no part of whether a run stands


@pytest.mark.parametrize("what, why, problem", [
    ("adapter", "its adapter has changed since the run", None),
    ("executor", "its executor has changed since the run", None),
    ("column", "its adapter_sol was one-few, and is one-more in the table", None),
    ("no test passed", "it did not converge", None),
    ("the model", "its model is not that of one-1", None),
    ("result", "its solution.json is not the file its record names", "its solution.json is not the file its record names"),
    ("no record", "it holds no record.yml", "it holds no record.yml"),
    ("record", "its record does not validate", "its record does not validate"),
])
def test_a_run_that_no_longer_stands_says_why_and_only_a_false_statement_is_a_problem(stored, monkeypatch, capsys, what, why, problem):
    name, said = {"column": "one-1", "no test passed": "other-1"}.get(what, "one-2"), json.loads(json.dumps(alone("one-1", "one-2", "other-1")))
    run = stored / "runs" / name / "solution"
    if what == "adapter":
        write(stored / "adapters/one-more/adapter.py", "print()\n")
    elif what == "executor":
        write(stored / "executors/e/executor.py", "print(1)\n")
    elif what == "column":
        said["runs"] = {"one-1": {"adapter_sol": "one-more"}, "other-1": said["runs"]["other-1"]}
    elif what == "no test passed":
        shutil.rmtree(run)
        a_run(stored, name, converged=False)
    elif what == "the model":
        shutil.rmtree(run)
        a_run(stored, name, problem={"digests": {"stationary_sha256": "from a to another k"}})
    elif what == "result":
        write(run / "solution.json", (run / "solution.json").read_text() + " ")
    elif what == "no record":
        (run / "record.yml").unlink()
    else:
        in_the_record(run, lambda record: record.pop("steps"))
    root = lists(stored, said)
    found = status.read(root)
    runs = the_runs(found)
    assert runs[name]["stands"] is False and why in " ".join(runs[name]["wrong"]) and why in row_of(found, name)[-1] and row_of(found, name)[-2] == "no"
    problems = found["data"]["problems"]
    assert [p.startswith(f"experiments/two-ways/runs/{name}/solution: {problem}") for p in problems] == ([True] if problem else [])
    monkeypatch.chdir(root)
    assert runner.main(["status"]) == (1 if problem else 0)
    assert ("Problems:" in capsys.readouterr().out) == bool(problem)
    # what stands is what `trellis-experiment` finds nothing wrong with, of what it can say without a computation
    assert runner.main(["trellis-experiment", str(stored), "--json"]) == 1
    wrong = {r["name"]: r["wrong"] for r in json.loads(capsys.readouterr().out)["runs"]}
    assert {n: r["wrong"] for n, r in runs.items()} == wrong


def test_a_run_that_is_not_stored_and_one_that_is_not_listed_are_named_and_are_no_problem(stored):
    shutil.rmtree(stored / "runs/one-3/solution")
    shutil.rmtree(stored / "runs/other-3")
    root = lists(stored, {**ALL, "runs": {n: columns for n, columns in ALL["runs"].items() if n != "one-1"},
                          "ladders": {"one": ["one-2", "one-3"], "other": ["other-1", "other-2", "other-3"]}})
    found = status.read(root)
    runs = the_runs(found)
    assert runs["other-3"]["stands"] is None and row_of(found, "other-3") == ["two-ways", "other-3", "", "", "", "", "not stored", ""]
    assert runs["by-panel"]["stands"] is False and runs["by-panel"]["wrong"][0] == "its solution: not stored"  # its simulation is
    assert found["data"]["experiment_folders"][0]["not_listed"] == ["one-1"]
    assert "- two-ways: its folder holds one-1, which its file does not list" in found["table"]
    assert found["summary"].startswith("1 experiment in a folder of its own: 3 of 7 runs stand") and "problem" in found["summary"]
    assert all("simulation: it started from solutions/one-3/solution.json, which the folder does not hold" in p for p in found["data"]["problems"])


def test_what_an_experiment_lacks_to_bring_its_runs_back_is_said_below_the_table(stored):
    (stored / "Dockerfile").unlink()
    found = status.read(lists(stored))
    assert "- two-ways: the folder holds no Dockerfile" in found["table"] and not found["data"]["problems"]


def test_a_run_from_a_tree_with_uncommitted_changes_stands_and_is_noted(stored):
    def dirty(record):
        for step in record["steps"].values():
            step["repository"].update(dirty=True, worktree_tree="b" * 40)
    in_the_record(stored / "runs/one-3/solution", dirty)
    found = status.read(lists(stored))
    assert not found["data"]["problems"]
    noted = {name: run["notes"] for name, run in the_runs(found).items() if run["notes"]}
    assert noted == {name: ["its solution was run from a tree with uncommitted changes"] for name in ("one-3", "by-panel", "by-grid")}
    assert found["summary"] == "1 experiment in a folder of its own: 8 of 8 runs stand; notes on 3"


def test_an_experiment_that_the_command_refuses_is_a_problem_and_the_others_are_still_read(stored, tmp_path):
    root = lists(stored)
    write(root / "experiments/another/experiment.yml", yaml.safe_dump({**json.loads(json.dumps(SAID)), "name": "misnamed"}))
    write(root / "experiments/unread/experiment.yml", "name: [\n")
    write(root / "experiments/of-the-harness/experiment.yaml", "experiment: x\n")   # one of the registry's kind, which is not this table's
    found = status.read(root)
    another, unread = found["data"]["problems"]
    assert another == "experiments/another/experiment.yml: its name is misnamed, and its folder's another"
    assert unread.startswith("experiments/unread/experiment.yml: ") and str(tmp_path) not in found["table"]
    assert len(the_runs(found)) == 8 and found["summary"] == "3 experiments in folders of their own: 8 of 8 runs stand; 2 problems"


def test_a_repository_that_keeps_runs_in_both_places_has_a_table_for_each(registered, folder, monkeypatch, capsys):  # noqa: F811
    alone_ = status.read(registered["root"])
    assert alone_["data"]["experiment_folders"] == []                      # with a registry alone the report is as before
    a_run(folder, "one-1")
    keeps(folder, "solution")
    repository = lists(folder, alone("one-1"))
    for name in ("model", "executors", "experiments"):
        shutil.copytree(repository / name, registered["root"] / name, dirs_exist_ok=True)
    found = status.read(registered["root"])
    assert found["summary"] == f"{alone_['summary']}. 1 experiment in a folder of its own: 1 of 1 run stands"
    assert found["table"].startswith(alone_["table"] + "\n| experiment | run |")
    assert found["data"]["cells"] == alone_["data"]["cells"] and list(the_runs(found)) == ["one-1"]
    # the same where the registry file is given, and the command is run elsewhere
    monkeypatch.chdir(registered["root"].parent)
    assert runner.main(["--registry", str(registered["registry"]), "status"]) == 0
    assert capsys.readouterr().out == f"{found['summary']}\n\n{found['table']}"


def test_a_repository_with_neither_is_refused_and_so_is_a_registry_file_that_is_not_there(folder, monkeypatch):
    root = folder.parents[1]                                               # it has an experiment's folder, and no file in it
    with pytest.raises(ValueError, match="no registry file: .*, and no experiments/\\*/experiment.yml"):
        status.read(root)
    monkeypatch.chdir(root)
    with pytest.raises(SystemExit, match="no registry file"):
        runner.main(["status"])
    lists(folder)
    with pytest.raises(SystemExit, match="no registry file at .*nowhere"):  # though there is an experiment
        runner.main(["--registry", "nowhere/toolkits.yaml", "status"])


def test_a_run_stands_by_the_copy_of_its_executor_that_the_experiment_keeps(stored):
    write(stored.parents[1] / "executors/e/executor.py", "print('another')\n")  # the repository's own has moved on
    assert all(run["stands"] for run in the_runs(status.read(lists(stored))).values())
    assert (stored / trellis_experiment.EXECUTORS / "e/executor.py").read_text() == "print()\n"
