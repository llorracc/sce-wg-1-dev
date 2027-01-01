"""An experiment, `wg1core trellis-experiment` (trellis_experiment.py): what can be checked without docker. Stand-ins for `trellis-solve` and
`trellis-simulate` store what a run would, one for the check against the theory says what the test has it say, and one for what judges
(trellis_answers.py) finds of a solution the number that the test gave it. So what the command makes of these is checked; that a real run
comes through is checked by hand."""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from types import SimpleNamespace

import numpy as np
import pytest
import yaml
from test_trellis import TEST, a_record

from wg1core import trellis, trellis_answers, trellis_experiment as experiment, trellis_kept, trellis_sample, trellis_status, trellis_theory
from wg1core.trellis_answers import OWN, TWICE, Answers, Choice

STATES = (-0.1, 0.1)
TRELLIS = ("!trellis\nname: consumer\nperiods:\n  - stages:\n      x: {stage: stages/x.bl}\n    stationary: {a: k}\n"
           "methods_sol:\n  egm: {x: stages/egm.bl}\nparameterizations:\n  p: {x: {β: 0.96}}\n")
FOUND = {"one-1": 1.16, "one-2": 1.04, "one-3": 1.01, "other-1": 1.32, "other-2": 1.08, "other-3": 1.02}                    # each goes to one
LADDERS = {toolkit: [f"{toolkit}-{i}" for i in (1, 2, 3)] for toolkit in ("one", "other")}
FIXED = {"parameterization": "p", "methods_sol": "egm"}
SOLVING = {run: {"adapter_sol": f"{toolkit}-{points}"} for toolkit, runs in LADDERS.items() for run, points in zip(runs, ("few", "more", "many"))}
SIMULATING = {f"by-{name}": {"adapter_sol": "one-many", "adapter_sim": name} for name in ("panel", "grid")}
SAID = {"name": "two-ways", "asks": "Alike?", "model": "../../model", "executors": "../../executors", "fixed": FIXED, "runs": SOLVING, "ladders": LADDERS}
ALL = {**SAID, "runs": {**SOLVING, **SIMULATING}}
EXECUTOR = {"solution": "e", "simulation": "s"}                                                                             # which one makes each


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def alone(*names, **change):
    """The experiment on some of its runs, without a ladder."""
    return {**{k: v for k, v in SAID.items() if k != "ladders"}, "runs": {name: ALL["runs"][name] for name in names}, **change}


def an_adapter(folder, name, kind="solution"):
    write(folder / f"adapters/{name}/adapter.yml", yaml.safe_dump(
        {"name": name, "kind": kind, "command": ["python", "adapter.py"], "executor": EXECUTOR[kind]}))


def an_executor(folder, kind="solution", dockerfile="FROM python:3.12\nCOPY executor.py .python-version ./\nCMD [\"python\"]\n"):
    said = {"name": EXECUTOR[kind], "kind": kind, "command": ["python", "executor.py"]}
    for name, text in {"executor.yml": yaml.safe_dump(said), "executor.py": "print()\n", "Dockerfile": dockerfile, ".python-version": "3.12\n"}.items():
        write(folder / EXECUTOR[kind] / name, text)


def keeps(folder, *kinds):
    """Gives an experiment what the command would have written beside its runs: copies of the executors and the Dockerfile."""
    for name in (EXECUTOR[kind] for kind in kinds):
        shutil.copytree(folder.parents[1] / "executors" / name, folder / "executors" / name)
    write(folder / "Dockerfile", trellis_kept.dockerfile(folder, sorted(folder.glob("runs/*/*"))))


def rule(factor, points=(1.0, 2.0, 5.0), states=STATES):
    """A consumption function on a chain: half of resources, and `factor` times that."""
    return {"coordinate": "m", "given": "z", "each": [
        {"z": z, "form": "linear-interpolation", "x": list(points), "y": [factor * (0.5 + z) * m for m in points],
         "below": "undefined", "above": "extend"} for z in states]}


def a_problem(adapter, parameterization, digests=None, **change):
    """What Bellman's package states of a run by this adapter, as far as an experiment reads it."""
    return json.dumps({"form": trellis_theory.PROBLEM_FORMS[-1], "parameterization": parameterization, "methods_sol": "egm", "digests": {
        "problem_sha256": "a problem", "stationary_sha256": "from a to k", "values_sha256": f"{parameterization}'s values",
        "files": {"stages/x.bl": "the stage", "stages/egm.bl": "its methods"}, "adapter_sha256": f"{adapter}'s files",
        "settings_sha256": f"those of {adapter}", **(digests or {})}, "attached": [{"at": {"period": 0, "stage": "x"}, "handler": "a.routine", "settings": {
            "points": {"few": 100, "more": 200, "many": 400}.get(adapter.split("-")[-1]), "tolerance": 1.0e-06}}], **change})


def recorded(folder, run, record, adapter, parameterization, results, **held):
    """Writes a run's record, which names the files of its folder as they stand."""
    extension, root, executor = record["extensions"]["trellis"], folder.parents[1], EXECUTOR[run.name]
    extension.update({"name": run.parent.name, "adapter": adapter, "executor": executor, "parameterization": parameterization, **held})
    record["steps"]["executor"]["environment"].update(path=f"executors/{executor}", sha256=trellis_kept.hash_of(root / "executors" / executor))
    extension["digests"].update({"problem.json": trellis.sha256_file(run / "problem.json"),
                                 "adapter": trellis.files_under(folder / "adapters" / adapter, folder),
                                 "executor": trellis.files_under(root / "executors" / executor, root),
                                 "results": {results: trellis.sha256_file(run / results)}})
    record = json.loads(json.dumps(record))                                # so that no block stands in the file as an alias of another
    write(run / "record.yml", yaml.safe_dump(record, allow_unicode=True, sort_keys=False))
    return run


def a_run(folder, name, function=None, adapter=None, parameterization="p", out=None, converged=True, problem=None, failed=None,
          form=trellis_theory.SOLUTION_FORMS[0], beside=None, **said):
    """The solution of a run, stored: its consumption `function`, and others `beside` it. `said` is what the check against the theory is to
    say of it, its `verdict`, and the number that is to be `found` of it. Where it `failed` it holds its executor's report, with that reason,
    and no solution."""
    run, record, adapter = out or folder / "runs" / name / "solution", a_record(), adapter or ALL["runs"][name]["adapter_sol"]
    write(run / "problem.json", a_problem(adapter, parameterization, **(problem or {})))
    write(run / "said.json", json.dumps({"found": FOUND.get(name, 1.0), **said}))
    if failed:
        write(run / "report.yml", yaml.safe_dump({"status": "refused", "error": failed}))
        record["steps"]["executor"]["outcome"]["exit_code"] = 1
        return recorded(folder, run, record, adapter, parameterization, "report.yml")
    write(run / "solution.json", json.dumps({"form": form, "parameterization": parameterization, "periods": [
        {"stages": {"x": {"functions": {"c[~]": function or rule(1.0), **(beside or {})}}}}]}))
    return recorded(folder, run, record, adapter, parameterization, "solution.json",
                    convergence={"test": TEST, "converged": converged, "largest_difference": 1.0e-12})


def a_simulation(folder, name, start="one-3", adapter=None, parameterization="p", out=None, values=(1.0, 3.0), problem=None, started=None, **said):
    """The simulation of a run, stored, which started from the solution of the run `start`. And what the check against the theory is to say of
    it: its `verdict`, and the `mean` of its assets, beside which it sets 2."""
    run, record, adapter = out or folder / "runs" / name / "simulation", a_record("simulate"), adapter or ALL["runs"][name]["adapter_sim"]
    sample = {"values": list(values), "weights": [1.0, 3.0], "measure": "probability", "time": 9}
    write(run / "problem.json", a_problem(adapter, parameterization, solution={"name": start}, **(problem or {})))
    write(run / "simulation.json", json.dumps({"form": trellis_sample.SAMPLE_FORM, "solution": start,
                                               "periods": [{"stages": {"x": {"samples": {"a": sample}}}}]}))
    write(run / "said.json", json.dumps(said))
    record["extensions"]["trellis"]["digests"]["solution"] = trellis.sha256_file((started or folder / "runs" / start / "solution") / "solution.json")
    return recorded(folder, run, record, adapter, parameterization, "simulation.json", solution=start)


def reports(run, **said):
    """Gives a stored run its executor's report, which says this of how the routine ran. The run's record names it."""
    write(run / "report.yml", yaml.safe_dump({"toolkit": {"name": "t", "version": 1}, "run": said}))
    record = yaml.safe_load((run / "record.yml").read_text(encoding="utf-8"))
    record["extensions"]["trellis"]["digests"]["results"]["report.yml"] = trellis.sha256_file(run / "report.yml")
    write(run / "record.yml", yaml.safe_dump(record, allow_unicode=True, sort_keys=False))


@pytest.fixture(autouse=True)
def the_check(monkeypatch):
    """Says of a stored run what its said.json has it say. It keeps which ones it was asked of."""
    asked_of = []

    def hold(run, most, folder):
        asked_of.append(f"{run.parent.name}/{run.name}")
        said = json.loads((run / "said.json").read_text(encoding="utf-8"))
        if "refused" in said:
            raise trellis_theory.Unread(said["refused"])
        verdict = said.get("verdict", "holds")
        line = {"statement": "a line", "holds": {"holds": True, "fails": False}.get(verdict), "not_judged": "a reason of its own"}
        return {"verdict": verdict, "equations": [], "statements": [line], "distances": {}, "says": f"within {most}", "sample": {"measure": said.get("measure")},
                "means": {"a": {"sample": said["mean"], "stored_rule": 2.05, "core_s_own_rule": 2.0, "true_rule": 3.0}} if "mean" in said else {}}
    monkeypatch.setattr(trellis_theory, "asked_of", lambda kind, run: SimpleNamespace(
        hold=hold, table=lambda answer: [kind.name, run.name], passes=lambda answer: answer["verdict"] == "holds"))
    return asked_of


@pytest.fixture(autouse=True)
def judge(monkeypatch):
    """Finds of each run the number that it was given, and of the core's own solution `own`; or reads no household, and says `unread`."""
    held = SimpleNamespace(own=(1.001, 1.0), unread=None, asked=[], lines=None, kept="a", cost=1e-9)

    def answers(runs, lines):
        held.asked.append([*runs])
        if held.lines:
            held.lines(lines)
        if held.unread:
            raise trellis_theory.Unread(held.unread)
        numbers = {name: json.loads((run / "said.json").read_text(encoding="utf-8"))["found"] for name, run in runs.items()}
        chosen = {name: trellis_answers.functions_of(run)["c[~]"] for name, run in runs.items()}
        if held.own:
            numbers |= dict(zip(TWICE, held.own))
            chosen[TWICE[1]] = Choice(np.array(STATES), [np.array([1.0, 5.0])] * 2, lambda j, m: (0.5 + STATES[j]) * m)
        why = {name: "a reason" for name, n in numbers.items() if not math.isfinite(n)}
        return Answers("a mean", "c[~]", {name: (n * (1 + held.cost), n) for name, n in numbers.items()}, why, chosen, np.array([4.0, 4.0]),
                       "of the same household", held.kept)
    monkeypatch.setattr(trellis_answers, "answers", answers)
    return held


@pytest.fixture
def folder(tmp_path):
    """An experiment's folder beside its model and its executors, with its adapters and no run."""
    root = tmp_path / "repository"
    write(root / "model/trellis.yml", TRELLIS)
    write(root / "model/theory-check.yml", "equations_within: 1.0e-06\n")
    for kind in EXECUTOR:
        an_executor(root / "executors", kind)
    for columns in SOLVING.values():
        an_adapter(root / "experiments/two-ways", columns["adapter_sol"])
    for name in ("panel", "grid"):
        an_adapter(root / "experiments/two-ways", name, "simulation")
    return root / "experiments/two-ways"


@pytest.fixture
def stored(folder):
    """The six solutions of the experiment: each toolkit's go steadily to one. And one of them simulated in two ways."""
    for name, number in FOUND.items():
        a_run(folder, name, rule(1 + (number - 1) / 10))
    for name, mean in (("by-panel", 2.1), ("by-grid", 2.2)):
        a_simulation(folder, name, mean=mean)
    keeps(folder, *EXECUTOR)
    return folder


def asked(folder, capsys, said=SAID, **given):
    """The exit status and the answer of the command, asked for data."""
    said = json.loads(json.dumps(said))                                    # so that nothing stands in the file as an alias of another
    write(folder / "experiment.yml", yaml.safe_dump(said, allow_unicode=True, sort_keys=False))
    args = {"experiment": folder, "bellman": None, "bellman_remote": None, "again": None, "bring_back": False, "json": True, "cpus": 1.0,
            "memory": "1g", "threads": 1, "wall_seconds": None, **given}
    code = experiment.command(SimpleNamespace(**args))
    printed = capsys.readouterr().out
    return code, json.loads(printed) if args["json"] else printed


def of(answer, name, what="wrong"):
    return next(r for r in answer["runs"] if r["name"] == name)[what]


def faulty(answer):
    return [r["name"] for r in answer["runs"] if r["wrong"]]


def table_in(text, number=0):
    """The cells of one of a report's tables, the runs' being the first, without the line below its head."""
    block = [block for block in text.split("\n\n") if block.startswith("| run")][number]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in block.splitlines() if not line.startswith("|-")]


# Side by side -----------------------------------------------------------------------------------------------------------

def test_two_toolkits_and_the_core_s_own_solution_side_by_side(stored, capsys):
    code, answer = asked(stored, capsys)
    assert code == 0 and not any(r["wrong"] or r["notes"] for r in answer["runs"])
    assert answer["judged"] == {"p": {"by": "a mean", "own": "of the same household", "own_found": [1.001, 1.0], "exact": False,
                                      "within": pytest.approx(1.32e-9, rel=1e-5)}}                          # the most that was taken off a run's
    assert [(x["ladder"], x["runs"], x["holds"]) for x in answer["ladders"]] == [("one", LADDERS["one"], True), ("other", LADDERS["other"], True)]
    assert [x["limit"] for x in answer["ladders"]] == pytest.approx([1.0, 1.0]) and [x["within"] for x in answer["ladders"]] == pytest.approx([0.03, 0.06])
    assert [(x["between"], x["holds"]) for x in answer["pairs"]] == [(["one", "other"], True), (["one", OWN], True), (["other", OWN], True)]
    assert [x["allowed"] for x in answer["pairs"]] == pytest.approx([0.09, 0.031, 0.061])
    assert answer["pairs"][0]["furthest"]["c[~]"]["share"] == pytest.approx(1 - 1.001 / 1.002)          # said, and judged by nothing
    assert [r["found"] for r in answer["runs"]] == [*FOUND.values()] and answer["runs"][0]["off"] == pytest.approx(1 - 1 / 1.016)
    text = asked(stored, capsys, json=False)[1]
    assert [row[-1] for row in table_in(text)] == ["stands", *["holds"] * 6] and text.count("\n- holds: ") == 2 + 3
    assert "FAILS" not in text and "\nWhat judges: a mean. " in text and "\n- holds: one goes to 1, within 0.03\n" in text
    assert " by one program and known within 1.3e-09. What it can still be off is nearly the same for every run, so the difference of two is" in text
    assert "\n- holds: one and other: apart by" in text and "and 0.09 is allowed; c[~] differs by at most 0.001 of it, at" in text


def test_a_number_is_said_to_be_known_within_something_only_where_it_is_the_mean_of_a_population(stored, capsys, judge):
    """The others are found as exactly as rounding lets them. And of runs that all save without end no number is known within anything."""
    judge.cost = 0.0
    assert asked(stored, capsys)[1]["judged"]["p"]["within"] == trellis_answers.NEAR
    judge.kept = None
    assert asked(stored, capsys)[1]["judged"]["p"]["within"] is None and " by one program. `differs` is " in asked(stored, capsys, json=False)[1]
    judge.kept, judge.own = "a", None
    for name in FOUND:
        write(stored / "runs" / name / "solution/said.json", json.dumps({"found": math.inf}))
    assert asked(stored, capsys)[1]["judged"]["p"]["within"] is None and " by one program. `differs` is " in asked(stored, capsys, json=False)[1]


def test_each_run_has_its_five_columns_and_the_table_shows_those_that_are_not_the_same_for_all(stored, capsys):
    answer = asked(stored, capsys, ALL)[1]
    assert [[answer["runs"][i][column] for column in experiment.COLUMNS] for i in (0, 7)] == [
        ["p", "egm", "one-few", None, None], ["p", "egm", "one-many", None, "grid"]]
    text = asked(stored, capsys, ALL, json=False)[1]
    head, first, *_, last = table_in(text)
    assert head == ["run", "adapter_sol", "adapter_sim", "solved by", "number", "differs", "simulated by", "mean", "its rule's", "the core's", "true", "stands"]
    assert first[:3] == ["one-1", "one-few", ""] and last[:3] == ["by-grid", "one-many", "grid"]
    assert "\nIn every run: parameterization p, methods_sol egm.\n" in text
    text = asked(stored, capsys, alone(fixed={"methods_sol": "egm"}, runs={
        name: {"parameterization": "p", **SOLVING[name]} for name in ("one-1", "one-2")}), json=False)[1]
    assert "\nIn every run: methods_sol egm.\n" in text and "What judges under p: a mean." in text
    assert table_in(text)[1][:3] == ["one-1", "p", "one-few"] and "adapter_sim" not in text


def test_the_number_of_periods_that_a_routine_solved_is_printed_as_its_executor_s_report_gives_it(stored, capsys):
    """And how many more the executor then solved, where it did. No verdict changes, and nothing is printed where no report gives it."""
    before = asked(stored, capsys, ALL, json=False)[1]
    assert "periods" not in before
    for name, said in {"one-1": {"periods_solved": 40}, "one-2": {"periods_solved": 50, "periods_beyond": 1}, "one-3": {"periods_solved": 60, "periods_beyond": 0},
                       "other-1": {"steps": 70}, "other-2": {"periods_solved": "80"}}.items():
        reports(stored / "runs" / name / "solution", **said)
    code, answer = asked(stored, capsys, ALL)
    assert code == 0 and [of(answer, name, "solution")["periods"] for name in FOUND] == [
        {"solved": 40, "beyond": None}, {"solved": 50, "beyond": 1}, {"solved": 60, "beyond": 0}, None, None, None]
    text = asked(stored, capsys, ALL, json=False)[1]
    head, *rows = table_in(text)
    assert head[2:6] == ["adapter_sim", "solved by", "periods", "number"] and [row[4] for row in rows] == ["40", "50 + 1", "60", "?", "?", "?", "60", "60"]
    assert "by its executor's report. After a + stands how many more the executor then solved. It stored the last of them. No verdict" in text
    assert [line for line in text.splitlines() if line.startswith("- ")] == [line for line in before.splitlines() if line.startswith("- ")] != []
    assert "by its executor's report. No verdict rests on it.\n" in asked(stored, capsys, alone("one-1", "one-3"), json=False)[1]


def test_a_run_says_in_what_it_differs_from_the_one_that_it_was_made_from(stored, capsys):
    """Where both are of this experiment. A run of another is named, and nothing judges any of it."""
    said = json.loads(json.dumps(ALL))
    for name, before in (("one-2", "one-1"), ("one-3", "a run of another"), ("by-panel", "one-3")):
        said["runs"][name]["made_from"] = before
    code, answer = asked(stored, capsys, said)
    assert code == 0 and [of(answer, name, "differs_from_it") for name in ("one-2", "one-3", "by-panel")] == [
        {"in": ["adapter_sol"], "routines": {}, "settings": {"solution": {"points": [100, 200]}}}, None,
        {"in": ["adapter_sim", "executor_sim"], "routines": {}, "settings": {"solution": {}}}]
    text = asked(stored, capsys, said, json=False)[1]
    assert ("\n- one-2 was made from one-1, and differs from it in adapter_sol. Of the settings of its solution, 1 differs: "
            "points is 200, and was 100.\n") in text and "\n- one-3 was made from a run of another.\n" in text
    assert "differs from it in adapter_sim, executor_sim. The settings of its solution are the same.\n" in text


def test_settings_are_compared_where_two_runs_used_the_same_routine_and_part_by_part(stored, capsys):
    """Two routines name their settings each in its own way. And one name can stand in a solution and in the simulation from it."""
    def given(routine, stages=("x",), **settings):
        return {"attached": [{"at": {"period": 0, "stage": stage}, "handler": routine, "settings": settings} for stage in stages]}
    said = json.loads(json.dumps(ALL))
    said["runs"] |= {"by-both": {"adapter_sol": "one-few", "adapter_sim": "panel", "made_from": "by-panel"}}
    a_simulation(stored, "by-both", start="one-1", adapter="panel", problem=given("a.routine", points=9, tolerance=1.0e-06), mean=2.1)
    said["runs"]["by-grid"]["made_from"] = "by-panel"
    a_simulation(stored, "by-grid", problem=given("a.grid", nodes=30), mean=2.2)
    said["runs"]["other-1"]["made_from"] = "one-1"
    a_run(stored, "other-1", problem=given("another.routine", ("x", "y"), nodes=7), found=FOUND["other-1"])
    code, answer = asked(stored, capsys, said)
    both, grid, other = (of(answer, name, "differs_from_it") for name in ("by-both", "by-grid", "other-1"))
    assert both["routines"] == {} and both["settings"] == {"solution": {"points": [400, 100]}, "simulation": {"points": [None, 9]}}
    assert grid["routines"] == {"simulation": ["a.routine", "a.grid"]} and grid["settings"] == {"solution": {}}
    assert other["routines"] == {"solution at 0.x": ["a.routine", "another.routine"], "solution at 0.y": [None, "another.routine"]} and other["settings"] == {}
    text = asked(stored, capsys, said, json=False)[1]
    assert "Of the settings of its solution, 1 differs: points is 100, and was 400. Of the settings of its simulation, 1 differs: points is 9, and was null.\n" in text
    assert "differs from it in adapter_sim. Its simulation is by a.grid, and was by a.routine. The settings of its solution are the same.\n" in text
    assert "Its solution at 0.y is by another.routine, and was by none.\n" in text and "nodes" not in text


def test_the_report_gives_the_hashes_of_what_each_run_was_made_of(stored, capsys):
    head, *_, last = table_in(asked(stored, capsys, ALL, json=False)[1], 1)
    assert head == ["run", "model", "parameterization", "methods_sol", "adapter_sol", "executor_sol", "adapter_sim", "executor_sim", "solution", "simulation"]
    executors = [trellis_kept.hash_of(stored / "executors" / name)[:8] for name in EXECUTOR.values()]
    assert last[2] == "p's valu" and last[4] == "one-many" and last[6] == "grid's f" and [last[5], last[7]] == executors and last[8] == last[9] == "7" * 12
    assert table_in(asked(stored, capsys, json=False)[1], 1)[0][-2:] == ["executor_sol", "solution"]           # no run of these simulates


def test_a_setting_is_told_by_its_name_and_where_it_was_given():
    assert [experiment.value(x) for x in (1.0e-10, "linear", [1, 2], [0.5] * 40, "x" * 100)] == [
        "1e-10", '"linear"', "[1, 2]", "40 entries", "a text of 100 characters"]


# The file --------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("said, why", [
    ({**SAID, "settings": {"points": 100}}, "has no other"), ({**SAID, "asks": ""}, "has no other"),
    ({k: v for k, v in SAID.items() if k != "runs"}, "has no other"), ({k: v for k, v in SAID.items() if k != "model"}, "has no other"),
    ({"name": "n", "asks": "a", "trellis": "consumer", "fixed": FIXED, "runs": SOLVING}, "the form of before core 0.28.0"),
    ({"name": "n", "asks": "a", "trellis": "consumer", "parameterizations": ["p"], "solutions": {"one": ["one-few"]}}, "the form of before core 0.28.0"),
    ({**SAID, "name": "another"}, "its name is another, and its folder's two-ways"),
    ({**SAID, "model": "../model"}, "its model, ../model, holds no trellis.yml"), ({**SAID, "executors": "../executors"}, "its executors, ../executors, are no folder"),
    ({**SAID, "fixed": {**FIXED, "parameterization": "q"}}, "no parameterization 'q'"),
    ({**SAID, "fixed": {"methods_sol": "egm"}}, "the run one-1 says nothing of its parameterization"),
    ({**SAID, "fixed": {"parameterization": "p"}}, "the run one-1 says nothing of its methods_sol, and what trellis.yml names under methods_sol is egm"),
    ({**SAID, "fixed": {**FIXED, "methods_sol": "vfi"}}, "the run one-1 has the methods_sol vfi, and what trellis.yml names under methods_sol is egm"),
    (alone(runs={"a": {**SIMULATING["by-panel"], "methods_sim": "s"}}), "the run a has the methods_sim s, and what trellis.yml names under methods_sim is nothing"),
    ({**SAID, "fixed": {**FIXED, "points": "100"}}, "points, which is none of its columns"),
    (alone(runs={"a": {"adapter_sol": "one-few", "points": "100"}}), "points, which is none of its columns"),
    (alone("one-1", fixed={**FIXED, "made_from": "b"}), "made_from, which is none of its columns"),
    (alone(runs={"a": {"adapter_sol": 100}}), "the run a: each column holds text"), (alone(runs={"a": "one-few"}), "the run a: each column holds text"),
    (alone(runs={"a": {"methods_sim": "s"}}), "the run a says nothing of its adapter_sol"),
    (alone(runs={"a": {"adapter_sol": "another"}}), "another/adapter.yml"),
    (alone(runs={"a": {"adapter_sol": "panel"}}), "whose kind is 'solution'"),
    (alone(runs={"a": {"adapter_sol": "one-few", "adapter_sim": "one-more"}}), "whose kind is 'simulation'"),
    (alone(runs={"a": {"adapter_sol": "one-few", "methods_sol": "egm"}}), "the run a gives methods_sol, which is fixed for every run"),
    (alone(runs={"a": {"adapter_sol": "one-few", "methods_sim": "panel"}}), "the run a has a methods_sim and no adapter_sim"),
    (alone(runs={"a": {"adapter_sol": "one-few"}, "b": {"adapter_sol": "one-few", "made_from": "a"}}), "the runs a and b have the same columns"),
    *((alone(runs={name: {"adapter_sol": "one-few"}}), "its name is that of its folder too") for name in ("one few", "..", "a/b", "")),
    ({**SAID, "ladders": {"one": ["one-1", "nobody"]}}, "the ladder one lists nobody, which is no run"),
    ({**SAID, "ladders": {"one": "one-1"}}, "the ladder one is no list"),
    ({**ALL, "ladders": {"one": ["one-2", "one-3", "by-panel"]}}, "two runs of the ladder one have the same solution"),
    ({**SAID, "ladders": {"one": LADDERS["one"], "again": LADDERS["one"]}}, "the ladders one and again have the same solutions")])
def test_a_file_that_holds_anything_else_or_names_what_is_not_there_is_refused(stored, capsys, said, why):
    with pytest.raises(SystemExit, match=re.escape(why)):
        asked(stored, capsys, said)


def test_a_ladder_s_runs_differ_in_their_adapters_alone(stored, capsys):
    write(stored.parents[1] / "model/trellis.yml", TRELLIS + "  q: {x: {β: 0.9}}\n")
    runs = {f"at-{p}": {"parameterization": p, "adapter_sol": f"one-{points}"} for p, points in (("p", "few"), ("q", "more"))}
    with pytest.raises(SystemExit, match="the runs of the ladder l differ in more than their adapters"):
        asked(stored, capsys, alone(fixed={"methods_sol": "egm"}, runs=runs, ladders={"l": ["at-p", "at-q"]}))


def test_a_folder_without_the_file_is_no_experiment(folder):
    with pytest.raises(SystemExit, match="no experiment is here"):
        experiment.read(folder)


# As one trellis folder --------------------------------------------------------------------------------------------------

def test_an_experiment_is_laid_out_as_one_trellis_folder_of_links(stored, capsys):
    """What a model's folder holds of its own runs and programs is left out, so an ordinary trellis folder can be a model too."""
    asked(stored, capsys, ALL)
    root = stored.parents[1]
    for path in ("solutions/old/solution.json", "simulations/old/x", "adapters/old/adapter.yml", "executors/old/x", ".hidden", "prompts/one.md"):
        write(root / "model" / path, "x")
    with experiment.laid_out(experiment.read(stored)) as folder:
        assert folder.name == "two-ways" and trellis_status.named(folder) == "two-ways"
        links = {str(p.relative_to(folder)): p.resolve() for p in [*folder.iterdir(), *folder.glob("[es]*/*")] if p.is_symlink()}
        assert {there: source.resolve() for source, there, _ in trellis.shown(folder)} == {f"/trellis/{path}": leads for path, leads in links.items()}
    assert links == {**{path: root / "model" / path for path in ("trellis.yml", "theory-check.yml", "prompts")}, "adapters": stored / "adapters",
                     **{f"executors/{name}": stored / "executors" / name for name in EXECUTOR.values()}, **{f"solutions/{name}": stored / f"runs/{name}/solution" for name in FOUND},
                     **{f"simulations/{name}": stored / f"runs/{name}/simulation" for name in SIMULATING}}
    assert not folder.exists() and (stored / "runs/one-1/solution/solution.json").is_file() and (root / "model/trellis.yml").is_file()


def test_a_stored_run_of_an_experiment_is_held_to_the_theory_by_the_command_for_that(stored, the_check, capsys):
    asked(stored, capsys, ALL)
    the_check.clear()
    runs = [str(stored / path) for path in ("runs/one-1/solution", "runs/by-panel/simulation")]
    assert trellis_theory.command(SimpleNamespace(runs=runs, equations_within=None)) == 0
    assert the_check == ["solutions/one-1", "simulations/by-panel"] and "simulation\nby-panel\n  within 1e-06\n" in capsys.readouterr().out
    assert all("within 1e-06" in (stored / run / "theory.yml").read_text(encoding="utf-8") for run in runs)
    a_run(stored, "old", adapter="one-few")
    with pytest.raises(SystemExit, match="lists no such run"):
        trellis_theory.command(SimpleNamespace(runs=[str(stored / "runs/old/solution")], equations_within=None))


# What is wrong with a run ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("what, name, said", [
    (lambda f: a_run(f, "one-3", adapter="one-few"), "one-3", "its adapter_sol was one-few, and is one-many in the table"),
    (lambda f: a_run(f, "one-3", parameterization="q"), "one-3", "its parameterization was q, and is p in the table"),
    (lambda f: a_run(f, "one-3", problem={"methods_sol": "vfi"}), "one-3", "its methods_sol was vfi, and is egm in the table"),
    (lambda f: a_run(f, "one-3", problem={"methods_sol": None}), "one-3", "its methods_sol was none, and is egm in the table"),
    (lambda f: a_simulation(f, "by-panel", "one-2"), "by-panel", "its simulation: its solution was one-2, and is one-3 in the table"),
    (lambda f: a_simulation(f, "by-panel", adapter="grid"), "by-panel", "its simulation: its adapter_sim was grid, and is panel in the table"),
    (lambda f: a_simulation(f, "by-panel", problem={"methods_sim": "s"}), "by-panel", "its simulation: its methods_sim was s, and is none in the table")])
def test_a_run_is_what_its_columns_say(stored, capsys, what, name, said):
    what(stored)
    code, answer = asked(stored, capsys, ALL)
    assert code == 1 and said in of(answer, name) and [x["ladder"] for x in answer["ladders"]] == (["one", "other"] if name == "by-panel" else ["other"])


@pytest.mark.parametrize("what, said", [
    (lambda f: write(f / "adapters/one-many/adapter.yml", "name: one-many\nkind: solution\ncommand: [python]\n"), "its adapter has changed"),
    (lambda f: write(f / "runs/one-3/solution/solution.json", "{}"), "is not the file its record names"),
    (lambda f: a_run(f, "one-3", converged=False), "did not converge"),
    (lambda f: a_run(f, "one-3", verdict="fails"), "fails (an equation may be missed by 1e-06): a line"),
    (lambda f: a_run(f, "one-3", verdict="not judged"), "not judged (an equation may be missed by 1e-06): a line: a reason of its own"),
    (lambda f: a_run(f, "one-3", refused="another model"), "refused: another model"),
    (lambda f: a_run(f, "one-3", found=math.nan), "a reason"),
    (lambda f: a_run(f, "one-3", form="a form to come"), "solution.json in the form 'a form to come', which this check does not read"),
    (lambda f: a_run(f, "one-3", {**rule(1.0), "each": [{**part, "form": "cubic-spline"} for part in rule(1.0)["each"]]}),
     "c[~] is stored in the form 'cubic-spline'"),
    (lambda f: a_run(f, "one-3", problem={"digests": {"settings_sha256": "those of one-more"}}), "it was given the same settings as one-2"),
    *((lambda f, digests=digests: a_run(f, "one-3", problem={"digests": digests}), f"its {what} is not that of one-1") for what, digests in (
        ("model", {"files": {"stages/x.bl": "another", "stages/egm.bl": "its methods"}}), ("model", {"stationary_sha256": "another"}),
        ("methods_sol egm", {"files": {"stages/x.bl": "the stage", "stages/egm.bl": "others"}}), ("parameterization p", {"values_sha256": "others"})))])
def test_what_is_wrong_with_a_run_fails_the_experiment(stored, capsys, what, said):
    what(stored)
    code, answer = asked(stored, capsys)
    assert code == 1 and any(said in w for w in of(answer, "one-3")) and faulty(answer) == ["one-3"]


def test_a_name_stands_for_the_same_adapter_and_executor_in_every_run(stored, capsys):
    """And two names for the same values make no fault of a run, but it shows no difference between them."""
    write(stored.parents[1] / "model/trellis.yml", TRELLIS + "  q: {x: {β: 0.96}}\n")
    said = alone(fixed={"methods_sol": "egm", "adapter_sol": "one-few"}, runs={f"at-{p}": {"parameterization": p} for p in "pq"})
    a_run(stored, "at-p", adapter="one-few")
    a_run(stored, "at-q", adapter="one-few", parameterization="q", problem={"digests": {"adapter_sha256": "another", "values_sha256": "p's values"}})
    code, answer = asked(stored, capsys, said)
    assert code == 1 and of(answer, "at-q") == ["its adapter_sol one-few is not that of at-p"] and of(answer, "at-p") == []
    assert of(answer, "at-q", "notes") == ["its parameterization q is the same as the p of at-p"]
    write(stored.parents[1] / "executors/e/executor.py", "print(2)\n")
    a_run(stored, "at-q", adapter="one-few", parameterization="q")
    answer = asked(stored, capsys, said)[1]                                 # it is held to the executor that the experiment keeps
    assert of(answer, "at-q") == ["its executor has changed since the run", "its executor_sol e is not that of at-p"] and of(answer, "at-p") == []


def test_a_run_whose_functions_are_not_read_leaves_out_its_own_ladder_alone(stored, judge, capsys):
    """In a form to come the points of a function may stand for something else than its values, so no number is made of them."""
    a_run(stored, "other-3", form="a form to come")
    code, answer = asked(stored, capsys)
    assert code == 1 and [x["ladder"] for x in answer["ladders"]] == ["one"] and [x["between"] for x in answer["pairs"]] == [["one", OWN]]
    assert of(answer, "other-1", "found") == 1.32 and of(answer, "other-3", "found") is None              # and its other runs are shown
    judge.unread = "two assets"
    code, answer = asked(stored, capsys)
    assert code == 1 and answer["pairs"] == []


def test_what_a_run_lacks_from_which_a_ladder_goes_on_is_said_and_not_held_against_it(stored, capsys):
    a_run(stored, "one-1", rule(0.98), verdict="fails", found=math.nan)
    code, answer = asked(stored, capsys)
    assert code == 0 and of(answer, "one-1") == [] and "a line" in of(answer, "one-1", "notes")[0] and of(answer, "one-1", "notes")[1] == "a reason"
    assert [x["holds"] for x in answer["ladders"]] == [None, True] and [x["holds"] for x in answer["pairs"]] == [None, None, True]
    text = asked(stored, capsys, json=False)[1]
    assert table_in(text)[1][-1] == "?" and "\n- one-1: a reason\n" in text and "\n- ?: one has too few runs that give such a number" in text


def test_a_run_in_no_ladder_stands_for_itself(stored, capsys):
    assert asked(stored, capsys, alone("one-1", "one-2"))[0] == 0
    a_run(stored, "one-1", verdict="fails")
    code, answer = asked(stored, capsys, alone("one-1", "one-2"))
    assert code == 1 and "a line" in of(answer, "one-1")[0] and answer["ladders"] == answer["pairs"] == []
    a_run(stored, "one-1", found=math.nan)
    code, answer = asked(stored, capsys, alone("one-1", "one-2"))
    assert code == 1 and of(answer, "one-1") == ["a reason"]


def test_uncommitted_changes_are_no_fault_of_a_run(stored, capsys):
    path = stored / "runs/one-1/solution/record.yml"
    record = yaml.safe_load(path.read_text(encoding="utf-8"))
    for block in record["steps"].values():
        block["repository"] = {**block["repository"], "dirty": True, "worktree_tree": "b" * 40}
    write(path, yaml.safe_dump(record, allow_unicode=True))
    assert asked(stored, capsys)[0] == 0


def test_what_is_stored_and_not_listed_is_named(stored, capsys):
    a_run(stored, "old", adapter="one-few")
    code, answer = asked(stored, capsys)
    assert code == 0 and answer["not_listed"] == ["by-grid", "by-panel", "old"]
    assert "\nStored, and not in the table: by-grid, by-panel, old.\n" in asked(stored, capsys, json=False)[1]


# Limits ----------------------------------------------------------------------------------------------------------------

def test_a_ladder_whose_runs_do_not_go_steadily_fails_and_agrees_with_nobody(stored, capsys):
    a_run(stored, "one-3", found=1.06)
    code, answer = asked(stored, capsys)
    assert code == 1 and [x["holds"] for x in answer["ladders"]] == [False, True] and [x["holds"] for x in answer["pairs"]] == [None, None, True]
    assert "\n- FAILS: one does not go steadily to a limit\n" in asked(stored, capsys, json=False)[1]


def test_two_runs_show_no_limit_and_nothing_is_said_of_them(stored, capsys):
    code, answer = asked(stored, capsys, {**SAID, "ladders": {**LADDERS, "one": LADDERS["one"][1:]}})
    assert code == 0 and [x["holds"] for x in answer["ladders"]] == [None, True] and answer["pairs"][0]["holds"] is None
    assert answer["pairs"][0]["apart"] == pytest.approx(0.01)               # how far its last is from the other's limit is said


def test_a_mistake_that_every_toolkit_makes_shows_beside_the_core_s_own_solution(stored, judge, capsys):
    judge.own = (0.701, 0.7)
    code, answer = asked(stored, capsys)
    assert code == 1 and [x["holds"] for x in answer["pairs"]] == [True, False, False]
    judge.own = None                                                        # where the core has none, the toolkits stand alone
    code, answer = asked(stored, capsys)
    assert code == 0 and len(answer["pairs"]) == 1 and answer["judged"]["p"]["own_found"] is None and answer["runs"][0]["off"] is None


def test_where_the_households_of_one_toolkit_save_without_end_it_agrees_with_none_whose_do_not(stored, capsys):
    for name in LADDERS["one"]:
        a_run(stored, name, found=math.inf)
    code, answer = asked(stored, capsys)
    assert code == 1 and faulty(answer) == [] and of(answer, "one-1", "notes") == ["a reason"] and of(answer, "one-1", "found") is None
    assert [(x["apart"], x["holds"]) for x in answer["pairs"][:2]] == [(None, False)] * 2
    assert "\n- FAILS: one and other: the households of one alone save without end; " in asked(stored, capsys, json=False)[1]


def test_a_ladder_whose_last_run_gives_no_number_agrees_with_nobody(stored, capsys):
    a_run(stored, "one-3", found=math.nan)
    code, answer = asked(stored, capsys)
    assert code == 1 and [(x["apart"], x["holds"]) for x in answer["pairs"][:2]] == [(None, None)] * 2 and answer["pairs"][2]["holds"]
    assert "\n- ?: one and other: not both give such a number; " in asked(stored, capsys, json=False)[1]


def test_what_the_core_cannot_read_is_said_and_every_stored_function_set_side_by_side(stored, judge, capsys):
    judge.unread = "two assets"
    code, answer = asked(stored, capsys)
    assert code == 0 and answer["judged"]["p"] == {"by": None, "why_not": "two assets"} and answer["ladders"] == []
    (pair,) = answer["pairs"]
    assert pair["holds"] is None and pair["furthest"]["c[~]"]["share"] == pytest.approx(1 - 1.001 / 1.002)
    text = asked(stored, capsys, json=False)[1]
    assert "Nothing judges the runs beside each other: two assets." in text and "\n- ?: one and other: c[~] differs by at most 0.001 of it, at" in text
    code, answer = asked(stored, capsys, alone("one-1", "one-2", "other-1"))                 # without ladders, each beside the first
    assert code == 0 and [x["between"] for x in answer["pairs"]] == [["one-1", "one-2"], ["one-1", "other-1"]]


def test_a_marginal_value_stored_as_a_curve_is_no_fault_of_a_run_and_is_compared_as_one(stored, judge, capsys):
    """One run holds (4 - a)³ as the curve that it is, and the other by straight lines through the same three points. So they are the same at
    each point, and furthest apart between the last two."""
    x = np.array([0.0, 1.0, 3.0])
    line = {"coordinate": "a", "form": "linear-interpolation", "x": x.tolist(), "y": ((4 - x) ** 3).tolist(), "below": "undefined", "above": "undefined"}
    a_run(stored, "one-3", rule(1.001), beside={"D_{a}V[>]": {**line, "form": "cubic-hermite", "dydx": (-3 * (4 - x) ** 2).tolist()}})
    a_run(stored, "other-3", rule(1.002), beside={"D_{a}V[>]": line})
    code, answer = asked(stored, capsys)
    assert code == 0 and faulty(answer) == [] and [x["holds"] for x in answer["pairs"]] == [True] * 3
    judge.unread = "two assets"
    code, answer = asked(stored, capsys)
    (pair,) = answer["pairs"]
    assert code == 0 and faulty(answer) == [] and pair["furthest"]["D_{a}V[>]"] == {"share": pytest.approx(1 - 8 / 14), "at": 2.0}


# Runs that simulate ----------------------------------------------------------------------------------------------------

def test_runs_that_solve_alike_share_one_solution_and_each_has_its_own_simulation(stored, the_check, judge, capsys):
    code, answer = asked(stored, capsys, ALL)
    assert code == 0 and sorted(the_check) == sorted([*(f"solutions/{name}" for name in FOUND), *(f"simulations/{name}" for name in SIMULATING)])
    assert judge.asked == [[*SOLVING]]                                                       # each stored run is asked of once
    one, panel, grid = (next(r for r in answer["runs"] if r["name"] == name) for name in ("one-3", "by-panel", "by-grid"))
    assert one["solution"] == panel["solution"] == grid["solution"] and one["found"] == panel["found"] == 1.01 and one["simulation"] is None
    assert [r["simulation"]["run"] for r in (panel, grid)] == ["by-panel", "by-grid"]
    assert [[r["simulation"][mean] for mean in experiment.MEANS] for r in (panel, grid)] == [[2.1, 2.05, 2.0, 3.0], [2.2, 2.05, 2.0, 3.0]]
    text = asked(stored, capsys, ALL, json=False)[1]
    assert table_in(text)[-2] == ["by-panel", "one-many", "panel", "?", "1.01", "0.001", "?", "2.1", "2.05", "2", "3", "holds"]
    assert table_in(text)[1][-5:] == ["", "", "", "", "holds"] and "\nWhere a run simulates, `mean` is what its own households hold on average." in text
    assert ", the second what the solution does, and the third what it costs that the shocks have so few values. None of this judges.\n" in text


def test_the_report_says_in_which_runs_a_household_counts_by_its_permanent_income(stored, capsys):
    said = " None of this judges. Each household counts by its permanent income%s, in the mean and in the numbers beside it%s.\n"
    a_simulation(stored, "by-grid", mean=2.2, measure="permanent-income-neutral")
    assert said % (" in by-grid", ", and as one in the others") in asked(stored, capsys, ALL, json=False)[1]
    a_simulation(stored, "by-panel", mean=2.1, measure="permanent-income-neutral")
    code, answer = asked(stored, capsys, ALL)
    assert code == 0 and of(answer, "by-panel", "simulation")["measure"] == "permanent-income-neutral"
    assert said % ("", "") in asked(stored, capsys, ALL, json=False)[1]


def test_the_shared_solution_is_found_where_it_is_stored_and_stands_there_once(stored, capsys):
    shutil.move(stored / "runs/one-3/solution", stored / "runs/by-grid/solution")
    for name, mean in (("by-panel", 2.1), ("by-grid", 2.2)):
        a_simulation(stored, name, "by-grid", mean=mean)
    code, answer = asked(stored, capsys, ALL)
    assert code == 0 and {of(answer, name, "solution")["run"] for name in ("one-3", "by-panel", "by-grid")} == {"by-grid"}
    a_run(stored, "one-3")
    code, answer = asked(stored, capsys, ALL)
    assert code == 1 and of(answer, "by-grid")[0] == "its solution is stored in its own folder and in that of one-3, which has the same: move one away"


@pytest.mark.parametrize("what, wrong, note", [
    (lambda f: a_simulation(f, "by-panel", verdict="fails"), "its simulation, against the theory: fails (an equation may be missed by 1e-06): a line", None),
    (lambda f: a_simulation(f, "by-panel", verdict="not judged"), None, "its simulation, against the theory: nothing fails, and 1 line is not judged"),
    (lambda f: a_simulation(f, "by-panel", refused="another model"), "its simulation, against the theory: refused: another model", None),
    (lambda f: shutil.rmtree(f / "runs/by-panel/simulation"), "its simulation: not stored", None),
    (lambda f: write(f / "adapters/panel/adapter.yml", "name: panel\nkind: simulation\ncommand: [python]\n"), "its simulation: its adapter has changed", None),
    (lambda f: a_run(f, "one-3", rule(1.5)), "its simulation: it started from solutions/one-3/solution.json, which is not the file", None)])
def test_what_is_wrong_with_a_simulation_is_wrong_with_its_run(stored, capsys, what, wrong, note):
    what(stored)
    code, answer = asked(stored, capsys, ALL)
    assert code == int(wrong is not None) and of(answer, "one-3") == []
    assert [w for w in of(answer, "by-panel") if w.startswith(wrong)] if wrong else of(answer, "by-panel") == []
    assert [n for n in of(answer, "by-panel", "notes") if n.startswith(note)] if note else of(answer, "by-panel", "notes") == []


def test_what_is_said_of_several_runs_is_said_once_with_all_their_names(stored, capsys):
    for name in ("by-panel", "by-grid"):
        a_simulation(stored, name, verdict="not judged", mean=2.0)
    said = "its simulation, against the theory: nothing fails, and 1 line is not judged: a line: a reason of its own"
    assert f"\n- by-panel, by-grid: {said}\n" in asked(stored, capsys, ALL, json=False)[1]
    a_simulation(stored, "by-grid", mean=2.0)
    for name in ("one-1", "one-2"):
        shutil.rmtree(stored / f"runs/{name}")
    text = asked(stored, capsys, ALL, json=False)[1]
    assert f"\n- by-panel: {said}\n" in text and "\n- one-1, one-2 FAIL: not stored\n" in text


def test_a_simulation_whose_solution_is_not_stored_is_wrong_with_it(stored, capsys):
    shutil.rmtree(stored / "runs/one-3")
    code, answer = asked(stored, capsys, ALL)
    assert code == 1 and faulty(answer) == ["one-3", "by-panel", "by-grid"] and of(answer, "one-3") == ["not stored"]
    assert of(answer, "by-panel") == ["not stored", "its simulation: it started from solutions/one-3/solution.json, which the folder does not hold"]


def test_where_no_theory_is_asked_the_mean_is_taken_from_what_the_simulation_stored(stored, capsys):
    (stored.parents[1] / "model/theory-check.yml").unlink()
    code, answer = asked(stored, capsys, ALL)
    simulation = of(answer, "by-panel", "simulation")
    assert code == 0 and simulation["theory"] is None
    assert [simulation[mean] for mean in experiment.MEANS] == [2.5, 1.01, 1.0, None]         # (1 + 3·3)/4, by its weights; and what judges its solution
    text = asked(stored, capsys, ALL, json=False)[1]
    assert table_in(text)[-2][-4:] == ["2.5", "1.01", "1", "whole"] and "true" not in table_in(text)[0]
    assert "what the simulation costs, and the second what the solution does. None of this judges.\n" in text


# The runs it makes ------------------------------------------------------------------------------------------------------

@pytest.fixture
def solving(folder, monkeypatch):
    """Stand-ins for `trellis-solve` and `trellis-simulate`: each stores a run where it is told, and says what it was given. And one for
    Bellman's package, which counts every stored run but those named as uncounted, under the statuses that it would give them."""
    given, uncounted, factors = [], [], dict.fromkeys((columns["adapter_sol"] for columns in SOLVING.values()), 1.0)
    for words in ("init -q", "remote add origin https://example.org/x", "add -A", "-c user.name=t -c user.email=t@example.org commit -q -m t"):
        subprocess.run(["git", *words.split()], cwd=folder.parents[1], check=True)

    def solve(args):
        given.append(args)
        print("a line that a run prints")
        fails, under = factors[args.adapter] is None, {"methods_sol": args.methods_sol}
        a_run(folder, args.run, rule(factors[args.adapter] or 1.0), args.adapter, args.parameterization, args.out, problem=under,
              failed="a debt that it does not serve" if fails else None)
        return int(fails)

    def simulate(args):
        given.append(args)
        a_simulation(folder, args.run, args.solution, args.adapter, args.parameterization, args.out, [1.0, 3.0 * factors.get(args.adapter, 1.0)],
                     started=args.trellis / "solutions" / args.solution)
        return 0

    def asked(folders, checkout, convergence):
        assert [f.name for f in folders] == ["two-ways"] and checkout == "a checkout"
        return {"read_by": {"package_version": "1.9", "package_tree": "f" * 40}, "runs": [
            {"kind": kind, "run": p.name, "reached": p.name not in uncounted, "notes": ["another problem"], "status": status}
            for kind, status in (("solutions", "simulable"), ("simulations", "simulated")) for p in (folders[0] / kind).glob("*")]}
    monkeypatch.setattr(trellis, "cmd_trellis_solve", solve)
    monkeypatch.setattr(trellis, "cmd_trellis_simulate", simulate)
    monkeypatch.setattr(trellis_status, "asked", asked)
    return SimpleNamespace(given=given, factors=factors, uncounted=uncounted)


def test_what_is_missing_is_made_in_one_go_and_outside_the_repository(folder, solving, capsys):
    """First the solutions, and then the simulations, which start from them. So no record names a tree with uncommitted runs."""
    kept = a_run(folder, "one-1")
    before = kept.stat().st_mtime_ns
    code, answer = asked(folder, capsys, ALL, bellman="a checkout")
    assert code == 0 and [(g.run, g.adapter) for g in solving.given] == [
        *((name, SOLVING[name]["adapter_sol"]) for name in [*FOUND][1:]), ("by-panel", "panel"), ("by-grid", "grid")]
    assert {(g.parameterization, g.methods_sol, g.methods_sim, g.bellman) for g in solving.given} == {("p", "egm", None, "a checkout")}
    assert [g.solution for g in solving.given[-2:]] == ["one-3"] * 2                         # one for both, and for the run that made it
    assert all(folder.parents[1] not in g.out.parents and not g.out.exists() and not g.trellis.exists() for g in solving.given)
    assert sorted(str(p.relative_to(folder)) for p in folder.glob("runs/*/*")) == sorted(
        [*(f"runs/{name}/solution" for name in FOUND), *(f"runs/{name}/simulation" for name in SIMULATING)])
    assert kept.stat().st_mtime_ns == before
    asked(folder, capsys, ALL, bellman="a checkout")
    assert len(solving.given) == 7                                                           # and none is made a second time


def test_the_report_is_what_the_command_prints_and_is_written_where_bellman_was_asked(stored, solving, capsys, tmp_path):
    text = asked(stored, capsys, ALL, json=False)[1]
    assert "was not asked, which takes --bellman" in text and "status" not in table_in(text)[0] and not (stored / "report.md").exists()
    text = asked(stored, capsys, ALL, json=False, bellman="a checkout")[1]
    assert (stored / "report.md").read_text(encoding="utf-8") == text and text.startswith("# two-ways\n\nAlike?\n\n")
    assert "Bellman's package, version 1.9, tree ffffffffff." in text and [row[-2] for row in table_in(text)] == ["status", *["simulable"] * 6, *["simulated"] * 2]
    (stored / "report.md").unlink()
    asked(stored, capsys, ALL, bellman="a checkout", again=tmp_path / "again")
    assert not (stored / "report.md").exists()


def test_an_experiment_in_another_repository_than_its_model_is_refused_before_it_makes_a_run(stored, solving, capsys):
    """A run's record names one repository for the model, the adapter and the executor."""
    subprocess.run(["git", "init", "-q"], cwd=stored, check=True)
    assert asked(stored, capsys, bellman="a checkout")[0] == 0
    shutil.rmtree(stored / "runs/one-1")
    with pytest.raises(SystemExit, match="are not all in one git repository"):
        asked(stored, capsys, bellman="a checkout")
    assert solving.given == []


def test_a_run_of_the_model_as_it_was_before_a_change_is_found_only_where_bellman_is_asked(stored, solving, capsys):
    solving.uncounted += ["one-3", "by-grid"]
    assert asked(stored, capsys, ALL)[0] == 0
    code, answer = asked(stored, capsys, ALL, bellman="a checkout")
    no = "by Bellman's package it does not solve the trellis as it stands now: another problem"
    assert code == 1 and faulty(answer) == ["one-3", "by-panel", "by-grid"] and of(answer, "one-3") == of(answer, "by-panel") == [no]
    assert of(answer, "by-grid") == [no, "its simulation: by Bellman's package it does not simulate the trellis as it stands now: another problem"]
    assert [x["ladder"] for x in answer["ladders"]] == ["other"]            # and its ladder is not set beside the others


def test_a_run_that_fails_is_kept_and_named_and_no_simulation_starts_from_it(folder, solving, capsys):
    solving.factors["one-many"] = None
    code, answer = asked(folder, capsys, ALL, bellman="a checkout")
    assert code == 1 and faulty(answer) == ["one-3", "by-panel", "by-grid"] and not any(g.run in SIMULATING for g in solving.given)
    assert of(answer, "one-3") == ["the executor did not end cleanly (exit code 1)", "a debt that it does not serve"]
    assert [x["ladder"] for x in answer["ladders"]] == ["other"] and [x["between"] for x in answer["pairs"]] == [["other", OWN]]
    asked(folder, capsys, ALL, bellman="a checkout")
    assert len(solving.given) == 6                                          # it is not made again while its folder is there
    shutil.rmtree(folder / "runs/one-3")
    solving.factors["one-many"] = 1.0
    assert asked(folder, capsys, ALL, bellman="a checkout")[0] == 0 and [g.run for g in solving.given[6:]] == ["one-3", "by-panel", "by-grid"]


def test_a_run_that_ended_before_its_record_stays_where_its_message_says_that_it_is(folder, solving, monkeypatch, capsys):
    def ends(args):
        write(args.out / "adapter.log", "no such module")
        solving.given.append(args)
        return 1
    monkeypatch.setattr(trellis, "cmd_trellis_solve", ends)
    code, answer = asked(folder, capsys, alone("one-1"), bellman="a checkout")
    (given,) = solving.given
    assert code == 1 and of(answer, "one-1") == ["not stored"] and not (folder / "runs").exists() and (given.out / "adapter.log").is_file()
    shutil.rmtree(given.out.parents[1])


def test_the_runs_of_two_parameterizations_are_judged_each_among_its_own(folder, solving, capsys):
    write(folder.parents[1] / "model/trellis.yml", TRELLIS + "  q: {x: {β: 0.9}}\n")
    said = {**SAID, "fixed": {"methods_sol": "egm"}, "ladders": {f"at-{p}": [f"few-at-{p}", f"many-at-{p}"] for p in "pq"}, "runs": {
        f"{points}-at-{p}": {"parameterization": p, "adapter_sol": f"one-{points}"} for p in "pq" for points in ("few", "many")}}
    code, answer = asked(folder, capsys, said, bellman="a checkout")
    assert code == 0 and [(x["parameterization"], x["ladder"]) for x in answer["ladders"]] == [("p", "at-p"), ("q", "at-q")]
    assert set(answer["judged"]) == {"p", "q"} and [(g.run, g.parameterization) for g in solving.given] == [(f"{x}-at-{p}", p) for p in "pq" for x in ("few", "many")]


def test_the_lines_of_the_stage_are_asked_of_bellman_and_kept_for_those_who_have_none(stored, solving, judge, capsys, monkeypatch):
    """They are kept under the hash of the problem that they are of, so that those of another are never taken for them."""
    asked_for, got = [], []

    def ask(folder, image, questions, caps):
        assert image == "an image" and (folder / "trellis.yml").is_file()
        asked_for.append(questions)
        return {"lines": [{"of": q["parameterization"]} for q in questions["lines"]]}
    monkeypatch.setattr(trellis_status, "built", lambda checkout: {"image": {"id": "an image"}})
    monkeypatch.setattr(trellis, "ask", ask)
    judge.lines = lambda lines: got.append(lines())
    assert "stage-lines.json holds none of this problem" in asked(stored, capsys)[1]["judged"]["p"]["why_not"]
    assert asked(stored, capsys, bellman="a checkout")[0] == 0 and asked_for == [{"lines": [{"parameterization": "p", "methods_sol": "egm"}]}]
    assert json.loads((stored / "stage-lines.json").read_text(encoding="utf-8")) == {"a problem": {"of": "p"}}
    assert asked(stored, capsys)[1]["judged"]["p"]["by"] == "a mean" and got == [{"of": "p"}] * 2 and len(asked_for) == 1
    for name in FOUND:
        a_run(stored, name, problem={"digests": {"problem_sha256": "another"}})
    assert "holds none of this problem" in asked(stored, capsys)[1]["judged"]["p"]["why_not"]


def test_the_numbers_are_made_again_and_held_to_the_stored_ones(folder, solving, capsys, tmp_path):
    for name in FOUND:
        a_run(folder, name)
    a_simulation(folder, "by-panel")
    write(folder.parents[1] / "model/stationary-period.egm.yml", yaml.safe_dump(TEST, allow_unicode=True))
    said = {**SAID, "runs": {**SOLVING, "by-panel": SIMULATING["by-panel"]}}
    with pytest.raises(SystemExit, match="takes --bellman"):
        asked(folder, capsys, said, again=tmp_path / "again")
    code, answer = asked(folder, capsys, said, bellman="a checkout", again=tmp_path / "again")
    assert code == 0 and [r["solution"]["again"] for r in answer["runs"]] == [0.0] * 7 and of(answer, "by-panel", "simulation")["again"] == 0.0
    assert len(solving.given) == 7 and (tmp_path / "again/by-panel/simulation/simulation.json").is_file()
    solving.factors.update({"one-few": 1 + 1e-9, "one-more": 1 + 1e-4, "other-few": None, "panel": 1 + 1e-3})
    code, answer = asked(folder, capsys, said, bellman="a checkout", again=tmp_path / "once-more")
    assert code == 1 and faulty(answer) == ["one-2", "other-1", "by-panel"]
    assert of(answer, "one-1", "solution")["again"] == pytest.approx(1e-9, rel=1e-3) and "differ by 1.0e-04, in periods/0/" in of(answer, "one-2")[0]
    assert of(answer, "by-panel")[0].startswith("its simulation: made again, its numbers differ by 1.0e-03, in ")
