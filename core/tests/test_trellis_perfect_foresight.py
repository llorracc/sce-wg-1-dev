"""A stored solution of a household with perfect foresight held to the theory, `wg1core trellis-theory` (trellis_perfect_foresight.py), and
set beside the closed form by `wg1core trellis-experiment` (trellis_answers.py).

The command is tried on a trellis folder made here, whose solutions come from an endogenous grid method written for these tests alone.
Every rule on its way is a line, so a right one is off by nothing but what is left of its iteration. A wrong one must fail where its
mistake is."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
import yaml
from test_trellis import a_record
from test_trellis_experiment import a_run as a_run_of_an_experiment, an_adapter, an_executor, keeps, table_in, write
from test_trellis_theory import edited, failing

from wg1core import canonical, records, runner, trellis, trellis_answers, trellis_perfect_foresight, trellis_theory
from wg1core.buffer_stock import Unread
from wg1core.trellis_answers import TWICE, furthest

VALUES = {"β": 0.96, "ρ": 2.0, "R": 1.04, "Γ": 1.02}
EULER, ARRIVAL, CONNECTOR = "u′(c) = β D_{a}V[>]", "D_{k}V[<] = R Γ^(−ρ) u′(c)", "D_{a}V[>] = D_{k}V[<] at k = a"
WAYS = {way: "# a stage\n@stage: x\n" + "".join(f"    {line}    :: [id=x]\n" for line in {**trellis_perfect_foresight.EQUATIONS, **written}.values())
        for way, written in trellis_perfect_foresight.WRITTEN.items()}             # the stage's file, by how it writes the feasible set
FILES = {"stages/x.bl": WAYS["with its end"],
         "stages/egm.bl": "@methods: x\n    𝑑𝑢(c : ℝ₊₊) := c^(-ρ)    # marginal utility\n"}


def egm(of=VALUES, steps=1500, top=60.0):
    """The endogenous grid method from a last period in which everything is spent. Two points hold each rule on its way: the least
    resources, at which nothing is consumed, and those that the assets `top` leave. Of a marginal value it gives the consumption whose
    marginal utility that is."""
    β, ρ, R, Γ = of.values()
    m, c = np.array([0.0, 1.0]), np.array([0.0, 1.0])

    def value():                                                  # at the assets that leave the least resources, and at `top`: R (Γ c)^(-ρ)
        return np.array([(m[0] - 1) * Γ / R, top]), np.array([0.0, R ** (-1 / ρ) * Γ * c[1] / (m[1] - m[0]) * (R / Γ * top + 1 - m[0])])
    for _ in range(steps):
        a, ending = value()
        m, c = a + β ** (-1 / ρ) * ending, β ** (-1 / ρ) * ending
    return {"c[~]": (m, c), "D_{a}V[>]": (a, ending), "D_{k}V[<]": value()}


def after(steps, of=VALUES):
    """The slope of the rule after so many steps, and its human wealth. Each is a sum of the periods that are left."""
    thorn_R, fhw = (of["β"] * of["R"]) ** (1 / of["ρ"]) / of["R"], of["Γ"] / of["R"]
    return 1 / sum(thorn_R**n for n in range(steps + 1)), sum(fhw**n for n in range(steps + 1))


def stored(functions):
    """What a solution holds of these functions: of a marginal value the consumption, and that it goes through marginal utility."""
    return {name: {"form": "linear-interpolation", "x": np.asarray(x).tolist(), "y": np.asarray(y).tolist(), "below": "undefined", "above": "extend",
                   **({} if name == "c[~]" else {"through": "𝑑𝑢"})} for name, (x, y) in functions.items()}


def periods(of=VALUES):
    return [{"stages": {"x": {"parameters": of, "distributions": {}}}, "stationary": {"a": "k"}}]


def a_run(folder, functions=None, of=VALUES, name="first", stage=FILES["stages/x.bl"]):
    """A trellis folder with one run, in the forms the package and an executor write."""
    run = folder / "solutions" / name
    for file, text in {**FILES, "stages/x.bl": stage}.items():
        write(folder / file, text)
    write(run / "problem.json", json.dumps({
        "form": trellis_theory.PROBLEM_FORMS[1], "parameterization": "p", "digests": {"files": {file: trellis.sha256_file(folder / file) for file in FILES}},
        "periods": periods(of), "attached": [{"handler": "a.routine", "settings": {"tolerance": 1e-8}}]}, ensure_ascii=False))
    write(run / "solution.json", json.dumps({"form": trellis_theory.SOLUTION_FORMS[1], "parameterization": "p", "periods": [
        {"stages": {"x": {"functions": stored(functions or egm(of))}}}]}, ensure_ascii=False))
    return run


@pytest.fixture(scope="module")
def right():
    """What the method gives, and nobody changes it."""
    return egm()


def missed(answer):
    return {e["equation"]: e["missed_by"] for e in answer["equations"] if "not_asked" not in e}


def off(answer):
    held = answer["distances"]["from_the_closed_form"]
    return held["above"]["consumption"], held["below"]["consumption"]


# A right solution --------------------------------------------------------------------------------------------------------

def test_a_right_solution_misses_no_equation_and_is_the_closed_form(tmp_path, right):
    answer = trellis_perfect_foresight.hold(a_run(tmp_path, right), 1e-6)
    assert answer["verdict"] == "holds" and failing(answer) == [] and len(answer["statements"]) == 3
    assert set(missed(answer)) == {EULER, ARRIVAL, CONNECTOR} and max(missed(answer).values()) < 1e-11 and max(off(answer)) < 1e-11
    mpc = 1 - math.sqrt(0.96 * 1.04) / 1.04
    assert answer["closed_form"] == {"mpc": pytest.approx(mpc), "human_wealth": pytest.approx(52), "entry": "BSM_0000115"}
    assert {name: (c["found"], c["holds"]) for name, c in answer["conditions"].items()} == {
        "RIC": (pytest.approx(1 - mpc), True), "FHWC": (pytest.approx(1.02 / 1.04), True)}
    beside = answer["distances"]["from_the_closed_form"]["beside"]
    assert [x["true"] for x in beside.values()] == pytest.approx([mpc, 52 * mpc, -51]) and all(abs(x["off_by"]) < 1e-10 for x in beside.values())


@pytest.mark.parametrize("steps", [3, 60, 400])
def test_a_right_method_misses_only_what_is_left_of_its_iteration(tmp_path, steps):
    """After any number of steps the rule has every property, and its own period's equations hold. It isn't yet the rule of the period
    after it, and it is off the closed form by exactly what the periods still to come would add."""
    answer = trellis_perfect_foresight.hold(a_run(tmp_path, egm(steps=steps)), 1e-6)
    assert failing(answer) == [] and answer["verdict"] == "fails" and missed(answer)[CONNECTOR] > 1e-6
    assert max(missed(answer)[EULER], missed(answer)[ARRIVAL]) < 1e-12
    (slope, wealth), (mpc, h) = after(steps), after(5000)
    ends = {m: slope * (m - 1 + wealth) - mpc * (m - 1 + h) for m in (1 - wealth, 1 + h)}
    assert off(answer) == pytest.approx([max(0.0, *ends.values()), max(0.0, *(-x for x in ends.values()))], rel=1e-9)
    held = answer["distances"]["from_the_closed_form"]
    assert held["below"]["m"] == pytest.approx(min(ends, key=ends.get)) and held["measured_to"] == pytest.approx(1 + h)
    assert held["beside"]["what a household without assets consumes"]["off_by"] == pytest.approx(slope * wealth - mpc * h)


def test_a_rule_that_begins_later_or_ends_sooner_is_asked_where_it_says_something(tmp_path, right):
    """One that stores nothing for a household without assets, and one that says nothing of the richest that the check asks about."""
    m, c = right["c[~]"]
    begins, ends = np.array([20.0, 60.0]), np.array([m[0], 40.0])
    late = trellis_perfect_foresight.hold(a_run(tmp_path, {**right, "c[~]": (begins, np.interp(begins, m, c))}), 1e-6)
    assert late["verdict"] == "holds" and max(off(late)) < 1e-11
    assert "what a household without assets consumes" not in late["distances"]["from_the_closed_form"]["beside"]
    run = a_run(tmp_path, {**right, "c[~]": (ends, np.interp(ends, m, c))}, name="short")
    edited(run, "solution.json", lambda s: functions_of(s)["c[~]"].update(above="undefined"))
    short = trellis_perfect_foresight.hold(run, 1e-6)
    assert short["verdict"] == "holds" and max(off(short)) < 1e-11
    assert "the MPC past the last point" not in short["distances"]["from_the_closed_form"]["beside"]


# Mistakes ----------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name, value, misses", [("β", 0.9599, {EULER}), ("ρ", 1.99, {EULER, ARRIVAL}), ("R", 1.0401, {ARRIVAL}), ("Γ", 1.0199, {ARRIVAL})])
def test_a_wrong_parameter_can_leave_every_property_and_misses_an_equation(tmp_path, name, value, misses):
    """The problem says one value, and the toolkit was given another. The rule has all that a correct one has."""
    answer = trellis_perfect_foresight.hold(a_run(tmp_path, egm({**VALUES, name: value})), 1e-6)
    assert failing(answer) == [] and answer["verdict"] == "fails"
    assert {equation for equation, by in missed(answer).items() if by > 1e-5} == misses
    assert all(by < 1e-11 for equation, by in missed(answer).items() if equation not in misses) and max(off(answer)) > 1e-5


@pytest.mark.parametrize("change, fails", [
    (lambda f: egm({**VALUES, "β": 0.97}), ["the MPC is at least its limit"]),
    (lambda f: egm({**VALUES, "Γ": 1.03}), ["consumption leaves no more debt than can be repaid"]),
    (lambda f: {**f, "c[~]": (f["c[~]"][0], np.array([0.0, 120.0]))}, ["consumption leaves no more debt than can be repaid", "the MPC is at most one"])])
def test_a_wrong_rule_fails_where_it_is_wrong(tmp_path, right, change, fails):
    answer = trellis_perfect_foresight.hold(a_run(tmp_path, change(right)))
    assert failing(answer) == fails and answer["verdict"] == "fails" and all(s["missed_by"] > 1e-4 for s in answer["statements"] if s["holds"] is False)


def test_a_marginal_value_of_another_step_is_seen(tmp_path, right):
    answer = trellis_perfect_foresight.hold(a_run(tmp_path, {**right, "D_{a}V[>]": egm(steps=60)["D_{a}V[>]"]}), 1e-6)
    assert failing(answer) == [] and missed(answer)[ARRIVAL] < 1e-12 and min(missed(answer)[EULER], missed(answer)[CONNECTOR]) > 0.01


def test_a_run_that_stores_consumption_alone_is_not_judged_and_has_its_distance(tmp_path, right):
    answer = trellis_perfect_foresight.hold(a_run(tmp_path, {"c[~]": right["c[~]"]}), 1e-6)
    assert answer["verdict"] == "not judged" and missed(answer) == {} and max(off(answer)) < 1e-11
    assert answer["equations"][2]["not_asked"] == "the run stores no D_{a}V[>]; the run stores no D_{k}V[<]"


# What the check does not read --------------------------------------------------------------------------------------------

def functions_of(solution):
    return solution["periods"][0]["stages"]["x"]["functions"]


def parameters_of(problem):
    return problem["periods"][0]["stages"]["x"]["parameters"]


@pytest.mark.parametrize("file, change, says", [
    ("problem.json", lambda p: parameters_of(p).update({"Γ": 1.04}), "has no solution that a run could be held to, since the finite human wealth factor is 1 "),
    ("problem.json", lambda p: parameters_of(p).update({"β": 1.2}), "since the return patience factor is 1.07"),
    ("solution.json", lambda s: functions_of(s).pop("c[~]"), "holds no c"),
    ("solution.json", lambda s: functions_of(s)["c[~]"].update(x=[53.5, 60.0]), "is stored for no resources below m = 53"),
    ("solution.json", lambda s: functions_of(s)["c[~]"].update(through="𝑑𝑢"), "stored through 𝑑𝑢, which this check does not read of consumption"),
    ("solution.json", lambda s: functions_of(s)["D_{a}V[>]"].update(through="𝑢"), "stored through 𝑢, which no file of the stage's defines as a power of its argument"),
    ("solution.json", lambda s: functions_of(s)["D_{a}V[>]"].update(y=[-1.0, 2.0]), "through a power of a number below zero, -1, which has none"),
    ("solution.json", lambda s: s.update(form=trellis_theory.SOLUTION_FORMS[0]), "stored through 𝑑𝑢, which no file in the form '.* 19 December 2026' can say"),
    ("solution.json", lambda s: s.update(form="a form to come"), "does not read")])
def test_a_run_the_check_does_not_read(tmp_path, right, file, change, says):
    run = a_run(tmp_path, right)
    edited(run, file, change)
    with pytest.raises(SystemExit, match=says):
        runner.main(["trellis-theory", str(run)])
    assert not (run / trellis.THEORY).exists()


@pytest.mark.parametrize("file, says", [("stages/egm.bl", "stages/egm.bl has changed since the run"), ("stages/x.bl", "stages/x.bl has changed since the run")])
def test_a_file_that_has_changed_since_the_run_is_not_read(tmp_path, right, file, says):
    run = a_run(tmp_path, right)
    write(tmp_path / file, FILES[file] + "# a note\n")
    with pytest.raises(Unread, match=says):
        trellis_perfect_foresight.hold(run)


@pytest.mark.parametrize("stage", WAYS.values(), ids=WAYS)
def test_the_feasible_set_may_have_its_end_or_not(tmp_path, right, stage):
    """Nobody is at that end, so the household is the same, and so is all that the check says of a run."""
    held, other = (trellis_perfect_foresight.hold(a_run(tmp_path / name, right, stage=text), 1e-6) for name, text in (("this", stage), ("other", FILES["stages/x.bl"])))
    assert held["verdict"] == "holds" and set(missed(held)) == {EULER, ARRIVAL, CONNECTOR} and held == {**other, "digests": held["digests"]}
    assert trellis_perfect_foresight.hold(a_run(tmp_path / "wrong", egm({**VALUES, "β": 0.95}), stage=stage), 1e-6)["verdict"] == "fails"


@pytest.mark.parametrize("line, another, says", [
    ("m = R*k/Γ + 1", "m = R*k/Γ + 2", "its equation for market resources is not the one this check knows"),
    ("c <= x + h[>]", "c <= x + h", "its equation for the feasible set is not one that this check knows")])
def test_a_stage_with_another_equation_is_refused(tmp_path, right, line, another, says):
    with pytest.raises(Unread, match=says):
        trellis_perfect_foresight.hold(a_run(tmp_path, right, stage=FILES["stages/x.bl"].replace(line, another)))


# The command -------------------------------------------------------------------------------------------------------------

def test_the_command_knows_the_household_and_writes_its_answer_beside_the_run(tmp_path, right, capsys):
    ask = ["trellis-theory", "--equations-within", "1e-6"]
    run, wrong = a_run(tmp_path, right), a_run(tmp_path, egm({**VALUES, "β": 0.95}), name="wrong")
    assert trellis_theory.asked_of(trellis.SOLUTION, run) is trellis_perfect_foresight
    assert runner.main([*ask, str(run)]) == 0
    answer = canonical.load_strict((run / trellis.THEORY).read_text(encoding="utf-8"), booleans=True)
    assert answer["form"] == trellis_perfect_foresight.FORM and answer["verdict"] == "holds" and [e["holds"] for e in answer["equations"]] == [True] * 3
    assert answer["digests"]["solution.json"] == trellis.sha256_file(run / "solution.json") and set(FILES) & set(answer["digests"])
    said = capsys.readouterr().out
    assert "The solution holds" in said and "So the true rule is c = 0.0392" in said and trellis_perfect_foresight.SAYS in said and "FAILS" not in said
    assert runner.main([*ask, str(run), str(wrong)]) == 1
    assert f"FAILS  {missed(trellis_perfect_foresight.hold(wrong))[EULER]:.1e}  {EULER}" in capsys.readouterr().out


def test_a_record_has_the_verdict_and_no_distance_since_that_is_no_share(tmp_path, right):
    said, record = trellis_theory.recorded(a_run(tmp_path, right), trellis.SOLUTION, {"equations_within": 1e-6}, tmp_path), a_record()
    assert said["verdict"] == "holds" and said["fails"] == said["not_judged"] == [] and len(said["equations"]) == 3 and said["distance"] is None
    record["extensions"]["trellis"]["theory"] = said
    records.validate(record, trellis.SCHEMA_ID)


# Beside the closed form --------------------------------------------------------------------------------------------------

def test_each_run_is_set_beside_the_true_solution(tmp_path):
    p, steps = trellis_perfect_foresight.Household(*VALUES.values()), {"few": 60, "many": 400}
    runs = {name: a_run(tmp_path, egm(steps=n), name=name) for name, n in steps.items()}
    rich = a_run(tmp_path, {"c[~]": (np.array([2.0, 9.0]), np.array([2.1, 2.3]))}, name="rich")
    got = trellis_answers.answers({**runs, "rich": rich}, None)
    assert got.exact and got.own == "the model's closed form" and got.up_to == pytest.approx([p.top])
    assert [got.found[name][1] for name in (*steps, TWICE[1])] == pytest.approx([*(math.prod(after(n)) for n in steps.values()), p.without_assets])
    assert math.isnan(got.found["rich"][1]) and got.why == {"rich": "it stores nothing for a household without assets"}
    for name, run in runs.items():
        far = furthest(got.chosen[name], got.chosen[TWICE[1]], got.up_to, absolute=True)
        held = trellis_perfect_foresight.hold(run)["distances"]["from_the_closed_form"]
        assert (far["difference"], far["at"]) == pytest.approx(max((held[way]["consumption"], held[way]["m"]) for way in ("above", "below")))


def test_an_experiment_says_how_far_each_run_is_from_the_truth(tmp_path, capsys):
    """Two parameterizations, each with its own closed form, and two adapters. The runs themselves are what this file's method gives. One of
    them says nothing of a household without assets, which is said of it and is no fault."""
    slower, folder = {**VALUES, "Γ": 1.01}, tmp_path / "experiments/how-far"
    write(tmp_path / "model/trellis.yml", "!trellis\nname: consumer\nperiods:\n  - stages:\n      x: {stage: stages/x.bl}\n    stationary: {a: k}\n"
          "methods_sol:\n  egm: {x: stages/egm.bl}\nparameterizations:\n  p: {x: {β: 0.96}}\n  slower: {x: {β: 0.96}}\n")
    for file, text in FILES.items():
        write(tmp_path / "model" / file, text)
    write(tmp_path / "model/theory-check.yml", "equations_within: 1.0e-03\n")
    an_executor(tmp_path / "executors")
    runs = {"few": ("p", "few", VALUES, 400), "many": ("p", "many", VALUES, 700), "slower-growth": ("slower", "many", slower, 700), "rich": ("p", "rich", VALUES, 700)}
    for name, (parameterization, adapter, of, steps) in runs.items():
        an_adapter(folder, adapter)
        run = a_run_of_an_experiment(folder, name, adapter=adapter, parameterization=parameterization, form=trellis_theory.SOLUTION_FORMS[1], problem={
            "periods": periods(of), "digests": {"files": {file: trellis.sha256_file(tmp_path / "model" / file) for file in FILES}}})
        (run / "said.json").unlink()                               # it is for the stand-ins of the other tests
        functions = egm(of, steps)
        if name == "rich":
            functions["c[~]"] = (m := np.array([20.0, 60.0]), np.interp(m, *functions["c[~]"]))
        edited(run, "solution.json", lambda s, functions=functions: functions_of(s).update(stored(functions)))
        edited_record(run)
    keeps(folder, "solution")
    write(folder / "experiment.yml", yaml.safe_dump({
        "name": "how-far", "asks": "How far?", "model": "../../model", "executors": "../../executors", "fixed": {"methods_sol": "egm"},
        "runs": {name: {"parameterization": of[0], "adapter_sol": of[1]} for name, of in runs.items()}, "ladders": {"steps": ["few", "many"]}}, sort_keys=False))
    assert runner.main(["trellis-experiment", str(folder), "--json"]) == 0
    answer = json.loads(capsys.readouterr().out)
    by_name = {r["name"]: r for r in answer["runs"]}
    assert by_name["rich"]["found"] is None and by_name["rich"]["notes"] == ["it stores nothing for a household without assets"] and not by_name["rich"]["wrong"]
    for name, (parameterization, _, of, steps) in [*runs.items()][:3]:
        (slope, wealth), (mpc, h) = after(steps, of), after(5000, of)
        assert by_name[name]["found"] == pytest.approx(slope * wealth)
        assert by_name[name]["off"] == pytest.approx(max(abs(slope * (m - 1 + wealth) - mpc * (m - 1 + h)) for m in (1 - wealth, 1 + h)), rel=1e-6)
        assert answer["judged"][parameterization]["exact"] and answer["judged"][parameterization]["own_found"][1] == pytest.approx(mpc * h)
    assert answer["ladders"] == answer["pairs"] == [] and answer["judged"]["p"]["ladders_not_asked"] == ["steps"]
    assert runner.main(["trellis-experiment", str(folder)]) == 0
    text = capsys.readouterr().out
    assert text.count("is known exactly: it is the model's closed form, and each run is set beside it") == 2 and "nothing is asked of the ladders: steps." in text
    head, *rows = table_in(text)
    assert [row[head.index("differs")] for row in rows] == [f"{by_name[name]['off']:.2g}" for name in runs] and "and not as a share" in text
    assert [row[head.index("stands")] for row in rows] == ["holds", "holds", "holds", "?"]


def edited_record(run):
    """The run's record names the files of its folder as they stand now."""
    record = yaml.safe_load((run / "record.yml").read_text(encoding="utf-8"))
    record["extensions"]["trellis"]["digests"]["results"]["solution.json"] = trellis.sha256_file(run / "solution.json")
    write(run / "record.yml", yaml.safe_dump(record, allow_unicode=True, sort_keys=False))
