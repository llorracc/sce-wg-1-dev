"""The starter, `starter/` at the top of this repository: its tests, in a copy to which a stand-in model, adapters and stored runs are
added. No docker is needed; that its scripts work on a real model is checked by hand."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml
from test_trellis_experiment import TRELLIS, a_run, rule, write

STARTER = Path(__file__).resolve().parents[2] / "starter"
ADAPTERS = ("one-100-points", "one-400-points", "other-100-points", "other-400-points")      # as its experiment.yml lists them


def its_tests_say(here, moved, nodes=("same", "same"), translation=("same", "same")):
    """What the starter's tests say of a comparison whose toolkits' last steps moved them by a share `moved`: those that fail, and how many
    pass."""
    shutil.copytree(STARTER, here)
    write(here / "trellis/trellis.yml", TRELLIS.replace("  p:", "  baseline:"))
    write(here / "trellis/executors/e/executor.py", "print()\n")
    for i, (adapter, factor) in enumerate(zip(ADAPTERS, (1 - moved, 1.0, 1 + moved, 1.0001))):
        write(here / f"trellis/adapters/{adapter}/adapter.yml", yaml.safe_dump({"name": adapter, "kind": "solution", "command": ["python"]}))
        write(here / f"trellis/adapters/{adapter}/translation.py", translation[i // 2])
        problem = {"attached": [{"settings": {"executor": adapter, "income_chain": nodes[i // 2], "points": i % 2}}]}
        a_run(here / "trellis", adapter, rule(factor, points=(0.5, 2.0, 50.0)), parameterization="baseline", problem=problem)
    said = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=here, capture_output=True, text=True).stdout
    failed = {re.sub(r".*::test_|\[.*| - .*", "", line) for line in said.splitlines() if line.startswith("FAILED")}
    return failed, int(re.search(r"(\d+) passed", said)[1])


def test_the_starter_s_tests_pass_on_a_comparison_and_find_what_is_wrong_with_one(tmp_path):
    assert its_tests_say(tmp_path / "right", 0.002) == (set(), 6)
    assert its_tests_say(tmp_path / "too-coarse", 0.03, nodes=("same", "other"), translation=("same", "other")) == (
        {"a_mistake_in_a_toolkit_s_translation_would_be_found", "a_setting_that_every_toolkit_has_is_the_same_for_all",
         "the_copies_of_a_file_are_the_same"}, 2)
