"""Tests of the database of numerical techniques: the source is sound, the generated files are current, the Turtle file
holds the rows, every deliberate error in a copy of the source is caught, and each technique's definition, written as
code in definitions.py, fixes its result.

    uv run --with pyyaml --with jsonschema --with numpy --with rdflib --with pytest pytest -q
"""

from __future__ import annotations

import copy
import json
import math

import numpy as np
import pytest

import definitions as d
import generate

SOURCE = generate.load_source()


def test_the_source_is_sound():
    assert generate.check(SOURCE) == []


def test_the_generated_files_are_current():
    assert generate.main(["--check"]) == 0


def test_the_table_holds_every_row_once_with_its_kind():
    table = json.loads(generate.TABLE.read_text(encoding="utf-8"))
    kinds = {key: kind for key, (kind, _) in generate.KINDS.items()}
    expected = sorted((row["id"], kinds[key]) for key in kinds for row in SOURCE[key])
    assert sorted((row["id"], row["kind"]) for row in table["rows"]) == expected
    assert table["ontology"]["source_sha256"] == generate.source_digest()


def test_the_turtle_file_parses_and_holds_each_row_in_its_class():
    rdflib = pytest.importorskip("rdflib")
    graph = rdflib.Graph().parse(generate.TURTLE, format="turtle")
    ns = rdflib.Namespace(SOURCE["ontology"]["namespace"])
    for key, (_, cls) in generate.KINDS.items():
        held = {str(s).rsplit("/", 1)[-1] for s in graph.subjects(rdflib.RDF.type, ns[cls])}
        assert held == {row["id"] for row in SOURCE[key]}, cls


def test_every_technique_imports_only_approximations_of_the_distributions_ontology():
    pd = {row["id"]: row for row in generate.pd_table(SOURCE)["rows"]}
    for row in SOURCE["techniques"]:
        for pid in row.get("imports", []):
            assert pd[pid]["kind"] == "operator" and pd[pid]["limit"]["to"] == "operand", (row["name"], pid)


def test_every_row_begins_proposed():
    """No name is shared in the first draft: a name becomes shared only with a recorded check."""
    assert {row["status"] for key in generate.KINDS for row in SOURCE[key]} == {"proposed"}


# Deliberate errors: each, made in a copy of the source, must be caught.

def _technique(source, name):
    return next(row for row in source["techniques"] if row["name"] == name)


def _duplicate_id(s):
    s["techniques"][1]["id"] = s["techniques"][0]["id"]


def _retired_id(s):
    s["retired"].append(s["computations"][0]["id"])


def _duplicate_name(s):
    s["techniques"][1]["name"] = s["techniques"][0]["name"]


def _unknown_computation(s):
    s["techniques"][0]["computation"] = "no-such-computation"


def _unknown_finished_object(s):
    _technique(s, "multi-exponential-grid")["finished_object"] = "no-such-object"


def _role_at_nothing(s):
    s["roles"][0]["at"] = "no-such-computation"


def _import_of_no_approximation(s):
    _technique(s, "integration-against-an-approximation")["imports"] = ["PD_0000001"]


def _import_of_nothing(s):
    _technique(s, "integration-against-an-approximation")["imports"] = ["PD_9999999"]


def _approximation_without_import(s):
    del _technique(s, "integration-against-an-approximation")["imports"]


def _limit_of_no_argument(s):
    _technique(s, "gauss-legendre-in-pieces")["limit"]["grows"] = ["m"]


def _missing_section(s):
    s["techniques"][0]["practice"] = "no-such-section"


def _shared_without_check(s):
    s["techniques"][0]["status"] = "shared"


def _technique_without_limit(s):
    del s["techniques"][0]["limit"]


def _unknown_domain(s):
    s["techniques"][0]["arguments"][0]["domain"] = "anything"


def _unknown_field(s):
    s["computations"][0]["setting"] = 1


def _wrong_import_version(s):
    s["ontology"]["imports"][0]["version"] = "0.1.0-draft.10"


ERRORS = [_duplicate_id, _retired_id, _duplicate_name, _unknown_computation, _unknown_finished_object,
          _role_at_nothing, _import_of_no_approximation, _import_of_nothing, _approximation_without_import,
          _limit_of_no_argument, _missing_section, _shared_without_check, _technique_without_limit, _unknown_domain,
          _unknown_field, _wrong_import_version]


@pytest.mark.parametrize("error", ERRORS, ids=[e.__name__.strip("_") for e in ERRORS])
def test_a_deliberate_error_is_caught(error):
    broken = copy.deepcopy(SOURCE)
    error(broken)
    assert generate.check(broken), error.__name__


# Each definition fixes its result.

def test_the_grid_with_nesting_minus_one_is_equally_spaced_and_with_zero_equally_spaced_in_logs():
    assert np.allclose(d.multi_exponential_grid(5, 1e-6, 100.0, -1), np.linspace(1e-6, 100.0, 5))
    assert np.allclose(d.multi_exponential_grid(5, 1e-6, 100.0, 0), np.geomspace(1e-6, 100.0, 5))


@pytest.mark.parametrize("nesting", [1, 2, 3])
def test_the_grid_is_equally_spaced_after_its_nesting_and_runs_from_least_to_top(nesting):
    x = d.multi_exponential_grid(300, 1e-6, 100.0, nesting)
    assert len(x) == 300 and math.isclose(x[0], 1e-6, rel_tol=1e-9) and math.isclose(x[-1], 100.0, rel_tol=1e-12)
    t = x
    for _ in range(nesting):
        t = np.log1p(t)
    assert np.allclose(np.diff(t), np.diff(t)[0], rtol=1e-9, atol=0)
    assert np.all(np.diff(np.diff(x)) > 0), "crowded toward the bound"


def test_the_grid_stands_above_its_bound_and_holds_the_bound_where_the_function_is_kinked():
    plain = d.multi_exponential_grid(10, 1e-6, 100.0, 3, bound=-2.0)
    kinked = d.multi_exponential_grid(10, 1e-6, 100.0, 3, bound=-2.0, kinked=True)
    assert np.all(plain > -2.0) and kinked[0] == -2.0 and np.array_equal(kinked[1:], plain)


@pytest.mark.parametrize("n", [1, 2, 4, 8])
def test_gauss_legendre_is_exact_below_degree_two_n_and_not_at_it(n):
    x, w = d.gauss_legendre(n, -0.5, 2.0)
    for k in range(2 * n):
        exact = (2.0 ** (k + 1) - (-0.5) ** (k + 1)) / (k + 1)
        assert math.isclose(float(np.sum(w * x**k)), exact, rel_tol=1e-12, abs_tol=1e-12), k
    k = 2 * n
    exact = (2.0 ** (k + 1) - (-0.5) ** (k + 1)) / (k + 1)
    assert not math.isclose(float(np.sum(w * x**k)), exact, rel_tol=1e-12)


def test_gauss_legendre_in_pieces_is_exact_with_a_cut_at_a_kink_and_converges_against_a_density():
    one = lambda x: np.ones_like(x)
    assert math.isclose(d.gauss_legendre_in_pieces(np.abs, one, [-1.0, 0.0, 2.0], 1), 2.5, rel_tol=1e-14)
    assert not math.isclose(d.gauss_legendre_in_pieces(np.abs, one, [-1.0, 2.0], 1), 2.5, rel_tol=1e-3)
    phi = lambda z: np.exp(-z**2 / 2) / math.sqrt(2 * math.pi)
    cuts = list(range(-10, 11))
    errors = [abs(d.gauss_legendre_in_pieces(np.exp, phi, cuts, n) - math.exp(0.5)) for n in (1, 2, 4, 8)]
    assert errors[-1] < 1e-12 and all(a > b for a, b in zip(errors, errors[1:]) if a > 1e-14)


def test_integration_against_an_approximation_is_the_exact_sum_over_the_product():
    psi = ([0.8, 1.0, 1.2], [0.25, 0.5, 0.25])
    xi = ([0.0, 1.0], [0.1, 0.9])
    got = d.integration_against_an_approximation(lambda a, b: a * (1 + b), [psi, xi])
    assert math.isclose(got, 1.0 * 1.9, rel_tol=1e-15)


def test_linear_interpolation_is_fixed_between_the_points_and_its_ends_are_its_arguments():
    p, v = np.array([0.0, 1.0, 3.0]), np.array([1.0, 3.0, 4.0])
    x = np.array([0.5, 2.0])
    assert np.allclose(d.linear_interpolation(p, v, x), [2.0, 3.5])
    out = np.array([-1.0, 4.0])
    assert np.all(np.isnan(d.linear_interpolation(p, v, out)))
    assert np.allclose(d.linear_interpolation(p, v, out, "linear", "linear"), [-1.0, 4.5])
    assert np.allclose(d.linear_interpolation(p, v, out, "constant", "constant"), [1.0, 4.0])
    affine = lambda t: 2 - 0.5 * t
    grid = d.multi_exponential_grid(20, 1e-3, 10.0, 2)
    probe = np.linspace(grid[0], grid[-1], 101)
    assert np.allclose(d.linear_interpolation(grid, affine(grid), probe), affine(probe), rtol=0, atol=1e-13)


def test_cubic_hermite_interpolation_takes_the_values_and_slopes_and_is_exact_for_cubics():
    cubic = lambda t: 1 + t - 2 * t**2 + 0.5 * t**3
    slope = lambda t: 1 - 4 * t + 1.5 * t**2
    p = np.array([0.0, 0.7, 2.0, 3.5])
    probe = np.linspace(0.0, 3.5, 57)
    got = d.cubic_hermite_interpolation(p, cubic(p), slope(p), probe)
    assert np.allclose(got, cubic(probe), rtol=0, atol=1e-12)
    assert np.allclose(d.cubic_hermite_interpolation(p, cubic(p), slope(p), p), cubic(p), rtol=0, atol=1e-14)
    above = d.cubic_hermite_interpolation(p, cubic(p), slope(p), np.array([4.0]), above="linear")
    assert math.isclose(float(above[0]), cubic(3.5) + slope(3.5) * 0.5, rel_tol=1e-14)


def test_iteration_to_a_tolerance_stops_on_its_distance_or_at_its_most_and_says_which():
    step = lambda r: 0.5 * r + 1.0              # a contraction with fixed point 2
    distance = lambda a, b: abs(a - b)
    rule, done, converged = d.iteration_to_a_tolerance(step, 0.0, distance, 1e-10, 1000)
    assert converged and abs(rule - 2.0) < 2e-10 and done < 1000
    rule, done, converged = d.iteration_to_a_tolerance(step, 0.0, distance, 1e-10, 5)
    assert not converged and done == 5
