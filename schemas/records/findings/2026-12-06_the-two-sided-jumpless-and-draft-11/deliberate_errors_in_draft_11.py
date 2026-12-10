"""Deliberate errors in draft 11's equiprobable discretization, its recorded limit, the jumpless family's new boundary
and the code that reads them: each put into a copy of the ontology's folder, whose generator and tests are then run.
An error is caught when the generator refuses it, writing the file of sample points fails, or a test fails.

    uv run --no-project --python 3.12 --with pyyaml --with jsonschema --with numpy --with rdflib --with pytest \
        python deliberate_errors_in_draft_11.py <ontology folder> <scratch folder>
"""
import shutil, subprocess, sys
from pathlib import Path

SRC = Path(sys.argv[1]); WORK = Path(sys.argv[2])
MUTATIONS = [  # (label, file, old, new)
    ("the intervals of probability 1/(n + 1), not 1/n", "test_ontology.py",
     "a, b = (mid, b) if cdf(mid) < i / n else (a, mid)", "a, b = (mid, b) if cdf(mid) < i / (n + 1) else (a, mid)"),
    ("each interval given its middle node, not its mean", "test_ontology.py",
     "points = np.array([float(w[bins == i] @ x[bins == i] / w[bins == i].sum()) for i in range(n)])",
     "points = np.array([float(x[bins == i][len(x[bins == i]) // 2]) for i in range(n)])"),
    ("the panels not broken at the intervals' edges", "test_ontology.py",
     'return {**pending, "breaks": list(extra_breaks)} if isinstance(pending, dict) and extra_breaks else pending',
     "return pending"),
    ("a mixture discretized whole, its point mass with it", "test_ontology.py",
     '        if spec["kind"] == "operator" and spec["mixes"]:\n            pairs = node.args\n            if len(pairs) == 1 and samples._names_j(pairs[0]):\n                each = [{**env, "j": j} for j in range(1, samples._count(pairs[0].elts[0], env) + 1)]\n                pairs = [pairs[0]] * len(each)\n            else:\n                each = [env] * len(pairs)\n            parts = [(value(p.elts[0], e), discretize(p.elts[1], e, n)) for p, e in zip(pairs, each)]',
     '        if False:\n            parts = []'),
    ("a finite distribution discretized too", "test_ontology.py",
     '            return "atoms" in root(rows, spec["family"])["properties"]', "            return False"),
    ("the operation records no limit", "source.yaml", "    limit: {grows: [n], to: operand}\n", ""),
    ("its spelling without n", "source.yaml",
     '{spelling: "Equiprobable(D, n)", head: Equiprobable, arguments: [n]}',
     '{spelling: "Equiprobable(D)", head: Equiprobable, arguments: []}'),
    ("its spelling under another name", "source.yaml",
     '{spelling: "Equiprobable(D, n)", head: Equiprobable, arguments: [n]}',
     '{spelling: "Discretized(D, n)", head: Discretized, arguments: [n]}'),
    ("the jumpless family's limit as bot goes to -inf the wrong family", "source.yaml",
     "{where: bot = -inf, family: lognormal, chart: meanlog-sdlog}",
     "{where: bot = -inf, family: point-mass, chart: lognormal-zero-spread}"),
    ("n not checked to be a whole number from one", "samples.py",
     "            if not (float(a.value).is_integer() and a.value >= 1):", "            if False:"),
    ("a kernel without its state read as a distribution", "samples.py",
     "        if state and not names_state(composition, state):\n            continue  # a kernel is a distribution only at a state\n        try:\n            point = point_of(",
     "        try:\n            point = point_of("),
    ("a limit that grows what is not an argument let through", "generate.py",
     '            if unknown:\n                raise SourceError(f"{where}: its limit grows {sorted(unknown)}, which are not its arguments")',
     "            if False:\n                pass"),
]
caught = 0
for label, path, old, new in MUTATIONS:
    base = (SRC / path).read_text(encoding="utf-8")
    assert base.count(old) == 1, (label, base.count(old))
    if WORK.exists():
        shutil.rmtree(WORK)
    shutil.copytree(SRC, WORK, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    (WORK / path).write_text(base.replace(old, new), encoding="utf-8")
    gen = subprocess.run([sys.executable, "generate.py"], cwd=WORK, capture_output=True, text=True)
    if gen.returncode != 0:
        print(f"CAUGHT by the generator: {label}\n    {(gen.stderr.strip().splitlines() or [''])[-1][:170]}")
        caught += 1; continue
    smp = subprocess.run([sys.executable, "samples.py"], cwd=WORK, capture_output=True, text=True)
    if smp.returncode != 0:
        print(f"CAUGHT writing samples:  {label}\n    {(smp.stderr.strip().splitlines() or [''])[-1][:170]}")
        caught += 1; continue
    test = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_ontology.py"],
                          cwd=WORK, capture_output=True, text=True)
    failed = [l for l in test.stdout.splitlines() if l.startswith("FAILED")]
    if test.returncode != 0 and failed:
        print(f"CAUGHT by {len(failed)} test(s):  {label}\n    {failed[0][:150]}"); caught += 1
    else:
        tail = test.stdout.strip().splitlines()[-1] if test.stdout.strip() else test.stderr[:200]
        print(f"NOT CAUGHT:              {label}\n    {tail}")
print(f"{caught} of {len(MUTATIONS)} caught")
