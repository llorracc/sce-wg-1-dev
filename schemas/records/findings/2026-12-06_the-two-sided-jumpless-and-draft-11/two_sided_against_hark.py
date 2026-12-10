"""
The ontology's two-sided jumpless truncated lognormal (draft 10, PD_0000088 to PD_0000092) against HARK's, at upstream
main, at every sample point of the ontology's charts.

    uv run --no-project --python 3.12 --with ./src/hark --with pyyaml --with jsonschema --with numpy \
        python -I probe/two_sided_against_hark.py <ontology folder>

Compared: the root family's moments of order -1, 0.5, 1, 2 and 3, its mass and its density in the normal's coordinate,
with HARK's LogNormalTruncatedJumpless(mu, sigma, bot, top); the mean-one chart of the standard deviation of the
logarithm, with HARK's LogNormalTruncatedJumplessMeanOne.from_sd_log(sd_log, bot, top); and the mean-one chart of
sigma, with LogNormalTruncatedJumplessMeanOne(sigma, bot, top). It also checks that HARK refuses the two pairs of
sample bounds the ontology's floor refuses, and that its one-sided class is the ontology's one-sided family.
"""

import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
import formulas  # noqa: E402
import generate  # noqa: E402
import samples  # noqa: E402

import HARK  # noqa: E402
from HARK.distributions import LogNormalTruncatedJumpless, LogNormalTruncatedJumplessMeanOne  # noqa: E402

rows = {r["id"]: r for r in generate.build(*generate.load())["rows"]}
family, canonical, sd_chart, sigma_chart = (rows[i] for i in ("PD_0000088", "PD_0000089", "PD_0000091", "PD_0000092"))
one_sided = rows["PD_0000065"]
print("HARK from", HARK.__file__.split("site-packages")[0][-40:], "| ontology", rows["PD_0000088"]["name"])


def rel(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return float(np.max(np.abs(a - b) / np.maximum(1e-300, np.abs(b))))


worst = {}
count = {}


def note(what, value):
    worst[what] = max(worst.get(what, 0.0), value)
    count[what] = count.get(what, 0) + 1


for p in samples.points(canonical):
    env = samples.family_env(family, p)
    hark = LogNormalTruncatedJumpless(mu=p["mu"], sigma=p["sigma"], bot=p["bot"], top=p["top"])
    for k in (-1.0, 0.5, 1.0, 2.0, 3.0):
        ours = formulas.evaluate(family["properties"]["moments"]["formula"], {**env, "k": k})
        note("root family: moments of order -1, 0.5, 1, 2, 3", rel(ours, hark.moment(k)))
    note("root family: mass (D against HARK's mass)", rel(env["D"], hark.mass))
    z = np.linspace(p["bot"], p["top"], 41)[1:-1]
    ours = formulas.FUNCTIONS["phi"](z) * formulas.evaluate("bridge(bot, top, z)", {**p, "z": z}) / env["D"]
    note("root family: density in the normal's coordinate, 39 points inside", rel(ours, hark.coordinate_density(z)))

for p in samples.points(sd_chart):
    c = samples.to_canonical(sd_chart, p)
    hark = LogNormalTruncatedJumplessMeanOne.from_sd_log(p["sd_log"], bot=p["bot"], top=p["top"])
    note("mean one, by sd_log: mu", rel(c["mu"], hark.mu))
    note("mean one, by sd_log: sigma", rel(c["sigma"], hark.sigma))
    note("mean one, by sd_log: HARK's mean", abs(hark.moment(1.0) - 1.0))

for p in samples.points(sigma_chart):
    c = samples.to_canonical(sigma_chart, p)
    hark = LogNormalTruncatedJumplessMeanOne(sigma=p["sigma"], bot=p["bot"], top=p["top"])
    note("mean one, by sigma: mu", rel(c["mu"], hark.mu))

# the bounds the floor refuses, HARK refuses too
refused = []
for bot in samples.SAMPLES["negative"]:
    for top in samples.SAMPLES["positive"]:
        try:
            LogNormalTruncatedJumpless(mu=0.0, sigma=0.3, bot=bot, top=top)
        except ValueError:
            refused.append((bot, top))

# the one-sided family is HARK's class with no upper bound
for p in samples.points(rows[one_sided["canonical_chart"]]):
    env = samples.family_env(one_sided, p)
    hark = LogNormalTruncatedJumpless(mu=p["mu"], sigma=p["sigma"], bot=p["bot"])
    for k in (-1.0, 0.5, 1.0, 2.0, 3.0):
        ours = formulas.evaluate(one_sided["properties"]["moments"]["formula"], {**env, "k": k})
        note("one-sided family: moments of order -1, 0.5, 1, 2, 3", rel(ours, hark.moment(k)))

for what in worst:
    print(f"{what:70s} {count[what]:4d} comparisons, largest relative gap {worst[what]:.1e}")
print("pairs of sample bounds HARK refuses:", refused)
