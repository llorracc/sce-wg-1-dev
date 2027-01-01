"""Tests of the database of numerical techniques: the source is sound, the generated files are current, the Turtle file
holds the rows, every deliberate error in a copy of the source is caught, and each technique's definition, written as
code in definitions.py, fixes its result.

    uv run --with pyyaml --with jsonschema --with numpy --with rdflib --with pytest pytest -q
"""

from __future__ import annotations

import copy
import json
import math
import re
from pathlib import Path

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


def test_every_technique_imports_only_approximations_or_stand_ins_of_the_distributions_ontology():
    """An import is an approximation, which converges to its operand, or a stand-in, whose departure from its operand
    no argument shrinks. Gauss-Legendre quadrature in pieces takes one stand-in, Jumpless(D), and its limit says that
    against it the expectation is under the stand-in, not the stated distribution."""
    pd = {row["id"]: row for row in generate.pd_table(SOURCE)["rows"]}
    for row in SOURCE["techniques"]:
        for pid in row.get("imports", []):
            target = pd[pid]
            assert target["kind"] == "operator", (row["name"], pid)
            assert target.get("limit", {}).get("to") == "operand" or "stands_in" in target, (row["name"], pid)
    gauss = _technique(SOURCE, "gauss-legendre-in-pieces")
    assert gauss["imports"] == ["PD_0000064"] and "stands_in" in pd["PD_0000064"]
    assert [w["spelling"] for w in pd["PD_0000064"]["written_as"]["ontology"]] == ["Jumpless(D)"]
    assert "not the stated distribution" in gauss["limit"]["to"]


def test_a_row_is_shared_only_with_its_check():
    """A row begins proposed and becomes shared only with a recorded check, which the rule asks of a technique alone.
    In draft 4 three techniques are shared."""
    rows = [row for key in generate.KINDS for row in SOURCE[key]]
    assert {row["status"] for row in rows} <= {"proposed", "shared"}
    shared = [row for row in rows if row["status"] == "shared"]
    assert all("check" in row for row in shared)
    assert all(row in SOURCE["techniques"] for row in shared)
    assert sorted(row["name"] for row in shared) == ["linear-interpolation", "multi-exponential-grid", "weighted-sum"]


def test_a_starting_point_supplies_what_a_repeated_map_takes_and_its_fixed_point_does_not():
    """A one-period task takes one thing more than the task that repeats it: the solution of the period that follows, or
    the population that enters. That is what a starting point supplies the first time, and it is what the map gives."""
    tasks = {row["name"]: row for row in SOURCE["tasks"]}
    taken = {name: {t["name"] for t in row["takes"]} for name, row in tasks.items()}
    repeated = {"stationary-rule": "one-period-rule", "stationary-population": "next-period-population"}
    (role,) = [row for row in SOURCE["roles"] if row["name"] == "starting-point"]
    assert generate.tasks_at(role) == list(repeated)
    for fixed_point, one_step in repeated.items():
        assert taken[one_step] - taken[fixed_point] == {tasks[one_step]["gives"]} == {tasks[fixed_point]["gives"]}
    (start,) = [a for a in _technique(SOURCE, "iteration-to-a-tolerance")["arguments"] if a["name"] == "start"]
    assert start["domain"] == tasks["stationary-rule"]["gives"]


def test_a_target_s_kinds_are_the_rows_of_the_ontology_of_buffer_stock_models():
    """The task's definition names every kind of target by its identifier in the other ontology, and no other row."""
    other = Path(__file__).resolve().parents[1] / "buffer-stock-models" / "buffer-stock-models.json"
    table = json.loads(other.read_text(encoding="utf-8"))
    kinds = {row["id"] for row in table["rows"] if row.get("category") == "target"}
    definition = next(row for row in SOURCE["tasks"] if row["name"] == "target")["definition"]
    assert kinds and set(re.findall(r"BSM_[0-9]{7}", definition)) == kinds


def test_the_readme_defines_every_thing_that_a_task_takes_or_gives():
    schema = json.loads(generate.SCHEMA.read_text(encoding="utf-8"))
    readme = (generate.HERE / "README.md").read_text(encoding="utf-8")
    things = schema["$defs"]["Thing"]["enum"]
    used = {t["name"] for row in SOURCE["tasks"] for t in row["takes"]} | {row["gives"] for row in SOURCE["tasks"]}
    assert used == set(things)
    assert [thing for thing in things if readme.count(f"\n| `{thing}` |") != 1] == []


# Deliberate errors: each, made in a copy of the source, must be caught.

def _technique(source, name):
    return next(row for row in source["techniques"] if row["name"] == name)


def _duplicate_id(s):
    s["techniques"][1]["id"] = s["techniques"][0]["id"]


def _retired_id(s):
    s["retired"].append(s["tasks"][0]["id"])


def _duplicate_name(s):
    s["techniques"][1]["name"] = s["techniques"][0]["name"]


def _unknown_task(s):
    s["techniques"][0]["task"] = "no-such-task"


def _unknown_finished_object(s):
    _technique(s, "multi-exponential-grid")["finished_object"] = "no-such-object"


def _role_at_nothing(s):
    s["roles"][0]["at"] = "no-such-task"


def _role_at_nothing_among_several(s):
    next(row for row in s["roles"] if isinstance(row["at"], list))["at"][-1] = "no-such-task"


def _task_that_says_nothing_of_what_it_takes(s):
    del s["tasks"][0]["takes"]


def _task_that_says_nothing_of_what_it_gives(s):
    del s["tasks"][0]["gives"]


def _task_that_takes_one_thing_twice(s):
    s["tasks"][0]["takes"].append(dict(s["tasks"][0]["takes"][0]))


def _task_that_takes_an_unknown_thing(s):
    s["tasks"][0]["takes"][0]["name"] = "anything"


def _import_of_no_approximation(s):
    _technique(s, "weighted-sum")["imports"] = ["PD_0000001"]


def _import_of_nothing(s):
    _technique(s, "weighted-sum")["imports"] = ["PD_9999999"]


def _discretization_without_import(s):
    del _technique(s, "weighted-sum")["imports"]


def _limit_of_no_argument(s):
    _technique(s, "gauss-legendre-in-pieces")["limit"]["grows"] = ["m"]


def _missing_section(s):
    s["techniques"][0]["practice"] = "no-such-section"


def _shared_without_check(s):
    next(row for row in s["techniques"] if row["status"] == "proposed")["status"] = "shared"


def _check_removed_from_a_shared_row(s):
    del next(row for row in s["techniques"] if row["status"] == "shared")["check"]


def _technique_without_limit(s):
    del s["techniques"][0]["limit"]


def _unknown_domain(s):
    s["techniques"][0]["arguments"][0]["domain"] = "anything"


def _unknown_field(s):
    s["tasks"][0]["setting"] = 1


def _wrong_import_version(s):
    s["ontology"]["imports"][0]["version"] = "0.1.0-draft.10"


ERRORS = [_duplicate_id, _retired_id, _duplicate_name, _unknown_task, _unknown_finished_object,
          _role_at_nothing, _role_at_nothing_among_several, _task_that_says_nothing_of_what_it_takes,
          _task_that_says_nothing_of_what_it_gives, _task_that_takes_one_thing_twice,
          _task_that_takes_an_unknown_thing, _import_of_no_approximation, _import_of_nothing,
          _discretization_without_import, _limit_of_no_argument, _missing_section, _shared_without_check,
          _check_removed_from_a_shared_row, _technique_without_limit, _unknown_domain, _unknown_field,
          _wrong_import_version]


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


@pytest.mark.parametrize("count", [1, 2, 19, 500])
def test_the_exponential_grid_is_the_multi_exponential_grid_with_no_nesting(count):
    x = d.exponential_grid(count, 0.001, 20.0)
    assert len(x) == count and np.allclose(x, d.multi_exponential_grid(count, 0.001, 20.0, 0), rtol=1e-13, atol=0)
    assert np.allclose(x[1:] / x[:-1], (20.0 / 0.001) ** (1 / max(count - 1, 1)), rtol=1e-12, atol=0)
    kinked = d.exponential_grid(count, 0.001, 20.0, bound=-2.0, kinked=True)
    assert kinked[0] == -2.0 and np.array_equal(kinked[1:], d.exponential_grid(count, 0.001, 20.0, bound=-2.0))


@pytest.mark.parametrize("nesting", [1, 2, 3])
def test_a_nested_grid_that_begins_at_its_bound_is_the_same_grid_with_the_bound_as_a_point(nesting):
    """Equal steps from zero, after the nesting: the first of them is the least distance, so the row needs no least of zero."""
    top, many = 20.0, 50
    for _ in range(nesting):
        top = np.log1p(top)
    from_the_bound = np.linspace(0, top, many)
    for _ in range(nesting):
        from_the_bound = np.expm1(from_the_bound)
    same = d.multi_exponential_grid(many - 1, from_the_bound[1], 20.0, nesting, kinked=True)
    assert len(same) == many and np.allclose(same, from_the_bound, rtol=1e-12, atol=0)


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


def test_the_weighted_sum_is_the_exact_sum_over_the_product():
    psi = ([0.8, 1.0, 1.2], [0.25, 0.5, 0.25])
    xi = ([0.0, 1.0], [0.1, 0.9])
    got = d.weighted_sum(lambda a, b: a * (1 + b), [psi, xi])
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


@pytest.mark.parametrize("interpolate", ["linear", "cubic-hermite"])
def test_the_limiting_line_leaves_the_last_point_and_tends_to_the_line(interpolate):
    """Above the last point, limiting-line passes through the last point, keeps the slope there where it decays, and
    tends to the line b + m*x; where it cannot decay, it is the line moved to pass through the last point."""
    p = np.array([0.0, 1.0, 2.0, 4.0])
    concave = lambda t: np.log1p(t) + 0.3 * t     # below the line 0.3*t + 2 at the last point, and steeper there
    slope = lambda t: 1 / (1 + t) + 0.3
    def f(x, **kw):
        if interpolate == "linear":
            return d.linear_interpolation(p, concave(p), x, **kw)
        return d.cubic_hermite_interpolation(p, concave(p), slope(p), x, **kw)
    s_n = slope(4.0) if interpolate == "cubic-hermite" else (concave(4.0) - concave(2.0)) / 2.0
    b, m = 2.0, 0.3
    near, far = np.array([4.0 + 1e-7]), np.array([200.0])
    assert math.isclose(float(f(near, above="limiting-line", intercept=b, slope=m)[0]), concave(4.0) + s_n * 1e-7,
                        rel_tol=1e-12)
    g = b + m * 4.0 - concave(4.0)
    assert g * (m - s_n) < 0                       # the line lies above the last point and is flatter: it decays
    assert math.isclose(float(f(far, above="limiting-line", intercept=b, slope=m)[0]), b + m * 200.0, rel_tol=1e-12)
    steeper = 1.0                                  # a line steeper than the last slope, from below: no decay
    moved = f(np.array([5.0, 9.0]), above="limiting-line", intercept=b, slope=steeper)
    assert np.allclose(moved, concave(4.0) + steeper * (np.array([5.0, 9.0]) - 4.0), rtol=0, atol=1e-13)
    with pytest.raises(ValueError):
        f(near, above="limiting-line")
    with pytest.raises(ValueError):
        f(near, above="linear", intercept=b, slope=m)


def test_iteration_to_a_tolerance_stops_on_its_distance_or_at_its_most_and_says_which():
    step = lambda r: 0.5 * r + 1.0              # a contraction with fixed point 2
    distance = lambda a, b: abs(a - b)
    rule, done, converged = d.iteration_to_a_tolerance(step, 0.0, distance, 1e-10, 1000)
    assert converged and abs(rule - 2.0) < 2e-10 and done < 1000
    rule, done, converged = d.iteration_to_a_tolerance(step, 0.0, distance, 1e-10, 5)
    assert not converged and done == 5


def test_grid_independence_doubles_the_points_until_no_reported_number_changes_or_says_that_one_still_does():
    """Each member keeps half of its assets and receives nothing or one, each half of the time. In the long run their assets
    are spread evenly from 0 to 2, with a standard deviation of 1/√3. Points, among which every member is shared between its
    two nearest, give a larger one."""
    def deviation(count):
        points, moves, row = np.linspace(0, 2, count), np.zeros((count, count)), np.arange(count)
        for received in (0.0, 1.0):
            at = (points / 2 + received) / points[1]
            low = np.minimum(at.astype(int), count - 2)
            np.add.at(moves, (row, low), (low + 1 - at) / 2)
            np.add.at(moves, (row, low + 1), (at - low) / 2)
        share = np.full(count, 1 / count)
        for _ in range(60):
            share = share @ moves
        return float(np.sqrt(share @ points**2 - (share @ points)**2))

    needed = []
    for digits in (2, 3, 5):
        number, count, independent = d.grid_independence(lambda n: round(deviation(n), digits), 5, 2000)
        assert independent and number == round(3**-0.5, digits) == round(deviation(count // 2), digits)
        needed.append(count)
    assert needed[0] < needed[1] < needed[2]
    number, count, independent = d.grid_independence(lambda n: round(deviation(n), 5), 5, needed[2] // 4)
    assert not independent and count == needed[2] // 4 and number == round(deviation(count), 5) != round(3**-0.5, 5)
