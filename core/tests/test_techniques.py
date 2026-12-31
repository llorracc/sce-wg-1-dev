"""Suggestions in the names of the database of numerical techniques (core 0.5.0; the weighted sum renamed in 0.6.0): the package's copy of the database,
the check of a suggestion against it, the one set of outcomes a settings file answers in, the entries an experiment
gives its suggestions to, and the verdict the runner keeps on a run's answers.

    uv run --project core --with pytest pytest -q core/tests
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

import pytest
import yaml

from test_core import git, manifest, run
from test_measure import folder, make_measured, read
from wg1core import techniques

ROOT = Path(__file__).resolve().parents[2]
TECHNIQUES_TABLE = ROOT / "ontologies" / "numerical-techniques" / "numerical-techniques.json"
DISTRIBUTIONS_TABLE = ROOT / "ontologies" / "probability-distributions" / "probability-distributions.json"
beside_the_database = pytest.mark.skipif(not TECHNIQUES_TABLE.exists(),
                                         reason="the database of numerical techniques is not in this tree")

SOUND = [
    {"at": "E_ψ_ξ", "technique": "weighted-sum",
     "arguments": {"representation": "Equiprobable(D, 7)"}},
    {"at": "policy", "technique": "multi-exponential-grid",
     "arguments": {"count": 300, "least": 1e-6, "top": 100.0, "nesting": 3}},
    {"at": "policy", "technique": "linear-interpolation", "arguments": {"above": "linear"}},
    {"at": "stationary-rule", "technique": "iteration-to-a-tolerance",
     "arguments": {"tolerance": 1e-8, "start": "the model's last period"}},
]


@beside_the_database
def test_the_package_s_copy_is_the_database_s():
    assert json.loads(techniques.TECHNIQUES_FILE.read_text(encoding="utf-8")) == \
        techniques.techniques_from(TECHNIQUES_TABLE, DISTRIBUTIONS_TABLE)


@beside_the_database
def test_the_copy_names_the_database_s_version_and_source():
    table = json.loads(TECHNIQUES_TABLE.read_text(encoding="utf-8"))["ontology"]
    db = techniques.database()["database"]
    assert (db["version"], db["source_sha256"]) == (table["version"], table["source_sha256"])


def test_sound_suggestions_have_no_problems():
    assert techniques.suggestion_problems(SOUND) == []
    assert techniques.suggestion_problems([]) == []


def test_every_technique_of_an_expectation_names_its_representation():
    """The weighted sum takes a discretization; Gauss–Legendre quadrature in pieces a continuous distribution, the
    stated one, D, written or left out."""
    db = techniques.database()
    expectation = [n for n, t in db["techniques"].items() if t["task"] == "expectation"]
    assert sorted(expectation) == ["gauss-legendre-in-pieces", "weighted-sum"]
    assert all("representation" in db["techniques"][n]["arguments"] for n in expectation)
    assert techniques.suggestion_problems([
        {"at": "E_ψ_ξ", "technique": "gauss-legendre-in-pieces", "arguments": {"representation": "D", "n": 8}},
        {"at": "dcsn_to_arvl.E_ψ_ξ", "technique": "gauss-legendre-in-pieces", "arguments": {"n": 8}}]) == []


@pytest.mark.parametrize("bad, found", [
    ([{"at": "x", "technique": "no-such-technique"}], "is no technique of the database"),
    ([{"technique": "linear-interpolation"}], "names no task at `at`"),
    ([{"at": "x", "technique": "linear-interpolation", "setting": 1}], "has an unknown key setting"),
    ([{"at": "x", "technique": "linear-interpolation", "arguments": {"degree": 1}}], "degree is none of its arguments"),
    ([{"at": "x", "technique": "linear-interpolation", "arguments": {"above": "cubic"}}], "'cubic' is none of"),
    ([{"at": "x", "technique": "multi-exponential-grid", "arguments": {"count": 0}}], "no whole number from one"),
    ([{"at": "x", "technique": "multi-exponential-grid", "arguments": {"count": 2.5}}], "no whole number from one"),
    ([{"at": "x", "technique": "multi-exponential-grid", "arguments": {"count": True}}], "no whole number from one"),
    ([{"at": "x", "technique": "multi-exponential-grid", "arguments": {"nesting": -2}}], "no whole number from -1"),
    ([{"at": "x", "technique": "multi-exponential-grid", "arguments": {"top": -1.0}}], "no positive number"),
    ([{"at": "x", "technique": "weighted-sum",
       "arguments": {"representation": "Median(D, 7)"}}], "Median is none of the approximations"),
    ([{"at": "x", "technique": "weighted-sum",
       "arguments": {"representation": "Equiprobable(7)"}}], "written with D for the distribution"),
    ([{"at": "x", "technique": "weighted-sum",
       "arguments": {"approximation": "Equiprobable(D, 7)"}}], "since the core's 0.6.0 it is named 'representation'"),
    ([{"at": "x", "technique": "gauss-legendre-in-pieces",
       "arguments": {"representation": "Equiprobable(D, 7)"}}], "no continuous distribution the technique takes"),
    ([{"at": "stationary-population", "technique": "iteration-to-a-tolerance"}], "approximates stationary-rule"),
    ([{"at": "stationary-rule", "technique": "iteration-to-a-tolerance",
       "arguments": {"start": 1.0}}], "does not say in words which solution"),
    ([{"at": "x", "technique": "integration-against-an-approximation"}], "since the core's 0.6.0 it is named 'weighted-sum'"),
    ([SOUND[0], SOUND[0]], "is suggested twice"),
    ({"at": "x"}, "is a list of suggestions"),
])
def test_a_deliberate_error_in_a_suggestion_is_caught(bad, found):
    problems = techniques.suggestion_problems(bad)
    assert any(found in p for p in problems), problems


def _answers(*outcomes, **extra):
    return [{"at": s["at"], "technique": s["technique"], "outcome": o, **extra} for s, o in zip(SOUND, outcomes)]


def test_answers_in_the_one_set_of_outcomes_are_sound():
    suggested = {"tolerance": 0.001, "techniques": SOUND}
    settings = {"suggestions": {"tolerance": {"outcome": "declined", "reason": "the toolkit stops on its own rule"}},
                "answers": _answers("taken", "taken", "not_applicable", "declined", reason="its own distance")}
    settings["answers"][1] = {**settings["answers"][1], "outcome": "adapted", "used": {"count": 250}}
    assert techniques.answer_problems(settings, suggested) == []
    assert techniques.answer_problems({"suggestions": {}}, {}) == []


@pytest.mark.parametrize("change, found", [
    (lambda s: s["answers"].pop(), "is not answered"),
    (lambda s: s["answers"].append(dict(s["answers"][0])), "is given twice"),
    (lambda s: s["answers"][0].update(outcome="ignored"), "'ignored' is none of the outcomes"),
    (lambda s: s["answers"][0].update(outcome="declined"), "declined, and gives no reason"),
    (lambda s: s["answers"][0].update(outcome="adapted"), "adapted, and gives no `used`"),
    (lambda s: s["answers"][0].update(technique="cubic-hermite-interpolation"), "it was not suggested"),
    (lambda s: s["answers"][0].update(note="x"), "has an unknown key note"),
    (lambda s: s.pop("answers"), "answers none of the 4 suggestions"),
    (lambda s: s["suggestions"].update(tolerance="declined"), "the answer to tolerance: declined, and gives no reason"),
    (lambda s: s["suggestions"].pop("tolerance"), "the suggestion tolerance is not answered"),
    (lambda s: s["suggestions"].update(grid="taken"), "grid is answered and was not suggested"),
])
def test_a_deliberate_error_in_the_answers_is_caught(change, found):
    suggested = {"tolerance": 0.001, "techniques": SOUND}
    settings = {"suggestions": {"tolerance": "taken"}, "answers": _answers("taken", "taken", "taken", "taken")}
    change(settings)
    problems = techniques.answer_problems(settings, suggested)
    assert any(found in p for p in problems), problems


# The runner, on the tiny model of test_measure.py, with a stand-in toolkit that answers suggestions in the database's
# names: each one taken, or with the outcome in STUB_OUTCOME and no reason.
ANSWERING_SOLVER = textwrap.dedent('''
    import argparse, json, os
    from pathlib import Path
    import yaml
    from wg1core import canonical
    ap = argparse.ArgumentParser()
    ap.add_argument("member"); ap.add_argument("--out", required=True); ap.add_argument("--suggest", required=True)
    ap.add_argument("--request", required=True)
    a = ap.parse_args()
    member, request = canonical.load_strict(Path(a.member).read_text()), canonical.load_strict(Path(a.request).read_text())
    suggested = yaml.safe_load(Path(a.suggest).read_text())["suggested"]
    tolerance = suggested.get("tolerance", 0.01)
    out = Path(a.out)
    solution = {"toolkit": {"name": "stub", "version": "0.0"}, "parameter_file_sha256": canonical.model_hash(member),
                "request_file_sha256": canonical.model_hash(request),
                "types": [{"rule": {"kind": "linear", "m": [1.0, 2.0], "c": [0.5 * member["beta"], 0.75 * member["beta"]]},
                           "own": {"kink": 1.25 + tolerance + member["beta"] / 100}}]}
    (out / "solution.json").write_text(json.dumps(solution))
    (out / "methods.yaml").write_text("policy: egm\\n")
    outcome = os.environ.get("STUB_OUTCOME", "taken")
    answers = [{"at": s["at"], "technique": s["technique"], "outcome": outcome} for s in suggested.get("techniques", [])]
    terms = {k: "taken" for k in suggested if k != "techniques"}
    (out / "settings.yaml").write_text(yaml.safe_dump({"settings": {"tolerance": tolerance}, "suggestions": terms,
                                                        "answers": answers}))
''')


def answering(tmp_path: Path, **experiment) -> dict:
    model = make_measured(tmp_path)
    (model["root"] / "harness" / "stub_solver.py").write_text(ANSWERING_SOLVER)
    exp = yaml.safe_load(model["experiment"].read_text())
    exp["suggestions"]["low"]["techniques"] = SOUND
    exp.update(experiment)
    model["experiment"].write_text(yaml.safe_dump(exp, sort_keys=False, allow_unicode=True))
    git(model["root"], "add", "-A")
    git(model["root"], "commit", "-q", "-m", "a stub that answers suggestions in the database's names")
    return model


def test_suggestions_in_the_database_s_names_reach_the_adapter_and_its_answers_are_recorded_sound(tmp_path):
    model = answering(tmp_path)
    assert run(model, "--levels", "low") == 0
    d = folder(model)
    given = yaml.safe_load((d / "suggestions.yaml").read_text())
    assert given["suggested"]["techniques"] == SOUND and given["suggested"]["tolerance"] == 0.0001
    assert read(d / "job.json")["solve"]["answers"] == {"verdict": "sound"}


def test_an_unsound_answer_is_recorded_and_fails_no_job(tmp_path, monkeypatch):
    model = answering(tmp_path)
    monkeypatch.setenv("STUB_OUTCOME", "declined")
    assert run(model, "--levels", "low") == 0
    assert [j["status"] for j in manifest(model)["jobs"]] == ["ok", "ok"]
    verdict = read(folder(model) / "job.json")["solve"]["answers"]
    assert verdict["verdict"] == "unsound" and len(verdict["problems"]) == len(SOUND)
    assert all("declined, and gives no reason" in p for p in verdict["problems"])


def test_suggestions_withheld_from_an_entry_give_it_nothing(tmp_path):
    model = answering(tmp_path, suggestions_to={"except": ["stub"]})
    assert run(model, "--levels", "low") == 0
    d = folder(model)
    assert yaml.safe_load((d / "suggestions.yaml").read_text()) == {"level": "low", "suggested": {}}
    assert "answers" not in read(d / "job.json")["solve"]


def test_suggestions_given_to_a_named_entry_reach_it(tmp_path):
    model = answering(tmp_path, suggestions_to={"entries": ["stub"]})
    assert run(model, "--levels", "low") == 0
    assert yaml.safe_load((folder(model) / "suggestions.yaml").read_text())["suggested"]["techniques"] == SOUND


def test_suggestions_to_an_entry_the_registry_does_not_have_is_refused(tmp_path):
    model = answering(tmp_path, suggestions_to={"entries": ["nobody"]})
    with pytest.raises(SystemExit, match="names no toolkit of the registry file"):
        run(model, "--levels", "low")


def test_an_experiment_whose_suggestion_the_database_refuses_is_refused(tmp_path):
    model = answering(tmp_path)
    exp = yaml.safe_load(model["experiment"].read_text())
    exp["suggestions"]["low"]["techniques"] = [{"at": "x", "technique": "no-such-technique"}]
    model["experiment"].write_text(yaml.safe_dump(exp, sort_keys=False, allow_unicode=True))
    with pytest.raises(SystemExit, match="the suggestions at low: techniques\\[0\\]"):
        run(model, "--levels", "low")


def test_a_stand_in_is_a_continuous_representation_where_the_technique_imports_it():
    """From the core's 0.21.0, Gauss-Legendre quadrature in pieces takes the stand-in Jumpless(D), a distribution used
    in place of the stated one, as its representation; the weighted sum, which takes a discretization, does not; and
    a stand-in takes no numbers."""
    db = techniques.database()
    assert db["techniques"]["gauss-legendre-in-pieces"]["stand_ins"] == ["Jumpless"]
    assert techniques.suggestion_problems([{"at": "E_ψ_ξ", "technique": "gauss-legendre-in-pieces",
                                            "arguments": {"representation": "Jumpless(D)", "n": 8}}]) == []
    refused = techniques.suggestion_problems([{"at": "E_ψ_ξ", "technique": "weighted-sum",
                                               "arguments": {"representation": "Jumpless(D)"}}])
    assert len(refused) == 1 and "Jumpless" in refused[0]
    refused = techniques.suggestion_problems([{"at": "E_ψ_ξ", "technique": "gauss-legendre-in-pieces",
                                               "arguments": {"representation": "Jumpless(D, 3)"}}])
    assert len(refused) == 1 and "Jumpless(D)" in refused[0]


def test_an_interpolation_may_approach_a_limiting_line_above_its_last_point():
    """From the core's 0.21.0, `above` takes limiting-line, with the line's intercept and slope, real numbers."""
    for name in ("linear-interpolation", "cubic-hermite-interpolation"):
        line = {"above": "limiting-line", "intercept": -0.4, "slope": 0.04}
        assert techniques.suggestion_problems([{"at": "policy", "technique": name, "arguments": line}]) == []
        refused = techniques.suggestion_problems([{"at": "policy", "technique": name,
                                                   "arguments": {**line, "intercept": "b"}}])
        assert len(refused) == 1 and "finite number" in refused[0]


def test_the_check_knows_every_domain_of_the_database():
    """The check refuses every value of a domain it does not know, and says that the domain is unknown. The database's
    draft 5 added a domain, the real numbers, so each new draft is asked for this."""
    for name, technique in techniques.database()["techniques"].items():
        for argument, domain in technique["arguments"].items():
            said = techniques.value_problems(domain, object())
            assert said and not any("unknown domain" in p for p in said), (name, argument, domain)
