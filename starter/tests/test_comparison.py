"""What a comparison holds itself to, whatever its model, in each of its experiments: the toolkits give the same answer by what is stored, a
mistake in a toolkit's translation would have been found, every adapter has the prompt that it was made from, and what the toolkits are given
in common is one and the same."""

import contextlib
import functools
import io
import json
import shutil
from pathlib import Path

import pytest
import yaml
from wg1core import canonical, runner, trellis, trellis_experiment

HERE = Path(__file__).resolve().parents[1]
EXPERIMENTS = {path.parent.name: trellis_experiment.read(path.parent) for path in sorted(HERE.glob("experiments/*/experiment.yml"))}
COPIES = ("translation.py", "shared.py")                    # files that several adapters, or several executors, hold as copies of one
APART = {"routine", "executor"}                            # what each toolkit's adapters write for their own executor


@functools.cache
def asked(folder):
    """The exit status of the command on an experiment's stored runs, and what it says of them."""
    with contextlib.redirect_stdout(io.StringIO()) as printed:
        code = runner.main(["trellis-experiment", str(folder), "--json"])
    return code, json.loads(printed.getvalue())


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


@pytest.mark.parametrize("name", EXPERIMENTS)
def test_the_toolkits_give_the_same_answer_by_what_is_stored(name):
    """No verdict is no agreement: where the command says `?`, it says what is missing."""
    code, answer = asked(EXPERIMENTS[name].folder)
    assert code == 0, [r["wrong"] for r in answer["runs"] if r["wrong"]] + [x for x in answer["ladders"] + answer["pairs"] if x["holds"] is False]
    assert not [held["why_not"] for held in answer["judged"].values() if not held["by"]]
    assert not [x for x in answer["ladders"] + answer["pairs"] if not x["holds"]]


@pytest.mark.parametrize("name, ladder", [(name, ladder) for name, experiment in EXPERIMENTS.items() for ladder in experiment.ladders])
def test_a_mistake_in_a_toolkit_s_translation_would_be_found(tmp_path, name, ladder):
    """What the household chooses, one percent too high in all of the toolkit's runs, as a wrong translation leaves it. Where this is not
    found, the toolkits' limits are not known well enough to show it: add points."""
    experiment = EXPERIMENTS[name]
    choice = next(function for pair in asked(experiment.folder)[1]["pairs"] for function in pair["furthest"])
    for folder in (experiment.folder, experiment.model, experiment.executors):
        shutil.copytree(folder, tmp_path / folder.relative_to(HERE))
    changed = trellis_experiment.read(tmp_path / experiment.folder.relative_to(HERE))
    for run in changed.ladders[ladder]:
        one_percent_more(changed.place(trellis.SOLUTION, changed.start(changed.runs[run])), choice)
    code, answer = asked(changed.folder)
    wrong = [w for r in answer["runs"] if r["name"] in changed.ladders[ladder] for w in r["wrong"]]
    assert code == 1 and not any("not the file" in w for w in wrong)
    assert wrong or any(p["holds"] is False for p in answer["pairs"] if ladder in p["between"])


@pytest.mark.parametrize("adapter", sorted(HERE.glob("experiments/*/adapters/*/adapter.yml")), ids=lambda path: path.parent.name)
def test_an_adapter_has_the_prompt_that_it_was_made_from(adapter):
    assert str(yaml.safe_load(adapter.read_text(encoding="utf-8")).get("prompt") or "").strip()


@pytest.mark.parametrize("name", EXPERIMENTS)
def test_a_setting_that_every_toolkit_has_is_the_same_for_all(name):
    """Such as the finite chain that stands in the place of the model's process, to rounding, since each adapter can have made it itself."""
    experiment, given = EXPERIMENTS[name], {}
    for run in (experiment.runs[names[-1]] for names in experiment.ladders.values()):
        settings = trellis_experiment.settings_of(experiment.place(trellis.SOLUTION, experiment.start(run)))
        given.setdefault(run.parameterization, []).append(settings)
    for one, *others in given.values():
        for setting in set(one).intersection(*others) - APART:
            assert all(trellis_experiment.difference([one[setting]], [other[setting]]) < 1e-9 for other in others), setting


@pytest.mark.parametrize("name", COPIES)
def test_the_copies_of_a_file_are_the_same(name):
    for programs in (*HERE.glob("experiments/*/adapters"), HERE / "executors"):
        copies = {path: path.read_bytes() for path in programs.glob(f"*/{name}")}
        assert len(set(copies.values())) <= 1, sorted(str(path.relative_to(HERE)) for path in copies)
