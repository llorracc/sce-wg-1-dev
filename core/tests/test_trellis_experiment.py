"""An experiment on a trellis folder, `wg1core trellis-experiment` (trellis_experiment.py): what can be checked without docker. A
stand-in for `trellis-solve` stores what a run would, one for the check against the theory says what the test has it say, and one for what
judges (trellis_answers.py) finds of a run the number that the test gave it. So what the command makes of these is checked; that a real run
comes through is checked by hand."""

from __future__ import annotations

import json
import math
from types import SimpleNamespace

import numpy as np
import pytest
import yaml
from test_trellis import TEST, a_record

from wg1core import trellis, trellis_answers, trellis_experiment as experiment, trellis_status, trellis_theory
from wg1core.trellis_answers import OWN, TWICE, Answers, Choice

STATES = (-0.1, 0.1)
TRELLIS = "!trellis\nname: consumer\nperiods: []\nparameterizations:\n  p: {x: {β: 0.96}}\n"
ADAPTERS = {toolkit: [f"{toolkit}-{n}" for n in ("few", "more", "many")] for toolkit in ("one", "other")}
SAID = {"name": "two-ways", "asks": "Alike?", "trellis": "consumer", "parameterizations": ["p"], "solutions": ADAPTERS}
FOUND = {"one-few": 1.16, "one-more": 1.04, "one-many": 1.01, "other-few": 1.32, "other-more": 1.08, "other-many": 1.02}     # each goes to one


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def rule(factor, points=(1.0, 2.0, 5.0), states=STATES):
    """A consumption function on a chain: half of resources, and `factor` times that."""
    return {"coordinate": "m", "given": "z", "each": [
        {"z": z, "form": "linear-interpolation", "x": list(points), "y": [factor * (0.5 + z) * m for m in points],
         "below": "undefined", "above": "extend"} for z in states]}


def a_run(folder, adapter, function=None, name=None, parameterization="p", out=None, converged=True, problem=None, failed=None,
          form=trellis_theory.SOLUTION_FORM, **said):
    """A stored run of an adapter, whose record names the files of its folder as they stand. `said` is what the check against the theory is
    to say of it, its `verdict`, and the number that is to be `found` of it. Where it `failed` it holds its executor's report, with that
    reason, and no solution."""
    run, record = out or folder / "solutions" / (name or adapter), a_record()
    held = record["extensions"]["trellis"]
    write(run / "problem.json", json.dumps({"form": trellis_theory.PROBLEM_FORMS[-1], "digests": {
        "problem_sha256": "a problem", "settings_sha256": f"those of {adapter}"}, **(problem or {})}))
    write(run / "said.json", json.dumps({"found": FOUND.get(adapter), **said}))
    held.update({"name": run.name, "adapter": adapter, "parameterization": parameterization})
    if failed:
        write(run / "report.yml", yaml.safe_dump({"status": "refused", "error": failed}))
        record["steps"]["executor"]["outcome"]["exit_code"] = 1
    else:
        write(run / "solution.json", json.dumps({"form": form, "periods": [{"stages": {"x": {"functions": {"c[~]": function or rule(1.0)}}}}]}))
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
        verdict = said.get("verdict", "holds")
        return {"verdict": verdict, "equations": [], "statements": [{"statement": "a line", "holds": verdict == "holds"}], "distances": {}}
    monkeypatch.setattr(trellis_theory, "asked_of", lambda kind, run: SimpleNamespace(hold=hold))


@pytest.fixture(autouse=True)
def judge(monkeypatch):
    """Finds of each run the number that it was given, and of the core's own solution `own`; or reads no household, and says `unread`."""
    held = SimpleNamespace(own=(1.001, 1.0), unread=None, asked=[], lines=None)

    def answers(runs, folder, lines):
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
        return Answers("a mean", "c[~]", {name: (n + 1e-9, n) for name, n in numbers.items()}, why, chosen, np.array([4.0, 4.0]), "of the same household")
    monkeypatch.setattr(trellis_answers, "answers", answers)
    return held


@pytest.fixture
def folder(tmp_path):
    f = tmp_path / "consumer"
    write(f / "trellis.yml", TRELLIS)
    write(f / "theory-check.yml", "equations_within: 1.0e-06\n")
    write(f / "executors/e/executor.py", "print()\n")
    for name in FOUND:
        write(f / f"adapters/{name}/adapter.yml", yaml.safe_dump({"name": name, "kind": "solution", "command": ["python", "adapter.py"]}))
    return f


@pytest.fixture
def stored(folder):
    """The six runs of the experiment: each toolkit's go steadily to one."""
    for adapter, number in FOUND.items():
        a_run(folder, adapter, rule(1 + (number - 1) / 10))
    return folder


def asked(folder, capsys, said=SAID, **given):
    """The exit status and the answer of the command, asked for data."""
    write(folder.parent / "experiment.yml", yaml.safe_dump(said, allow_unicode=True))
    args = {"experiment": folder.parent / "experiment.yml", "bellman": None, "bellman_remote": None, "again": None, "json": True, "cpus": 1.0,
            "memory": "1g", "threads": 1, "wall_seconds": None, **given}
    code = experiment.command(SimpleNamespace(**args))
    printed = capsys.readouterr().out
    return code, json.loads(printed) if args["json"] else printed


def test_two_toolkits_and_the_core_s_own_solution_side_by_side(stored, capsys):
    code, answer = asked(stored, capsys)
    assert code == 0 and not any(r["wrong"] or r["notes"] for r in answer["runs"])
    assert answer["judged"] == {"p": {"by": "a mean", "own": "of the same household", "own_found": [1.001, 1.0]}}
    assert [(x["toolkit"], x["holds"]) for x in answer["ladders"]] == [("one", True), ("other", True)]
    assert [x["limit"] for x in answer["ladders"]] == pytest.approx([1.0, 1.0]) and [x["within"] for x in answer["ladders"]] == pytest.approx([0.03, 0.06])
    assert [(x["toolkits"], x["holds"]) for x in answer["pairs"]] == [(["one", "other"], True), (["one", OWN], True), (["other", OWN], True)]
    assert [x["allowed"] for x in answer["pairs"]] == pytest.approx([0.09, 0.031, 0.061])
    assert answer["pairs"][0]["furthest"]["c[~]"]["share"] == pytest.approx(1 - 1.001 / 1.002)          # said, and judged by nothing
    assert [r["found"] for r in answer["runs"]] == [*FOUND.values()] and answer["runs"][0]["off"] == pytest.approx(1 - 1 / 1.016)
    text = asked(stored, capsys, json=False)[1]
    assert text.count("  holds  ") == 6 + 2 + 3 and "FAILS" not in text and "What judges: a mean." in text
    assert "  holds  one goes to 1, within 0.03\n" in text and "one and other: apart by" in text and "and 0.09 is allowed; c[~] differs by at most 0.001 of it, at" in text


@pytest.mark.parametrize("change, said", [
    ({"settings": {"points": 100}}, "no other"), ({"compare": {"c[~]": {"least": 1.0, "top": 2.0, "count": 9}}}, "no other"), ({"asks": ""}, "no other"),
    ({"parameterizations": ["q"]}, "no parameterization 'q'"), ({"trellis": "elsewhere"}, "holds no trellis.yml"),
    ({"solutions": {"one": ["one-few", "another"]}}, "another/adapter.yml"), ({"solutions": {"one": ["one-few"], "other": ["one-few"]}}, "listed twice")])
def test_a_file_that_holds_anything_else_or_names_what_is_not_there_is_refused(stored, capsys, change, said):
    with pytest.raises(SystemExit, match=said.replace("[", r"\[")):
        asked(stored, capsys, {**SAID, **change})


def test_a_run_is_found_by_what_its_record_says_and_must_be_there_once(folder, capsys):
    said = {**SAID, "solutions": {"one": ["one-few"]}}
    a_run(folder, "one-few", name="any-name")
    a_run(folder, "one-few", name="under-other-values", parameterization="q")
    code, answer = asked(folder, capsys, said)
    assert (code, answer["runs"][0]["run"], answer["runs"][0]["wrong"]) == (0, "any-name", [])
    a_run(folder, "one-few", name="twice")
    assert asked(folder, capsys, said)[1]["runs"][0]["wrong"] == ["stored 2 times: any-name, twice"]
    code, answer = asked(folder, capsys)
    assert code == 1 and answer["runs"][1]["wrong"] == ["not stored"] and answer["judged"]["p"]["why_not"] == "no toolkit has every run that is listed"


@pytest.mark.parametrize("what, said", [
    (lambda f: write(f / "adapters/one-many/adapter.yml", "name: one-many\nkind: solution\ncommand: [python]\n"), "its adapter has changed"),
    (lambda f: write(f / "solutions/one-many/solution.json", "{}"), "is not the file its record names"),
    (lambda f: a_run(f, "one-many", converged=False), "did not converge"),
    (lambda f: a_run(f, "one-many", verdict="fails"), "fails (an equation may be missed by 1e-06): a line"),
    (lambda f: a_run(f, "one-many", refused="another model"), "refused: another model"),
    (lambda f: a_run(f, "one-many", found=math.nan), "a reason"),
    (lambda f: a_run(f, "one-many", form="a form to come"), "solution.json in the form 'a form to come', which this check does not read"),
    (lambda f: a_run(f, "one-many", {**rule(1.0), "each": [{**part, "form": "cubic-spline"} for part in rule(1.0)["each"]]}),
     "c[~] is stored in the form 'cubic-spline'"),
    (lambda f: a_run(f, "one-many", problem={"digests": {"problem_sha256": "another", "settings_sha256": "s"}}), "it solved another problem than one-few"),
    (lambda f: a_run(f, "one-many", problem={"digests": {"problem_sha256": "a problem", "settings_sha256": "those of one-more"}}),
     "it was given the same settings as one-more")])
def test_what_is_wrong_with_a_run_fails_the_experiment(stored, capsys, what, said):
    what(stored)
    code, answer = asked(stored, capsys)
    assert code == 1 and any(said in w for w in answer["runs"][2]["wrong"]) and not answer["runs"][1]["wrong"]


def test_a_run_whose_functions_are_not_read_leaves_out_its_own_toolkit_alone(stored, judge, capsys):
    """In a form to come the points of a function may stand for something else than its values, so no number is made of them."""
    a_run(stored, "other-many", form="a form to come")
    code, answer = asked(stored, capsys)
    assert code == 1 and [x["toolkit"] for x in answer["ladders"]] == ["one"] and [x["toolkits"] for x in answer["pairs"]] == [["one", OWN]]
    judge.unread = "two assets"
    code, answer = asked(stored, capsys)
    assert code == 1 and answer["pairs"] == []


def test_what_a_coarser_run_lacks_is_said_and_not_held_against_it(stored, capsys):
    a_run(stored, "one-few", rule(0.98), verdict="fails", found=math.nan)
    code, answer = asked(stored, capsys)
    assert code == 0 and answer["runs"][0]["wrong"] == [] and "a line" in answer["runs"][0]["notes"][0] and answer["runs"][0]["notes"][1] == "a reason"
    assert [x["holds"] for x in answer["ladders"]] == [None, True] and [x["holds"] for x in answer["pairs"]] == [None, None, True]
    text = asked(stored, capsys, json=False)[1]
    assert "    ?    one-few" in text and "    ?    one has too few runs that give such a number" in text


def test_uncommitted_changes_are_no_fault_of_a_run(stored, capsys):
    path = stored / "solutions/one-few/record.yml"
    record = yaml.safe_load(path.read_text(encoding="utf-8"))
    for block in record["steps"].values():
        block["repository"] = {**block["repository"], "dirty": True, "worktree_tree": "b" * 40}
    write(path, yaml.safe_dump(record, allow_unicode=True))
    assert asked(stored, capsys)[0] == 0


def test_a_toolkit_whose_runs_do_not_go_steadily_fails_and_agrees_with_nobody(stored, capsys):
    a_run(stored, "one-many", found=1.06)
    code, answer = asked(stored, capsys)
    assert code == 1 and [x["holds"] for x in answer["ladders"]] == [False, True] and [x["holds"] for x in answer["pairs"]] == [None, None, True]
    assert "  FAILS  one does not go steadily to a limit" in asked(stored, capsys, json=False)[1]


def test_two_adapters_show_no_limit_and_nothing_is_said_of_them(stored, capsys):
    code, answer = asked(stored, capsys, {**SAID, "solutions": {**ADAPTERS, "one": ADAPTERS["one"][1:]}})
    assert code == 0 and [x["holds"] for x in answer["ladders"]] == [None, True] and answer["pairs"][0]["holds"] is None
    assert answer["pairs"][0]["apart"] == pytest.approx(0.01)               # how far its finest is from the other's limit is said


def test_a_mistake_that_every_toolkit_makes_shows_beside_the_core_s_own_solution(stored, judge, capsys):
    judge.own = (0.701, 0.7)
    code, answer = asked(stored, capsys)
    assert code == 1 and [x["holds"] for x in answer["pairs"]] == [True, False, False]
    judge.own = None                                                        # where the core has none, the toolkits stand alone
    code, answer = asked(stored, capsys)
    assert code == 0 and len(answer["pairs"]) == 1 and answer["judged"]["p"]["own_found"] is None and answer["runs"][0]["off"] is None


def test_where_the_households_of_one_toolkit_save_without_end_it_agrees_with_none_whose_do_not(stored, capsys):
    for adapter in ADAPTERS["one"]:
        a_run(stored, adapter, found=math.inf)
    code, answer = asked(stored, capsys)
    assert code == 1 and not any(r["wrong"] for r in answer["runs"]) and answer["runs"][0]["notes"] == ["a reason"] and answer["runs"][0]["found"] is None
    assert [(x["apart"], x["holds"]) for x in answer["pairs"][:2]] == [(None, False)] * 2
    assert "  FAILS  one and other: the households of one alone save without end; " in asked(stored, capsys, json=False)[1]


def test_a_toolkit_whose_finest_run_gives_no_number_agrees_with_nobody(stored, capsys):
    a_run(stored, "one-many", found=math.nan)
    code, answer = asked(stored, capsys)
    assert code == 1 and [(x["apart"], x["holds"]) for x in answer["pairs"][:2]] == [(None, None)] * 2 and answer["pairs"][2]["holds"]
    assert "    ?    one and other: not both give such a number; " in asked(stored, capsys, json=False)[1]


def test_what_the_core_cannot_read_is_said_and_every_stored_function_set_side_by_side(stored, judge, capsys):
    judge.unread = "two assets"
    code, answer = asked(stored, capsys)
    assert code == 0 and answer["judged"]["p"] == {"by": None, "why_not": "two assets"} and answer["ladders"] == []
    (pair,) = answer["pairs"]
    assert pair["holds"] is None and pair["furthest"]["c[~]"]["share"] == pytest.approx(1 - 1.001 / 1.002)
    text = asked(stored, capsys, json=False)[1]
    assert "Nothing judges its runs beside each other: two assets." in text and "    ?    one and other: c[~] differs by at most 0.001 of it, at" in text


def test_the_lines_of_the_stage_are_asked_of_bellman_and_kept_for_those_who_have_none(stored, judge, capsys, monkeypatch):
    """They are kept under the hash of the problem that they are of, so that those of another are never taken for them."""
    asked_for, got = [], []

    def ask(folder, image, questions, caps):
        assert image == "an image"
        asked_for.append(questions)
        return {"lines": [{"of": p} for p in questions["lines"]]}
    monkeypatch.setattr(trellis_status, "built", lambda checkout: {"image": {"id": "an image"}})
    monkeypatch.setattr(trellis_status, "asked", lambda folders, checkout, convergence: {"runs": []})
    monkeypatch.setattr(trellis, "ask", ask)
    judge.lines = lambda lines: got.append(lines())
    assert "stage-lines.json holds none of this problem" in asked(stored, capsys)[1]["judged"]["p"]["why_not"]
    assert asked(stored, capsys, bellman="a checkout")[0] == 0 and asked_for == [{"lines": ["p"]}]
    assert json.loads((stored / "stage-lines.json").read_text(encoding="utf-8")) == {"a problem": {"of": "p"}}
    assert asked(stored, capsys)[1]["judged"]["p"]["by"] == "a mean" and got == [{"of": "p"}] * 2 and len(asked_for) == 1
    for adapter in FOUND:
        a_run(stored, adapter, problem={"digests": {"problem_sha256": "another", "settings_sha256": adapter}})
    assert "holds none of this problem" in asked(stored, capsys)[1]["judged"]["p"]["why_not"]


# The runs it makes ------------------------------------------------------------------------------------------------------

@pytest.fixture
def solving(folder, monkeypatch):
    """A stand-in for `trellis-solve`: it stores a run where it is told, and says what it was given. And one for Bellman's package, which
    counts every stored run but those named as uncounted."""
    given, uncounted, factors = [], [], dict.fromkeys(FOUND, 1.0)

    def solve(args):
        given.append(args)
        print("a line that a run prints")
        fails = factors[args.adapter] is None
        a_run(folder, args.adapter, rule(factors[args.adapter] or 1.0), parameterization=args.parameterization, out=args.out,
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
    kept = a_run(folder, "one-few")
    before = kept.stat().st_mtime_ns
    code, answer = asked(folder, capsys, bellman="a checkout")
    assert code == 0 and [g.adapter for g in solving.given] == [*FOUND][1:]
    assert all(g.bellman == "a checkout" and folder not in g.out.parents and not g.out.exists() for g in solving.given)
    assert sorted(p.name for p in (folder / "solutions").iterdir()) == sorted(FOUND)
    assert kept.stat().st_mtime_ns == before
    asked(folder, capsys, bellman="a checkout")
    assert len(solving.given) == 5                                          # and none is made a second time


def test_a_run_of_the_trellis_as_it_was_before_a_change_is_found_only_where_bellman_is_asked(stored, solving, capsys):
    solving.uncounted.append("one-many")
    assert asked(stored, capsys)[0] == 0 and "was not asked" in asked(stored, capsys, json=False)[1]
    code, answer = asked(stored, capsys, bellman="a checkout")
    assert code == 1 and [r["adapter"] for r in answer["runs"] if r["wrong"]] == ["one-many"]
    assert answer["runs"][2]["wrong"] == ["by Bellman's package it does not solve the trellis as it stands now: another problem"]
    assert [x["toolkit"] for x in answer["ladders"]] == ["other"]           # and its toolkit is not set beside the others
    assert "was not asked" not in asked(stored, capsys, json=False, bellman="a checkout")[1]


def test_a_run_that_fails_is_kept_beside_the_others_and_named(folder, solving, capsys):
    solving.factors["one-many"] = None
    code, answer = asked(folder, capsys, bellman="a checkout")
    wrong = {r["adapter"]: r["wrong"] for r in answer["runs"] if r["wrong"]}
    assert code == 1 and wrong == {"one-many": ["the executor did not end cleanly (exit code 1)", "a debt that it does not serve"]}
    assert [x["toolkit"] for x in answer["ladders"]] == ["other"] and [x["toolkits"] for x in answer["pairs"]] == [["other", OWN]]
    asked(folder, capsys, bellman="a checkout")
    assert len(solving.given) == 6                                          # it is not made again while its folder is there


def test_under_several_parameterizations_a_run_s_folder_is_named_for_its_own(folder, solving, capsys):
    write(folder / "trellis.yml", TRELLIS + "  q: {x: {β: 0.9}}\n")
    said = {**SAID, "parameterizations": ["p", "q"], "solutions": {"one": ["one-few", "one-many"]}}
    code, answer = asked(folder, capsys, said, bellman="a checkout")
    assert code == 0 and [r["run"] for r in answer["runs"]] == ["one-few-p", "one-many-p", "one-few-q", "one-many-q"]
    assert len(answer["ladders"]) == 2


def test_the_numbers_are_made_again_and_held_to_the_stored_ones(folder, solving, capsys, tmp_path):
    stored = folder
    for adapter in FOUND:
        a_run(stored, adapter)
    write(stored / "stationary-period.yml", yaml.safe_dump(TEST, allow_unicode=True))
    with pytest.raises(SystemExit, match="takes --bellman"):
        asked(stored, capsys, again=tmp_path / "again")
    code, answer = asked(stored, capsys, bellman="a checkout", again=tmp_path / "again")
    assert code == 0 and [r["again"] for r in answer["runs"]] == [0.0] * 6 and len(solving.given) == 6
    solving.factors.update({"one-few": 1 + 1e-9, "one-more": 1 + 1e-4, "other-few": None})
    code, answer = asked(stored, capsys, bellman="a checkout", again=tmp_path / "once-more")
    assert code == 1 and [r["adapter"] for r in answer["runs"] if r["wrong"]] == ["one-more", "other-few"]
    assert answer["runs"][0]["again"] == pytest.approx(1e-9, rel=1e-3) and "differ by 1.0e-04" in answer["runs"][1]["wrong"][0]


@pytest.mark.parametrize("one, other, far", [
    ({"x": [0.0, 1.0], "n": "a"}, {"x": [0.0, 1.0], "n": "a"}, 0.0), ({"x": [0.0, 2.0]}, {"x": [1e-9, 2.0]}, 5e-10),
    ({"x": [1.0]}, {"x": [1.0, 2.0]}, np.inf), ({"x": [1.0]}, {"y": [1.0]}, np.inf), ({"n": "a"}, {"n": "b"}, np.inf), ([[1.0], [2.0]], [[1.0], [2.2]], 0.2 / 2.2)])
def test_how_far_two_files_numbers_are_apart(one, other, far):
    assert experiment.difference(one, other) == pytest.approx(far)
