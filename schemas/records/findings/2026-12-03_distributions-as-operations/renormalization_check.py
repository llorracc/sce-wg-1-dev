"""Check: the result form read as a renormalization within an orbit gives exactly the distributions that today's
parameter-file names state. For each chart of a mean-one family, at every sample point of the chart, compare
(a) the family's own measure at the chart point converted to canonical coordinates, with
(b) the keyword-less composition on STANDARD bases, renormalized within its (log-)affine orbit to the stated numbers.
Run from the ontology's folder."""
import math
import sys

import numpy as np

sys.path.insert(0, ".")
import generate
from test_ontology import (Degenerate, charts_of, close, compose, expectations, family_env, points, quadrature, root,
                           to_canonical)

rows = {r["id"]: r for r in generate.build(*generate.load())["rows"]}
by_name = {r["qualified_name"]: r for r in rows.values() if r["kind"] == "chart"}
fam_of = lambda chart: rows[chart["family"]]


def log_moments(x, w):
    m = float(w @ np.log(x))
    return m, math.sqrt(float(w @ (np.log(x) - m) ** 2))


def renorm_log(x, w, *, sd_log=None, mean_log=None, mean=None):
    """The member of the log-affine orbit {exp(a + b ln X)} with the stated properties."""
    m0, s0 = log_moments(x, w)
    b = 1.0 if sd_log is None else sd_log / s0
    y = np.exp(b * (np.log(x) - m0))  # log-mean zero, log-sd as stated
    if mean_log is not None:
        return y * math.exp(mean_log)
    if mean is not None:
        return y * (mean / float(w @ y))
    return y * math.exp(m0 * b) if sd_log is None else y


def renorm_affine(x, w, *, mean, half_width):
    m0 = float(w @ x)
    s0 = math.sqrt(float(w @ (x - m0) ** 2))
    b = half_width / (math.sqrt(3.0) * s0)
    return mean + b * (x - m0)


checked = {}


def same(label, got, expected, p):
    assert close(expectations(*got), expectations(*expected)), (label, p, expectations(*got), expectations(*expected))
    checked[label] = checked.get(label, 0) + 1


for q, build in {
    # MeanOne(LogNormal(), sd_log=s)
    "mean-one-lognormal/sd-log": lambda p: (lambda x, w: (renorm_log(x, w, sd_log=p["sigma"], mean=1.0), w))(
        *compose(rows, "LogNormal(0, 1)", {})),
    # MeanOne(Truncated(LogNormal(), bot=b, top=t), sd_log=s)
    "mean-one-truncated-lognormal/sd-log-standardized-bounds": lambda p: (
        lambda x, w: (renorm_log(x, w, sd_log=p["sd_log"], mean=1.0), w))(
        *compose(rows, "Truncated(LogNormal(0, 1), bot=bot, top=top)", p)),
    # MeanOne(Jumpless(Truncated(LogNormal(), bot=b)), sd_log=s)
    "mean-one-jumpless-truncated-lognormal/sd-log-standardized-bound": lambda p: (
        lambda x, w: (renorm_log(x, w, sd_log=p["sd_log"], mean=1.0), w))(
        *compose(rows, "Jumpless(Truncated(LogNormal(0, 1), bot=bot))", p)),
    # MeanOne(Uniform(), half_width=w)
    "mean-one-uniform/half-width": lambda p: (lambda x, w: (renorm_affine(x, w, mean=1.0, half_width=p["w"]), w))(
        *compose(rows, "Uniform(0, 1)", {})),
}.items():
    chart = by_name[q]
    top = root(rows, fam_of(chart))
    for p in points(chart):
        try:
            expected = quadrature(rows, top, to_canonical(chart, p))
            got = build(p)
        except Degenerate:
            continue
        same(q, got, expected, p)

# MeanOne(Mixture((w_j, Truncated(LogNormal(), bot=b_j, top=t_j, mean_log=m_j, sd_log=s_j)), …))
chart = by_name["mean-one-truncated-lognormal-mixture/relative-means-standardized-bounds"]
top = root(rows, fam_of(chart))
for p in points(chart):
    try:
        expected = quadrature(rows, top, to_canonical(chart, p))
        xs, ws = [], []
        for j, wj in enumerate(p["weights"]):
            x, w = compose(rows, "Truncated(LogNormal(0, 1), bot=b, top=t)", {"b": p["bot"][j], "t": p["top"][j]})
            xs.append(renorm_log(x, w, sd_log=p["sd_log"][j], mean_log=p["mean_log"][j]))
            ws.append(wj * w)
        x, w = np.concatenate(xs), np.concatenate(ws)
        got = (x / float(w @ x), w)
    except Degenerate:
        continue
    same(chart["qualified_name"], got, expected, p)

# MeanOne(Mixture((w_j, LogNormal(m_j, s_j)), …)): inputs only, no result numbers needed
chart = by_name["mean-one-lognormal-mixture/relative-means"]
top = root(rows, fam_of(chart))
for p in points(chart):
    expected = quadrature(rows, top, to_canonical(chart, p))
    x, w = compose(rows, "MeanOne(Mixture(weights, LogNormal(mean_log[j], sd_log[j])))", p)
    same(chart["qualified_name"], (x, w), expected, p)

# The employed component "with mean c": Truncated(LogNormal(), bot=-3, top=3, sd_log=s, mean=c) is the mean-one member times c
x, w = compose(rows, "Truncated(LogNormal(0, 1), bot=-3, top=3)", {})
c = 1 / (1 - 0.005)
scaled = renorm_log(x, w, sd_log=0.1, mean=c)
one = renorm_log(x, w, sd_log=0.1, mean=1.0)
assert close(expectations(scaled, w), expectations(c * one, w))
checked["a component given its mean is the mean-one member scaled"] = 1

# Where the orbit reading and "truncated at l and u, with this sd_log" part ways: bounds in the draw's units move.
x, w = compose(rows, "Truncated(LogNormal(0, 1), 0.5, 2)", {})
y = renorm_log(x, w, sd_log=0.1, mean=1.0)
print("bounds in the draw's units under the orbit reading: written [0.5, 2], result's support "
      f"[{y.min():.4f}, {y.max():.4f}] (nodes' extremes)")

for k, v in checked.items():
    print(f"{v:5d} points agree: {k}")
