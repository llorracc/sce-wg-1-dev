"""What an experiment keeps so that its runs can be brought back (trellis_kept.py): what can be checked without docker. A stand-in for docker
builds nothing and has an executor write what the test says; that a real run comes back is checked by hand."""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from test_trellis_experiment import EXECUTOR, FOUND, a_run, alone, an_executor, asked, of, write
from test_trellis_experiment import folder, judge, solving, stored, the_check  # fixtures; the_check and judge stand in for the theory

from wg1core import records, runner, trellis, trellis_experiment, trellis_kept as kept


def executor(tmp_path, dockerfile, kind="solution"):
    """The folder of an executor with this Dockerfile, named e, or s where it simulates."""
    an_executor(tmp_path / "executors", kind, dockerfile)
    return tmp_path / "executors" / EXECUTOR[kind]


# The Dockerfile ----------------------------------------------------------------------------------------------------------

def test_an_instruction_is_its_words_and_its_lines_and_goes_on_after_a_backslash():
    text = "FROM a\n\n# A comment.\nRUN x \\\n  # one within\n  && y \\ \n\n  z\nCOPY a b"
    assert [(words, len(lines)) for words, lines in kept.instructions(text)] == [
        (["FROM", "a"], 1), ([], 1), ([], 1), (["RUN", "x", "&&", "y", "z"], 5), (["COPY", "a", "b"], 1)]


def test_a_stage_is_the_executor_s_own_dockerfile_with_its_files_from_the_copy_and_the_command_of_a_run(tmp_path):
    own = ("FROM --platform=linux/amd64 python:3.12@sha256:ab as base\n\n# A program from another image.\nCOPY --from=tools:1 /uv /bin/\nARG X=1\n"
           "RUN a && \\\n    b\nWORKDIR /opt\nCOPY --chown=1:1 pyproject.toml \\\n    uv.lock ./\nADD https://example.org/x.tar data /opt/\ncopy . .\n"
           "ENTRYPOINT [\"tini\"]\nCMD [\"python\", \"executor.py\", \"--help\"]\n\n")
    assert kept.stage("e", executor(tmp_path, own), {"2"}) == (
        "FROM --platform=linux/amd64 python:3.12@sha256:ab AS e\n\n# A program from another image.\nCOPY --from=tools:1 /uv /bin/\nARG X=1\n"
        "RUN a && \\\n    b\nWORKDIR /opt\nCOPY --chown=1:1 executors/e/pyproject.toml \\\n     executors/e/uv.lock ./\n"
        "ADD https://example.org/x.tar \\\n     executors/e/data /opt/\nCOPY executors/e/. .\nENTRYPOINT [\"tini\"]\n\n"
        "# The executor where a run has it, the variables that a run sets, and the command with which it starts.\nCOPY executors/e/ /executor/\n"
        "ENV OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 HOME=/tmp NUMBA_CACHE_DIR=/tmp/numba MPLCONFIGDIR=/tmp/mpl\n"
        "CMD [\"python\", \"/executor/executor.py\", \"--problem\", \"/out/problem.json\", \"--out\", \"/out\"]\n")
    last = kept.stage("s", executor(tmp_path, "FROM a\n", "simulation")).splitlines()[-1]
    words = trellis.program(tmp_path, "executor", "s", trellis.SIMULATION, "/executor").words                   # as a run's container is given them
    assert json.loads(last.removeprefix("CMD ")) == words + ["--problem", "/out/problem.json", "--out", "/out", "--solution", "/solution"]


def test_an_image_has_the_variables_of_a_run_s_container_even_where_the_executor_sets_another(tmp_path):
    lines = kept.stage("e", executor(tmp_path, "FROM a\nENV OMP_NUM_THREADS=1\n"), {"4"}).splitlines()
    words = trellis.container("a-run", "an-image", [], [], {"cpus": 2.0, "threads": 4})
    given = [value for word, value in zip(words, words[1:]) if word == "--env"]
    assert [line.split()[1:] for line in lines if line.startswith("ENV")] == [["OMP_NUM_THREADS=1"], given] and "OMP_NUM_THREADS=4" in given


def test_a_stage_sets_the_number_of_threads_that_its_runs_had_and_says_so_where_they_differ(stored):
    """Since the last digits can depend on it."""
    def had(run, number):
        record = yaml.safe_load((run / "record.yml").read_text(encoding="utf-8"))
        record["steps"]["executor"]["conditions"]["thread_variables"] = dict.fromkeys(trellis.THREAD_VARIABLES, number)
        write(run / "record.yml", yaml.safe_dump(record, allow_unicode=True, sort_keys=False))

    runs, others = sorted(stored.glob("runs/*/*")), "HOME=/tmp NUMBA_CACHE_DIR=/tmp/numba MPLCONFIGDIR=/tmp/mpl"
    for run in runs:
        had(run, "8" if run.name == "simulation" else "1")
    of_e, of_s = kept.dockerfile(stored, runs).split("\nFROM ")[1:]
    assert f"\nENV OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 {others}\n" in of_e and " MKL_NUM_THREADS=8 " in of_s and "Its runs" not in of_e + of_s
    write(stored / "Dockerfile", kept.dockerfile(stored, runs))
    assert kept.lacking(stored, runs) == []
    had(runs[-1], "16")
    of_e = kept.dockerfile(stored, runs).split("\nFROM ")[1]
    assert f"\nENV {others}\n" in of_e and "\n# Its runs had 1 or 16 threads, so no number is set here. " in of_e
    assert kept.lacking(stored, runs) == ["its Dockerfile is not what the executors and the runs beside it give: --bellman writes it anew"]


@pytest.mark.parametrize("own, what", [
    ("FROM a AS x\nFROM b\n", "a second stage"), ("ARG V=1\nFROM a:$V\n", "an instruction, ARG, before its FROM"),
    ("# syntax=docker/dockerfile:1\nFROM a\n", "a line for Docker's parser at its top"), ("#escape=`\nFROM a\n", "a line for Docker's parser at its top"),
    ("FROM a\nRUN <<EOF\nx\nEOF\n", "a here-document"), ("FROM a\nCOPY <<-\"EOF\" /x\nx\nEOF\n", "a here-document"),
    ("FROM a\nRUN --mount=type=bind,target=/x make\n", "a RUN with --mount=type=bind,target=/x"), ("FROM a\nCOPY --parents a/b /x/\n", "a COPY with --parents"),
    ("FROM a\nCOPY [\"a b\", \"/x/\"]\n", "a COPY whose files stand in brackets")])
def test_a_dockerfile_that_cannot_stand_in_one_of_several_stages_is_refused(tmp_path, own, what):
    with pytest.raises(kept.NotJoined, match=re.escape(f"the Dockerfile of the executor e has {what}, which can't stand in one stage of several")):
        kept.stage("e", executor(tmp_path, own))


def test_what_only_looks_like_one_of_these_is_not_refused(tmp_path):
    kept.stage("e", executor(tmp_path, "# A syntax of its own.\nFROM a\nRUN --mount=type=cache,target=/c echo $((1<<2)) && cat <<<x\nCOPY --link a /x\n"))


def test_an_executor_is_refused_with_what_it_lacks_or_what_holds_for_a_whole_build(tmp_path):
    here = executor(tmp_path, "FROM a\n")
    write(here / ".dockerignore", "x")
    with pytest.raises(kept.NotJoined, match="a .dockerignore beside it"):
        kept.stage("e", here)
    write(here / "executor.yml", "name: e\n")
    with pytest.raises(kept.NotJoined, match="the executor e has no Dockerfile, or no executor.yml that states its kind and its command"):
        kept.stage("e", here)


# What is kept ------------------------------------------------------------------------------------------------------------

def committed(root):
    """Commits everything in the repository, and gives its state as a record has it."""
    write(root / ".gitignore", "__pycache__/\n")
    for words in ("add -A", "-c user.name=t -c user.email=t@example.org commit -q --allow-empty -m t"):
        subprocess.run(["git", *words.split()], cwd=root, check=True)
    return trellis.repository(root)


def made_at(run, state):
    """Has the record of a stored run name this state of its repository."""
    record = yaml.safe_load((run / "record.yml").read_text(encoding="utf-8"))
    for block in record["steps"].values():
        block["repository"] = dict(state)
    write(run / "record.yml", yaml.safe_dump(record, allow_unicode=True, sort_keys=False))


def test_the_command_keeps_each_executor_as_it_ran_and_writes_the_dockerfile(folder, solving, capsys):
    """With its hidden files, which docker copies and the record's hash is of too, and without a file that git ignores."""
    root = folder.parents[1]
    write(root / "executors/e/__pycache__/executor.pyc", "of this machine")
    committed(root)
    said = alone("one-1", "by-panel")
    code, answer = asked(folder, capsys, said, bellman="a checkout")
    assert code == 0 and answer["kept"] == ["e", "s"] and answer["lacking"] == []
    assert sorted(p.name for p in (folder / "executors/e").iterdir()) == [".python-version", "Dockerfile", "executor.py", "executor.yml"]
    text = (folder / "Dockerfile").read_text(encoding="utf-8")
    assert text == kept.dockerfile(folder, sorted(folder.glob("runs/*/*"))) and "the experiment two-ways back" in text
    assert re.findall(r"^FROM .* AS (.*)$", text, re.MULTILINE) == ["e", "s"]
    printed = asked(folder, capsys, said, json=False)[1]
    assert "\nWhat brings a run back from its problem.json alone is kept beside it: Dockerfile, and in executors/ each executor as it ran, e, s." in printed


def test_a_run_that_failed_keeps_no_executor(folder, solving, capsys):
    """So one that is repaired, and makes the run again, is the first that is kept."""
    solving.factors["one-few"] = None
    code, answer = asked(folder, capsys, alone("one-1"), bellman="a checkout")
    assert code == 1 and answer["kept"] == answer["lacking"] == [] and not (folder / "Dockerfile").exists()
    solving.factors["one-few"] = 1.0
    shutil.rmtree(folder / "runs/one-1")
    write(folder.parents[1] / "executors/e/executor.py", "print('repaired')\n")
    assert asked(folder, capsys, alone("one-1"), bellman="a checkout")[0] == 0
    assert (folder / "executors/e/executor.py").read_text(encoding="utf-8") == "print('repaired')\n"


def test_the_runs_are_held_to_the_kept_executor_when_the_repository_s_moves_on_and_a_further_run_is_refused(folder, solving, capsys):
    assert asked(folder, capsys, alone("one-1"), bellman="a checkout")[0] == 0
    write(folder.parents[1] / "executors/e/.python-version", "3.13\n")
    assert asked(folder, capsys, alone("one-1"), bellman="a checkout")[0] == 0 and len(solving.given) == 1
    with pytest.raises(SystemExit, match="executors/e is not the executor that this experiment keeps, .*two-ways/executors/e, which made its other runs"):
        asked(folder, capsys, alone("one-1", "one-2"), bellman="a checkout")
    assert len(solving.given) == 1 and not (folder / "runs/one-2").exists()
    write(folder.parents[1] / "executors/e/.python-version", "3.12\n")
    assert asked(folder, capsys, alone("one-1", "one-2"), bellman="a checkout")[0] == 0


def test_a_new_run_is_made_by_the_repository_s_executor_and_a_stored_one_is_made_again_by_the_kept_one(folder, solving, monkeypatch, capsys, tmp_path):
    """So a record names the executor where every experiment has it from."""
    solve, places = trellis.cmd_trellis_solve, []
    monkeypatch.setattr(trellis, "cmd_trellis_solve", lambda args: places.append((args.trellis / "executors/e").resolve()) or solve(args))
    asked(folder, capsys, alone("one-1"), bellman="a checkout")
    asked(folder, capsys, alone("one-1", "one-2"), bellman="a checkout")
    asked(folder, capsys, alone("one-1"), bellman="a checkout", again=tmp_path / "again")
    assert places == [folder.parents[1] / "executors/e"] * 2 + [folder / "executors/e"]


@pytest.mark.parametrize("own, what", [("FROM a\nFROM b\n", "has a second stage"), (None, "it holds no Dockerfile")])
def test_an_executor_that_could_not_be_kept_makes_no_run(folder, solving, capsys, own, what):
    path = folder.parents[1] / "executors/s/Dockerfile"
    write(path, own) if own else path.unlink()
    with pytest.raises(SystemExit, match=what):
        asked(folder, capsys, alone("one-1", "by-panel"), bellman="a checkout")
    assert solving.given == []                                                               # nor does the one that could


def test_an_adapter_that_names_no_executor_or_one_of_the_other_kind_is_refused_before_a_run(folder, solving, capsys):
    said = {"name": "one-more", "kind": "solution", "command": ["python"]}
    for change, what in (({}, "names no executor"), ({"executor": "s"}, "whose kind is 'solution'"), ({"executor": "e", "toolkit": "t"}, "is for the toolkit 't'")):
        write(folder / "adapters/one-more/adapter.yml", yaml.safe_dump({**said, **change}))
        with pytest.raises(SystemExit, match=what):
            asked(folder, capsys, alone("one-1", "one-2"), bellman="a checkout")
    assert solving.given == []


def test_a_copy_that_is_gone_is_taken_again_from_the_tree_that_ran_or_from_the_present_one(folder, solving, capsys):
    root = folder.parents[1]
    made_at(a_run(folder, "one-1"), committed(root))
    write(root / "executors/e/executor.py", "print('another')\n")
    committed(root)
    code, answer = asked(folder, capsys, alone("one-1"))
    assert code == 1 and answer["lacking"] == ["the folder holds no executors/e, a copy of the executor that made runs of it"]
    assert "\n- FAILS: the folder holds no executors/e, " in asked(folder, capsys, alone("one-1"), json=False)[1]
    assert asked(folder, capsys, alone("one-1"), bellman="a checkout")[0] == 0
    assert (folder / "executors/e/executor.py").read_text(encoding="utf-8") == "print()\n"
    shutil.rmtree(folder / "executors")
    made_at(folder / "runs/one-1/solution", {"remote": "https://example.org/x", "commit": "a" * 40, "dirty": False})    # git has it no longer
    assert asked(folder, capsys, alone("one-1"), bellman="a checkout")[1]["lacking"] and not (folder / "executors").exists()
    write(root / "executors/e/executor.py", "print()\n")
    assert asked(folder, capsys, alone("one-1"), bellman="a checkout")[0] == 0


@pytest.mark.parametrize("what, wrong, lacking", [
    (lambda f: write(f / "executors/e/executor.py", "print('changed')\n"), ["one-1"], None), (lambda f: write(f / "executors/e/.python-version", "3.13\n"), ["one-1"], None),
    (lambda f: write(f / "executors/e/more.py", ""), ["one-1"], None), (lambda f: (f / "executors/e/executor.py").chmod(0o755), ["one-1"], None),
    (lambda f: write(f / "executors/e/__pycache__/executor.pyc", ""), [], None), (lambda f: write(f / "executors/e/Dockerfile", "FROM a\nFROM b\n"), ["one-1"], "has a second stage"),
    (lambda f: (f / "Dockerfile").unlink(), [], "the folder holds no Dockerfile"),
    (lambda f: write(f / "Dockerfile", (f / "Dockerfile").read_text(encoding="utf-8").replace("AS e", "AS e\nRUN pip install x")), [], "its Dockerfile is not what"),
    (lambda f: write(f / "Dockerfile", (f / "Dockerfile").read_text(encoding="utf-8").replace("# ", "# In other words: ")), [], None)])
def test_a_change_to_what_is_kept_is_found(stored, capsys, what, wrong, lacking):
    """In a copy, any file but what python leaves there; in the Dockerfile, any instruction."""
    said = alone("one-1")
    assert asked(stored, capsys, said)[0] == 0
    what(stored)
    code, answer = asked(stored, capsys, said)
    assert code == int(bool(wrong or lacking)) and [r["name"] for r in answer["runs"] if r["wrong"]] == wrong and len(answer["lacking"]) == int(bool(lacking))
    assert not wrong or of(answer, "one-1") == ["its executor has changed since the run"]
    assert not lacking or lacking in answer["lacking"][0]


def test_a_stored_run_that_the_table_no_longer_has_can_still_be_brought_back(stored, solving, capsys):
    """So the executor of it is kept too."""
    shutil.rmtree(stored / "executors")
    code, answer = asked(stored, capsys, alone("one-1"))
    assert code == 1 and [line.split(",")[0] for line in answer["lacking"]] == [f"the folder holds no executors/{name}" for name in "es"]
    assert asked(stored, capsys, alone("one-1"), bellman="a checkout")[0] == 0 and (stored / "executors/s").is_dir()


def test_the_command_does_not_write_over_a_copy_that_was_changed(stored, solving, capsys):
    """It says so, and git has what the copy was."""
    write(stored / "executors/e/executor.py", "print('changed')\n")
    assert asked(stored, capsys, alone("one-1"), bellman="a checkout")[0] == 1
    assert (stored / "executors/e/executor.py").read_text(encoding="utf-8") == "print('changed')\n"


# Back again --------------------------------------------------------------------------------------------------------------

@pytest.fixture
def docker(monkeypatch):
    """A stand-in for docker. It keeps what it was asked to build and to start, and has each executor write what the stored run holds, as
    changed by `change[<the run>/<its kind>]`, a function of the bytes of its result."""
    held = SimpleNamespace(built=[], started=[], change={}, builds=0, runs=[])

    def build(words, log, cwd=None):
        held.built.append(words)
        log.write("a step\nERROR: no such package\n\n")
        return held.builds

    def execute(command, threads, context, log, name):
        mounts = dict(re.search(r"source=(.*),target=([^,]*)", word).groups()[::-1] for word in command if word.startswith("type=bind"))
        out = Path(mounts["/out"])
        run = next(run for run in held.runs if (run / "problem.json").read_bytes() == (out / "problem.json").read_bytes())
        held.started.append((f"{run.parent.name}/{run.name}", sorted(mounts), threads, command[command.index("--cpus") + 1], command[-1], [*out.iterdir()]))
        change = held.change.get(f"{run.parent.name}/{run.name}", lambda text: text)
        log.write_text("a line\nrefused: a reason\n", encoding="utf-8")
        for result in ("solution.json", "simulation.json"):
            if (run / result).is_file():
                text = change((run / result).read_text(encoding="utf-8"))
                if text is None:
                    return 1, "exited", None, {}
                write(out / result, text)
        write(out / "report.yml", "seconds: another\n")
        return 0, "exited", None, {}
    monkeypatch.setattr(trellis, "docker_build", build)
    monkeypatch.setattr(runner, "execute", execute)
    monkeypatch.setattr(records, "docker_runtime", lambda: "docker 1")
    return held


def back(folder, capsys, docker, **given):
    """The exit status of --bring-back, and its rows by the name of the run and its kind."""
    docker.runs = [run for run in folder.glob("runs/*/*") if (run / "problem.json").is_file()]
    args = {"experiment": folder, "bring_back": True, "bellman": None, "again": None, "json": True, **given}
    code = trellis_experiment.command(SimpleNamespace(**args))
    printed = capsys.readouterr().out
    return code, {f"{row['run']}/{row['kind']}": row for row in json.loads(printed)} if args["json"] else printed


WHERE = "periods/0/stages/x/functions/c[~]/each/0"                # of the first list of numbers in a result


def factor(by):
    """A change of a result: its first list of numbers, `by` times what it was."""
    def change(text):
        held = json.loads(text)
        part = held["periods"][0]["stages"]["x"]["functions"]["c[~]"]["each"][0]
        part["y"] = [by * y for y in part["y"]]
        return json.dumps(held)
    return change


def test_each_stored_run_comes_back_with_the_table_the_adapters_and_the_model_gone(stored, docker, capsys):
    root = stored.parents[1]
    for path in (stored / "adapters", root / "model", root / "executors"):
        shutil.rmtree(path)
    assert not (stored / "experiment.yml").exists()
    code, rows = back(stored, capsys, docker)
    assert code == 0 and [*rows] == [*(f"{name}/solution" for name in sorted(FOUND)), "by-grid/simulation", "by-panel/simulation"]
    assert all(row["same"] == [f"{row['kind']}.json"] and row["other"] == ["report.yml"] and row["apart"] is None and row["wrong"] is None for row in rows.values())
    assert {words[1] for words in docker.built} == {"e", "s"} and {words[-1] for words in docker.built} == {str(stored)}
    name, mounts, threads, cpus, image, there = docker.started[-1]
    assert name.startswith("by-") and mounts == ["/out", "/solution"] and [p.name for p in there] == ["problem.json"] and image == docker.built[-1][3]
    assert docker.started[0][1] == ["/out"] and docker.started[0][-2] == docker.built[0][3]                 # the image's own command, and no word after it
    printed = back(stored, capsys, docker, json=False)[1]
    assert "- one-1/solution came back from its problem.json by e: byte for byte, solution.json; with other bytes, report.yml\n" in printed


@pytest.mark.parametrize("one, other, by, at", [
    ({"above": {"gap": 2.5, "decay": 0.004}}, {"above": {"gap": 2.5, "decay": 0.004 * (1 + 1e-12)}}, 1e-12, "above/decay"),  # a number, by its own size
    ({"x": [0.0, 1.0, 20.0], "n": 3}, {"x": [0.0, 1.0 + 2e-9, 20.0], "n": 3}, 1e-10, "x"),                     # a list, by its largest number
    ({"each": [{"y": [1, 2]}, {"y": [1, 2], "k": 4.0}]}, {"each": [{"y": [1, 2]}, {"y": [1, 2], "k": 5}]}, 0.2, "each/1/k"),
    ({"a": [1.0], "time": 3000}, {"a": [1.5], "time": 3001}, math.inf, "time"),                                # a count is the same or another
    ({"a": [1.0, 2.0], "b": 1.0}, {"a": [1.0, math.nan], "b": 1.5}, math.inf, "a/1"), ({"a": 1.0, "b": 1.0}, {"a": 1.5, "b": math.inf}, math.inf, "b"),
    ({"a": 1e-9, "b": [1.0]}, {"a": -1e-9, "b": [1.0]}, 2.0, "a"), ({"a": 0.0, "b": 1.0}, {"a": 1e-300, "b": 1.0}, 1.0, "a"),
    ({"a": 1, "b": [], "c": {}, "d": None, "e": [None, 0]}, {"a": 1.0, "b": [], "c": {}, "d": None, "e": [None, 0]}, 0.0, None),
    ({"a": {"b": 1.0}}, {"a": {"c": 1.0}}, math.inf, "a"), ({"a": "extend"}, {"a": "undefined"}, math.inf, "a"), ({"a": [1, 2]}, {"a": [1]}, math.inf, "a"),
    ({"a": [1.0]}, {"a": 1.0}, math.inf, "a"), ({"a": 1.0}, {"a": None}, math.inf, "a"), ({"a": 1.0}, {"a": {"b": 1.0}}, math.inf, "a"),
    ({"a": [1.0, 2.0], "b": "x"}, {"a": [1.0, 2.1], "b": "y"}, math.inf, "b"), ([[1.0], [2.0]], [[1.0], [2.2]], 0.2 / 2.2, "1"), ([1.0], [1.0, 2.0], math.inf, "")])
def test_how_far_apart_two_results_are_and_where(one, other, by, at):
    for pair in ((one, other), (other, one)):
        assert kept.furthest(*pair) == (pytest.approx(by, rel=1e-3) if 0 < by < math.inf else by, at)
        assert kept.difference(*pair) == kept.furthest(*pair)[0]


@pytest.mark.parametrize("change, apart, wrong, words", [
    (lambda text: text + "\n", 0.0, None, "its numbers the same; with other bytes, "),
    (factor(1 + 1e-9), 1e-9, None, f"its numbers within 1.0e-09, the furthest in {WHERE}/y, where 1.0e-06 is allowed; "),
    (factor(1 + 1e-4), 1e-4, f"its numbers came back within 1.0e-04, the furthest in {WHERE}/y, and 1.0e-06 is allowed", "FAILS: its numbers came back"),
    (lambda text: text.replace("extend", "undefined"), None, f"its result is another, in {WHERE}/above", "FAILS: its result is another"),
    (lambda text: None, None, "its executor did not end cleanly (exited, exit code 1): refused: a reason", "FAILS: its executor did not end cleanly")])
def test_what_does_not_come_back_byte_for_byte_is_held_to_the_tolerance_of_the_run_s_own_test(stored, docker, capsys, change, apart, wrong, words):
    docker.change["one-1/solution"] = change
    code, rows = back(stored, capsys, docker)
    row = rows.pop("one-1/solution")
    assert code == int(wrong is not None) and row["wrong"] == wrong and not any(r["wrong"] for r in rows.values())
    assert row["apart"] == (pytest.approx(apart, rel=1e-3) if apart else apart) and words in back(stored, capsys, docker, json=False)[1]
    assert (row["at"] is None) == (not apart and "another" not in (wrong or ""))


def test_a_run_that_was_asked_no_test_of_convergence_comes_back_byte_for_byte_or_fails(stored, docker, capsys):
    path = stored / "runs/one-1/solution/record.yml"
    record = yaml.safe_load(path.read_text(encoding="utf-8"))
    del record["extensions"]["trellis"]["convergence"]
    write(path, yaml.safe_dump(record, allow_unicode=True))
    assert back(stored, capsys, docker)[0] == 0
    docker.change["one-1/solution"] = factor(1 + 1e-15)
    assert "no test of convergence says how much is allowed" in back(stored, capsys, docker)[1]["one-1/solution"]["wrong"]


@pytest.mark.parametrize("what, runs, wrong", [
    (lambda f: shutil.rmtree(f / "runs/one-3"), ["by-grid/simulation", "by-panel/simulation"], "the solution that it started from, that of one-3, is not stored"),
    (lambda f: write(f / "runs/one-3/solution/solution.json", "{}"), ["by-grid/simulation", "by-panel/simulation"], "the solution that it started from, that of one-3, is not stored"),
    (lambda f: shutil.rmtree(f / "executors/s"), ["by-grid/simulation", "by-panel/simulation"], "the folder holds no executors/s that is the executor that made it"),
    (lambda f: write(f / "executors/s/.python-version", "3.13\n"), ["by-grid/simulation", "by-panel/simulation"], "the folder holds no executors/s that is the executor that made it"),
    (lambda f: a_run(f, "one-1", failed="a debt"), ["one-1/solution"], "its record names no executor that ended cleanly"),
    (lambda f: (f / "runs/one-1/solution/record.yml").unlink(), ["one-1/solution"], "its record names no executor that ended cleanly")])
def test_a_run_that_cannot_be_started_fails_alone(stored, docker, capsys, what, runs, wrong):
    what(stored)
    code, rows = back(stored, capsys, docker)
    if (stored / "runs/one-3").is_dir() and (stored / "runs/one-3/solution/solution.json").read_text(encoding="utf-8") == "{}":
        rows.pop("one-3/solution")
    assert code == 1 and [name for name, row in rows.items() if row["wrong"]] == runs and {rows[name]["wrong"] for name in runs} == {wrong}


def test_an_image_that_does_not_build_is_said_with_docker_s_last_words(stored, docker, capsys):
    docker.builds = 1
    code, rows = back(stored, capsys, docker)
    assert code == 1 and rows["one-1/solution"]["wrong"] == "the stage e of its Dockerfile did not build: ERROR: no such package" and docker.started == []


def test_what_there_is_not_to_bring_back_is_said(folder, docker, capsys, monkeypatch):
    with pytest.raises(SystemExit, match="no run is stored"):
        back(folder, capsys, docker)
    a_run(folder, "one-1")
    with pytest.raises(SystemExit, match="it holds no Dockerfile. `wg1core trellis-experiment` with --bellman writes it"):
        back(folder, capsys, docker)
    for given in ({"bellman": "a checkout"}, {"again": "there"}):
        with pytest.raises(SystemExit, match="takes neither --bellman nor --again"):
            back(folder, capsys, docker, **given)
    monkeypatch.setattr(records, "docker_runtime", lambda: None)
    with pytest.raises(SystemExit, match="docker does not answer"):
        back(folder, capsys, docker)
