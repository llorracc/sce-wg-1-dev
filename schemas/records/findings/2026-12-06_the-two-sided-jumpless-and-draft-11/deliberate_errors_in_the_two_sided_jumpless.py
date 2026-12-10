"""Deliberate errors in the two-sided jumpless truncated lognormal of draft 10 and the code it needs: each put into a
copy of the ontology's folder, whose generator and tests are then run. An error is caught when the generator refuses
it, writing the file of sample points fails, or a test fails.

    uv run --no-project --python 3.12 --with pyyaml --with jsonschema --with numpy --with rdflib --with pytest \
        python deliberate_errors_in_the_two_sided_jumpless.py <ontology folder> <scratch folder>
"""
import shutil, subprocess, sys
from pathlib import Path

SRC = Path(sys.argv[1]); WORK = Path(sys.argv[2])
FLOOR = ">= 1e-6"
EZ2_TERM = " + xphi(bot - A) - xphi(top - A)) - sum("
MUTATIONS = [  # (label, file, old, new, every occurrence)
    ("only the images k = 0: one reflection in the lower bound", "formulas.py",
     "count = math.ceil(IMAGES_WITHIN / (2.0 * w))", "count = 0", False),
    ("the subtracted images spaced 4w apart", "formulas.py",
     "subtracted = [2.0 * lower - 2.0 * k * w for k", "subtracted = [2.0 * lower - 4.0 * k * w for k", False),
    ("the one-sided weight with the wrong sign inside", "formulas.py",
     "return 1 - _exp(2 * lower * (z - lower))", "return 1 - _exp(2 * lower * (z + lower))", False),
    ("normal_mass without the upper tail's form", "formulas.py",
     "return _Phi(-lo) - _Phi(-hi) if lo > 0 else _Phi(hi) - _Phi(lo)", "return _Phi(hi) - _Phi(lo)", False),
    ("normal_mass without the upper tail's form, on arrays too", "formulas.py",
     "return _np.where(lo > 0, _Phi(-lo) - _Phi(-hi), _Phi(hi) - _Phi(lo))", "return _Phi(hi) - _Phi(lo)", False),
    ("the two-sided family thinned at its lower bound only", "source.yaml",
     "{operator: reflection-thinning, lower: bot, upper: top}", "{operator: reflection-thinning, lower: bot, upper: inf}",
     False),
    ("the one-sided family thinned below an upper bound of 3", "source.yaml",
     "{operator: reflection-thinning, lower: bot, upper: inf}", "{operator: reflection-thinning, lower: bot, upper: 3}",
     False),
    ("the floor lowered to 1e-12 on every chart", "source.yaml", FLOOR, ">= 1e-12", True),
    ("a term of E[Z**2] lost, both ways", "source.yaml", EZ2_TERM, ") - sum(", True),
    ("the mean-one location's sign", "source.yaml",
     "m: -s**2/2 - log((sum(exp(s*A)", "m: s**2/2 - log((sum(exp(s*A)", False),
    ("the moments' exponent without k", "source.yaml",
     "formula: exp(k*mu + k**2*sigma**2/2)*(sum(exp(k*sigma*A)", "formula: exp(k*mu + k**2*sigma**2/2)*(sum(exp(sigma*A)",
     False),
    ("the two-sided form written with no upper bound", "source.yaml",
     'composition: "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, top)), 0, sd_log)))"',
     'composition: "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, inf)), 0, sd_log)))"', False),
    ("a text's domain not checked when it is read back", "samples.py",
     'if not in_domain(point[c["name"]], c["domain"]):', "if False:", False),
]
caught = 0
for label, path, old, new, every in MUTATIONS:
    base = (SRC / path).read_text(encoding="utf-8")
    n = base.count(old)
    assert n >= 1 and (every or n == 1), (label, n)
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
