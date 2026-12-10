"""
The ontology's Equiprobable(D, n) (draft 11, PD_0000093), computed by its tests' rule, against HARK's own equiprobable
discretization, discretize(n, method="equiprobable"), at every sample point of the four lognormal forms with mean one.

    uv run --no-project --python 3.12 --with ./src/hark --with pyyaml --with jsonschema --with numpy --with pytest \
        python -I probe/equiprobable_against_hark.py <ontology folder>

HARK is given the canonical coordinates the ontology's chart converts the point to: LogNormal(mu, sigma),
LogNormalTruncated(mu, sigma, bot, top), and LogNormalTruncatedJumpless(mu, sigma, bot) or (mu, sigma, bot, top).
"""

import math
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
import samples  # noqa: E402
import test_ontology as t  # noqa: E402
import generate  # noqa: E402

from HARK.distributions import LogNormal, LogNormalTruncated, LogNormalTruncatedJumpless  # noqa: E402

rows = {r["id"]: r for r in generate.build(*generate.load())["rows"]}
spelled = samples.heads(rows)
written = {c["qualified_name"]: (c, f) for c, f in samples.forms(rows)}


def none_if_infinite(x):
    return None if math.isinf(x) else x


def hark_law(name, p, c):
    if name == "mean-one-lognormal/sd-log":
        return LogNormal(mu=c["mu"], sigma=c["sigma"])
    if name == "mean-one-truncated-lognormal/sd-log-standardized-bounds":
        return LogNormalTruncated(mu=c["mu"], sigma=c["sigma"], bot=none_if_infinite(p["bot"]),
                                  top=none_if_infinite(p["top"]))
    if name == "mean-one-jumpless-truncated-lognormal/sd-log-standardized-bound":
        return LogNormalTruncatedJumpless(mu=c["mu"], sigma=c["sigma"], bot=p["bot"])
    return LogNormalTruncatedJumpless(mu=c["mu"], sigma=c["sigma"], bot=p["bot"], top=p["top"])


for name in ("mean-one-lognormal/sd-log", "mean-one-truncated-lognormal/sd-log-standardized-bounds",
             "mean-one-jumpless-truncated-lognormal/sd-log-standardized-bound",
             "mean-one-two-sided-jumpless-truncated-lognormal/sd-log-standardized-bounds"):
    chart, composition = written[name]
    worst, compared, skipped = 0.0, 0, 0
    for p in samples.points(chart):
        c = samples.to_canonical(chart, p)
        text = samples.text_at(composition, p, spelled)
        for n in (2, 7):
            try:
                x, w = t.compose(rows, f"Equiprobable({text}, {n})", {})
            except t.Degenerate:
                skipped += 1
                continue
            d = hark_law(name, p, c).discretize(n, method="equiprobable")
            atoms, pmv = np.ravel(d.atoms), np.ravel(d.pmv)
            assert np.allclose(pmv, 1.0 / n) and np.allclose(w, 1.0 / n)
            worst = max(worst, float(np.max(np.abs(x - atoms) / atoms)))
            compared += 1
    print(f"{name:75s} {compared:3d} compared ({skipped} skipped, too little mass), largest relative gap {worst:.1e}")
