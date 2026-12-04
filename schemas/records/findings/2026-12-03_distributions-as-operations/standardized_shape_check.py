"""exp(m + s * Standardized(Z)), for Z a shape on the standard normal, then MeanOne where stated, computed directly
and compared with the ontology's own measure at every sample point of each parameterization. Run from the ontology's
folder, with the ontology at draft 9, whose test module has `compose`."""
import math
import sys

import numpy as np

sys.path.insert(0, ".")
import generate
from test_ontology import Degenerate, close, compose, expectations, points, quadrature, root, to_canonical

rows = {r["id"]: r for r in generate.build(*generate.load())["rows"]}
charts = {r["qualified_name"]: r for r in rows.values() if r["kind"] == "chart"}


def standardized(z, w):
    m = float(w @ z)
    return (z - m) / math.sqrt(float(w @ (z - m) ** 2))


def exp_of(m, s, shape):
    z, w = shape
    return np.exp(m + s * standardized(z, w)), w


def mean_one(d):
    x, w = d
    return x / float(w @ x), w


def truncated_standard_normal(b, t):
    return compose(rows, "Truncated(Normal(0, 1), b, t)", {"b": b, "t": t})


def jumpless_standard_normal(b):
    return compose(rows, "Jumpless(Truncated(Normal(0, 1), bot=b))", {"b": b})


done = {}


def check(qualified_name, build):
    chart = charts[qualified_name]
    top = root(rows, rows[chart["family"]])
    for p in points(chart):
        try:
            expected = quadrature(rows, top, to_canonical(chart, p))
            got = build(p)
        except Degenerate:
            continue
        assert close(expectations(*got), expectations(*expected)), (qualified_name, p)
        done[qualified_name] = done.get(qualified_name, 0) + 1


check("mean-one-truncated-lognormal/sd-log-standardized-bounds",
      lambda p: mean_one(exp_of(0.0, p["sd_log"], truncated_standard_normal(p["bot"], p["top"]))))
check("mean-one-jumpless-truncated-lognormal/sd-log-standardized-bound",
      lambda p: mean_one(exp_of(0.0, p["sd_log"], jumpless_standard_normal(p["bot"]))))


def mixture(p):
    parts = [exp_of(p["mean_log"][j], p["sd_log"][j], truncated_standard_normal(p["bot"][j], p["top"][j]))
             for j in range(len(p["weights"]))]
    x = np.concatenate([x for x, _ in parts])
    w = np.concatenate([wj * w for wj, (_, w) in zip(p["weights"], parts)])
    return mean_one((x, w))


check("mean-one-truncated-lognormal-mixture/relative-means-standardized-bounds", mixture)
for name, n in done.items():
    print(f"{n:4d} sample points agree: {name}")
x, w = mean_one(exp_of(0.0, 0.1, truncated_standard_normal(-3.0, 3.0)))
print("MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1))): mean", round(float(w @ x), 15),
      "| sd of log", round(math.sqrt(float(w @ (np.log(x) - w @ np.log(x)) ** 2)), 15))
