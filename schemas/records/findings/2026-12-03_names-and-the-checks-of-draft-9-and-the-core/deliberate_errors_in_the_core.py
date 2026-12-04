"""Deliberate errors in the core's reader of a distribution, version 0.4.0: each is put into a copy of the fork's core,
schemas and ontologies, and the copy's tests of the reader and of the classes are run. An error is caught when a
test fails."""
import shutil, subprocess, sys
from pathlib import Path
SRC = Path(sys.argv[1]); WORK = Path(sys.argv[2])
D, L = "core/wg1core/distributions.py", "core/wg1core/laws.py"
MUTATIONS = [
    ("the truncated form's bounds are given to the class in the other order", D,
     'lambda p: {"sd_log": p["sd_log"], "bot": _lower(p["bot"]), "top": _upper(p["top"])}),',
     'lambda p: {"sd_log": p["sd_log"], "bot": _lower(p["top"]), "top": _upper(p["bot"])}),'),
    ("a number the form fixes is not compared", D, '        if value != pattern[1]:\n', '        if False:\n'),
    ("the identity lists the coordinates in reverse", D,
     '    law.identity = [form["chart"], *(_json_number(point[name]) for name in form["coordinates"])]',
     '    law.identity = [form["chart"], *(_json_number(point[name]) for name in reversed(form["coordinates"]))]'),
    ("a parameter file's hash is over the file as written", D,
     '    return canonical.model_hash(identified(member))', '    return canonical.model_hash(member)'),
    ("a request file's hash covers its block", D,
     '    return canonical.model_hash({key: item for key, item in request.items() if key != BLOCK})',
     '    return canonical.model_hash(request)'),
    ("a request file's block is never refused", D,
     '    return [] if same else [f"the request file\'s {BLOCK} block is not what the parameter file\'s text reads to"]',
     '    return []'),
    ("a string that cannot be read is hashed as text", D,
     '        try:\n            return identity(value)\n        except DistributionError as e:\n            raise DistributionError(f"{path or \'the file\'}: {e}") from None',
     '        try:\n            return identity(value)\n        except DistributionError as e:\n            return value'),
    ("the quantile table's points are built in the written order", D,
     '{"points": [[u, q] for u, q in zip(p["u"], p["q"])]}', '{"points": [[q, u] for u, q in zip(p["u"], p["q"])]}'),
    ("an infinite bound keeps its sign nowhere", D,
     '            return ("number", -INF if negative else INF, False)', '            return ("number", INF, False)'),
    ("a mapping's bound left out is written as two standard deviations", L,
     'BOUND_THROUGH_0_3_0 = 3.0', 'BOUND_THROUGH_0_3_0 = 2.0'),
    ("the uniform's mean is not checked", L,
     '        if abs((self.a + self.b) / 2 - 1) > TOLERANCE:', '        if False:'),
    ("a mapping is read after all", L,
     '    raise ValueError(refusal(name, params))', '    return LAWS[RENAMED.get(name, name)](params)'),
    ("a name is read as a number", D,
     '            raise DistributionError(f"{text!r}: at character {position_of_name + 1}, the name {value!r}; a parameter "\n                                    f"file writes numbers, and no name but inf")',
     '            return ("number", 0.0, False)'),
    ("the point mass may be anywhere", D, '    if point["x"] != 1.0:', '    if False:'),
]
caught = 0
for label, path, old, new in MUTATIONS:
    base = (SRC / path).read_text(encoding="utf-8")
    assert base.count(old) == 1, (label, base.count(old))
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    for folder in ("core", "schemas", "ontologies"):
        shutil.copytree(SRC / folder, WORK / folder, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".venv", "*.egg-info"))
    (WORK / path).write_text(base.replace(old, new), encoding="utf-8")
    test = subprocess.run(["uv", "run", "--project", "core", "--python", "3.13", "--with", "pytest", "pytest", "-q", "-x",
                           "-p", "no:cacheprovider", "core/tests/test_distributions.py", "core/tests/test_laws.py"],
                          cwd=WORK, capture_output=True, text=True)
    failed = [l for l in test.stdout.splitlines() if l.startswith("FAILED") or l.startswith("ERROR")]
    if test.returncode != 0 and failed:
        print(f"CAUGHT by a test: {label}\n    {failed[0][:140]}"); caught += 1
    else:
        print(f"NOT CAUGHT:       {label}\n    {(test.stdout.strip().splitlines() or [test.stderr[:200]])[-1]}")
print(f"{caught} of {len(MUTATIONS)} deliberate errors caught")
