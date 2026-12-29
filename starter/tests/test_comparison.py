"""What a comparison holds itself to, whatever its model: the experiment holds as it is stored, a mistake in a toolkit's translation
would have been found, and what the toolkits are given in common is one and the same."""

import json
import shutil
from pathlib import Path

import pytest
import yaml
from wg1core import canonical, runner, trellis, trellis_experiment

HERE = Path(__file__).resolve().parents[1]
SAID, FOLDER = trellis_experiment.read(HERE / "experiment.yml")
COPIES = ("translation.py", "shared.py")                    # files that several adapters, or several executors, hold as copies of one
APART = {"executor"}                                       # a setting that each toolkit's adapters write for their own executor


def asked(experiment, capsys):
    code = runner.main(["trellis-experiment", str(experiment), "--json"])
    return code, json.loads(capsys.readouterr().out)


def one_percent_more(run, name):
    """A stored function one percent higher everywhere. The run's record is made to name the changed file, so that only the numbers can
    give it away."""
    solution = json.loads((run / trellis.SOLVED).read_text(encoding="utf-8"))
    for stage in (stage for period in solution["periods"] for stage in period["stages"].values() if name in stage["functions"]):
        for part in stage["functions"][name].get("each", [stage["functions"][name]]):
            part["y"] = [1.01 * y for y in part["y"]]
    (run / trellis.SOLVED).write_text(json.dumps(solution), encoding="utf-8")
    record = canonical.load_strict((run / trellis.RECORD).read_text(encoding="utf-8"), booleans=True)
    record["extensions"]["trellis"]["digests"]["results"][trellis.SOLVED] = trellis.sha256_file(run / trellis.SOLVED)
    (run / trellis.RECORD).write_text(yaml.safe_dump(record, allow_unicode=True, sort_keys=False), encoding="utf-8")


def test_the_experiment_holds_as_it_is_stored(capsys):
    code, answer = asked(HERE / "experiment.yml", capsys)
    assert code == 0, [r["wrong"] for r in answer["runs"] if r["wrong"]] + [x for x in answer["ladders"] + answer["pairs"] if x["holds"] is False]


@pytest.mark.parametrize("toolkit", SAID["solutions"])
def test_a_mistake_in_a_toolkit_s_translation_would_be_found(tmp_path, capsys, toolkit):
    """The first function that is compared, one percent too high in all of the toolkit's runs, as a wrong translation leaves it. Where
    this is not found, the toolkits' last steps still move them by that much: add points."""
    shutil.copytree(FOLDER, tmp_path / SAID["trellis"])
    shutil.copy(HERE / "experiment.yml", tmp_path)
    for (_, adapter), found in trellis_experiment.stored(tmp_path / SAID["trellis"]).items():
        if adapter in SAID["solutions"][toolkit]:
            one_percent_more(found[0][0], next(iter(SAID["compare"])))
    code, answer = asked(tmp_path / "experiment.yml", capsys)
    wrong = [w for r in answer["runs"] if r["toolkit"] == toolkit for w in r["wrong"]]
    assert code == 1 and not any("not the file" in w for w in wrong)
    assert wrong or any(p["holds"] is False for p in answer["pairs"] if toolkit in p["toolkits"])


@pytest.mark.parametrize("parameterization", SAID["parameterizations"])
def test_a_setting_that_every_toolkit_has_is_the_same_for_all(parameterization):
    """Such as the finite chain that stands in the place of the model's process: one chain, number for number."""
    given, held = {}, trellis_experiment.stored(FOLDER)
    for toolkit, adapters in SAID["solutions"].items():
        run = held[parameterization, adapters[-1]][0][0]
        rows = json.loads((run / trellis.PROBLEM).read_text(encoding="utf-8"))["attached"]
        given[toolkit] = {name: value for row in rows for name, value in row["settings"].items()}
    for name in set.intersection(*map(set, given.values())) - APART:
        assert len({json.dumps(settings[name], sort_keys=True) for settings in given.values()}) == 1, name


@pytest.mark.parametrize("name", COPIES)
def test_the_copies_of_a_file_are_the_same(name):
    for programs in ("adapters", "executors"):
        copies = {path: path.read_bytes() for path in (FOLDER / programs).glob(f"*/{name}")}
        assert len(set(copies.values())) <= 1, sorted(str(path.relative_to(FOLDER)) for path in copies)
