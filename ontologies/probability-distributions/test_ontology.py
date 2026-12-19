"""Tests of the ontology of probability distributions.

    uv run --with pyyaml --with jsonschema --with numpy --with rdflib --with pytest pytest -q

The generator already refuses a source that fails its checks; these tests run it, and then check the math: every
conversion round-trips, every mean and moment the rows state agrees with the measure the row defines, every constraint
holds on its subfamily's charts, every boundary and reduction meets the family it names, the generated files are
current, and the Turtle file parses as RDF. Points are drawn from each coordinate's domain and kept where the chart's
joint conditions hold; agreement is to the relative tolerance of irrational conversions, 1e-12. A point at which a
truncation keeps less than MIN_MASS of the base measure is skipped: there a difference of two values of Φ loses the
precision that tolerance asks for, though the formulas remain right.

A family on ℝⁿ is integrated by the tensor product of a rule on the line, at its sample points of dimension two: its
mean and covariance, its coordinates' meanings, and its marginals against the families on the line that they name.

A chart's form in the ontology's own format, its spellings nested, is integrated by carrying each call through the rule
of what it spells, and compared with the chart's own measure at every sample point: as the form states it in the
chart's coordinates, and again as the text a file writes at the point, read back. The sample points, and the file of
every such form written at them, are the module samples.
"""

from __future__ import annotations

import ast
import json
import math

import numpy as np
import pytest

import formulas
import generate
import samples
from samples import (INF, SAMPLES, STATE, charts_of, family_env, forms, from_canonical, heads, holds, identity,
                     names_state, point_of, points, root, state_of, text_at, to_canonical, tree_of, written_points)

TOLERANCE = 1e-12
MIN_MASS = 1e-3  # the least mass a truncation may keep at a tested point
CUTOFF = 40.0  # a base measure's mass beyond ±CUTOFF is negligible: the normal's and the Gumbel's both
PANEL, NODES = 0.5, 16  # composite Gauss-Legendre: panel width and nodes per panel
VECTOR_CUTOFF = 12.0  # on ℝⁿ each entry is integrated over ±VECTOR_CUTOFF: a standard normal's mass beyond is below 1e-32
MAX_DIMENSION = 2  # the tensor rule's size is the line's to the power n, so laws on ℝⁿ are integrated for n = 2 alone


@pytest.fixture(scope="module")
def table():
    source, digest = generate.load()
    return generate.build(source, digest)


@pytest.fixture(scope="module")
def rows(table):
    return {r["id"]: r for r in table["rows"]}


def close(a, b) -> bool:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if a.shape != b.shape:
        return False
    infinite = np.isinf(a) | np.isinf(b)
    if not np.array_equal(a[infinite], b[infinite]):
        return False
    a, b = a[~infinite], b[~infinite]
    return bool(np.all(np.abs(a - b) <= TOLERANCE * np.maximum(1.0, np.maximum(np.abs(a), np.abs(b)))))


class Degenerate(Exception):
    """A point whose truncation keeps too little mass to test at the tolerance."""


def base_rule(measure: dict, lower: float, upper: float, breaks=()) -> tuple[np.ndarray, np.ndarray]:
    """Nodes and weights for a named measure conditioned on [lower, upper], by composite Gauss-Legendre against the
    density the row states. Unconditioned, the weights must sum to one, which checks the density; conditioned, they are
    divided by the interval's mass, found the same way and not from any formula of the rows."""
    lo_base = formulas.evaluate(measure["support"]["lower"], {})
    hi_base = formulas.evaluate(measure["support"]["upper"], {})
    conditioned = lower > lo_base or upper < hi_base
    a, b = max(lower, lo_base, -CUTOFF), min(upper, hi_base, CUTOFF)
    if not a < b:
        raise Degenerate
    panels = max(1, math.ceil((b - a) / PANEL))
    edges = np.unique(np.concatenate([np.linspace(a, b, panels + 1), [t for t in breaks if a < t < b]]))
    x, w = np.polynomial.legendre.leggauss(NODES)
    mid, half = (edges[:-1] + edges[1:]) / 2, (edges[1:] - edges[:-1]) / 2
    z = (mid[:, None] + half[:, None] * x[None, :]).ravel()
    density = np.broadcast_to(np.asarray(formulas.evaluate(measure["density"], {"z": z}), dtype=float), z.shape)
    weights = (half[:, None] * w[None, :]).ravel() * density
    if conditioned:
        mass = float(weights.sum())
        if mass < MIN_MASS:
            raise Degenerate
        weights = weights / mass
    return z, weights


def vector_rule(measure: dict, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Nodes and weights for a named measure on ℝⁿ: the tensor product of composite Gauss-Legendre rules on
    [−VECTOR_CUTOFF, VECTOR_CUTOFF], weighted by the density the row states. The nodes are n arrays of points, entry
    first. The weights must sum to one, which checks the density."""
    if n > MAX_DIMENSION:
        raise Degenerate
    lo = max(formulas.evaluate(measure["support"]["lower"], {}), -VECTOR_CUTOFF)
    hi = min(formulas.evaluate(measure["support"]["upper"], {}), VECTOR_CUTOFF)
    edges = np.linspace(lo, hi, math.ceil((hi - lo) / PANEL) + 1)
    x, w = np.polynomial.legendre.leggauss(NODES)
    mid, half = (edges[:-1] + edges[1:]) / 2, (edges[1:] - edges[:-1]) / 2
    line = (mid[:, None] + half[:, None] * x[None, :]).ravel()
    volume = (half[:, None] * w[None, :]).ravel()
    z = np.stack([g.ravel() for g in np.meshgrid(*([line] * n), indexing="ij")])
    cell = np.prod(np.stack([g.ravel() for g in np.meshgrid(*([volume] * n), indexing="ij")]), axis=0)
    density = np.asarray(formulas.evaluate(measure["density"], {"z": z}), dtype=float)
    return z, cell * density


def states(family: dict, point: dict) -> list:
    """The states at which to test a kernel, or one empty state for a law."""
    if "state" not in family:
        return [{}]
    n = int(formulas.evaluate(family["state"]["range"], family_env(family, point)))
    return [{family["state"]["name"]: i} for i in range(1, n + 1)]


def quadrature(rows: dict, family: dict, point: dict, state: dict | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Nodes and weights integrating against the family's measure at a point of its canonical chart, built from the
    row's own definition: its atoms, or its base measure carried through its operators, component by component for a
    mixture. Conditioning on an interval after increasing maps is conditioning the base on the interval's preimage,
    since f⁻¹(f(A)) = A."""
    props = family["properties"]
    env = {**family_env(family, point), **(state or {})}
    if "atoms" in props:
        at = np.concatenate([np.atleast_1d(np.asarray(formulas.evaluate(a["at"], env), dtype=float))
                             for a in props["atoms"]])
        mass = np.concatenate([np.atleast_1d(np.asarray(formulas.evaluate(a["mass"], env), dtype=float))
                               for a in props["atoms"]])
        return at, mass
    built = family["built_from"]
    if "mixture" in built:
        weights = np.atleast_1d(np.asarray(formulas.evaluate(built["mixture"]["weights"], env), dtype=float))
        nodes, masses = [], []
        for j, wj in enumerate(weights, 1):
            z, w = _construct(rows, built, {**env, "j": j})
            nodes.append(z)
            masses.append(wj * w)
        return np.concatenate(nodes), np.concatenate(masses)
    return _construct(rows, built, env)


def _construct_vector(rows: dict, built: dict, env: dict) -> tuple[np.ndarray, np.ndarray]:
    """The same for a family on ℝⁿ: the base's tensor rule, carried through each operator by the map its row states.
    A location is evaluated as a column, so that it adds to every point at once."""
    steps = [(rows[step["operator"]], {k: np.asarray(formulas.evaluate(f, env), dtype=float)
                                       for k, f in step["arguments"].items()}) for step in built["operators"]]
    assert steps and steps[0][0]["name"] == "matrix-affine-pushforward", "a law on ℝⁿ starts from an affine map"
    z, w = vector_rule(rows[built["base"]], len(steps[0][1]["location"]))
    for op, args in steps:
        if op["name"] == "matrix-affine-pushforward":
            assert abs(np.linalg.det(args["scale"])) > 0
            args = {**args, "location": args["location"][:, None]}
        elif op["name"] != "exponential-pushforward":
            raise AssertionError(f"no quadrature rule on ℝⁿ for the operator {op['name']}")
        z = np.asarray(formulas.evaluate(op["map"], {**args, "z": z}), dtype=float)
    return z, w


def _construct(rows: dict, built: dict, env: dict) -> tuple[np.ndarray, np.ndarray]:
    if "dimension" in rows[built["base"]]:
        return _construct_vector(rows, built, env)
    forward, inverse = [], []  # the increasing maps applied so far, and their inverses
    lower, upper = -INF, INF  # the base's conditioning interval
    breaks = []  # points where a map has a kink, at which the base's panels must break
    thinning = []  # the probabilities of keeping a draw of the base, as functions of it
    for step in built["operators"]:
        op = rows[step["operator"]]["name"]
        args = {k: formulas.evaluate(f, env) for k, f in step["arguments"].items()}
        if op == "affine-pushforward":
            a, b = args["location"], args["scale"]
            assert b > 0
            forward.append(lambda z, a=a, b=b: a + b * z)
            inverse.append(lambda y, a=a, b=b: (y - a) / b)
        elif op == "exponential-pushforward":
            forward.append(np.exp)
            inverse.append(lambda y: formulas.FUNCTIONS["log"](y))
        elif op == "piecewise-linear-pushforward":
            assert not forward, "a piecewise-linear map applies to the base"
            knots_u, knots_q = np.asarray(args["knots_u"]), np.asarray(args["knots_q"])
            forward.append(lambda z, ku=knots_u, kq=knots_q: np.interp(z, ku, kq))
            breaks.extend(knots_u.tolist())
        elif op == "reflection-thinning":
            assert not forward, "a thinning applies to the base"
            weight = rows[step["operator"]]["weight"]
            thinning.append(lambda z, a=args, f=weight: np.asarray(formulas.evaluate(f, {**a, "z": z}), dtype=float))
        elif op == "interval-conditioning":
            lo, hi = args["lower"], args["upper"]
            for g in reversed(inverse):
                lo, hi = g(lo), g(hi)
            lower, upper = max(lower, lo), min(upper, hi)
        else:
            raise AssertionError(f"no quadrature rule for the operator {op}")
    z, w = base_rule(rows[built["base"]], lower, upper, breaks)
    for keep in thinning:
        w = w * keep(z)
        mass = float(w.sum())
        if mass < MIN_MASS:
            raise Degenerate
        w = w / mass
    for f in forward:
        z = f(z)
    return z, w


def root_families(rows):
    return [r for r in rows.values() if r["kind"] == "family" and "subfamily_of" not in r]


INCREASING = ("affine-pushforward", "exponential-pushforward")  # the maps a truncation can be carried back through


def _pending(rows: dict, family: dict, point: dict):
    """A base distribution at a point of its canonical chart. Where its construction is a measure on the line carried
    through increasing maps, it is not yet integrated: its base measure, those maps, and the base's conditioning
    interval and thinnings, which the operations around the call change. Any other is integrated at once."""
    built = family.get("built_from")
    if built is None or "mixture" in built or "dimension" in rows[built["base"]] \
            or any(rows[s["operator"]]["name"] not in INCREASING for s in built["operators"]):
        return quadrature(rows, family, point)
    env = family_env(family, point)
    forward, inverse, identity_map = [], [], True
    for step in built["operators"]:
        a = {k: formulas.evaluate(f, env) for k, f in step["arguments"].items()}
        if rows[step["operator"]]["name"] == "affine-pushforward":
            assert a["scale"] > 0
            identity_map = identity_map and a["location"] == 0 and a["scale"] == 1
            forward.append(lambda z, a=a["location"], b=a["scale"]: a + b * z)
            inverse.append(lambda y, a=a["location"], b=a["scale"]: (y - a) / b)
        else:
            identity_map = False
            forward.append(np.exp)
            inverse.append(lambda y: formulas.FUNCTIONS["log"](y))
    standard = rows[built["base"]]["name"] == "standard-normal" and identity_map  # Normal(0, 1) itself
    return {"base": rows[built["base"]], "forward": forward, "inverse": inverse, "lower": -INF, "upper": INF,
            "thinning": [], "standard": standard}


def _integrate(d) -> tuple[np.ndarray, np.ndarray]:
    if isinstance(d, tuple):
        return d
    z, w = base_rule(d["base"], d["lower"], d["upper"], d.get("breaks", ()))
    for keep in d["thinning"]:
        w = w * keep(z)
        mass = float(w.sum())
        if mass < MIN_MASS:
            raise Degenerate
        w = w / mass
    for f in d["forward"]:
        z = f(z)
    return z, w


def compose(rows: dict, text: str, env: dict) -> tuple[np.ndarray, np.ndarray]:
    """Nodes and weights for a composition at a point: each call carried through the rule of what it spells. The text
    is a form with a chart's coordinates in `env`, or what a file writes, every number written out."""
    spelled = heads(rows)
    extra_breaks: list[float] = []  # where the base's panels must also break, while an equiprobable rule integrates

    def value(node, env):
        if isinstance(node, ast.Tuple):  # a vector or a matrix, as a file writes one
            return np.array([value(e, env) for e in node.elts], dtype=float)
        return formulas.evaluate(ast.unparse(node), env)

    def finite(node) -> bool:
        """Whether a distribution's text writes a finite distribution: a base distribution with atoms, a mixture of
        finite ones, or an operation applied to one."""
        spec = spelled[node.func.id]
        if spec["kind"] == "family":
            return "atoms" in root(rows, spec["family"])["properties"]
        if spec["mixes"]:
            return all(finite(p.elts[1]) for p in node.args)
        return finite(node.args[0])

    def base_level(node, env) -> dict:
        """The base measure a continuous distribution's text is built on, with its conditioning and thinnings. The
        maps applied after them are increasing, so they move no probability between intervals of the base's
        coordinate."""
        spec = spelled[node.func.id]
        if spec["kind"] == "operator" and spec["operator"]["name"] in ("mean-one-scaling", "standardizing", "scaling",
                                                                        "exponential-pushforward"):
            return base_level(node.args[0], env)
        d = ev(node, env)
        assert isinstance(d, dict), f"{ast.unparse(node)}: no equiprobable rule for a distribution that is not a " \
                                    f"measure on the line carried through increasing maps"
        return d

    def equiprobable(node, env, n: int) -> tuple[np.ndarray, np.ndarray]:
        """n points, each the mean of a continuous distribution over one of n intervals of equal probability, with
        probability 1/n: the intervals found in the base's coordinate by bisection on its distribution function, and
        each integrated on panels of its own."""
        d = base_level(node, env)
        lo = max(d["lower"], formulas.evaluate(d["base"]["support"]["lower"], {}), -CUTOFF)
        hi = min(d["upper"], formulas.evaluate(d["base"]["support"]["upper"], {}), CUTOFF)

        def cdf(t: float) -> float:
            z, w = base_rule(d["base"], d["lower"], d["upper"], (t,))
            for keep in d["thinning"]:
                w = w * keep(z)
            return float(w[z < t].sum() / w.sum())

        edges = []
        for i in range(1, n):
            a, b = lo, hi
            while True:
                mid = 0.5 * (a + b)
                if mid in (a, b):
                    break
                a, b = (mid, b) if cdf(mid) < i / n else (a, mid)
            edges.append(0.5 * (a + b))
        extra_breaks[:] = edges
        try:
            x, w = _integrate(ev(node, env))
        finally:
            extra_breaks[:] = []
        z, _ = base_rule(d["base"], d["lower"], d["upper"], edges)
        assert len(z) == len(x), "the integrated distribution keeps the base's nodes, in order"
        bins = np.searchsorted(np.asarray(edges), z, side="right")
        points = np.array([float(w[bins == i] @ x[bins == i] / w[bins == i].sum()) for i in range(n)])
        return points, np.full(n, 1.0 / n)

    def discretize(node, env, n: int) -> tuple[np.ndarray, np.ndarray]:
        """Equiprobable(D, n) for the distribution D a node writes: a finite one unchanged, a mixture component by
        component with its point masses kept, and a continuous one by its equiprobable points. A mixture inside an
        operation, such as MeanOne(Mixture(...)), has no rule here."""
        spec = spelled[node.func.id]
        if finite(node):
            return _integrate(ev(node, env))
        if spec["kind"] == "operator" and spec["mixes"]:
            pairs = node.args
            if len(pairs) == 1 and samples._names_j(pairs[0]):
                each = [{**env, "j": j} for j in range(1, samples._count(pairs[0].elts[0], env) + 1)]
                pairs = [pairs[0]] * len(each)
            else:
                each = [env] * len(pairs)
            parts = [(value(p.elts[0], e), discretize(p.elts[1], e, n)) for p, e in zip(pairs, each)]
            return (np.concatenate([x for _, (x, _) in parts]), np.concatenate([wj * w for wj, (_, w) in parts]))
        return equiprobable(node, env, n)

    def operation(node) -> str | None:
        spec = spelled[node.func.id] if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) else None
        return spec["operator"]["name"] if spec and spec["kind"] == "operator" else None

    def truncated_standard_normal(node) -> bool:
        return operation(node) == "interval-conditioning" and ast.unparse(node.args[0]).replace(" ", "") == "Normal(0,1)"

    def stand_in(node):
        """Jumpless(D) for D a truncated lognormal, as the operator's stands_in reads it: D with its truncated normal
        thinned, keeping D's bounds, its standard deviation of the logarithm and its mean. These tests read it at a D
        written with mean one, MeanOne(exp(Standardized(Truncated(Normal(0, 1), bot, top), 0, σ))), where thinning the
        truncated normal under Standardized and MeanOne keeps both."""
        assert operation(node) == "mean-one-scaling", "the tests read Jumpless(D) at a truncated lognormal with mean one"

        def swap(n):
            if truncated_standard_normal(n):
                return ast.Call(func=ast.Name(id="Jumpless", ctx=ast.Load()), args=[n], keywords=[])
            assert operation(n) in ("mean-one-scaling", "exponential-pushforward", "standardizing"), \
                f"{ast.unparse(n)}: Jumpless stands in only for a truncated lognormal"
            return ast.Call(func=n.func, args=[swap(n.args[0]), *n.args[1:]], keywords=[])
        return swap(node)

    def ev(node, env):
        spec = spelled[node.func.id]
        if spec["kind"] == "operator" and spec["operator"]["name"] == "reflection-thinning" \
                and not truncated_standard_normal(node.args[0]):
            return ev(stand_in(node.args[0]), env)
        if spec["kind"] == "family":  # a base distribution, its numbers the coordinates its spelling lists
            chart = spec["chart"]
            values = [value(a, env) for a in node.args]
            point = dict(zip(spec["form"]["arguments"], values))
            assert set(point) == {c["name"] for c in chart["coordinates"]}
            family = root(rows, spec["family"])
            if "state" in family:  # a kernel is a distribution only at a state: its form at a state writes the point
                assert len(values) == len(spec["form"]["arguments"]) + 1, \
                    f"{node.func.id} without its state is a kernel, not a distribution"
                vector = ast.parse(spec["state_form"]["arguments"][-1], mode="eval").body.value.id
                entries = [float(v) for v in np.atleast_1d(point[vector])]
                state = {family["state"]["name"]: entries.index(float(values[-1])) + 1}
                return quadrature(rows, family, to_canonical(chart, point), state)
            assert len(values) == len(spec["form"]["arguments"])
            pending = _pending(rows, family, to_canonical(chart, point))
            return {**pending, "breaks": list(extra_breaks)} if isinstance(pending, dict) and extra_breaks else pending
        op = spec["operator"]["name"]
        if op == "equiprobable-discretization":
            n = value(node.args[1], env)
            assert float(n).is_integer() and n >= 1, "Equiprobable takes a whole number of points from one"
            return discretize(node.args[0], env, int(n))
        if spec["mixes"]:
            pairs = node.args
            if len(pairs) == 1 and samples._names_j(pairs[0]):
                each = [{**env, "j": j} for j in range(1, samples._count(pairs[0].elts[0], env) + 1)]
                pairs = [pairs[0]] * len(each)
            else:
                each = [env] * len(pairs)
            parts = [(value(p.elts[0], e), _integrate(ev(p.elts[1], e))) for p, e in zip(pairs, each)]
            return (np.concatenate([x for _, (x, _) in parts]), np.concatenate([wj * w for wj, (_, w) in parts]))
        inner = ev(node.args[0], env)
        given = dict(zip(spec["form"]["arguments"], (value(a, env) for a in node.args[1:])))  # by the spelling's order
        if op == "mean-one-scaling":
            x, w = _integrate(inner)
            assert np.all(x > 0), "MeanOne applies to a distribution on (0, ∞)"
            return x / float(w @ x), w
        if op == "standardizing":
            x, w = _integrate(inner)
            mean = float(w @ x)
            sd = math.sqrt(float(w @ (x - mean) ** 2))
            assert sd > 0 and given["sd"] > 0, "Standardized applies to a distribution with a positive variance"
            return given["mean"] + given["sd"] * (x - mean) / sd, w
        if op in ("exponential-pushforward", "scaling"):  # a map of the draw, as the operator's row states it
            f = lambda z, m=spec["operator"]["map"], a=given: np.asarray(formulas.evaluate(m, {**a, "z": z}), dtype=float)
            if op == "scaling":
                assert given["scale"] > 0
                g = lambda y, c=given["scale"]: y / c
            else:
                g = lambda y: formulas.FUNCTIONS["log"](y)
            if isinstance(inner, dict):
                return {**inner, "forward": inner["forward"] + [f], "inverse": inner["inverse"] + [g], "standard": False}
            return f(inner[0]), inner[1]
        assert isinstance(inner, dict), f"{node.func.id} applies before any MeanOne, Standardized or Mixture"
        if op == "interval-conditioning":
            lo, hi = given["lower"], given["upper"]
            for g in reversed(inner["inverse"]):
                lo, hi = g(lo), g(hi)
            return {**inner, "lower": max(inner["lower"], lo), "upper": min(inner["upper"], hi)}
        if op == "reflection-thinning":
            lower, upper = inner["lower"], inner["upper"]
            assert inner["standard"] and -INF < lower < 0 < upper, \
                "Jumpless applies to the standard normal truncated below zero, and above zero or not at all"
            weight = spec["operator"]["weight"]
            keep = lambda z, a=lower, b=upper: np.asarray(formulas.evaluate(weight, {"lower": a, "upper": b, "z": z}),
                                                          dtype=float)
            return {**inner, "thinning": inner["thinning"] + [keep]}
        raise AssertionError(f"no rule for the operator {op}")

    return _integrate(ev(ast.parse(text, mode="eval").body, env))


def expectations(x: np.ndarray, w: np.ndarray) -> list[float]:
    """Expectations that tell two distributions on the line apart: bounded ones, the first two moments, and the mean
    of the logarithm where the draw is positive."""
    out = [float(w @ np.arctan(x)), float(w @ np.exp(-np.abs(x))), float(w @ x), float(w @ x**2)]
    if np.all(x > 0):
        out.append(float(w @ np.log(x)))
    return out


def on_the_line(rows: dict, chart: dict) -> bool:
    top = root(rows, rows[chart["family"]])
    return "dimension" not in rows[top.get("built_from", {}).get("base", top["id"])]


def test_generated_files_are_current():
    assert generate.main(["--check"]) == 0


def test_identifiers_are_well_formed_and_unique(table):
    ids = [r["id"] for r in table["rows"]]
    assert len(ids) == len(set(ids))
    assert all(len(i) == 10 and i.startswith("PD_") and i[3:].isdigit() for i in ids)
    assert not set(ids) & set(table["retired"])


def test_every_family_has_its_charts_and_a_canonical_one(rows):
    for fam in rows.values():
        if fam["kind"] != "family":
            continue
        for c in fam["charts"]:
            assert rows[c]["family"] == fam["id"]
        if "subfamily_of" not in fam:
            canonical = [rows[c] for c in fam["charts"] if rows[c]["canonical"]]
            assert [c["id"] for c in canonical] == [fam["canonical_chart"]]


def test_conversions_round_trip(rows):
    checked = 0
    for fam in rows.values():
        if fam["kind"] != "family":
            continue
        top = root(rows, fam)
        canonical = rows[top["canonical_chart"]]
        for chart in charts_of(rows, fam):
            if chart["canonical"]:
                continue
            for p in points(chart):
                back = from_canonical(chart, to_canonical(chart, p))
                assert all(close(back[k], p[k]) for k in p), (chart["qualified_name"], p, back)
                checked += 1
            if "subfamily_of" in fam:
                continue  # a reduced chart reaches only its subfamily
            for c in points(canonical):
                if "covers" in chart and not holds(chart["covers"], c):
                    continue
                again = to_canonical(chart, from_canonical(chart, c))
                assert all(close(again[k], c[k]) for k in c), (chart["qualified_name"], c, again)
    assert checked > 0


def test_means_and_moments_agree_with_the_measures(rows):
    checked = 0
    for fam in root_families(rows):
        props = fam["properties"]
        canonical = rows[fam["canonical_chart"]]
        for p, state in ((p, s) for p in points(canonical) for s in states(fam, p)):
            try:
                x, w = quadrature(rows, fam, p, state)
            except Degenerate:
                continue
            env = {**family_env(fam, p), **state}
            assert close(float(w.sum()), 1.0), (fam["name"], p)
            if "mean" in props:
                assert close(x @ w, formulas.evaluate(props["mean"], env)), (fam["name"], p)
                checked += 1
            if "covariance" in props:
                mean = x @ w
                covariance = (x * w) @ x.T - np.outer(mean, mean)
                assert close(covariance, formulas.evaluate(props["covariance"], env)), (fam["name"], p)
                checked += 1
            moments = props.get("moments", {})
            if "formula" in moments:
                orders = (1, 2, 3) if moments["orders"] == "nonnegative-integers" else (-1.0, 0.5, 1, 2, 3)
                for k in orders:
                    expected = formulas.evaluate(moments["formula"], {**env, "k": k})
                    assert close(float(w @ x**k), expected), (fam["name"], p, k)
                    checked += 1
            support = props.get("support")
            if support:
                lo = formulas.evaluate(support["infimum"], env)
                hi = formulas.evaluate(support["supremum"], env)
                assert np.all((x >= lo) & (x <= hi)), (fam["name"], p)
                at_lo = float(w[x == lo].sum())
                assert close(at_lo, formulas.evaluate(support["mass_at_infimum"], env)), (fam["name"], p)
    assert checked > 0


def test_coordinates_mean_what_they_say(rows):
    """A coordinate stated as an expectation equals that expectation under the law at the point, by quadrature."""
    checked = 0
    for fam in rows.values():
        if fam["kind"] != "family":
            continue
        top = root(rows, fam)
        for chart in charts_of(rows, fam):
            stated = [c for c in chart["coordinates"] if "as_expectation" in c]
            if not stated:
                continue
            for p in points(chart):
                try:
                    x, w = quadrature(rows, top, to_canonical(chart, p))
                except Degenerate:
                    continue
                expect = {"E": lambda g: np.asarray(g(x), dtype=float) @ w}  # a number, a vector or a matrix
                for c in stated:
                    value = formulas.evaluate(c["as_expectation"], expect)
                    assert close(value, p[c["name"]]), (chart["qualified_name"], c["name"], p, value)
                    checked += 1
    assert checked > 0


def test_components_mean_what_they_say(rows):
    """Entry j of a mixture chart's coordinate stated as a component's expectation equals that expectation under
    component j's law, by quadrature."""
    checked = 0
    for fam in rows.values():
        if fam["kind"] != "family":
            continue
        top = root(rows, fam)
        for chart in charts_of(rows, fam):
            stated = [c for c in chart["coordinates"] if "as_component_expectation" in c]
            for p in (points(chart) if stated else []):
                canonical = to_canonical(chart, p)
                env = family_env(top, canonical)
                weights = np.atleast_1d(formulas.evaluate(top["built_from"]["mixture"]["weights"], env))
                for j in range(1, len(weights) + 1):
                    try:
                        x, w = _construct(rows, top["built_from"], {**env, "j": j})
                    except Degenerate:
                        continue
                    expect = {"E": lambda g, x=x, w=w: float(w @ g(x))}
                    for c in stated:
                        value = formulas.evaluate(c["as_component_expectation"], expect)
                        assert close(value, p[c["name"]][j - 1]), (chart["qualified_name"], c["name"], p, j, value)
                        checked += 1
    assert checked > 0


def test_constraints_hold_on_their_subfamilies(rows):
    for fam in rows.values():
        if fam["kind"] != "family" or "subfamily_of" not in fam:
            continue
        top = root(rows, fam)
        for constraint in (rows[c] for c in fam["constraints"]):
            prop = rows[constraint["property"]]["name"]
            target = formulas.evaluate(constraint["value"], {})
            for chart in charts_of(rows, fam):
                for p in points(chart):
                    value = formulas.evaluate(top["properties"][prop], family_env(top, to_canonical(chart, p)))
                    assert constraint["relation"] == "=" and close(value, target), (chart["qualified_name"], p)


def _same_law(rows, fam: dict, here: dict, other: dict, there: dict, label) -> None:
    """The family at a canonical point and another family at one of its own agree in mean and moments."""
    mine, theirs = family_env(fam, here), family_env(other, there)
    assert close(formulas.evaluate(fam["properties"]["mean"], mine),
                 formulas.evaluate(other["properties"]["mean"], theirs)), label
    f = fam["properties"].get("moments", {}).get("formula")
    g = other["properties"].get("moments", {}).get("formula")
    if f and g:
        for k in (1, 2, 3):
            assert close(formulas.evaluate(f, {**mine, "k": k}), formulas.evaluate(g, {**theirs, "k": k})), (label, k)


LIMIT_STEP = 1e-9  # where a family's formulas divide by the coordinate a boundary sets, the limit is taken this near it


def test_boundaries_meet_the_family_they_name(rows):
    """At each boundary the family's mean and moments are the other family's, at every sample point of the other
    canonical coordinates where the canonical chart's other conditions and the boundary's own condition (when) hold.
    Where the formulas divide by the coordinate the boundary sets, they are taken LIMIT_STEP inside the domain."""
    for fam in root_families(rows):
        canonical = rows[fam["canonical_chart"]]
        for b in fam.get("boundaries", []):
            coordinate, _, value = b["where"].partition(" = ")
            chart = rows[b["chart"]]
            free = [c for c in canonical["coordinates"] if c["name"] != coordinate]
            others = [c for c in canonical.get("domain_conditions", []) if coordinate not in formulas.names(c)]
            checked = 0
            for p in points({"coordinates": free, "domain_conditions": others}, free):
                if "when" in b and not holds(b["when"], p):
                    continue
                at = formulas.evaluate(value, p)
                there = to_canonical(chart, {c["name"]: p[c["name"]] for c in chart["coordinates"]})
                try:
                    _same_law(rows, fam, {**p, coordinate: at}, rows[b["family"]], there, (fam["name"], b, p))
                except ZeroDivisionError:
                    try:
                        _same_law(rows, fam, {**p, coordinate: at + LIMIT_STEP}, rows[b["family"]], there,
                                  (fam["name"], b, p, "limit"))
                    except ZeroDivisionError:  # the truncation keeps no mass near the boundary: no limit here
                        raise AssertionError((fam["name"], b, p, "no limit near the boundary")) from None
                checked += 1
            assert checked > 0, (fam["name"], b, "no sample point meets the boundary's conditions")


def test_a_boundary_s_condition_leaves_its_coordinate_free():
    source, digest = generate.load()
    fam = next(f for f in source["families"] if f["name"] == "truncated-lognormal")
    fam["boundaries"][0]["when"] = "sigma < 1 and l <= exp(mu)"
    with pytest.raises(generate.SourceError, match="boundary's when"):
        generate.build(source, digest)


def test_reductions_meet_the_family_they_name(rows):
    for fam in root_families(rows):
        canonical = rows[fam["canonical_chart"]]
        for r in fam.get("reductions", []):
            checked = 0
            chart = rows[r["chart"]]
            for p in points(canonical):
                if not holds(r["when"], family_env(fam, p)):
                    continue
                there = to_canonical(chart, {c["name"]: p[c["name"]] for c in chart["coordinates"]})
                _same_law(rows, fam, p, rows[r["family"]], there, (fam["name"], r, p))
                x, w = quadrature(rows, fam, p)  # a vacuous truncation keeps all the mass
                assert close(float(w @ x), formulas.evaluate(rows[r["family"]]["properties"]["mean"],
                                                             family_env(rows[r["family"]], there)))
                checked += 1
            assert checked > 0, (fam["name"], r, "no sample point satisfies the reduction")


def test_written_forms_and_cross_references(table, rows):
    formats = set(table["ontology"]["formats"])
    for row in rows.values():
        assert set(row.get("written_as", {})) <= formats
        for x in row.get("cross_references", []):
            assert x["iri"].startswith(tuple(table["ontology"]["prefixes"].values()))


def test_an_exact_match_names_one_row(table):
    """skos:exactMatch is transitive, so a target on two rows would make them exact matches of each other."""
    targets = [x["target"] for r in table["rows"] for x in r.get("cross_references", [])
               if x["predicate"] == "skos:exactMatch"]
    assert len(targets) == len(set(targets))
    source, digest = generate.load()
    normal = next(f for f in source["families"] if f["name"] == "normal")
    lognormal = next(f for f in source["families"] if f["name"] == "lognormal")
    lognormal["cross_references"] = lognormal.get("cross_references", []) + [normal["cross_references"][0]]
    with pytest.raises(generate.SourceError, match="exact match of both"):
        generate.build(source, digest)


def test_every_root_family_states_its_canonical_basis(rows):
    for fam in (r for r in rows.values() if r["kind"] == "family" and "subfamily_of" not in r):
        assert fam["canonical_basis"].strip(), fam["name"]


def test_a_deprecated_form_names_a_live_replacement():
    source, digest = generate.load()
    chart = next(c for f in source["families"] if f["name"] == "normal" for c in f["charts"] if c["name"] == "mean-variance")
    form = chart["written_as"]["bellman-sym"][0]
    live = next(c for f in source["families"] if f["name"] == "uniform" for c in f["charts"])["written_as"]["bellman-sym"][0]
    form["deprecated"] = {"since": "0.1.0-draft.5", "replaced_by": "NoSuchHead"}
    with pytest.raises(generate.SourceError, match="does not write"):
        generate.build(source, digest)
    form["deprecated"] = {"since": "0.1.0-draft.5", "replaced_by": live["head"]}
    table = generate.build(source, digest)
    assert "owl:deprecated true" in generate.turtle(table)


# The parameter files' heads renamed at draft 6, each on the chart of the head it replaces.
RENAMED_HEADS = {
    "LogNormal": "LogNormalMeanOne",
    "TruncatedLogNormal": "LogNormalTruncatedMeanOne",
    "JumplessTruncatedLogNormal": "LogNormalTruncatedJumplessMeanOne",
    "Uniform": "UniformMeanOne",
    "LogNormalMixture": "LogNormalMixtureMeanOne",
    "TruncatedLogNormalMixture": "LogNormalTruncatedMixtureMeanOne",
}


def test_a_renamed_head_writes_the_same_form(rows):
    """A parameter-file form renamed at draft 6 and the form that replaced it sit on one chart and differ in the head
    alone: the same fields, formulas, defaults and token for no bound. So a file written with the old head states the
    law it stated, and only its spelling, and with it its hash, was another."""
    found = {}
    for row in rows.values():
        mappings = row.get("written_as", {}).get("parameter-file", [])
        by_head = {f["head"]: f for f in mappings}
        for old in (f for f in mappings if "replaced_by" in f.get("deprecated", {})):
            new = by_head[old["deprecated"]["replaced_by"]]  # on the same chart
            found[old["head"]] = new["head"]
            assert old["deprecated"]["since"] == "0.1.0-draft.6"
            assert new["spelling"] == old["spelling"].replace(old["head"], new["head"], 1)
            same = lambda f: {k: v for k, v in f.items() if k not in ("spelling", "head", "deprecated")}
            assert same(new) == same(old), row["id"]
    assert found == RENAMED_HEADS
    named = [f["head"] for row in rows.values() for f in row.get("written_as", {}).get("parameter-file", [])]
    assert len(named) == len(set(named))  # a parameter file's head names one chart


# The parameter files' mappings that the core read at 0.3.0, each with the chart whose form in the ontology's own format
# a file writes in its place from 0.4.0.
MAPPINGS = {
    "LogNormalMeanOne": "mean-one-lognormal/sd-log",
    "LogNormalTruncatedMeanOne": "mean-one-truncated-lognormal/sd-log-standardized-bounds",
    "LogNormalTruncatedJumplessMeanOne": "mean-one-jumpless-truncated-lognormal/sd-log-standardized-bound",
    "LogNormalMixtureMeanOne": "mean-one-lognormal-mixture/relative-means",
    "LogNormalTruncatedMixtureMeanOne": "mean-one-truncated-lognormal-mixture/relative-means-standardized-bounds",
    "UniformMeanOne": "uniform/endpoints",
    "Degenerate": "point-mass/value",
    "Discrete": "finite-discrete/values-probabilities",
    "Tabulated": "quantile-table/points",
}


def test_every_mapping_of_a_parameter_file_is_deprecated_for_a_form_of_the_ontology_s(rows):
    """No parameter-file mapping is written any longer. Each of the nine the core read at 0.3.0 is deprecated since
    draft 9, with no replacement among the mappings: from the core's 0.4.0 a file writes instead the form, in the
    ontology's own format, of the mapping's own chart, or, for the four whose mean is checked and not built in, of
    its root family's canonical chart. Every point of the mapping's chart is a point that form writes, and the text
    read back is that point."""
    written = {chart["qualified_name"]: (chart, composition) for chart, composition in forms(rows)}
    spelled = heads(rows)
    found = {}
    for row in rows.values():
        for form in row.get("written_as", {}).get("parameter-file", []):
            assert "deprecated" in form, form["head"]
            if "replaced_by" in form["deprecated"]:
                continue
            assert form["deprecated"]["since"] == "0.1.0-draft.9"
            found[form["head"]] = row
    assert set(found) == set(MAPPINGS)
    for head, row in found.items():
        chart, composition = written[MAPPINGS[head]]
        own = chart["id"] == row["id"]
        assert own or (chart["canonical"] and chart["family"] == root(rows, rows[row["family"]])["id"]), head
        checked = 0
        for p in points(row):
            there = p if own else to_canonical(row, p)
            text = text_at(composition, there, spelled)
            back = point_of(composition, text, chart, spelled)
            assert all(close(back[k], there[k]) for k in there), (head, p)
            checked += 1
        assert checked > 0, head


def test_a_kernel_s_form_may_name_its_state(rows):
    """A written form of a kernel's chart may name the kernel's state, and then writes the kernel at that state: its
    third argument is the point in the state's position. A form of a law's chart names its coordinates alone."""
    kernel = next(r for r in rows.values() if r["kind"] == "family" and r["name"] == "finite-markov-kernel")
    state = kernel["state"]["name"]
    chart = rows[kernel["canonical_chart"]]
    naming = [f for f in chart["written_as"]["bellman-sym"] if any(state in formulas.names(a) for a in f["arguments"])]
    assert sorted(f["head"] for f in naming) == ["DiscreteMarkov", "MarkovChain"]
    checked = 0
    for p in points(chart):
        for s in states(kernel, p):
            for f in naming:
                assert formulas.evaluate(f["arguments"][2], {**p, **s}) == p["points"][s[state] - 1]
                checked += 1
    assert checked > 0
    source, digest = generate.load()
    normal = next(c for f in source["families"] if f["name"] == "normal" for c in f["charts"] if c["name"] == "mean-variance")
    normal["written_as"]["bellman-sym"][0]["arguments"] = ["mu", "v", state]
    with pytest.raises(generate.SourceError, match="are allowed here"):
        generate.build(source, digest)


def families_on_rn(rows):
    return [f for f in root_families(rows) if "dimension" in rows[f.get("built_from", {}).get("base", f["id"])]]


def test_the_matrix_samples_are_in_their_domains():
    for m in map(np.array, SAMPLES["positive-definite-matrix"]):
        assert np.array_equal(m, m.T) and np.all(np.linalg.eigvalsh(m) > 0)
    for m in map(np.array, SAMPLES["cholesky-factor"]):
        assert np.array_equal(m, np.tril(m)) and np.all(np.diag(m) > 0)
    assert any(np.count_nonzero(m - np.diag(np.diag(m))) == 0 for m in map(np.array, SAMPLES["positive-definite-matrix"]))


def test_matrix_formulas():
    env = {"A": np.array([[2.0, 1.0], [1.0, 3.0]]), "u": np.array([1.0, -2.0]), "v": np.array([0.5, 4.0])}
    assert close(formulas.evaluate("matmul(A, inverse(A))", env), np.eye(2))
    assert close(formulas.evaluate("matmul(cholesky(A), transpose(cholesky(A)))", env), env["A"])
    assert close(formulas.evaluate("matmul(A, u)", env), [0.0, -5.0])
    assert close(formulas.evaluate("diag(A)", env), [2.0, 3.0])
    assert close(formulas.evaluate("outer(u, v)", env), [[0.5, 4.0], [-1.0, -8.0]])
    assert close(formulas.evaluate("sum(A)", env), [3.0, 4.0])  # a matrix is a vector of its rows
    assert formulas.evaluate("count(A)", env) == 2
    lower = formulas.evaluate("cholesky(A)", env)
    assert np.array_equal(lower, np.tril(lower)) and np.all(np.diag(lower) > 0)
    assert formulas.is_exact("matmul(L, transpose(L))") and formulas.is_exact("inverse(P)")
    assert not formulas.is_exact("cholesky(Sigma)")


def test_a_map_on_rn_acts_point_by_point(rows):
    """The map an operator on ℝⁿ states gives, at many points at once, what it gives at each."""
    by_name = {r["name"]: r for r in rows.values() if r["kind"] == "operator"}
    a, scale = np.array([0.5, -1.0]), np.array([[0.5, 0.0], [0.2, 0.6]])
    z = np.array([[0.3, -1.2, 2.0], [0.0, 0.7, -0.4]])  # three points of ℝ², entry first
    together = formulas.evaluate(by_name["matrix-affine-pushforward"]["map"], {"location": a[:, None], "scale": scale, "z": z})
    for i in range(z.shape[1]):
        alone = formulas.evaluate(by_name["matrix-affine-pushforward"]["map"], {"location": a, "scale": scale, "z": z[:, i]})
        assert close(together[:, i], alone) and close(alone, a + scale @ z[:, i])
    assert close(formulas.evaluate(by_name["coordinate-projection"]["map"], {"entry": 2, "z": z}), z[1])
    assert close(formulas.evaluate(by_name["exponential-pushforward"]["map"], {"z": z}), np.exp(z))


def test_marginals_are_the_families_they_name(rows):
    """Each entry of a draw of a family on ℝⁿ has the law of the family on the line its marginals name: by the tensor
    rule, the entry's first four moments are those of that family's own rule, the coordinates of that family's chart
    mean what they say under the entry's law, and its mean and moments are the ones that family states."""
    checked = 0
    for fam in families_on_rn(rows):
        other, chart = rows[fam["marginals"]["family"]], rows[fam["marginals"]["chart"]]
        for p in points(rows[fam["canonical_chart"]]):
            try:
                x, w = quadrature(rows, fam, p)
            except Degenerate:
                continue
            env = family_env(fam, p)
            values = {k: np.asarray(formulas.evaluate(f, env), dtype=float) for k, f in fam["marginals"]["coordinates"].items()}
            for j in range(x.shape[0]):
                there = {k: float(v[j]) for k, v in values.items()}
                assert all(holds(c, there) for c in chart.get("domain_conditions", []))
                at = to_canonical(chart, there)
                x1, w1 = quadrature(rows, other, at)
                for k in (1, 2, 3, 4):
                    assert close(x[j]**k @ w, x1**k @ w1), (fam["name"], p, j, k)
                expect = {"E": lambda g, j=j: np.asarray(g(x[j]), dtype=float) @ w}
                for c in (c for c in chart["coordinates"] if "as_expectation" in c):
                    assert close(formulas.evaluate(c["as_expectation"], expect), there[c["name"]]), (fam["name"], p, j, c["name"])
                theirs = family_env(other, at)
                assert close(x[j] @ w, formulas.evaluate(other["properties"]["mean"], theirs)), (fam["name"], p, j)
                moments = other["properties"].get("moments", {}).get("formula")
                for k in ((1, 2, 3) if moments else ()):
                    assert close(x[j]**k @ w, formulas.evaluate(moments, {**theirs, "k": k})), (fam["name"], p, j, k)
                checked += 1
    assert checked > 0


def test_a_diagonal_covariance_is_a_product(rows):
    """Where the covariance matrix of the underlying normal is diagonal, the entries are independent: a mixed moment
    is the product of the entries' moments. Where it is not, the stated covariance of the first two entries is not
    zero."""
    products = correlated = 0
    for fam in families_on_rn(rows):
        for p in points(rows[fam["canonical_chart"]]):
            try:
                x, w = quadrature(rows, fam, p)
            except Degenerate:
                continue
            sigma = p["Sigma"]
            if np.count_nonzero(sigma - np.diag(np.diag(sigma))) == 0:
                for a, b in ((1, 1), (1, 2), (2, 1), (2, 2)):
                    assert close((x[0]**a * x[1]**b) @ w, (x[0]**a @ w) * (x[1]**b @ w)), (fam["name"], p, a, b)
                products += 1
            else:
                covariance = formulas.evaluate(fam["properties"]["covariance"], family_env(fam, p))
                assert abs(covariance[0][1]) > 1e-3, (fam["name"], p)
                correlated += 1
    assert products > 0 and correlated > 0


def test_marginals_and_covariance_belong_to_a_family_on_rn():
    source, digest = generate.load()
    normal = next(f for f in source["families"] if f["name"] == "normal")
    joint = next(f for f in source["families"] if f["name"] == "multivariate-normal")
    normal["marginals"] = dict(joint["marginals"])
    with pytest.raises(generate.SourceError, match="marginals are of a family on ℝⁿ"):
        generate.build(source, digest)
    del normal["marginals"]
    normal["properties"]["covariance"] = "sigma**2"
    with pytest.raises(generate.SourceError, match="a covariance is a property of a family on ℝⁿ"):
        generate.build(source, digest)
    del normal["properties"]["covariance"]
    joint["marginals"]["coordinates"] = {"mu": "mu"}
    with pytest.raises(generate.SourceError, match="must give exactly"):
        generate.build(source, digest)


# The ontology's own spellings, as the owner took them on 2026-12-03 from the survey of practice: each head with the
# numbers it takes, in order. A base distribution's are coordinates of its chart; an operation's follow the
# distribution it applies to, and are its own arguments. Mixture takes pairs, and lists none.
SPELLINGS = {
    "Normal": ["mu", "sigma"], "LogNormal": ["mu", "sigma"], "Uniform": ["a", "b"], "PointMass": ["x"],
    "FiniteDiscrete": ["values", "probs"], "QuantileTable": ["q", "u"], "Bernoulli": ["p"],
    "MultivariateNormal": ["mu", "Sigma"], "MultivariateLogNormal": ["mu", "Sigma"],
    "Gumbel": ["mu", "s"], "Categorical": ["f"], "MarkovChain": ["Pi", "points"],
    "Truncated": ["lower", "upper"], "Jumpless": [], "exp": [], "Standardized": ["mean", "sd"], "Scaled": ["scale"],
    "MeanOne": [], "Stationary": [], "Mixture": None, "Equiprobable": ["n"],
}


def test_the_spellings_are_the_ones_taken(rows):
    """The heads of the ontology's own format and the order of their numbers are the ones decided, and each is one
    row's: a base distribution's on a chart of a root family, an operation's on its operator. None takes a default."""
    spelled = heads(rows)
    assert {head: spec["form"].get("arguments") for head, spec in spelled.items()} == SPELLINGS
    for head, spec in spelled.items():
        assert "defaults" not in spec["form"] and "none" not in spec["form"], head
        if spec["kind"] == "family":
            assert "subfamily_of" not in spec["family"], head
    assert spelled["exp"]["function"] and not any(s["function"] for h, s in spelled.items() if h != "exp")
    # a kernel's spelling, and its form at a state, which writes the current point
    assert spelled["MarkovChain"]["state_form"]["arguments"] == ["Pi", "points", "points[i]"]
    assert spelled["MarkovChain"]["arities"] == {2, 3}
    assert [h for h, s in spelled.items() if "state_form" in s] == ["MarkovChain"]


def test_a_form_is_its_chart_s_own_measure(rows):
    """A chart's form in the ontology's own format, its spellings nested, is the chart's own measure at every sample
    point: as the form states it in the chart's coordinates, and as the text a file writes there, read back."""
    spelled = heads(rows)
    checked: dict[str, int] = {}
    wanted = set()
    for chart, composition in forms(rows):
        state = state_of(rows, chart)
        if not on_the_line(rows, chart) or (state and not names_state(composition, state)):
            continue  # a distribution on ℝⁿ is checked elsewhere; a kernel is one only at a state
        wanted.add(chart["qualified_name"])
        top = root(rows, rows[chart["family"]])
        for p in written_points(rows, chart, composition):
            coordinates = {k: v for k, v in p.items() if k != state}
            at = {state: p[state]} if state in p else None
            try:
                expected = expectations(*quadrature(rows, top, to_canonical(chart, coordinates), at))
                stated = expectations(*compose(rows, composition, p))
                read_back = expectations(*compose(rows, text_at(composition, p, spelled), {}))
            except Degenerate:
                continue
            assert close(stated, expected), (chart["qualified_name"], p)
            assert close(read_back, expected), (chart["qualified_name"], p)
            checked[chart["qualified_name"]] = checked.get(chart["qualified_name"], 0) + 1
    assert set(checked) == wanted
    # the new spellings of draft 10, at every sample point, the kernel at each of its states
    assert checked["type-1-extreme-value/location-scale"] == 9
    assert checked["categorical/weights"] == 4
    assert checked["finite-markov-kernel/transitions-points"] == 13
    # the two-sided jumpless truncated lognormal of draft 10, at the 3 x 7 sample points its bounds' floor keeps
    assert checked["mean-one-two-sided-jumpless-truncated-lognormal/sd-log-standardized-bounds"] == 21
    # the forms the parameter files write, at every sample point of their charts
    assert checked["mean-one-lognormal/sd-log"] == 3
    assert checked["mean-one-truncated-lognormal/sd-log-standardized-bounds"] == 15
    assert checked["mean-one-jumpless-truncated-lognormal/sd-log-standardized-bound"] == 9
    assert checked["mean-one-lognormal-mixture/relative-means"] == 5
    assert checked["mean-one-truncated-lognormal-mixture/relative-means-standardized-bounds"] == 5


def test_a_text_states_one_point_of_one_chart(rows):
    """What a file writes is read back to the point it was written at, and it is the form of no other chart: a text
    has one identity, its chart's identifier and that chart's coordinates."""
    spelled = heads(rows)
    every = list(forms(rows))
    checked = 0
    for chart, composition in every:
        state = state_of(rows, chart)
        for p in written_points(rows, chart, composition):
            text = text_at(composition, p, spelled)
            back = point_of(composition, text, chart, spelled, state)
            expected = {k: v for k, v in p.items() if k != state}
            if state in p:  # the kernel at a state writes the current point
                expected[STATE] = float(formulas.evaluate(spelled["MarkovChain"]["state_form"]["arguments"][-1], p))
            assert identity(chart, back) == identity(chart, expected), (chart["qualified_name"], text)
            for other, theirs in every:
                if (other["id"], theirs) != (chart["id"], composition):
                    with pytest.raises(ValueError):
                        point_of(theirs, text, other, spelled, state_of(rows, other))
            checked += 1
    assert checked > 0
    # a kernel's identity, and the kernel's at a state, which ends with the current point
    chart = rows["PD_0000050"]
    kernel = point_of("MarkovChain(Pi, points)", "MarkovChain(((0.9, 0.1), (0.2, 0.8)), (-0.25, 0.25))", chart, spelled, "i")
    assert identity(chart, kernel) == ["PD_0000050", [[0.9, 0.1], [0.2, 0.8]], [-0.25, 0.25]]
    at = point_of("MarkovChain(Pi, points, points[i])", "MarkovChain(((0.9, 0.1), (0.2, 0.8)), (-0.25, 0.25), 0.25)",
                  chart, spelled, "i")
    assert identity(chart, at) == ["PD_0000050", [[0.9, 0.1], [0.2, 0.8]], [-0.25, 0.25], 0.25]
    # the current point must be one of the points
    with pytest.raises(ValueError, match="none of points"):
        point_of("MarkovChain(Pi, points, points[i])", "MarkovChain(((0.9, 0.1), (0.2, 0.8)), (0.5, 1.5), 1)",
                 chart, spelled, "i")


def test_normal_mass_keeps_the_upper_tail_s_digits():
    """normal_mass(lo, hi) is Φ(hi) − Φ(lo), for one pair of numbers or for vectors of them; above zero it keeps the
    digits that a difference of two numbers close to one would lose."""
    for lo, hi in ((-1.0, 0.5), (-9.0, -8.0), (8.0, 9.0), (0.3, float("inf")), (-float("inf"), 0.2)):
        tail = formulas.evaluate("Phi(-lo) - Phi(-hi)", {"lo": lo, "hi": hi})
        head = formulas.evaluate("Phi(hi) - Phi(lo)", {"lo": lo, "hi": hi})
        expected = tail if lo > 0 else head
        assert close(formulas.evaluate("normal_mass(lo, hi)", {"lo": lo, "hi": hi}), expected), (lo, hi)
        vector = formulas.evaluate("normal_mass(lo, hi)", {"lo": np.array([lo, -2.0]), "hi": np.array([hi, -1.0])})
        assert close(vector, [expected, formulas.evaluate("Phi(-1) - Phi(-2)", {})]), (lo, hi)
    stable, naive = formulas.evaluate("Phi(-8) - Phi(-9)", {}), formulas.evaluate("Phi(9) - Phi(8)", {})
    assert formulas.evaluate("normal_mass(8, 9)", {}) == stable and abs(naive - stable) > 0.05 * stable


def test_the_two_sided_jumpless_is_a_brownian_motion_kept_between_its_bounds(rows):
    """Jumpless keeps a draw at z with the probability that a Brownian bridge from zero to z stays between the bounds.
    With no upper bound that is the one-sided weight, 1 − exp(2a(z − a)). With one it is zero at both bounds, and
    integrated against the normal it is the probability that a Brownian motion from zero stays between them up to time
    one, which the images give and which the series in sines, the eigenfunctions on the interval, gives independently,
    as HARK computes it. The bounds' floor keeps 7 of the 9 pairs of sample bounds and refuses the two narrowest."""
    z = np.linspace(-2.9, 4.0, 12)
    assert close(formulas.evaluate("bridge(-3, inf, z)", {"z": z}), 1 - np.exp(2 * -3.0 * (z + 3.0)))
    mass = ("sum(normal_mass(lo - added_images(lo, hi), hi - added_images(lo, hi)))"
            " - sum(normal_mass(lo - subtracted_images(lo, hi), hi - subtracted_images(lo, hi)))")
    nodes, weights = np.polynomial.legendre.leggauss(64)
    for lo, hi in ((-3.0, 0.9), (-1.3, 0.05), (-0.25, 0.9), (-1.0, 1.0), (-2.0, 3.0)):
        env = {"lo": lo, "hi": hi}
        # zero at both bounds, and rising linearly from each: a millionth inside, a few millionths
        for at in (lo + 1e-6, hi - 1e-6):
            assert 0.0 < formulas.evaluate("bridge(lo, hi, at)", {**env, "at": at}) < 1e-4, (lo, hi, at)
        n = np.arange(1, 401, 2)
        sines = float(np.sum(4 / (n * np.pi) * np.sin(n * np.pi * -lo / (hi - lo))
                             * np.exp(-0.5 * (n * np.pi / (hi - lo)) ** 2)))
        assert close(formulas.evaluate(mass, env), sines), (lo, hi)
        x = (lo + hi) / 2 + (hi - lo) / 2 * nodes
        kept = (hi - lo) / 2 * weights @ (formulas.FUNCTIONS["phi"](x) * formulas.evaluate("bridge(lo, hi, x)", {**env, "x": x}))
        assert close(kept, sines), (lo, hi)
    chart = next(r for r in rows.values() if r.get("qualified_name") == "two-sided-jumpless-truncated-lognormal/"
                 "meanlog-sdlog-standardized-bounds")
    pairs = [(b, t) for b in SAMPLES["negative"] for t in SAMPLES["positive"]]
    floor = chart["domain_conditions"][0]
    assert [p for p in pairs if not holds(floor, {"bot": p[0], "top": p[1]})] == [(-0.25, 0.05), (-0.25, 0.3)]
    with pytest.raises(formulas.FormulaError, match="too narrow"):
        formulas.evaluate("added_images(-0.001, 0.001)", {})
    # a one-sided text is no point of the two-sided chart, and a two-sided text none of the one-sided one
    spelled = heads(rows)
    written = {c["qualified_name"]: (c, f) for c, f in forms(rows)}
    one, one_form = written["mean-one-jumpless-truncated-lognormal/sd-log-standardized-bound"]
    two, two_form = written["mean-one-two-sided-jumpless-truncated-lognormal/sd-log-standardized-bounds"]
    with pytest.raises(ValueError, match="outside its domain"):
        point_of(two_form, "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -3, inf)), 0, 0.1)))", two, spelled)
    with pytest.raises(ValueError, match="where the form fixes inf"):
        point_of(one_form, "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -3, 3)), 0, 0.1)))", one, spelled)
    assert point_of(two_form, "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -3, 3)), 0, 0.1)))",
                    two, spelled) == {"sd_log": 0.1, "bot": -3.0, "top": 3.0}
    with pytest.raises(ValueError, match="outside the chart's condition"):
        point_of(two_form, "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -0.25, 0.3)), 0, 0.1)))",
                 two, spelled)


def _Phi_inverse(p: float) -> float:
    """The standard normal quantile, by bisection on Φ to the last representable number."""
    a, b = -40.0, 40.0
    while True:
        mid = 0.5 * (a + b)
        if mid in (a, b):
            return mid
        a, b = (mid, b) if formulas.FUNCTIONS["Phi"](mid) < p else (a, mid)


def test_the_equiprobable_discretization(rows):
    """Equiprobable(D, n) is n points, each the mean of D over one of n intervals of equal probability, with
    probability 1/n. At sample points of the parameter files' truncated lognormal with mean one its points are the
    closed form's: the truncated normal's quantiles, and each interval's mean of exp(μ + σZ) by differences of Φ. On
    the other lognormal forms with mean one the points rise, lie inside the support and keep the mean. A mixture keeps
    its point mass and discretizes its continuous component; a finite distribution is unchanged. As n grows the points'
    second moment approaches the distribution's, the limit the operation records."""
    spelled = heads(rows)
    written = {c["qualified_name"]: (c, f) for c, f in forms(rows)}
    mass = formulas.FUNCTIONS["normal_mass"]
    chart, composition = written["mean-one-truncated-lognormal/sd-log-standardized-bounds"]
    checked = 0
    for p in list(points(chart))[::3]:
        c = to_canonical(chart, p)
        mu, sigma, bot, top = c["mu"], c["sigma"], p["bot"], p["top"]
        text = text_at(composition, p, spelled)
        for n in (1, 2, 7):
            try:
                x, w = compose(rows, f"Equiprobable({text}, {n})", {})
            except Degenerate:
                continue
            lo, hi = formulas.FUNCTIONS["Phi"](bot), formulas.FUNCTIONS["Phi"](top)
            z = [bot] + [_Phi_inverse(lo + i / n * (hi - lo)) for i in range(1, n)] + [top]
            expected = [math.exp(mu + sigma**2 / 2) * mass(z[i] - sigma, z[i + 1] - sigma) / mass(z[i], z[i + 1])
                        for i in range(n)]
            assert close(w, np.full(n, 1.0 / n)) and close(x, expected), (p, n)
            assert close(float(w @ x), 1.0), (p, n)
            checked += 1
    assert checked >= 10
    for name in ("mean-one-lognormal/sd-log", "mean-one-jumpless-truncated-lognormal/sd-log-standardized-bound",
                 "mean-one-two-sided-jumpless-truncated-lognormal/sd-log-standardized-bounds"):
        chart, composition = written[name]
        top_family = root(rows, rows[chart["family"]])
        support = top_family["properties"]["support"]
        for p in list(points(chart))[:3]:
            text = text_at(composition, p, spelled)
            x, w = compose(rows, f"Equiprobable({text}, 7)", {})
            y, v = compose(rows, text, {})
            env = family_env(top_family, to_canonical(chart, p))
            assert close(w, np.full(7, 1 / 7)) and np.all(np.diff(x) > 0), (name, p)
            assert np.all(x > formulas.evaluate(support["infimum"], env)), (name, p)
            assert np.all(x < formulas.evaluate(support["supremum"], env)), (name, p)
            assert close(float(w @ x), float(v @ y)), (name, p)
    # a mixture's point mass kept, and its continuous component discretized; a finite distribution unchanged
    employed = "MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))"
    p_zero, at = 0.07, 0.3
    scale = (1 - p_zero * at) / (1 - p_zero)
    x, w = compose(rows, f"Equiprobable(Mixture(({p_zero}, PointMass({at})), ({1 - p_zero}, Scaled({employed}, "
                         f"{scale}))), 7)", {})
    assert len(x) == 8 and close(float(w[x == at].sum()), p_zero) and close(float(w @ x), 1.0)
    assert close(w[x != at], np.full(7, (1 - p_zero) / 7))
    x, w = compose(rows, "Equiprobable(FiniteDiscrete((0.5, 1.5), (0.25, 0.75)), 3)", {})
    assert close(x, [0.5, 1.5]) and close(w, [0.25, 0.75])
    # the limit: as n grows, the second moment the points lose to the spread within each interval goes to zero
    text = "MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.3)))"
    y, v = compose(rows, text, {})
    second = float(v @ y**2)
    gaps = []
    for n in (3, 9, 27):
        x, w = compose(rows, f"Equiprobable({text}, {n})", {})
        gaps.append(second - float(w @ x**2))
    assert gaps[2] > 0 and gaps[1] < gaps[0] / 2 and gaps[2] < gaps[1] / 2, gaps  # at least halved as n triples
    for bad in ("Equiprobable(Normal(0, 1), 0)", "Equiprobable(Normal(0, 1), 2.5)"):
        with pytest.raises(AssertionError, match="whole number of points"):
            compose(rows, bad, {})


def test_an_approximation_s_text_has_an_identity(rows):
    """A text that applies an approximation to a whole distribution states the operation's identifier, then the
    identity of the distribution it applies to, then the operation's numbers. The distribution's text must be the form
    of one chart, a kernel only at a state, and Equiprobable's n a whole number from one."""
    spelled = heads(rows)
    checked = 0
    for chart, composition in forms(rows):
        state = state_of(rows, chart)
        if state and not names_state(composition, state):
            continue  # a kernel is a distribution only at a state
        p = next(iter(written_points(rows, chart, composition)))
        text = text_at(composition, p, spelled)
        inner = identity(chart, point_of(composition, text, chart, spelled, state))
        assert samples.approximation_identity(rows, f"Equiprobable({text}, 7)") == ["PD_0000093", inner, 7], text
        checked += 1
    assert checked == len(list(forms(rows))) - 1
    for text, refusal in (("Equiprobable(Normal(0, 1), 0)", "whole number from one"),
                          ("Equiprobable(Normal(0, 1), 2.5)", "whole number from one"),
                          ("Equiprobable(Normal(0, 1))", "takes a distribution"),
                          ("Equiprobable(Normal(0, 1), n=7)", "takes a distribution"),
                          ("Equiprobable(Normel(0, 1), 7)", "form of 0 charts"),
                          ("Equiprobable(MarkovChain(((0.9, 0.1), (0.2, 0.8)), (-0.25, 0.25)), 7)", "form of 0 charts"),
                          ("MeanOne(LogNormal(0, 0.1))", "does not apply an approximation")):
        with pytest.raises(ValueError, match=refusal):
            samples.approximation_identity(rows, text)


def test_an_approximation_records_what_it_converges_to(rows):
    """An operation that approximates the distribution it applies to records its limit: the arguments whose growth makes
    it converge, and what it converges to. Equiprobable alone does so far, converging to its operand as n grows; the
    generator refuses a limit that grows what is not an argument."""
    assert rows["PD_0000093"]["limit"] == {"grows": ["n"], "to": "operand"}
    assert [r["id"] for r in rows.values() if r["kind"] == "operator" and "limit" in r] == ["PD_0000093"]
    source, digest = generate.load()
    equiprobable = next(o for o in source["operators"] if o["name"] == "equiprobable-discretization")
    equiprobable["limit"]["grows"] = ["m"]
    with pytest.raises(generate.SourceError, match="not its arguments"):
        generate.build(source, digest)


def test_jumpless_stands_in_for_a_truncated_lognormal(rows):
    """Jumpless(D), D a truncated lognormal, is a stand-in for D and no approximation of it: it keeps D's bounds, its
    standard deviation of the logarithm and its mean, and departs from D by an amount the bounds fix. The departure the
    row states is checked against the operator's own weight, integrated against the normal: the mass the truncation
    leaves out of the normal, and the mass the thinning leaves out."""
    jumpless = rows["PD_0000064"]
    s = jumpless["stands_in"]
    assert "limit" not in jumpless and s["for"] == ["PD_0000029"] and s["gives"] == ["PD_0000065", "PD_0000088"]
    for sd, bot, top in ((0.05, -3, "inf"), (0.1, -3, 3), (0.2, -2.5, 2)):
        d = f"MeanOne(exp(Standardized(Truncated(Normal(0, 1), {bot}, {top}), 0, {sd})))"
        x, w = compose(rows, f"Jumpless({d})", {})
        same = compose(rows, f"MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), {bot}, {top})), 0, {sd})))", {})
        assert np.allclose(x, same[0]) and np.allclose(w, same[1])
        log_x = np.log(x)
        assert close(float(w @ x), 1.0) and close(math.sqrt(float(w @ log_x ** 2) - float(w @ log_x) ** 2), sd)
        assert not np.allclose(expectations(x, w), expectations(*compose(rows, d, {})), rtol=1e-6)
    normal = next(r for r in rows.values() if r["kind"] == "measure" and r["name"] == "standard-normal")
    stated = {(-3, INF): ("0.135", "0.270"), (-3, 3): ("0.270", "0.540"), (-2, 2): ("4.55", "9.10")}
    for (bot, top), (truncated, thinned) in stated.items():
        z, w = base_rule(normal, -CUTOFF, CUTOFF, (bot, top))
        inside = (z >= bot) & (z <= top)
        keep = np.asarray(formulas.evaluate(jumpless["weight"], {"lower": bot, "upper": top, "z": z[inside]}), dtype=float)
        for figure, mass in ((truncated, 1 - float(w[inside].sum())), (thinned, 1 - float(w[inside] @ keep))):
            assert f"{figure} " in s["departure"] or f"{figure} percent" in s["departure"], figure
            assert abs(100 * mass - float(figure)) < 0.5 * 10 ** -(len(figure.split(".")[1])), (bot, top, figure, mass)
    with pytest.raises(AssertionError, match="stands in only"):
        compose(rows, "Jumpless(MeanOne(exp(Normal(0, 0.1))))", {})


def test_the_location_cancels_under_mean_one(rows):
    """MeanOne divides every draw by the mean, so the scale of what it is given cancels: under exp, the location of
    the logarithm. A form under MeanOne therefore fixes that location at zero, and a mixture's means of the logarithm
    are relative, their weighted sum zero: any other number there would write the same distribution a second way."""
    same = lambda a, b: close(expectations(*compose(rows, a, {})), expectations(*compose(rows, b, {})))
    assert same("MeanOne(LogNormal(0, 0.3))", "MeanOne(LogNormal(0.7, 0.3))")
    assert same("MeanOne(exp(Standardized(Truncated(Normal(0, 1), -2, 0.5), 0, 0.3)))",
                "MeanOne(exp(Standardized(Truncated(Normal(0, 1), -2, 0.5), 0.7, 0.3)))")
    assert same("MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -1.3, inf)), 0, 0.3)))",
                "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -1.3, inf)), -0.4, 0.3)))")
    assert same("MeanOne(Mixture((0.25, LogNormal(-0.3, 0.1)), (0.75, LogNormal(0.1, 0.2))))",
                "MeanOne(Mixture((0.25, LogNormal(0.2, 0.1)), (0.75, LogNormal(0.6, 0.2))))")
    assert not same("MeanOne(LogNormal(0, 0.3))", "MeanOne(LogNormal(0, 0.4))")
    # so a text that writes another location is the form of no chart
    spelled = heads(rows)
    chart, composition = next((c, f) for c, f in forms(rows) if c["qualified_name"] == "mean-one-lognormal/sd-log")
    assert point_of(composition, "MeanOne(LogNormal(0, 0.3))", chart, spelled) == {"sigma": 0.3}
    with pytest.raises(ValueError, match="where the form fixes 0"):
        point_of(composition, "MeanOne(LogNormal(0.7, 0.3))", chart, spelled)


def test_the_operations_the_income_shock_needs(rows):
    """A point mass, a constant times a distribution, and their mixture: with probability p the draw is a point, and
    otherwise a draw of mean one times a constant that keeps the mixture's mean at one."""
    p_zero, at, sd = 0.07, 0.3, 0.1
    scale = (1 - p_zero * at) / (1 - p_zero)
    employed = f"MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, {sd})))"
    x, w = compose(rows, f"Mixture(({p_zero}, PointMass({at})), ({1 - p_zero}, Scaled({employed}, {scale})))", {})
    assert close(float(w.sum()), 1.0) and close(float(w @ x), 1.0)
    assert close(float(w[x == at].sum()), p_zero) and float(x.min()) == at
    y, v = compose(rows, employed, {})
    assert close(float(w[x != at] @ np.log(x[x != at])) / (1 - p_zero), float(v @ np.log(y)) + math.log(scale))
    # scaling the whole mixture to mean one would move the point, which is why the scaling is the component's
    z, _ = compose(rows, f"MeanOne(Mixture(({p_zero}, PointMass({at})), ({1 - p_zero}, {employed})))", {})
    assert close(float(z.min()), at / (p_zero * at + 1 - p_zero)) and float(z.min()) > at


def test_a_form_takes_its_arguments_by_position_and_calls_what_the_ontology_spells():
    source, digest = generate.load()
    family = next(f for f in source["families"] if f["name"] == "mean-one-jumpless-truncated-lognormal")
    form = next(c for c in family["charts"] if c["name"] == "sd-log-standardized-bound")["written_as"]["ontology"][0]
    good = form["composition"]
    assert good == "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, inf)), 0, sd_log)))"
    for broken, refusal in (
            (good.replace("Normal", "Normel"), "not a call of one"),
            (good.replace("bot, inf", "bot=bot, top=inf"), "by name"),
            (good.replace("bot, inf", "bot"), "takes 2 argument"),
            (good.replace("0, sd_log", "0, d"), "are allowed here"),
            ("MeanOne(LogNormal(0, sd_log), LogNormal(0, sd_log))", "applies to 1 distribution"),
            ("MeanOne(exp(sd_log))", "applies to a distribution"),
            ("MeanOne(Standardized(0, 1, Normal(0, 1)))", "applies to a distribution"),
            ("MeanOne(Mixture((0.5, 0.5), LogNormal(0, sd_log)))", "takes pairs"),
            ("MeanOne(Mixture((0.5, LogNormal(bot[j], sd_log)), (0.5, LogNormal(0, sd_log))))", "are allowed here"),
            (good[len("MeanOne("):-1], "the head of a composition")):
        form["composition"] = broken
        with pytest.raises(generate.SourceError, match=refusal):
            generate.build(source, digest)
    form["composition"] = good
    form["arguments"] = ["sd_log", "bot"]
    with pytest.raises(generate.SourceError, match="are written in it"):
        generate.build(source, digest)


def test_the_file_of_sample_points_is_current_and_reads_back(rows):
    """The file is what the module writes today, its supports to the tolerance of floating point across machines, and
    each of its texts parses to the tree beside it and states the identity beside it."""
    assert samples.main(["--check"]) == 0
    written = json.loads(samples.FILE.read_text(encoding="utf-8"))
    today = json.loads(samples.samples_json(generate.build(*generate.load())))
    assert samples.differences(written, today) == []
    # a support moved in its last digits is the same file; moved further, or a text or a number written moved, is not
    shifted = json.loads(json.dumps(written))
    point = next(p for f in shifted["forms"] for p in f["points"] if p.get("support", {}).get("supremum"))
    point["support"]["supremum"] *= 1 + 1e-15
    assert samples.differences(shifted, today) == []
    point["support"]["supremum"] *= 1 + 1e-9
    assert samples.differences(shifted, today) != []
    shifted = json.loads(json.dumps(written))
    shifted["forms"][0]["points"][0]["identity"][1] = 0.123
    assert samples.differences(shifted, today) != []
    content = json.loads(samples.FILE.read_text(encoding="utf-8"))
    spelled = heads(rows)
    checked = 0
    for entry in content["forms"]:
        chart = rows[entry["chart"]]
        assert entry["coordinates"] == [c["name"] for c in chart["coordinates"]]
        for point in entry["points"]:
            assert tree_of(point["text"]) == point["tree"]
            read = point_of(entry["form"], point["text"], chart, spelled, state_of(rows, chart))
            assert identity(chart, read) == point["identity"]
            at_state = names_state(entry["form"], state_of(rows, chart))
            assert len(point["identity"]) == 1 + len(entry["coordinates"]) + at_state  # the current point, at a state
            assert point["identity"][0] == entry["chart"]
            checked += 1
    assert checked == sum(len(e["points"]) for e in content["forms"]) > 100
    assert {"PD_0000019", "PD_0000032", "PD_0000068", "PD_0000054", "PD_0000058",
            "PD_0000035", "PD_0000021", "PD_0000043", "PD_0000061"} <= {e["chart"] for e in content["forms"]}


def test_the_turtle_file_parses():
    rdflib = pytest.importorskip("rdflib")
    graph = rdflib.Graph()
    graph.parse(generate.TURTLE, format="turtle")
    table = generate.build(*generate.load())
    ns = table["ontology"]["namespace"]
    owl = rdflib.Namespace("http://www.w3.org/2002/07/owl#")
    for row in table["rows"]:
        subject = rdflib.URIRef(ns + row["id"])
        assert (subject, rdflib.RDF.type, owl.NamedIndividual) in graph, row["id"]
        assert (subject, rdflib.RDFS.label, None) in graph, row["id"]
    ontologies = list(graph.subjects(rdflib.RDF.type, owl.Ontology))
    assert ontologies == [rdflib.URIRef(ns.rstrip("/"))]
