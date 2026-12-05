"""Deliberate errors in the new rows of draft 10: each put into a copy of the ontology's folder, whose generator and
tests are then run. An error is caught when the generator refuses it or a test fails."""
import shutil, subprocess, sys
from pathlib import Path
SRC = Path(sys.argv[1]); WORK = Path(sys.argv[2])
MUTATIONS = [
    ("the Gumbel's arguments in the other order", "source.yaml", 'head: Gumbel, arguments: [mu, s]', 'head: Gumbel, arguments: [s, mu]'),
    ("the Gumbel spelled TypeIExtremeValue in the own format", "source.yaml", '{spelling: "Gumbel(μ, s)", head: Gumbel', '{spelling: "TypeIExtremeValue(μ, s)", head: TypeIExtremeValue'),
    ("the kernel's state form writes the first point", "source.yaml", '{spelling: "MarkovChain(Π, points, x)", head: MarkovChain, arguments: [Pi, points, "points[i]"]}', '{spelling: "MarkovChain(Π, points, x)", head: MarkovChain, arguments: [Pi, points, "points[1]"]}'),
    ("the kernel spelled DiscreteMarkov", "source.yaml", 'ontology:\n            - {spelling: "MarkovChain(Π, points)", head: MarkovChain, arguments: [Pi, points]}', 'ontology:\n            - {spelling: "DiscreteMarkov(Π, points)", head: DiscreteMarkov, arguments: [Pi, points]}'),
    ("the kernel's arguments in the other order", "source.yaml", 'ontology:\n            - {spelling: "MarkovChain(Π, points)", head: MarkovChain, arguments: [Pi, points]}', 'ontology:\n            - {spelling: "MarkovChain(Π, points)", head: MarkovChain, arguments: [points, Pi]}'),
    ("the categorical lost", "source.yaml", '          ontology:\n            - {spelling: "Categorical((f₁, …, fₙ))", head: Categorical, arguments: [f]}\n', ''),
    ("the state named in an argument before the last", "source.yaml", '{spelling: "MarkovChain(Π, points, x)", head: MarkovChain, arguments: [Pi, points, "points[i]"]}', '{spelling: "MarkovChain(Π, points, x)", head: MarkovChain, arguments: [Pi, "points*i", "points[i]"]}'),
    ("a third form of the kernel", "source.yaml", '            - {spelling: "MarkovChain(Π, points, x)", head: MarkovChain, arguments: [Pi, points, "points[i]"]}\n', '            - {spelling: "MarkovChain(Π, points, x)", head: MarkovChain, arguments: [Pi, points, "points[i]"]}\n            - {spelling: "MarkovChain(Π, points, x, y)", head: MarkovChain, arguments: [Pi, points, "points[i]", "points[i]"]}\n'),
    ("the current point not checked against the points", "samples.py", '        if value not in entries:', '        if False:'),
    ("the identity without the current point", "samples.py", "            *([plain(point[STATE])] if STATE in point else [])]", "            ]"),
]
caught = 0
for label, path, old, new in MUTATIONS:
    base = (SRC / path).read_text(encoding="utf-8")
    assert base.count(old) == 1, (label, base.count(old))
    if old == new:
        print(f"SKIPPED (no change):     {label}"); continue
    if WORK.exists():
        shutil.rmtree(WORK)
    shutil.copytree(SRC, WORK, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    (WORK / path).write_text(base.replace(old, new), encoding="utf-8")
    gen = subprocess.run([sys.executable, "generate.py"], cwd=WORK, capture_output=True, text=True)
    if gen.returncode != 0:
        print(f"CAUGHT by the generator: {label}\n    {gen.stderr.strip()[:170]}"); caught += 1; continue
    smp = subprocess.run([sys.executable, "samples.py"], cwd=WORK, capture_output=True, text=True)
    if smp.returncode != 0:
        print(f"CAUGHT writing samples:  {label}\n    {(smp.stderr.strip().splitlines() or [''])[-1][:170]}"); caught += 1; continue
    test = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "test_ontology.py"], cwd=WORK, capture_output=True, text=True)
    failed = [l for l in test.stdout.splitlines() if l.startswith("FAILED")]
    if test.returncode != 0 and failed:
        print(f"CAUGHT by a test:        {label}\n    {failed[0][:150]}"); caught += 1
    else:
        print(f"NOT CAUGHT:              {label}\n    {test.stdout.strip().splitlines()[-1] if test.stdout.strip() else test.stderr[:200]}")
print(f"{caught} caught")
