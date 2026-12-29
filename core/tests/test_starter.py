"""The starter, `starter/` at the top of this repository: its tests, in a copy to which a stand-in model, adapters and stored runs are
added. No docker is needed; that its scripts work on a real model is checked by hand."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml
from test_stage_lines import HUGGETT, UTILITY, changed, held, line
from test_trellis_experiment import TRELLIS, a_run, an_executor, keeps, write

from wg1core import stage_lines

STARTER = Path(__file__).resolve().parents[2] / "starter"
EXPERIMENT = "experiments/the-model-solved-by-two-toolkits"
RUNS = {f"{toolkit}-{n}": (i, n) for i, toolkit in enumerate(("one", "other")) for n in (100, 200, 400)}                 # as its experiment.yml lists them
# Huggett's household, less patient, so that it is quickly solved
STAGE = held(changed(("lines", "worth"), line(f"{UTILITY}    return u(c) + β*V\n", ("V", "m", "e_d", "c"), ("V",), β=0.9, σ=1.5), HUGGETT))


def its_tests_say(here, off=0.0, chain=(0.5, 0.5), translation=("same", "same"), prompt="Make it. " * 100):
    """What the starter's tests say of two toolkits whose runs solve the household on 100, 200 and 400 points: those that fail, and how many
    pass. Each run chooses less than its solution by the share `off` and a half and a fourth of it, as a coarse one could."""
    stage, folder = stage_lines.stage_of(STAGE), here / EXPERIMENT
    shutil.copytree(STARTER, here)
    write(here / "model/trellis.yml", TRELLIS.replace("  p:", "  baseline:"))
    an_executor(here / "executors")
    write(folder / "stage-lines.json", json.dumps({"a problem": STAGE}))
    for run, (toolkit, count) in RUNS.items():
        adapter = f"{run}-points"
        said = {"name": adapter, "kind": "solution", "command": ["python"], "prompt": prompt}
        write(folder / f"adapters/{adapter}/adapter.yml", yaml.safe_dump(said))
        write(folder / f"adapters/{adapter}/translation.py", translation[toolkit])
        parts = [{"e_d": z, "form": "linear-interpolation", "x": m.tolist(), "y": ((1 - off * 100 / count) * c).tolist(), "below": "undefined", "above": "extend"}
                 for z, (m, c) in zip((0.1, 1.0), stage.solve(count, 20.0 + 10 * toolkit))]
        a_run(folder, run, {"coordinate": "m", "given": "e_d", "each": parts}, adapter, "baseline", problem={
            "periods": [{"stages": {"x": {}}, "stationary": {"s": "k", "e_s": "e_k"}}],
            "attached": [{"handler": run, "settings": {"executor": adapter, "income_chain": [chain[toolkit], 1 - chain[toolkit]], "points": count}}]})
    keeps(folder, "solution")
    said = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=here, capture_output=True, text=True).stdout
    failed = {re.sub(r".*::test_|\[.*| - .*", "", line) for line in said.splitlines() if line.startswith("FAILED")}
    return failed, int(re.search(r"(\d+) passed", said)[1])


def test_the_starter_s_tests_pass_on_a_comparison_and_find_what_is_wrong_with_one(tmp_path):
    assert its_tests_say(tmp_path / "right", chain=(0.5, 0.5 + 1e-15)) == (set(), 12)      # a chain that each made is the same to rounding
    assert its_tests_say(tmp_path / "too-coarse", 0.04, chain=(0.5, 0.5 + 1e-6), translation=("same", "other"), prompt=" ") == (
        {"a_mistake_in_a_toolkit_s_translation_would_be_found", "a_setting_that_every_toolkit_has_is_the_same_for_all",
         "the_copies_of_a_file_are_the_same", "an_adapter_has_the_prompt_that_it_was_made_from"}, 2)
