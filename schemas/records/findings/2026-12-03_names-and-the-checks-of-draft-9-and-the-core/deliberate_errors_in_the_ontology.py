"""Deliberate errors in the new rows of the revised draft 9: each is put into a copy of the ontology's folder, and the
copy's generator and tests are run. An error is caught when the generator refuses it or a test fails."""
import shutil, subprocess, sys
from pathlib import Path
SRC = Path(sys.argv[1]); WORK = Path(sys.argv[2])
MUTATIONS = [
    ("the truncated form states twice the standard deviation", '0, sd_log)))"\n          parameter-file:\n            - spelling: "{LogNormalTruncatedMeanOne', '0, 2*sd_log)))"\n          parameter-file:\n            - spelling: "{LogNormalTruncatedMeanOne'),
    ("the truncated form's bounds are swapped", 'Truncated(Normal(0, 1), bot, top), 0, sd_log)))"', 'Truncated(Normal(0, 1), top, bot), 0, sd_log)))"'),
    ("the jumpless form leaves out Jumpless", 'Standardized(Jumpless(Truncated(Normal(0, 1), bot, inf)), 0, sd_log)', 'Standardized(Truncated(Normal(0, 1), bot, inf), 0, sd_log)'),
    ("the lognormal with mean one states twice the standard deviation", 'composition: "MeanOne(LogNormal(0, sigma))"', 'composition: "MeanOne(LogNormal(0, 2*sigma))"'),
    ("the mixture's relative means change sign", 'LogNormal(mean_log[j], sd_log[j])', 'LogNormal(-mean_log[j], sd_log[j])'),
    ("the truncated mixture standardizes to the wrong mean", 'bot[j], top[j]), mean_log[j], sd_log[j])', 'bot[j], top[j]), 0, sd_log[j])'),
    ("the truncated normal's bounds are swapped", 'composition: "Truncated(Normal(mu, sigma), l, u)"', 'composition: "Truncated(Normal(mu, sigma), u, l)"'),
    ("the truncated lognormal truncates a normal", 'composition: "Truncated(LogNormal(mu, sigma), l, u)"', 'composition: "Truncated(Normal(mu, sigma), l, u)"'),
    ("the quantile table's arguments are in the chart's order", 'head: QuantileTable, arguments: [q, u]', 'head: QuantileTable, arguments: [u, q]'),
    ("the finite discrete distribution takes the probabilities first", 'head: FiniteDiscrete, arguments: [values, probs]', 'head: FiniteDiscrete, arguments: [probs, values]'),
    ("scaling adds its constant", '    map: scale*z\n', '    map: scale + z\n'),
    ("the exponential map is the identity", '    map: exp(z)\n    written_as:', '    map: z\n    written_as:'),
    ("a bound is given by name", 'Truncated(Normal(0, 1), bot, top), 0, sd_log)))"', 'Truncated(Normal(0, 1), bot=bot, top=top), 0, sd_log)))"'),
    ("a mixture takes its weights apart from its components", 'composition: "Mixture((weights[j], LogNormal(mu[j], sigma[j])))"', 'composition: "Mixture(weights, LogNormal(mu[j], sigma[j]))"'),
    ("a mapping has no form to replace it", '''          ontology:
            - spelling: "MeanOne(LogNormal(0, σ))"
              head: MeanOne
              composition: "MeanOne(LogNormal(0, sigma))"
''', ''),
    ("Standardized takes the standard deviation before the mean", 'head: Standardized, arguments: [mean, sd]', 'head: Standardized, arguments: [sd, mean]'),
    ("Truncated takes the upper bound before the lower", 'head: Truncated, arguments: [lower, upper]', 'head: Truncated, arguments: [upper, lower]'),
    ("the point mass is spelled Dirac", 'spelling: "PointMass(x)", head: PointMass', 'spelling: "Dirac(x)", head: Dirac'),
]
base = (SRC / "source.yaml").read_text(encoding="utf-8")
caught = 0
for label, old, new in MUTATIONS:
    assert base.count(old) == 1, (label, base.count(old))
    if WORK.exists():
        shutil.rmtree(WORK)
    shutil.copytree(SRC, WORK, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    (WORK / "source.yaml").write_text(base.replace(old, new), encoding="utf-8")
    gen = subprocess.run([sys.executable, "generate.py"], cwd=WORK, capture_output=True, text=True)
    if gen.returncode != 0:
        print(f"CAUGHT by the generator: {label}\n    {gen.stderr.strip()[:170]}"); caught += 1; continue
    subprocess.run([sys.executable, "samples.py"], cwd=WORK, capture_output=True, text=True)
    test = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "test_ontology.py"], cwd=WORK, capture_output=True, text=True)
    failed = [l for l in test.stdout.splitlines() if l.startswith("FAILED")]
    if test.returncode != 0 and failed:
        print(f"CAUGHT by a test:        {label}\n    {failed[0][:150]}"); caught += 1
    else:
        print(f"NOT CAUGHT:              {label}\n    {test.stdout.strip().splitlines()[-1] if test.stdout.strip() else test.stderr[:200]}")
print(f"{caught} of {len(MUTATIONS)} deliberate errors caught")
