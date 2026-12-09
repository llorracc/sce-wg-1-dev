"""Sample points of the charts, and the file of every form of the format ontology written at them.

    uv run --with pyyaml --with jsonschema --with numpy python samples.py            # write the file
    uv run --with pyyaml --with jsonschema --with numpy python samples.py --check    # exit 1 if it is out of date

The ontology's tests integrate each family at sample points of its charts: every combination of each coordinate's
sample values, by its domain, at which the chart's joint conditions hold. This module holds those points and what
carries one between charts.

It also writes probability-distributions.samples.json. For each chart that has a form in the format ontology, the file
gives the form at sample points of the chart: the text a file would write, the tree that text parses to, the identity
of what it states, and the support of the distribution. The identity is the chart's identifier followed by its
coordinates, in the chart's order: the numbers the text writes and no others. A kernel's form at a state is written
at each state of each sample point, and its identity ends with the one number more that it writes, the current point.
A reader of the ontology's spellings can test itself against the file without running any code of the ontology.

In the file a tree is nested lists: a call is its head, a string, followed by its arguments; a pair or a vector is the
list of its entries. null stands for no bound: −∞ where a lower bound or an infimum is written, ∞ where an upper bound
or a supremum is.

The texts, trees and identities are written from the sample values themselves, so they are the same on every machine.
A support is computed, by the root family's formulas in floating point, and its last digits can differ between
machines, with their mathematical libraries and processors. So `--check` requires the file's texts, trees and
identities to be exactly the ones written today, and its supports to agree with today's to a relative 1e-12, the
tolerance of the ontology's tests.
"""

from __future__ import annotations

import argparse
import ast
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

import formulas
import generate

INF = math.inf
FORMAT = generate.ONTOLOGY
FILE = generate.HERE / "probability-distributions.samples.json"
MOST = 16  # the most sample points of one chart that the file writes, spread over all of them

SAMPLES = {
    "real": (-1.3, 0.0, 0.45),
    "positive": (0.05, 0.3, 0.9),
    "negative": (-3.0, -1.3, -0.25),
    "unit-interval": (0.0, 0.3, 1.0),
    "extended-real": (-INF, -2.0, 0.5, INF),
    "extended-nonnegative": (0.0, 0.6, 1.4, INF),
    # vectors of two and three entries; a chart's joint conditions keep the combinations that fit together
    "real-vector": ([-0.25, 0.25], [-0.5, 0.0, 0.5], [0.5, 1.5], [0.5, 1.0, 1.5], [0.5, 0.75, 2.0],
                    [0.5, 0.5, 1.0, 2.0]),
    "positive-vector": ([0.5, 1.5], [0.5, 1.0, 1.5], [0.05, 0.3], [0.1, 0.2, 0.4], [0.5, 0.75, 2.0],
                        [0.5, 0.5, 1.0, 2.0]),
    "unit-interval-vector": ([0.0, 1.0], [0.0, 0.25, 1.0], [0.0, 0.5, 1.0], [0.0, 0.5, 0.5, 1.0]),
    "extended-real-vector": ([-2.0, -INF], [-3.0, -2.0, -INF], [2.0, INF], [3.0, 2.0, INF]),
    "extended-nonnegative-vector": ([0.0, 0.5], [0.0, 0.2, 0.5], [0.0, 0.0], [2.0, INF], [3.0, 2.0, INF], [INF, INF]),
    "probability-vector": ([0.5, 0.5], [0.25, 0.5, 0.25], [0.75, 0.25], [0.0, 1.0]),
    "positive-probability-vector": ([0.5, 0.5], [0.25, 0.5, 0.25], [0.75, 0.25]),
    "stochastic-matrix": ([[0.9, 0.1], [0.2, 0.8]], [[0.5, 0.25, 0.25], [0.1, 0.8, 0.1], [0.0, 0.5, 0.5]]),
    # square matrices of two and three rows; the first of each size is not diagonal, and one of two rows is
    "positive-definite-matrix": ([[0.25, 0.1], [0.1, 0.5]], [[0.3, 0.0], [0.0, 0.2]],
                                 [[0.4, -0.15, 0.05], [-0.15, 0.3, 0.1], [0.05, 0.1, 0.5]]),
    "cholesky-factor": ([[0.5, 0.0], [0.2, 0.6]], [[0.7, 0.0, 0.0], [-0.2, 0.5, 0.0], [0.1, 0.3, 0.6]]),
}

def holds(condition: str, env: dict) -> bool:
    """A condition holds when it holds at every entry."""
    return bool(np.all(formulas.evaluate(condition, env)))


# The numbers each domain admits, entry by entry for its vectors. The domains of probability vectors and of matrices
# are left to the charts' joint conditions.
DOMAINS = {
    "real": lambda x: -INF < x < INF,
    "positive": lambda x: 0 < x < INF,
    "negative": lambda x: -INF < x < 0,
    "nonnegative": lambda x: 0 <= x < INF,
    "unit-interval": lambda x: 0 <= x <= 1,
    "extended-real": lambda x: not math.isnan(x),
    "extended-nonnegative": lambda x: x >= 0,
}


def in_domain(value, domain: str) -> bool:
    """Whether a coordinate's value lies in its domain: a number in a domain of numbers, and a vector of such numbers in
    the same domain's vectors."""
    test = DOMAINS.get(domain.removesuffix("-vector"))
    if test is None:
        return True
    vector = domain.endswith("-vector")
    if np.ndim(value) != (1 if vector else 0):
        return False
    return all(test(float(x)) for x in np.atleast_1d(value))


def points(chart: dict, coordinates: list[dict] | None = None):
    """Every combination of each coordinate's sample values at which the chart's joint conditions hold."""
    coordinates = chart["coordinates"] if coordinates is None else coordinates
    names = [c["name"] for c in coordinates]
    for values in itertools.product(*(SAMPLES[c["domain"]] for c in coordinates)):
        p = {n: (np.array(v, dtype=float) if isinstance(v, list) else v) for n, v in zip(names, values)}
        try:
            if all(holds(c, p) for c in chart.get("domain_conditions", [])):
                yield p
        except (ValueError, IndexError):  # vectors of different lengths do not fit together
            continue


def root(rows: dict, family: dict) -> dict:
    while "subfamily_of" in family:
        family = rows[family["subfamily_of"]]
    return family


def charts_of(rows: dict, family: dict) -> list[dict]:
    return [rows[c] for c in family["charts"]]


def to_canonical(chart: dict, point: dict) -> dict:
    if chart["canonical"]:
        return dict(point)
    env = formulas.evaluate_all(chart.get("to_canonical_where", {}), point)
    return {k: formulas.evaluate(f, env) for k, f in chart["to_canonical"].items()}


def from_canonical(chart: dict, point: dict) -> dict:
    if chart["canonical"]:
        return dict(point)
    env = formulas.evaluate_all(chart.get("from_canonical_where", {}), point)
    return {k: formulas.evaluate(f, env) for k, f in chart["from_canonical"].items()}


def family_env(family: dict, point: dict) -> dict:
    """A point of the canonical chart, with the family's auxiliary quantities."""
    return formulas.evaluate_all(family.get("where", {}), point)


# ----------------------------------------------------------------------------------------------------------------------
# The format ontology: its spellings, a form written at a point, and a text read back

def state_of(rows: dict, chart: dict) -> str | None:
    """The name of the state of the kernel a chart belongs to, or None for a chart of a distribution."""
    return root(rows, rows[chart["family"]]).get("state", {}).get("name")


def names_state(composition: str, state: str | None) -> bool:
    """Whether a form names a kernel's state, and so writes the kernel at that state."""
    return state is not None and any(isinstance(n, ast.Name) and n.id == state
                                     for n in ast.walk(ast.parse(composition, mode="eval")))


def heads(rows: dict) -> dict:
    """The ontology's spellings: each head, with the chart of the base distribution it spells or the operator, and what
    the generator's check of a composition needs to know of it. A kernel's head also gives its form at a state."""
    out = {}
    for r in rows.values():
        for form in r.get("written_as", {}).get(FORMAT, []):
            if "composition" in form:
                continue
            if r["kind"] == "chart":
                state = state_of(rows, r)
                if names_state(f"{form['head']}({', '.join(form['arguments'])})", state):
                    out.setdefault(form["head"], {}).update(state_form=form, state=state)
                    continue
                out.setdefault(form["head"], {}).update(form=form, positional=len(form.get("arguments", [])),
                                                        mixes=False, function=False, kind="family", chart=r,
                                                        family=rows[r["family"]])
            else:
                out[form["head"]] = {"form": form, "positional": len(form.get("arguments", [])), "kind": "operator",
                                     "operator": r, "mixes": r["name"] == generate.MIXING,
                                     "function": form["head"] in formulas.FUNCTIONS}
    for spec in out.values():
        spec["arities"] = {spec["positional"]} | ({spec["positional"] + 1} if "state_form" in spec else set())
    return out


def written_points(rows: dict, chart: dict, composition: str):
    """The points a form is written at: the chart's sample points, and, for a kernel's form at a state, each of them at
    each state, the state's value added to the point."""
    state = state_of(rows, chart)
    if not names_state(composition, state):
        yield from points(chart)
        return
    top = root(rows, rows[chart["family"]])
    for p in points(chart):
        n = int(formulas.evaluate(top["state"]["range"], family_env(top, to_canonical(chart, p))))
        for k in range(1, n + 1):
            yield {**p, state: k}


def forms(rows: dict):
    """Every chart's form in the format ontology, as (chart, composition): a base distribution's spelling is the call
    of its head on its arguments."""
    for chart in sorted((r for r in rows.values() if r["kind"] == "chart"), key=lambda r: r["id"]):
        for form in chart.get("written_as", {}).get(FORMAT, []):
            yield chart, form.get("composition") or f"{form['head']}({', '.join(form['arguments'])})"


def number(x) -> str:
    """A number as a file writes it: a whole number without a point, any other as the shortest decimal that reads
    back to the same double, and inf or -inf for no bound."""
    x = float(x)
    if math.isinf(x):
        return "inf" if x > 0 else "-inf"
    return repr(int(x)) if x == int(x) and abs(x) < 1e15 else repr(x)


def written(value) -> str:
    """A number, a vector or a matrix as a file writes it: a vector is a tuple, a matrix a tuple of its rows."""
    value = np.asarray(value, dtype=float)
    if value.ndim == 0:
        return number(value)
    assert len(value) >= 2, "a tuple of one entry would read back as a number"
    return "(" + ", ".join(written(v) for v in value) + ")"


def _names_j(node: ast.AST) -> bool:
    return any(isinstance(n, ast.Name) and n.id == "j" for n in ast.walk(node))


def _count(weight: ast.AST, env: dict) -> int:
    """The number of components of a mixture whose one pair names j: the length of the vector its weight is an entry
    of."""
    lengths = {len(env[n.id]) for n in ast.walk(weight)
               if isinstance(n, ast.Name) and n.id != "j" and np.ndim(env.get(n.id)) == 1}
    assert len(lengths) == 1, "the weight of a pair that names j is an entry of one vector"
    return lengths.pop()


def text_at(composition: str, point: dict, spelled: dict) -> str:
    """The composition at a point of its chart, as a file writes it: every number written out, and a pair that names j
    written once for every component."""
    def pair(node: ast.Tuple, env: dict) -> str:
        weight, component = node.elts
        return f"({written(formulas.evaluate(ast.unparse(weight), env))}, {write(component, env)})"

    def write(node: ast.AST, env: dict) -> str:
        if not generate.is_distribution(node, spelled):
            return written(formulas.evaluate(ast.unparse(node), env))
        head = node.func.id
        if spelled[head]["mixes"]:
            if len(node.args) == 1 and _names_j(node.args[0]):
                parts = [pair(node.args[0], {**env, "j": j})
                         for j in range(1, _count(node.args[0].elts[0], env) + 1)]
            else:
                parts = [pair(p, env) for p in node.args]
            return f"{head}({', '.join(parts)})"
        return f"{head}({', '.join(write(a, env) for a in node.args)})"

    return write(ast.parse(composition, mode="eval").body, point)


def tree_of(text: str):
    """The tree a written text parses to: a call is a list, its head first; a pair or a vector is the list of its
    entries; a number is a number, and inf or -inf is None."""
    def walk(node: ast.AST):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            return [node.func.id, *(walk(a) for a in node.args)]
        if isinstance(node, ast.Tuple):
            return [walk(e) for e in node.elts]
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            inner = walk(node.operand)
            if inner is None or type(inner) in (int, float):
                return None if inner is None else -inner
        if isinstance(node, ast.Name) and node.id == "inf":
            return None
        raise ValueError(f"{ast.unparse(node)!r} is no call, pair, vector or number")

    return walk(ast.parse(text, mode="eval").body)


STATE = "@state"  # the key under which point_of gives the current point that a kernel's form at a state writes


def point_of(composition: str, text: str, chart: dict, spelled: dict, state: str | None = None) -> dict:
    """The point of the chart that a written text states, or ValueError where the text is not the composition at any
    point: the text's calls are the composition's, a number the composition fixes is that number, and each coordinate
    is read where the composition names it. The coordinates named in a pair that names j are read once per pair. A
    kernel's form at a state, `state` the state's name, writes the current point where it names the state; the point
    must be an entry of the vector the form takes it from, and is given under STATE."""
    found: dict[str, object] = {}
    at_state: list[tuple[str, float]] = []

    def read_number(node: ast.AST):
        """A written number, vector or matrix, with inf and -inf as written."""
        if isinstance(node, ast.Tuple):
            return [read_number(e) for e in node.elts]
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id == "inf":
            return INF
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -read_number(node.operand)
        raise ValueError(f"{ast.unparse(node)!r} is not a number")

    def bind(name: str, value, index: int | None) -> None:
        if index is None:
            if name in found:
                raise ValueError(f"{name} is written twice")
            found[name] = value
        else:
            found.setdefault(name, [])
            if len(found[name]) != index - 1:
                raise ValueError(f"{name}[{index}] is out of order")
            found[name].append(value)

    def match(pattern: ast.AST, node: ast.AST, j: int | None) -> None:
        if generate.is_distribution(pattern, spelled):
            head = pattern.func.id
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == head
                    and not node.keywords):
                raise ValueError(f"{ast.unparse(node)!r} is not a call of {head}")
            if spelled[head]["mixes"] and len(pattern.args) == 1 and _names_j(pattern.args[0]):
                if len(node.args) < 2:
                    raise ValueError(f"{head} mixes at least two components")
                for k, pair in enumerate(node.args, 1):
                    if not (isinstance(pair, ast.Tuple) and len(pair.elts) == 2):
                        raise ValueError(f"{ast.unparse(pair)!r} is not a pair")
                    match(pattern.args[0].elts[0], pair.elts[0], k)
                    match(pattern.args[0].elts[1], pair.elts[1], k)
                return
            if len(node.args) != len(pattern.args):
                raise ValueError(f"{head} takes {len(pattern.args)} argument(s), not {len(node.args)}")
            for a, b in zip(pattern.args, node.args):
                match(a, b, j)
            return
        if isinstance(pattern, ast.Tuple):
            if not (isinstance(node, ast.Tuple) and len(node.elts) == len(pattern.elts)):
                raise ValueError(f"{ast.unparse(node)!r} is not a pair")
            for a, b in zip(pattern.elts, node.elts):
                match(a, b, j)
            return
        value = read_number(node)
        if isinstance(pattern, ast.Name) and pattern.id != "inf":
            bind(pattern.id, value, None)
        elif isinstance(pattern, ast.Subscript) and isinstance(pattern.value, ast.Name) \
                and isinstance(pattern.slice, ast.Name) and pattern.slice.id == "j":
            bind(pattern.value.id, value, j)
        elif isinstance(pattern, ast.Subscript) and isinstance(pattern.value, ast.Name) \
                and isinstance(pattern.slice, ast.Name) and state is not None and pattern.slice.id == state:
            if not isinstance(value, float):
                raise ValueError(f"{ast.unparse(node)!r} is written where one number, the current point, is expected")
            at_state.append((pattern.value.id, value))
        else:  # a number the composition fixes
            fixed = formulas.evaluate(ast.unparse(pattern), {})
            if not (value == fixed):
                raise ValueError(f"{ast.unparse(node)!r} is written where the form fixes {number(fixed)}")

    match(ast.parse(composition, mode="eval").body, ast.parse(text, mode="eval").body, None)
    names = [c["name"] for c in chart["coordinates"]]
    if set(found) != set(names):
        raise ValueError(f"the text gives {sorted(found)}, not the chart's {names}")
    point = {n: (np.array(found[n], dtype=float) if isinstance(found[n], list) else found[n]) for n in names}
    # a number outside its coordinate's domain, or a point outside the chart's joint conditions, is no point of the
    # chart: so a text whose bound is inf is not the form, at any point, of a chart whose bound is a positive number
    for c in chart["coordinates"]:
        if not in_domain(point[c["name"]], c["domain"]):
            raise ValueError(f"{c['name']} = {plain(point[c['name']])} is outside its domain, {c['domain']}")
    for condition in chart.get("domain_conditions", []):
        try:
            kept = holds(condition, point)
        except (ArithmeticError, ValueError, IndexError) as e:
            raise ValueError(f"the chart's condition {condition!r} cannot be evaluated at the text's point: {e}") from None
        if not kept:
            raise ValueError(f"the text's point is outside the chart's condition {condition!r}")
    for vector, value in at_state:
        entries = [float(v) for v in np.atleast_1d(point[vector])]
        if value not in entries:
            raise ValueError(f"{number(value)} is written as the current point, which is none of {vector}")
        point[STATE] = value
    return point


def plain(value):
    """A value as JSON holds it: a number, a list of them, or None for no bound."""
    value = np.asarray(value, dtype=float)
    if value.ndim == 0:
        return None if math.isinf(float(value)) else float(value)
    return [plain(v) for v in value]


def identity(chart: dict, point: dict) -> list:
    """What a text states: its chart's identifier, then the chart's coordinates in the chart's order, and, for a
    kernel's form at a state, the current point it writes."""
    return [chart["id"], *(plain(point[c["name"]]) for c in chart["coordinates"]),
            *([plain(point[STATE])] if STATE in point else [])]


# The numbers of an approximation that count something, by its head: a whole number from one
COUNTS = {"Equiprobable": ("n",)}


def approximation_identity(rows: dict, text: str) -> list:
    """What a text that applies an approximation to a whole distribution states, as Equiprobable(D, n) does: the
    operation's identifier, then the identity of the distribution it applies to, then the operation's own numbers. An
    approximation is an operation whose row records its limit. The distribution's text must be the form of exactly one
    chart; anything else is a ValueError."""
    spelled = heads(rows)
    node = ast.parse(text, mode="eval").body
    spec = spelled.get(node.func.id) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) else None
    if spec is None or spec["kind"] != "operator" or "limit" not in spec["operator"]:
        raise ValueError(f"{text!r} does not apply an approximation to a distribution")
    if node.keywords or len(node.args) != 1 + spec["positional"]:
        raise ValueError(f"{node.func.id} takes a distribution and {spec['positional']} number(s), by position")
    names = spec["form"]["arguments"]
    numbers = []
    for name, a in zip(names, node.args[1:]):
        if not (isinstance(a, ast.Constant) and type(a.value) in (int, float)):
            raise ValueError(f"{ast.unparse(a)!r} is not a number")
        if name in COUNTS.get(node.func.id, ()):
            if not (float(a.value).is_integer() and a.value >= 1):
                raise ValueError(f"{name} = {a.value!r} is not a whole number from one")
            numbers.append(int(a.value))
        else:
            numbers.append(float(a.value))
    inner = ast.unparse(node.args[0])
    found = []
    for chart, composition in forms(rows):
        state = state_of(rows, chart)
        if state and not names_state(composition, state):
            continue  # a kernel is a distribution only at a state
        try:
            point = point_of(composition, inner, chart, spelled, state_of(rows, chart))
        except ValueError:
            continue
        found.append(identity(chart, point))
    if len(found) != 1:
        raise ValueError(f"{inner!r} is the form of {len(found)} charts, not of one")
    return [spec["operator"]["id"], found[0], *numbers]


def support_at(rows: dict, chart: dict, point: dict) -> dict | None:
    """The support of the chart's distribution at a point, as its root family states it."""
    top = root(rows, rows[chart["family"]])
    support = top.get("properties", {}).get("support")
    if support is None:
        return None
    env = family_env(top, to_canonical(chart, point))
    return {k: plain(formulas.evaluate(support[k], env)) for k in ("infimum", "supremum", "mass_at_infimum")}


def spread(items: list, most: int) -> list:
    """At most `most` of the items, spread over the whole list."""
    if len(items) <= most:
        return items
    return [items[round(i * (len(items) - 1) / (most - 1))] for i in range(most)]


def samples(table: dict) -> dict:
    """The file's content: each form of the format ontology at sample points of its chart."""
    rows = {r["id"]: r for r in table["rows"]}
    spelled = heads(rows)
    out = []
    for chart, composition in forms(rows):
        entries = []
        for p in spread(list(written_points(rows, chart, composition)), MOST):
            text = text_at(composition, p, spelled)
            read = point_of(composition, text, chart, spelled, state_of(rows, chart))
            entry = {"text": text, "tree": tree_of(text), "identity": identity(chart, read)}
            support = support_at(rows, chart, p) if STATE not in read else None
            if support is not None:
                entry["support"] = support
            entries.append(entry)
        out.append({"chart": chart["id"], "name": chart["qualified_name"], "family": chart["family"],
                    "form": composition, "coordinates": [c["name"] for c in chart["coordinates"]], "points": entries})
    meta = table["ontology"]
    return {"ontology": {"title": meta["title"], "version": meta["version"], "source_sha256": meta["source_sha256"]},
            "format": FORMAT,
            "none": "null stands for no bound: −∞ where a lower bound or an infimum is written, ∞ where an upper "
                    "bound or a supremum is",
            "forms": out}


def samples_json(table: dict) -> str:
    return json.dumps(samples(table), ensure_ascii=False, indent=1, allow_nan=False) + "\n"


CHECK_TOLERANCE = 1e-12  # how far a support written in the file may be from today's, relative to the larger of the two


def _same_number(a, b) -> bool:
    if a is None or b is None:
        return a is b
    return abs(a - b) <= CHECK_TOLERANCE * max(1.0, abs(a), abs(b))


def differences(written: dict, today: dict) -> list[str]:
    """Where the file's content differs from today's: anything but a support exactly, a support beyond the tolerance."""
    out = []
    if {k: v for k, v in written.items() if k != "forms"} != {k: v for k, v in today.items() if k != "forms"}:
        out.append("the file's head")
    if len(written.get("forms", [])) != len(today["forms"]):
        return out + ["the number of forms"]
    for old, new in zip(written["forms"], today["forms"]):
        if {k: v for k, v in old.items() if k != "points"} != {k: v for k, v in new.items() if k != "points"} \
                or len(old["points"]) != len(new["points"]):
            out.append(f"the form of {new['chart']}")
            continue
        for a, b in zip(old["points"], new["points"]):
            if {k: v for k, v in a.items() if k != "support"} != {k: v for k, v in b.items() if k != "support"}:
                out.append(f"{new['chart']}: {b['text']}")
            elif set(a.get("support", {})) != set(b.get("support", {})) or not all(
                    _same_number(a["support"][k], b["support"][k]) for k in b.get("support", {})):
                out.append(f"{new['chart']}: the support of {b['text']}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="exit 1 if the file is out of date")
    args = parser.parse_args(argv)
    try:
        table = generate.build(*generate.load())
    except generate.SourceError as e:
        print(f"source.yaml: {e}", file=sys.stderr)
        return 1
    text = samples_json(table)
    if args.check:
        if not FILE.exists():
            print(f"missing: {FILE.name}; run samples.py", file=sys.stderr)
            return 1
        found = differences(json.loads(FILE.read_text(encoding="utf-8")), json.loads(text))
        if found:
            print(f"out of date: {FILE.name}, at {'; '.join(found[:5])}; run samples.py", file=sys.stderr)
            return 1
        return 0
    FILE.write_text(text, encoding="utf-8")
    content = json.loads(text)
    print(f"wrote {FILE.name}: {len(content['forms'])} forms at {sum(len(f['points']) for f in content['forms'])} points")
    return 0


if __name__ == "__main__":
    sys.exit(main())
