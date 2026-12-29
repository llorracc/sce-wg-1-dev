"""An experiment on a trellis folder, `wg1core trellis-experiment` (trellis_experiment.py): what can be checked without docker. A
stand-in for `trellis-solve` stores what a run would, and one for the check against the theory says what the test has it say, so what
the command makes of the runs is checked; that a real run comes through is checked by hand."""

from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np
import pytest
import yaml
from test_trellis import TEST, a_record

from wg1core import trellis, trellis_experiment as experiment, trellis_status, trellis_theory

STATES = (-0.1, 0.1)
TRELLIS = "!trellis\nname: consumer\nperiods: []\nparameterizations:\n  p: {x: {β: 0.96}}\n"
SAID = {"name": "two-ways", "asks": "Alike?", "trellis": "consumer", "parameterizations": ["p"],
        "solutions": {"one": ["one-few", "one-many"], "other": ["other-few", "other-many"]},
        "compare": {"c[~]": {"least": 1.0, "top": 4.0, "count": 31}}}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def rule(factor, points=(1.0, 2.0, 5.0), states=STATES):
    """A consumption function on a chain: half of resources, and `factor` times that."""
    return {"coordinate": "m", "given": "z", "each": [
        {"z": z, "form": "linear-interpolation", "x": list(points), "y": [factor * (0.5 + z) * m for m in points],
         "below": "undefined", "above": "extend"} for z in states]}


def a_run(folder, adapter, function, name=None, parameterization="p", out=None, converged=True, stages=("x",), problem=None, failed=None,
          **said):
    """A stored run of an adapter, whose record names the files of its folder as they stand. `said` is what the check against the theory
    is to say of it: how far `off` it is from the solution on its own nodes, within what that is `known`, and its `verdict`. Where it
    `failed` it holds its executor's report, with that reason, and no solution."""
    run, record = out or folder / "solutions" / (name or adapter), a_record()
    held = record["extensions"]["trellis"]
    write(run / "problem.json", json.dumps(problem or {}))
    write(run / "said.json", json.dumps(said))
    held.update({"name": run.name, "adapter": adapter, "parameterization": parameterization})
    if failed:
        write(run / "report.yml", yaml.safe_dump({"status": "refused", "error": failed}))
        record["steps"]["executor"]["outcome"]["exit_code"] = 1
    else:
        write(run / "solution.json", json.dumps({"periods": [{"stages": {s: {"functions": {"c[~]": function}} for s in stages}}]}))
        held["convergence"] = {"test": TEST, "converged": converged, "largest_difference": 1.0e-12}
    results = "report.yml" if failed else "solution.json"
    held["digests"].update({"problem.json": trellis.sha256_file(run / "problem.json"),
                            "adapter": trellis.files_under(folder / "adapters" / adapter, folder),
                            "executor": trellis.files_under(folder / "executors/e", folder),
                            "results": {results: trellis.sha256_file(run / results)}})
    record = json.loads(json.dumps(record))                                # so that no block stands in the file as an alias of another
    write(run / "record.yml", yaml.safe_dump(record, allow_unicode=True, sort_keys=False))
    return run


@pytest.fixture(autouse=True)
def the_check(monkeypatch):
    def hold(run, most, folder):
        said = json.loads((run / "said.json").read_text(encoding="utf-8"))
        if "refused" in said:
            raise trellis_theory.Unread(said["refused"])
        own = {"functions": {"c[~]": {"above": {"share": 0.0}, "below": {"share": said["off"]}}}, "known_within": said.get("known", 1e-9)}
        verdict = said.get("verdict", "holds")
        return {"verdict": verdict, "equations": [], "statements": [{"statement": "a line", "holds": verdict == "holds"}],
                "distances": {"stored": {}, "from_the_solution_on_its_own_chain": own,
                              "from_the_true_solution": {"functions": {"c[~]": {"above": {"share": 0.07}, "below": {"share": 0.0}}}, "known_within": 1e-9}}}
    monkeypatch.setattr(trellis_theory, "asked_of", lambda kind, run: SimpleNamespace(hold=hold))


@pytest.fixture
def folder(tmp_path):
    f = tmp_path / "consumer"
    write(f / "trellis.yml", TRELLIS)
    write(f / "theory-check.yml", "equations_within: 1.0e-06\n")
    write(f / "executors/e/executor.py", "print()\n")
    for name in ("one-few", "one-many", "other-few", "other-many", "one-more"):
        write(f / f"adapters/{name}/adapter.yml", yaml.safe_dump({"name": name, "kind": "solution", "command": ["python", "adapter.py"]}))
    return f


@pytest.fixture
def stored(folder):
    """The four runs of the experiment: each toolkit's second is nearer the truth than its first, and the two agree."""
    for adapter, factor, off in (("one-few", 0.98, 2e-2), ("one-many", 0.999, 1e-3), ("other-few", 0.97, 3e-2), ("other-many", 0.998, 2e-3)):
        a_run(folder, adapter, rule(factor), off=off)
    return folder


@pytest.fixture
def stage(monkeypatch):
    """A stand-in for Bellman's package and for what the core makes of the stage's lines: the solution on its points and on twice as many,
    or why it is not read."""
    from wg1core import stage_lines

    held = SimpleNamespace(solutions=[rule(0.9996), rule(1.0)], refused=None, reach=None, questions=None)

    def solution(lines, reach):
        held.reach = reach
        if held.refused:
            raise trellis_theory.Unread(held.refused)
        assert lines == "the lines under p"
        return {"choice": "c[~]", "kept": "a", "least": -0.5, "points": [10, 20], "solutions": held.solutions}

    def ask(folder, image, questions, caps):
        assert image == "an image"
        held.questions = questions
        return {"lines": [f"the lines under {p}" for p in questions["lines"]]}
    monkeypatch.setattr(trellis_status, "built", lambda checkout: {"image": {"id": "an image"}})
    monkeypatch.setattr(trellis_status, "asked", lambda folders, checkout, convergence: {"runs": []})
    monkeypatch.setattr(trellis, "ask", ask)
    monkeypatch.setattr(stage_lines, "solution", solution)
    return held


def asked(folder, capsys, said=SAID, **given):
    """The exit status and the answer of the command, asked for data."""
    write(folder.parent / "experiment.yml", yaml.safe_dump(said, allow_unicode=True))
    args = {"experiment": folder.parent / "experiment.yml", "bellman": None, "bellman_remote": None, "again": None, "json": True, "cpus": 1.0,
            "memory": "1g", "threads": 1, "wall_seconds": None, **given}
    code = experiment.command(SimpleNamespace(**args))
    printed = capsys.readouterr().out
    return code, json.loads(printed) if args["json"] else printed


def test_four_runs_side_by_side(stored, capsys):
    code, answer = asked(stored, capsys)
    assert code == 0 and not any(r["wrong"] for r in answer["runs"])
    assert [(x["toolkit"], x["off"], x["holds"]) for x in answer["ladders"]] == [("one", [2e-2, 1e-3], True), ("other", [3e-2, 2e-3], True)]
    (pair,) = answer["pairs"]
    assert pair["holds"] and pair["share"] == pytest.approx(1 - 0.998 / 0.999) and pair["moved"] == pytest.approx([1 - 0.98 / 0.999, 1 - 0.97 / 0.998])
    text = asked(stored, capsys, json=False)[1]
    assert text.count("holds") == 7 and "FAILS" not in text and "apart by at most 0.001" in text
    assert {tuple(line.split()[1:4]) for line in text.splitlines()} >= {("one-many", "0.001", "0.07"), ("other-few", "0.03", "0.07")}

    a_run(stored, "one-few", rule(0.9989), off=2e-2)                        # the check has points of its own, so the 0.001 that is left there
    assert asked(stored, capsys)[0] == 0                                    # is not held to how far the run moved at the experiment's


@pytest.mark.parametrize("change, said", [
    ({"settings": {"points": 100}}, "no other"), ({"asks": ""}, "no other"), ({"parameterizations": ["q"]}, "no parameterization 'q'"),
    ({"trellis": "elsewhere"}, "holds no trellis.yml"), ({"solutions": {"one": ["one-few", "another"]}}, "another/adapter.yml"),
    ({"solutions": {"one": ["one-few"], "other": ["one-few"]}}, "listed twice"),
    ({"compare": {"c[~]": {"least": 1.0, "top": 1.0, "count": 9}}}, "evenly spaced"), ({"compare": {"c[~]": {"points": [1.0]}}}, "evenly spaced")])
def test_a_file_that_holds_anything_else_or_names_what_is_not_there_is_refused(stored, capsys, change, said):
    with pytest.raises(SystemExit, match=said.replace("[", r"\[")):
        asked(stored, capsys, {**SAID, **change})


def test_a_run_is_found_by_what_its_record_says_and_must_be_there_once(folder, capsys):
    said = {**SAID, "solutions": {"one": ["one-few"]}}
    a_run(folder, "one-few", rule(1.0), name="any-name", off=0.1)
    a_run(folder, "one-few", rule(1.0), name="under-other-values", parameterization="q", off=0.1)
    code, answer = asked(folder, capsys, said)
    assert (code, answer["runs"][0]["run"], answer["runs"][0]["wrong"]) == (0, "any-name", [])
    assert answer["ladders"][0]["holds"] is None                         # one run moved nowhere, and nothing is said of it
    a_run(folder, "one-few", rule(1.0), name="twice", off=0.1)
    assert asked(folder, capsys, said)[1]["runs"][0]["wrong"] == ["stored 2 times: any-name, twice"]
    assert asked(folder, capsys)[1]["runs"][1]["wrong"] == ["not stored"]


@pytest.mark.parametrize("what, said", [
    (lambda f: write(f / "adapters/one-many/adapter.yml", "name: one-many\nkind: solution\ncommand: [python]\n"), "its adapter has changed"),
    (lambda f: write(f / "solutions/one-many/solution.json", "{}"), "is not the file its record names"),
    (lambda f: a_run(f, "one-many", rule(0.999), off=1e-3, converged=False), "did not converge"),
    (lambda f: a_run(f, "one-many", rule(0.999), off=1e-3, verdict="fails"), "fails (an equation may be missed by 1e-06): a line"),
    (lambda f: a_run(f, "one-many", rule(0.999), refused="another model"), "refused: another model")])
def test_what_is_wrong_with_a_run_fails_the_experiment(stored, capsys, what, said):
    what(stored)
    code, answer = asked(stored, capsys)
    assert code == 1 and any(said in w for w in answer["runs"][1]["wrong"]) and not answer["runs"][0]["wrong"]


def test_a_limit_on_accuracy_is_for_a_toolkit_s_finest_run_to_meet(stored, capsys):
    a_run(stored, "one-few", rule(0.98), off=2e-2, verdict="fails")
    code, answer = asked(stored, capsys)
    assert code == 0 and answer["runs"][0]["wrong"] == [] and "a line" in answer["runs"][0]["notes"][0]
    assert "  ?    one-few" in asked(stored, capsys, json=False)[1]


def test_uncommitted_changes_are_no_fault_of_a_run(stored, capsys):
    path = stored / "solutions/one-few/record.yml"
    record = yaml.safe_load(path.read_text(encoding="utf-8"))
    for block in record["steps"].values():
        block["repository"] = {**block["repository"], "dirty": True, "worktree_tree": "b" * 40}
    write(path, yaml.safe_dump(record, allow_unicode=True))
    assert asked(stored, capsys)[0] == 0


def test_a_toolkit_whose_error_does_not_fall_fails(stored, capsys):
    a_run(stored, "one-many", rule(0.999), off=2.5e-2)
    code, answer = asked(stored, capsys)
    assert code == 1 and [x["holds"] for x in answer["ladders"]] == [False, True]
    a_run(stored, "one-many", rule(0.999), off=2.5e-2, known=3e-2)          # as near as the truth is known is near enough
    assert asked(stored, capsys)[0] == 0


def test_where_the_core_knows_no_true_solution_a_toolkit_s_finest_stands_in_its_place(folder, capsys):
    (folder / "theory-check.yml").unlink()
    said = {**SAID, "solutions": {"one": ["one-few", "one-more", "one-many"]}}
    for middle, holds in ((0.99, True), (0.97, False)):
        for adapter, factor in (("one-few", 0.98), ("one-more", middle), ("one-many", 1.0)):
            a_run(folder, adapter, rule(factor))
        code, answer = asked(folder, capsys, said)
        (ladder,) = answer["ladders"]
        assert (ladder["from"], ladder["holds"], code) == ("its finest", holds, int(not holds))
        assert ladder["off"] == pytest.approx([0.02, 1 - middle])
    two = asked(folder, capsys, {**said, "solutions": {"one": ["one-few", "one-many"]}})[1]["ladders"]
    assert two[0]["holds"] is None and two[0]["moved_last"] == pytest.approx(0.02)


def test_where_there_is_no_check_against_the_theory_the_stage_s_own_solution_stands_beside_the_toolkits(stored, stage, capsys):
    """It is one more of them, and what each run is said to be off by is the distance from it."""
    (stored / "theory-check.yml").unlink()
    code, answer = asked(stored, capsys, bellman="a checkout")
    assert code == 0 and (stage.reach, stage.questions) == (4.0, {"lines": ["p"]})
    assert answer["from_the_stage"] == {"p": {"choice": "c[~]", "kept": "a", "least": -0.5, "points": [10, 20], "moved_last": pytest.approx(4e-4)}}
    assert [r["off"] for r in answer["runs"]] == pytest.approx([2e-2, 1e-3, 3e-2, 2e-3]) and answer["runs"][0]["known_within"] == pytest.approx(4e-4)
    assert [x["from"] for x in answer["ladders"]] == 2 * [f"the solution of {experiment.STAGE}"]
    assert [(x["toolkits"], x["holds"]) for x in answer["pairs"]] == [(["one", "other"], True), (["one", experiment.STAGE], True), (["other", experiment.STAGE], True)]
    text = asked(stored, capsys, bellman="a checkout", json=False)[1]
    assert "own equations, solved here: a is kept, at least -0.5; on twice the points" in text and "c[~] moves by 0.0004" in text
    assert text.count("whole") == 4 and text.count("holds") == 5            # nothing was asked of a run; two errors fall and three pairs agree
    assert asked(stored, capsys)[1]["from_the_stage"] == {}                 # it takes Bellman's package, and the runs do without


def test_a_mistake_that_every_toolkit_makes_shows_beside_the_stage_s_own_solution(stored, stage, capsys):
    (stored / "theory-check.yml").unlink()
    for adapter, factor in (("one-few", 1.301), ("one-many", 1.2995), ("other-few", 1.302), ("other-many", 1.299)):
        a_run(stored, adapter, rule(factor))
    assert asked(stored, capsys)[0] == 0                                    # the toolkits agree, and each converges
    code, answer = asked(stored, capsys, bellman="a checkout")
    assert code == 1 and [x["holds"] for x in answer["pairs"]] == [True, False, False]
    assert answer["pairs"][2]["share"] == pytest.approx(1 - 1 / 1.299)
    for ladder in answer["ladders"]:                                        # nor do its errors count as falling, since they stay
        assert ladder["off"][1] < ladder["off"][0] and ladder["holds"] is False


def test_a_stage_that_is_not_read_is_no_fault_of_a_run(stored, stage, capsys):
    (stored / "theory-check.yml").unlink()
    stage.refused = "2 names for the shock"
    code, answer = asked(stored, capsys, bellman="a checkout")
    assert code == 0 and answer["from_the_stage"] == {"p": {"not_read": "2 names for the shock"}} and len(answer["pairs"]) == 1
    assert "own equations are not solved here: 2 names for the shock" in asked(stored, capsys, bellman="a checkout", json=False)[1]


def test_where_the_theory_is_asked_the_stage_is_not_solved(stored, stage, capsys):
    code, answer = asked(stored, capsys, bellman="a checkout")
    assert code == 0 and answer["from_the_stage"] == {} and stage.questions is None and len(answer["pairs"]) == 1


def test_two_toolkits_that_solve_different_problems_do_not_agree(stored, capsys):
    """Each converges, by its own lights, and the two end further apart than either still moves."""
    a_run(stored, "other-few", rule(1.09), off=3e-2)
    a_run(stored, "other-many", rule(1.10), off=2e-3)
    code, answer = asked(stored, capsys)
    assert code == 1 and [x["holds"] for x in answer["ladders"]] == [True, True] and answer["pairs"][0]["holds"] is False


def test_a_toolkit_with_one_adapter_is_set_beside_the_others_and_not_judged(stored, capsys):
    code, answer = asked(stored, capsys, {**SAID, "solutions": {**SAID["solutions"], "other": ["other-many"]}})
    (pair,) = answer["pairs"]
    assert code == 0 and pair["holds"] is None and pair["moved"][1] is None and pair["share"] == pytest.approx(1 - 0.998 / 0.999)


def test_a_function_that_a_run_stores_nowhere_or_in_two_stages_is_not_compared(stored, capsys):
    with pytest.raises(SystemExit, match=r"one-few stores a\[~\] 0 times"):
        asked(stored, capsys, {**SAID, "compare": {"a[~]": SAID["compare"]["c[~]"]}})
    a_run(stored, "one-few", rule(0.98), off=2e-2, stages=("x", "y"))
    with pytest.raises(SystemExit, match=r"one-few stores c\[~\] 2 times"):
        asked(stored, capsys)


def test_a_difference_beyond_the_last_point_of_a_run_is_said_to_be_there(stored, capsys):
    """How a run goes on past its points is its own reading, so a difference there is another than one between them."""
    low = rule(0.999)
    for part in low["each"]:                                               # the last slope of the two is twice the one before
        part.update(x=[1.0, 2.0, 2.5], y=[part["y"][0], part["y"][1], 1.5 * part["y"][1]])
    a_run(stored, "one-many", low, off=1e-3)
    (pair,) = asked(stored, capsys)[1]["pairs"]
    assert pair["at"] == 4.0 and pair["beyond"] == ["one"]
    assert "at 4 and -0.1, beyond the last point of one;" in asked(stored, capsys, json=False)[1]


def test_the_points_where_one_of_two_runs_is_not_defined_are_left_out(stored, capsys):
    a_run(stored, "one-many", rule(0.999, points=(2.0, 5.0)), off=1e-3)
    assert asked(stored, capsys)[1]["pairs"][0]["share"] == pytest.approx(1 - 0.998 / 0.999)
    a_run(stored, "one-many", rule(0.999, points=(4.5, 5.0)), off=1e-3)
    with pytest.raises(SystemExit, match="none of the points"):
        asked(stored, capsys)
    a_run(stored, "one-many", rule(0.999, states=(-0.2, 0.2)), off=1e-3)
    with pytest.raises(SystemExit, match="other values of its second argument"):
        asked(stored, capsys)


# The runs it makes ------------------------------------------------------------------------------------------------------

@pytest.fixture
def solving(folder, monkeypatch):
    """A stand-in for `trellis-solve`: it stores a run where it is told, and says what it was given. And one for Bellman's package, which
    counts every stored run but those named as uncounted."""
    given, uncounted = [], []
    factors = {"one-few": 0.98, "one-many": 0.999, "other-few": 0.97, "other-many": 0.998}

    def solve(args):
        given.append(args)
        print("a line that a run prints")
        fails, factor = factors[args.adapter] is None, factors[args.adapter] or 1.0
        a_run(folder, args.adapter, rule(factor), parameterization=args.parameterization, off=abs(1 - factor), out=args.out,
              failed="a debt that it does not serve" if fails else None)
        return int(fails)

    def asked(folders, checkout, convergence):
        assert folders == [folder] and checkout == "a checkout"
        return {"runs": [{"kind": "solutions", "run": p.name, "reached": p.name not in uncounted, "notes": ["another problem"]}
                         for p in (folder / "solutions").iterdir()]}
    monkeypatch.setattr(trellis, "cmd_trellis_solve", solve)
    monkeypatch.setattr(trellis_status, "asked", asked)
    return SimpleNamespace(given=given, factors=factors, uncounted=uncounted)


def test_the_missing_runs_alone_are_made_and_outside_the_repository(folder, solving, capsys):
    kept = a_run(folder, "one-few", rule(0.98), off=2e-2)
    before = kept.stat().st_mtime_ns
    code, answer = asked(folder, capsys, bellman="a checkout")
    assert code == 0 and [g.adapter for g in solving.given] == ["one-many", "other-few", "other-many"]
    assert all(g.bellman == "a checkout" and folder not in g.out.parents and not g.out.exists() for g in solving.given)
    assert sorted(p.name for p in (folder / "solutions").iterdir()) == ["one-few", "one-many", "other-few", "other-many"]
    assert kept.stat().st_mtime_ns == before
    asked(folder, capsys, bellman="a checkout")
    assert len(solving.given) == 3                                          # and none is made a second time


def test_a_run_of_the_trellis_as_it_was_before_a_change_is_found_only_where_bellman_is_asked(stored, solving, capsys):
    solving.uncounted.append("one-many")
    assert asked(stored, capsys)[0] == 0 and "was not asked" in asked(stored, capsys, json=False)[1]
    code, answer = asked(stored, capsys, bellman="a checkout")
    assert code == 1 and [bool(r["wrong"]) for r in answer["runs"]] == [False, True, False, False]
    assert answer["runs"][1]["wrong"] == ["by Bellman's package it does not solve the trellis as it stands now: another problem"]
    assert "was not asked" not in asked(stored, capsys, json=False, bellman="a checkout")[1]


def test_a_run_that_fails_is_kept_beside_the_others_and_named(folder, solving, capsys):
    solving.factors["one-many"] = None
    code, answer = asked(folder, capsys, bellman="a checkout")
    wrong = {r["adapter"]: r["wrong"] for r in answer["runs"] if r["wrong"]}
    assert code == 1 and wrong == {"one-many": ["the executor did not end cleanly (exit code 1)", "a debt that it does not serve"]}
    assert [x["toolkit"] for x in answer["ladders"]] == ["other"] and answer["pairs"] == []
    asked(folder, capsys, bellman="a checkout")
    assert len(solving.given) == 4                                          # it is not made again while its folder is there


def test_under_several_parameterizations_a_run_s_folder_is_named_for_its_own(folder, solving, capsys):
    write(folder / "trellis.yml", TRELLIS + "  q: {x: {β: 0.9}}\n")
    said = {**SAID, "parameterizations": ["p", "q"], "solutions": {"one": ["one-few", "one-many"]}}
    code, answer = asked(folder, capsys, said, bellman="a checkout")
    assert code == 0 and [r["run"] for r in answer["runs"]] == ["one-few-p", "one-many-p", "one-few-q", "one-many-q"]
    assert len(answer["ladders"]) == 2


def test_the_numbers_are_made_again_and_held_to_the_stored_ones(stored, solving, capsys, tmp_path):
    write(stored / "stationary-period.yml", yaml.safe_dump(TEST, allow_unicode=True))
    with pytest.raises(SystemExit, match="takes --bellman"):
        asked(stored, capsys, again=tmp_path / "again")
    code, answer = asked(stored, capsys, bellman="a checkout", again=tmp_path / "again")
    assert code == 0 and [r["again"] for r in answer["runs"]] == [0.0] * 4 and len(solving.given) == 4
    solving.factors.update({"one-few": 0.98 * (1 + 1e-9), "one-many": 0.999 * (1 + 1e-4), "other-few": None})
    code, answer = asked(stored, capsys, bellman="a checkout", again=tmp_path / "once-more")
    assert code == 1 and [bool(r["wrong"]) for r in answer["runs"]] == [False, True, True, False]
    assert answer["runs"][0]["again"] == pytest.approx(1e-9, rel=1e-3) and "differ by 1.0e-04" in answer["runs"][1]["wrong"][0]


@pytest.mark.parametrize("one, other, far", [
    ({"x": [0.0, 1.0], "n": "a"}, {"x": [0.0, 1.0], "n": "a"}, 0.0), ({"x": [0.0, 2.0]}, {"x": [1e-9, 2.0]}, 5e-10),
    ({"x": [1.0]}, {"x": [1.0, 2.0]}, np.inf), ({"x": [1.0]}, {"y": [1.0]}, np.inf), ({"n": "a"}, {"n": "b"}, np.inf), ([[1.0], [2.0]], [[1.0], [2.2]], 0.2 / 2.2)])
def test_how_far_two_files_numbers_are_apart(one, other, far):
    assert experiment.furthest(one, other) == pytest.approx(far)
