"""A test that Bellman reads every stage-file form the ontology records.

    uv run --python 3.12 --with pyyaml --with jsonschema --with numpy --with pytest --with ../../core \
        --with "bellman @ git+https://github.com/econ-ark/bellman@b8aef36620a57dc9ca36b58ae0c495d210ed13ce#subdirectory=packages/bellman" \
        pytest -q test_bellman_reads.py

A written form says what a format reads, so each `bellman-sym` form of the table is checked against Bellman's public
package, econ-ark/bellman, at the commit PIN. For each form:

- its head is in Bellman's table of families, and the table admits the form's number of arguments;
- declarations built from the form, at sample points of its chart, elaborate and calibrate in the package's own
  two-node example stage.

The table is checked because Bellman refuses a family it does not know only when the forward measures are built: a
declaration of one elaborates and calibrates without a refusal. At the commit PIN its definition is marked
unresolved, which the second check looks for; d0aef6b, the commit pinned until 2026-12-20, marked nothing, so there a
spelling that Bellman does not have would have passed the second check alone.

The ontology's own format is checked too, as far as Bellman's grammar goes: Bellman's parser reads every text of the
file of sample points, probability-distributions.samples.json, and gives the tree the file records. And the core's
own reader, which imports nothing of Bellman's, gives every text a parameter file can write the tree Bellman's parser
gives it. That is parsing alone, and says nothing of what Bellman makes of an operation.

The tests are skipped where the package is not installed, unless REQUIRE_BELLMAN is set, as it is in the fork's CI:
then a missing package, or one not installed from the commit PIN, fails. They import only from the package.
"""

from __future__ import annotations

import importlib.metadata
import json
import math
import os

import numpy as np
import pytest

import formulas
import generate
import samples
from test_ontology import points, root, to_canonical

REQUIRED = bool(os.environ.get("REQUIRE_BELLMAN"))
if not REQUIRED:
    pytest.importorskip("bellman", reason="Bellman's public package is not installed")

import bellman.syntax.parse as bellman_parse  # noqa: E402
from bellman.distributions.families import FAMILY_ARGUMENTS  # noqa: E402
from bellman.refusal_examples import TWO_NODES  # noqa: E402
from bellman.stage import elaborate_stage  # noqa: E402
from bellman.stage.binding_verbs import calibrate  # noqa: E402

PIN = "b8aef36620a57dc9ca36b58ae0c495d210ed13ce"  # econ-ark/bellman's export of 2026-12-21
FORMAT = "bellman-sym"
DECLARED = "y ~ N(0,1)\nz : ℝ\nz ~ N(0,1)\n"  # the example stage's two declarations; the first is replaced
CALIBRATION = {"β": 0.96, "R": 1.03}  # the example stage's two parameters
STATE_FIELD = "k_d"  # a state at the source perch of the shock's edge in the example stage: a kernel's previous point
MOST = 8  # the most sample points at which one form is written


@pytest.fixture(scope="module")
def rows():
    return {r["id"]: r for r in generate.build(*generate.load())["rows"]}


def number(x) -> str:
    x = float(x)
    if math.isinf(x):
        return "inf" if x > 0 else "-inf"
    text = repr(int(x)) if x == int(x) else repr(x)
    assert "e" not in text, f"{x!r} would be written with an exponent"
    return text


def written(value) -> str:
    """A number, a vector or a matrix in a stage file's syntax: a vector is a tuple, a matrix a tuple of its rows."""
    value = np.asarray(value, dtype=float)
    if value.ndim == 0:
        return number(value)
    return "(" + ", ".join(written(v) for v in value) + ")"


def components(head: str, *fields) -> str:
    """A mixture of components `head(...)`, or of numbers where head is empty, with the weights first."""
    weights, *rest = fields
    parts = [f"({number(w)}, " + (f"{head}({', '.join(number(v) for v in values)})" if head else number(values[0])) + ")"
             for w, *values in zip(weights, *rest)]
    return "Mixture(" + ", ".join(parts) + ")"


# How a form that lists no arguments is written from a point of its root family's canonical chart.
BY_FAMILY = {
    "finite-discrete": lambda p: components("", p["probs"], p["values"]),
    "lognormal-mixture": lambda p: components("LogNormal", p["weights"], p["mu"], p["sigma"]),
    "truncated-lognormal-mixture": lambda p: components("TruncatedLogNormal", p["weights"], p["mu"], p["sigma"],
                                                        p["l"], p["u"]),
}
# An operator's form is written of laws, not of a chart's point.
BY_OPERATOR = {"finite-mixture": ["Mixture((0.25, N(0, 1)), (0.75, LogNormal(0, 0.5)))"]}


def spread(items: list, most: int) -> list:
    """At most `most` of the items, spread over the whole list."""
    if len(items) <= most:
        return items
    return [items[round(i * (len(items) - 1) / (most - 1))] for i in range(most)]


def declarations(rows: dict, row: dict, form: dict) -> list[str]:
    """The form written at sample points of its chart, or the operator's examples."""
    if row["kind"] == "operator":
        return BY_OPERATOR[row["name"]]
    family = rows[row["family"]]
    top = root(rows, family)
    state = top.get("state", {}).get("name")
    out = []
    for p in spread(list(points(row)), MOST):
        if "arguments" not in form:
            out.append(BY_FAMILY[top["name"]](to_canonical(row, p)))
            continue
        arguments = []
        for a in form["arguments"]:
            if state in formulas.names(a):  # the kernel's state is a field of the stage, not a number
                arguments.append(STATE_FIELD)
            else:
                arguments.append(written(formulas.evaluate(a, p)))
        out.append(f"{form['head']}({', '.join(arguments)})")
    return out


def outcome(declaration: str) -> str:
    """What the package does with the example stage whose first shock is `y ~ declaration`."""
    assert TWO_NODES.count(DECLARED) == 1, "the package's two-node example no longer holds the expected declarations"
    text = TWO_NODES.replace(DECLARED, f"y ~ {declaration}\nz : ℝ\nz ~ N(0,1)\n")
    try:
        stage = elaborate_stage({"stage": {"text": text, "origin": "ontology"}, "calibration": {}, "settings": {},
                                 "methods": {}})
    except Exception as refusal:  # the package's refusals are of several classes
        return f"refused at elaboration ({getattr(refusal, 'rule', None)}): {refusal}"
    definition = stage.definitions["two_nodes:distribution:y"]
    marked = hasattr(definition, "math") and "UNRESOLVED" in str(definition.math)  # a mark that d0aef6b did not print
    try:
        calibrate(stage, CALIBRATION)
    except Exception as refusal:
        return f"refused at calibration ({getattr(refusal, 'rule', None)}): {refusal}"
    return "elaborates and calibrates" + (", its definition unresolved" if marked else "")


def forms(rows: dict):
    for row in sorted(rows.values(), key=lambda r: r["id"]):
        for form in row.get("written_as", {}).get(FORMAT, []):
            yield row, form


def test_the_package_is_the_pinned_one():
    text = importlib.metadata.distribution("bellman").read_text("direct_url.json")
    commit = (json.loads(text) if text else {}).get("vcs_info", {}).get("commit_id")
    if commit is None and not REQUIRED:
        pytest.skip("the package was not installed from a commit of its repository")
    assert commit == PIN


def test_every_head_is_in_bellman_s_table_with_its_number_of_arguments(rows):
    checked = 0
    for row, form in forms(rows):
        assert form["head"] in FAMILY_ARGUMENTS, (row["id"], form["spelling"], "not a family Bellman knows")
        if "arguments" in form:
            shape = FAMILY_ARGUMENTS[form["head"]]
            count = len(form["arguments"])
            assert shape.fewest <= count and (shape.most is None or count <= shape.most), (row["id"], form["spelling"])
        checked += 1
    assert checked > 0


def test_every_form_elaborates_and_calibrates(rows):
    for row, form in forms(rows):
        written_at = declarations(rows, row, form)
        assert written_at, (row["id"], form["spelling"], "no sample point to write it at")
        for declaration in written_at:
            assert outcome(declaration) == "elaborates and calibrates", (row["id"], form["spelling"], declaration)


def test_the_check_of_the_table_is_needed():
    """A family Bellman does not know elaborates and calibrates without a refusal all the same. At the commit PIN its
    definition is marked unresolved; at d0aef6b, the commit pinned until 2026-12-20, nothing marked it, and only the
    table told them apart. When this fails, Bellman has begun to refuse it, and the note above can go."""
    assert "LogNormel" not in FAMILY_ARGUMENTS
    assert outcome("LogNormel(0, 1)").startswith("elaborates and calibrates")


def test_the_stationary_distribution_has_no_spelling_to_record(rows):
    """The ontology records no stage-file form for the stationary distribution because Bellman's table has none:
    `Invariant`, which stage files write, is not in it. When this fails, Bellman has a spelling, and the ontology
    should record it."""
    operator = next(r for r in rows.values() if r["kind"] == "operator" and r["name"] == "stationary-distribution")
    assert FORMAT not in operator.get("written_as", {})
    assert "Invariant" not in FAMILY_ARGUMENTS


def bellman_tree(parser, text: str):
    """The tree Bellman's own parser gives the right side of `y ~ text`, in the shape of the file of sample points: a
    call is its head followed by its arguments, a tuple the list of its items, a number a number, and inf or -inf
    None. Bellman's grammar reads a negative number as a negation applied to a number and inf as a name; a number
    written without a point is whole."""
    def name(node) -> str:
        return str(node.children[0])

    def walk(node):
        if node.data == "call":
            return [name(node.children[0]), *(walk(c) for c in node.children[1:] if c is not None)]
        if node.data == "tuple":
            return [walk(c) for c in node.children]
        if node.data == "number":
            token = str(node.children[0])
            return float(token) if any(ch in token for ch in ".eE") else int(token)
        if node.data == "neg":
            inner = walk(node.children[0])
            return None if inner is None else -inner
        if node.data == "constant" and name(node.children[0]) == "inf":
            return None
        raise AssertionError(f"{text!r}: Bellman's parser gave a {node.data}")

    law = parser.parse(f"y ~ {text}\n").children[0]
    assert law.data == "law" and name(law.children[0]) == "y", text
    return walk(law.children[1])


def test_bellman_s_parser_gives_the_trees_of_the_file_of_sample_points():
    """Every form of the ontology's own format, written at its sample points, is text Bellman's grammar parses, to the
    tree the file records: the same calls, in the same nesting, with the same numbers."""
    parser = bellman_parse.build_parser()
    content = json.loads(samples.FILE.read_text(encoding="utf-8"))
    checked = set()
    for form in content["forms"]:
        for point in form["points"]:
            assert bellman_tree(parser, point["text"]) == point["tree"], point["text"]
            checked.add(form["chart"])
    assert checked == {form["chart"] for form in content["forms"]} and len(checked) >= 18



def test_the_core_s_reader_gives_bellman_s_trees():
    """The core reads a parameter file's distributions with a reader of its own. For every text of the file of sample
    points that is a form the core reads, its tree is the tree Bellman's parser gives the same text: a parameter
    file and a stage file are read alike. Skipped where the core is not installed, unless Bellman is required."""
    if REQUIRED:
        from wg1core import distributions
    else:
        distributions = pytest.importorskip("wg1core.distributions", reason="the core is not installed")
    parser = bellman_parse.build_parser()
    content = json.loads(samples.FILE.read_text(encoding="utf-8"))
    read = {form["chart"] for form in distributions.forms()}
    checked = set()
    for form in content["forms"]:
        if form["chart"] not in read:
            continue
        for point in form["points"]:
            assert distributions.tree(point["text"]) == bellman_tree(parser, point["text"]), point["text"]
            checked.add(form["chart"])
    assert checked == read and len(read) == 9
