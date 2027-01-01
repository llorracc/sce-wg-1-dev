"""Tests of the ontology of buffer-stock models.

    uv run --with pyyaml --with jsonschema --with referencing --with scipy --with numpy --with rdflib --with pytest pytest -q

The generator already refuses a source that fails its checks; these tests run it, and then check what the ontology
claims:
- the generated files are current, and the Turtle file parses as RDF;
- the generator refuses a broken source;
- the moments' formulas agree with the closed forms of the mean-one lognormal;
- minimum human wealth's formula is the limit of its recursion, and minus the natural limit's value;
- every implication among the conditions alone holds on sampled models, and is tested on enough of them that it is not
  vacuous; and conditions the ontology keeps apart do come apart;
- the classes form a tree and the two constraints are told apart; the ontology names no toolkit;
- the Tractable model is a scenario of its own, the only one whose permanent shock is zero with positive probability;
  its target's formula gives the values its text reports, its growth condition is Harmenberg's, and its limiting MPC
  is not BST's. These tests evaluate the ontology's formulas, and solve no model;
- the class's rule on the permanent shock: one that is not degenerate has no mass at its lowest value, in every
  scenario but the Tractable model's;
- the targets, as numbers, are what their rows say, of five models that the repository's core solves. These are the
  only tests here that solve a model.

The tests that hold the ontology to the buffer-stock families, that every condition evaluated from the ontology's own
formulas gives the families' checker's verdict for every type of every member, that the axioms classify the members
each in exactly its family's scenario, and that every written form a term names exists in the parameter files and the
stage files, run in the buffer-stock model's repository, which holds the members, the checker and the stage files.
"""

from __future__ import annotations

import copy
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq
from scipy.special import ndtr, ndtri

import generate
import formulas

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "core"))
from wg1core import buffer_stock

SOURCE, _ = generate.load()
BY_NAME = {row["name"]: (kind, row) for kind, row in generate.rows(SOURCE)}
CONDITIONS = {c["name"]: c for c in SOURCE["conditions"]}
MARGIN = 1e-9


def environment(primitives: dict, expectation, bounds: dict) -> dict:
    """Every symbol of the ontology for one model, from its primitives, its law of ψ and its bounds, by the ontology's
    own formulas: the moments under the law, then the quantities in order."""
    env = dict(primitives)
    env.update(bounds)
    for m in SOURCE["moments"]:
        env[m["symbol"]] = formulas.evaluate(m["formula"], {**env, "E": expectation})
    for q in SOURCE["quantities"]:
        try:
            env[q["symbol"]] = formulas.evaluate(q["formula"], env)
        except ZeroDivisionError:
            env[q["symbol"]] = math.inf
    return env


def holds(env: dict) -> dict:
    return {name: bool(formulas.evaluate(c["holds"], env)) for name, c in CONDITIONS.items()}


def margins(env: dict) -> dict:
    """How far each condition is from its boundary, so that a sample on a boundary can be set aside."""
    out = {}
    for name, c in CONDITIONS.items():
        left, right = re.split(r"\s*<\s*", c["holds"])
        out[name] = abs(formulas.evaluate(left, env) - formulas.evaluate(right, env))
    return out


def discrete(atoms, weights):
    atoms, weights = np.asarray(atoms, float), np.asarray(weights, float)
    return lambda g: float(np.sum(weights * g(atoms)))


def lognormal(sigma: float, nodes: int = 120):
    """The expectation under the mean-one lognormal with standard deviation σ of the log, by Gauss-Hermite."""
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    atoms = np.exp(-sigma**2 / 2 + sigma * x)
    return discrete(atoms, w / w.sum())


# The generated files and the generator's refusals.

def test_generated_files_are_current():
    assert generate.main(["--check"]) == 0


def test_turtle_parses_as_rdf():
    rdflib = pytest.importorskip("rdflib")
    graph = rdflib.Graph().parse(data=generate.TURTLE.read_text(encoding="utf-8"), format="turtle")
    ns = rdflib.Namespace(SOURCE["ontology"]["namespace"])
    rows = {s for s in graph.subjects() if str(s).startswith(str(ns) + "BSM_")}
    assert len(rows) == len(generate.rows(SOURCE))


def test_each_bellman_concept_links_to_its_page():
    """A term or category that names a Bellman-SYM concept links to the concept's page on bellman.io."""
    table = json.loads(generate.TABLE.read_text(encoding="utf-8"))
    named = [r for r in table["rows"] if "bellman_concept" in r]
    assert named
    for r in named:
        assert r["bellman_url"] == f"https://bellman.io/wiki/{r['bellman_concept']}/"
    ttl = generate.TURTLE.read_text(encoding="utf-8")
    assert ttl.count("rdfs:seeAlso <https://bellman.io/wiki/") == ttl.count(":bellmanConcept \"")


@pytest.mark.parametrize("break_it", [
    lambda s: s["results"][0]["assumes"].append("no-such-condition"),
    lambda s: s["conditions"][0].update(holds="thorn < undefined_symbol"),
    lambda s: s["objects"][3]["sources"].update(bst=["not-an-anchor-of-the-page"]),
    lambda s: s["objects"][3].setdefault("written_as", {}).update(registry="not-a-registry-key"),
    lambda s: s["quantities"][1].update(id=s["quantities"][0]["id"]),
    lambda s: s["model-classes"][1].update(subclass_of="no-such-class"),
    lambda s: s["objects"][7].update(law={"pd": ["PD_9999999"]}),
    lambda s: s["quantities"][0].update(formula="E(X)"),
    lambda s: next(r for r in s["objects"] if r["name"] == "value-arrival").update(perch="perch-decision"),
    lambda s: next(r for r in s["objects"] if r["name"] == "stage").update(bellman_concept="not-a-bellman-concept"),
    lambda s: s["ontology"]["sources"].pop("bellman-sym"),
    lambda s: next(r for r in s["objects"] if r["name"] == "value-decision").update(of_state="consumption"),
    lambda s: next(r for r in s["results"] if r["name"] == "liquidity-constrained-limit").update(limit_in="crra"),
    lambda s: next(r for r in s["model-classes"] if r["name"] == "tractable-model")["sources"].update(tbs=["not-an-anchor-of-the-pages"]),
])
def test_the_generator_refuses_a_broken_source(break_it):
    broken = copy.deepcopy(SOURCE)
    break_it(broken)
    with pytest.raises(generate.SourceError):
        generate.check(broken)


# The formulas.

@pytest.mark.parametrize("sigma", [0.05, 0.1, 0.3, 0.6])
@pytest.mark.parametrize("rho", [1.5, 2.0, 4.0])
def test_moments_agree_with_the_lognormal_closed_forms(sigma, rho):
    primitives = {"rho": rho, "beta": 0.96, "L": 1.0, "R": 1.03, "G": 1.01, "wp": 0.0, "xi_u": 0.0, "a_Art": 0.0}
    env = environment(primitives, lognormal(sigma), {"psi_min": 0.0, "xi_min": 0.0, "xi_atom": 0.0, "p_worst": 0.0})
    s2 = sigma**2
    assert env["E_psi_inv"] == pytest.approx(math.exp(s2), rel=1e-12)
    assert env["E_psi_1mrho"] == pytest.approx(math.exp((1 - rho) * (-rho) * s2 / 2), rel=1e-12)
    assert env["E_log_psi"] == pytest.approx(-s2 / 2, rel=1e-12)
    assert env["E_psi_log_psi"] == pytest.approx(s2 / 2, rel=1e-10)
    assert env["E_psi_mrho"] == pytest.approx(math.exp(rho * (rho + 1) * s2 / 2), rel=1e-10)


@pytest.mark.parametrize("R, G, psi_min, xi_min", [(1.03, 1.01, 0.8, 0.3), (1.04, 1.0, 0.95, 0.1), (1.02, 1.03, 0.5, 0.0),
                                                   (1.01, 1.0, 0.0, 0.2)])
def test_minimum_human_wealth_is_the_recursions_limit_and_minus_the_natural_limit(R, G, psi_min, xi_min):
    """The row minimum-human-wealth: its recursion, zero in the last period and (𝒢ψ_min/R)(ξ_min + the next period's)
    before it, tends to its formula as the horizon recedes, and that limit is minus the natural limit's value."""
    primitives = {"rho": 2.0, "beta": 0.96, "L": 1.0, "R": R, "G": G, "wp": 0.0, "xi_u": 0.0, "a_Art": 0.0}
    env = environment(primitives, lognormal(0.1), {"psi_min": psi_min, "xi_min": xi_min, "xi_atom": 0.0, "p_worst": 0.0})
    h = 0.0
    for _ in range(5000):
        h = (G * psi_min / R) * (xi_min + h)
    assert env["h_min"] == pytest.approx(h, rel=1e-12, abs=1e-15)
    assert env["a_Nat_value"] == pytest.approx(-env["h_min"], rel=1e-12, abs=1e-15)


# The implications among the conditions.

def sampled_models(n: int, seed: int = 20261031):
    rng = np.random.default_rng(seed)
    for i in range(n):
        if i % 3 == 0:
            expectation = lognormal(rng.uniform(0.0, 0.8))
        else:
            k = int(rng.integers(1, 6))
            atoms = rng.uniform(0.05, 3.0, size=k)
            weights = rng.dirichlet(np.ones(k))
            atoms = atoms / np.sum(weights * atoms)  # mean one
            expectation = discrete(atoms, weights)
        primitives = {"rho": rng.uniform(1.01, 8.0), "beta": rng.uniform(0.3, 1.3), "L": min(1.0, rng.uniform(0.8, 1.05)),
                      "R": rng.uniform(0.85, 1.2), "G": rng.uniform(0.85, 1.2), "wp": rng.uniform(0, 0.3),
                      "xi_u": 0.0, "a_Art": 0.0}
        bounds = {"psi_min": 0.0, "xi_min": 0.0, "xi_atom": 0.0, "p_worst": rng.uniform(0.0, 1.0)}
        yield environment(primitives, expectation, bounds)


IMPLICATIONS = [r for r in SOURCE["results"]
                if r["concludes"] and all(x.removeprefix("not ") in CONDITIONS for x in r["assumes"] + r["concludes"])]


def test_there_are_implications_to_test():
    assert len(IMPLICATIONS) >= 10


def test_every_implication_among_the_conditions_holds():
    tested = {r["name"]: 0 for r in IMPLICATIONS}
    for env in sampled_models(6000):
        verdict, margin = holds(env), margins(env)

        def true(literal):
            return not verdict[literal[4:]] if literal.startswith("not ") else verdict[literal]

        for r in IMPLICATIONS:
            involved = [x.removeprefix("not ") for x in r["assumes"] + r["concludes"]]
            if any(margin[c] < MARGIN for c in involved):
                continue
            if all(true(x) for x in r["assumes"]):
                tested[r["name"]] += 1
                assert all(true(x) for x in r["concludes"]), (r["name"], {k: env[k] for k in ("rho", "beta", "L", "R", "G")})
    vacuous = [name for name, count in tested.items() if count < 50]
    assert not vacuous, f"premises too rarely met to test: {vacuous}"


def test_the_growth_conditions_are_distinct():
    """GIC-Mod, GIC-Szeidl and GIC are three conditions, not one: there are models that satisfy each and not the next
    stronger, as the paper's example with a larger permanent shock shows."""
    found = {("gic", "gic-szeidl"): False, ("gic-szeidl", "gic-mod"): False, ("wric", "ric"): False,
             ("gic-harmenberg", "gic"): False, ("gic-liv", "gic"): False}
    for env in sampled_models(3000):
        v = holds(env)
        for weaker, stronger in found:
            if v[weaker] and not v[stronger]:
                found[(weaker, stronger)] = True
    assert all(found.values()), [pair for pair, seen in found.items() if not seen]


# The axioms.

def axiom_holds(name: str, env: dict) -> bool:
    return bool(formulas.evaluate(BY_NAME[name][1]["check"], env))


# The classes.

def test_the_classes_form_a_tree():
    classes = {c["name"]: c for c in SOURCE["model-classes"]}
    for name, c in classes.items():
        seen, at = set(), name
        while "subclass_of" in classes[at]:
            assert at not in seen
            seen.add(at)
            at = classes[at]["subclass_of"]
        assert at == "buffer-stock-model" or "benchmark_of" in c, name
    assert classes["perfect-foresight-benchmark"].get("benchmark_of") == "buffer-stock-model"


def test_the_two_constraints_are_told_apart():
    """The natural and the artificial constraint make different models: the atom at the worst transitory shock is
    required only where the natural constraint is in force; the natural constraint never binds and an artificial one
    does; the constrained perfect-foresight benchmark is the artificial class's limit as the shocks vanish, as BST's own
    class approaches it as the zero-income event's probability vanishes."""
    classes = {c["name"]: c for c in SOURCE["model-classes"]}
    results = {r["name"]: r for r in SOURCE["results"]}
    assert BY_NAME["point-mass-at-joint-worst-income"][1]["check"] == "p_worst > 0"
    assert BY_NAME["point-mass-at-joint-worst-income"][1]["of"] == "natural-with-point-mass"
    assert classes["with-artificial-constraint"]["reduces_to"]["when"] == "a_Art <= a_Nat"
    assert (results["natural-constraint-never-binds"]["within"], results["natural-constraint-never-binds"]["concludes"]) \
        == ("natural-with-point-mass", ["not constraint-binds"])
    assert (results["zero-infima-constraint-binds"]["within"], results["zero-infima-constraint-binds"]["concludes"]) \
        == ("zero-infima", ["constraint-binds"])
    assert classes["bst-model"]["subclass_of"] == "natural-with-point-mass"
    assert (results["artificial-constraint-binds"]["within"], results["artificial-constraint-binds"]["concludes"]) \
        == ("with-artificial-constraint", ["constraint-binds"])
    pfc = classes["perfect-foresight-constrained"]
    assert pfc["subclass_of"] == "perfect-foresight-benchmark" and pfc["benchmark_of"] == "liquidity-constrained"
    assert classes["liquidity-constrained"]["subclass_of"] == "buffer-stock-model"
    assert results["liquidity-constrained-limit"]["limit_in"] == "liquidity-constrained"
    for name in ("pf-constrained", "pf-constraint-relevance", "pf-constrained-without-ric", "pf-constrained-degenerate",
                 "pf-constraint-slack", "pf-constrained-converges"):
        assert results[name]["within"] == "perfect-foresight-constrained", name


# The Tractable model.

SCENARIOS = ("natural-with-point-mass", "natural-without-point-mass", "with-artificial-constraint", "zero-infima",
             "tractable-model")


def tractable_shock(mho: float):
    """The expectation under the Tractable model's permanent shock: zero with probability ℧, 1/(1 − ℧) otherwise. The
    atom at zero adds nothing to E[ψ log ψ], which is the mean of log ψ under ψ times ψ's distribution (0 log 0 = 0)."""
    atoms, weights = np.array([0.0, 1.0 / (1.0 - mho)]), np.array([mho, 1.0 - mho])

    def expectation(g):
        with np.errstate(divide="ignore", invalid="ignore"):
            return float(np.nansum(weights * g(atoms)))
    return expectation


def tractable_environment(mho: float = 0.005, rate: float = 0.10, R: float = 1.03, G: float = 1.0, rho: float = 2.0) -> dict:
    """Every symbol of the ontology for a Tractable model, at its text's benchmark unless told otherwise: the
    probability ℧ that ψ = 0, the time preference rate, the return factor, the growth factor of the wage, which is 𝒢,
    and ϱ. There is no transitory shock and no artificial constraint."""
    primitives = {"rho": rho, "beta": 1.0 / (1.0 + rate), "L": 1.0, "R": R, "G": G, "wp": 0.0, "xi_u": 0.0,
                  "a_Art": -math.inf}
    bounds = {"psi_min": 0.0, "psi_max": 1.0 / (1.0 - mho), "psi_atom": mho, "theta_min": 1.0, "theta_max": 1.0,
              "xi_min": 1.0, "xi_atom": 1.0, "p_worst": mho}
    with np.errstate(divide="ignore", invalid="ignore"):
        env = environment(primitives, tractable_shock(mho), bounds)
    env["a_Nat"] = env["a_Nat_value"]
    env["a_min"] = max(env["a_Art"], env["a_Nat"])
    return env


def test_the_tractable_model_is_a_scenario_of_its_own():
    """The Tractable model at its text's benchmark meets every checkable axiom of its class and of the class of
    buffer-stock models, and fails a checkable membership axiom of each of the other four scenarios: bounded support
    in the two natural ones, positive floors in the artificial one, finite negative moments in the zero-infima one. So
    no other scenario admits a permanent shock that is zero with positive probability. A model with a positive lowest
    permanent shock, or with a zero infimum and no mass there, is no Tractable model."""
    classes = {c["name"]: c for c in SOURCE["model-classes"]}
    assert classes["tractable-model"]["subclass_of"] == "buffer-stock-model"
    assert all(s in BY_NAME["in-a-constraint-scenario"][1]["statement"] for s in SCENARIOS)
    env = tractable_environment()
    for name in ("tractable-model", "buffer-stock-model"):
        for axiom in classes[name]["axioms"]:
            if "check" in BY_NAME[axiom][1]:
                assert axiom_holds(axiom, env), axiom
    assert not axiom_holds("bounded-support", env)
    assert not axiom_holds("positive-floors", env)
    assert axiom_holds("zero-infimum", env) and axiom_holds("no-zero-income-event", env)
    assert not axiom_holds("finite-negative-moments", env)
    assert not axiom_holds("point-mass-at-zero-permanent-shock", {**env, "psi_min": 0.5})
    primitives = {"rho": 2.0, "beta": 0.96, "L": 1.0, "R": 1.03, "G": 1.01, "wp": 0.0, "xi_u": 0.0, "a_Art": 0.0}
    untruncated = environment(primitives, lognormal(0.1), {"psi_min": 0.0, "xi_min": 0.0, "xi_atom": 0.0, "p_worst": 0.0})
    assert axiom_holds("finite-negative-moments", untruncated)
    assert not axiom_holds("point-mass-at-zero-permanent-shock", untruncated)


@pytest.mark.parametrize("change, target", [({}, 5.48), ({"R": 1.07}, 6.89), ({"mho": 0.015}, 7.50), ({"rate": 0.08}, 7.19)])
def test_the_tractable_target_is_its_text_s(change, target):
    """The row tractable-target-value gives the target the Tractable model's text reports, to the text's two decimals:
    at its benchmark (℧ = 0.005, a time preference rate of 0.10, R = 1.03, G = 1 and ϱ = 2), and after each of its three
    experiments: the interest rate raised by 0.04, the risk tripled, the time preference rate lowered to 0.08."""
    assert tractable_environment(**change)["m_target_tbs"] == pytest.approx(target, abs=0.005)


def test_the_tractable_growth_condition_is_harmenberg_s():
    """For the Tractable model's permanent shock exp(E[ψ log ψ]) = 1/(1 − ℧), so GIC-Harmenberg is the text's growth
    impatience condition at G̊ = 𝒢/(1 − ℧), Þ/G̊ < 1; and under return impatience the row tractable-target-value is
    positive and finite exactly when it holds. The strong and the log growth impatience conditions and the finite value
    of autarky fail in every Tractable model. On sampled models, away from the conditions' boundaries."""
    rng = np.random.default_rng(20261215)
    seen = {True: 0, False: 0}
    for _ in range(2000):
        mho = rng.uniform(0.001, 0.5)
        env = tractable_environment(mho=mho, rate=rng.uniform(-0.2, 1.5), R=rng.uniform(0.9, 1.2),
                                    G=rng.uniform(0.6, 1.2), rho=rng.uniform(1.01, 8.0))
        assert env["E_psi_log_psi"] == pytest.approx(-math.log(1 - mho), rel=1e-12)
        thorn_ring = env["thorn"] * (1 - mho) / env["G"]
        if abs(thorn_ring - 1) < 1e-6 or abs(env["thorn_R"] - 1) < 1e-6:
            continue
        verdict = holds(env)
        assert verdict["gic-harmenberg"] == (thorn_ring < 1)
        assert not (verdict["gic-mod"] or verdict["gic-szeidl"] or verdict["fvac"])
        if verdict["ric"]:
            assert (0 < env["m_target_tbs"] < math.inf) == verdict["gic-harmenberg"], (mho, env["m_target_tbs"])
            seen[verdict["gic-harmenberg"]] += 1
    assert min(seen.values()) >= 50, seen


def test_the_tractable_limiting_mpc_is_not_bst_s():
    """The row tractable-mpc-max, κ/(κ + Þ_R ℧^(1/ϱ)): between κ and one, tending to one as ℧ falls to zero and to κ as
    it rises to one, as the text says; and far from BST's κ_max at the same probability."""
    env = tractable_environment()
    kappa = 1 - env["thorn_R"]
    assert env["mpc_max_tbs"] == pytest.approx(kappa / (kappa + env["thorn_R"] * 0.005 ** 0.5), rel=1e-12)
    assert kappa < env["mpc_max_tbs"] < 1
    assert tractable_environment(mho=1e-12)["mpc_max_tbs"] == pytest.approx(1.0, abs=1e-4)
    assert tractable_environment(mho=1 - 1e-12)["mpc_max_tbs"] == pytest.approx(kappa, rel=1e-6)
    assert abs(env["mpc_max_tbs"] - env["mpc_max"]) > 0.4


def test_no_point_mass_at_the_lowest_permanent_shock():
    """The class's rule on the permanent shock: one that is not degenerate has no mass at its lowest value, in every
    scenario but the Tractable model's. The axiom is the whole class's. It holds of a permanent shock with a density at
    its lowest value, of a degenerate one, and of the Tractable model's, whose mass is at zero; it fails for a mass at
    a positive lowest value, the setup of BST's appendix on a positive minimum income, whatever the mass."""
    classes = {c["name"]: c for c in SOURCE["model-classes"]}
    axiom = BY_NAME["no-point-mass-at-lowest-permanent-shock"][1]
    assert axiom["of"] == "buffer-stock-model" and axiom["name"] in classes["buffer-stock-model"]["axioms"]
    assert axiom["check"] == "psi_atom == 0 or psi_min == psi_max or psi_min == 0"
    assert BY_NAME["permanent-atom-prob"][1]["symbol"] == "psi_atom"
    holds_of = lambda **bounds: axiom_holds("no-point-mass-at-lowest-permanent-shock", bounds)
    assert holds_of(psi_min=0.74, psi_max=1.35, psi_atom=0.0)       # a lognormal truncated on both sides
    assert holds_of(psi_min=0.0, psi_max=math.inf, psi_atom=0.0)    # a lognormal with no bounds
    assert holds_of(psi_min=1.0, psi_max=1.0, psi_atom=1.0)         # no permanent shock
    env = tractable_environment()
    assert env["psi_atom"] == 0.005 and holds_of(**{k: env[k] for k in ("psi_min", "psi_max", "psi_atom")})
    for mass in (0.005, 0.5, 0.999):
        assert not holds_of(psi_min=0.9, psi_max=1.2, psi_atom=mass)


# The targets, as numbers. These tests solve models.

CUT = 3.0
INSIDE = ndtr(CUT) - ndtr(-CUT)
SIGMA = 0.1 / math.sqrt(1 - 2 * CUT * math.exp(-CUT**2 / 2) / math.sqrt(2 * math.pi) / INSIDE)
MU = math.log(INSIDE / (ndtr(CUT - SIGMA) - ndtr(-CUT - SIGMA))) - SIGMA**2 / 2


def shock(mean: float = 1.0) -> dict:
    """The shock of BST's example: a lognormal cut at three standard deviations of its logarithm on each side, which has the
    standard deviation 0.1 after the cut; with the mean given; in the form in which the core reads a distribution."""
    mu = MU + math.log(mean)
    return {"family": "Truncated", "arguments": [{"family": "LogNormal", "arguments": [mu, SIGMA]},
                                                 math.exp(mu - CUT * SIGMA), math.exp(mu + CUT * SIGMA)]}


def a_model(p_zero: float = 0.0, a_Art: float | None = None, rho: float = 2.0, psi: bool = True):
    """A model with BST's baseline parameters, and with its zero-income event or an artificial limit on debt."""
    nothing = {"family": "PointMass", "arguments": [0.0]}
    xi = shock() if not p_zero else \
        {"family": "Mixture", "arguments": [[p_zero, nothing], [1 - p_zero, shock(1 / (1 - p_zero))]]}
    psi = shock() if psi else {"family": "PointMass", "arguments": [1.0]}
    return buffer_stock.Problem(0.96, 1.0, rho, 1.04, 1.03, buffer_stock.Distribution(psi), buffer_stock.Distribution(xi), a_Art)


TARGETS = {"BST's baseline": dict(p_zero=0.005), "a greater risk aversion": dict(p_zero=0.005, rho=4.0),
           "no permanent shock": dict(p_zero=0.005, psi=False), "no debt": dict(a_Art=0.0), "a debtor": dict(a_Art=-0.3)}


def targets_of(problem) -> dict:
    """The five numbers of a model, each the one root of its row's equation, by the model's solution and under its stated
    distributions."""
    rule, within = buffer_stock.solve(problem, 1e-7)
    assert within < 1e-6
    corner = rule.corner if problem.binds else -math.inf

    def expected(g, a):
        """E[g(m′, ψ′)] after each of the assets a; g can jump in its slope at the corner of the rule."""
        return sum(np.sum(w * g(m, psi), axis=tuple(range(1, m.ndim)))
                   for m, w, psi in buffer_stock.outcomes(problem, np.atleast_1d(a), corner, 96))

    def left(m):
        return m - np.asarray(rule(m))

    def one_root(change, low):
        at = low + np.geomspace(1e-4, 1e3, 400)
        rises = change(at) > 0
        assert rises[0] and not rises[-1] and np.count_nonzero(rises[:-1] != rises[1:]) == 1
        i = int(np.flatnonzero(~rises)[0])
        return float(brentq(lambda x: float(change(np.array([x]))[0]), at[i - 1], at[i], xtol=1e-13))

    least = problem.a_min
    resources = {"target-value": one_root(lambda m: expected(lambda after, psi: after, left(m)) - m, least),
                 "pseudo-target-value": one_root(lambda m: expected(lambda after, psi: psi * after, left(m)) - m, least),
                 "log-target-value": one_root(lambda m: expected(lambda after, psi: np.log(after), left(m)) - np.log(m),
                                              max(least, 0.0))}
    return {**resources, "target-assets": {name: float(left(np.array([m]))[0]) for name, m in resources.items()},
            "target-at-arrival": one_root(lambda k: expected(lambda after, psi: left(after), k) - k, least)}


@pytest.fixture(scope="module")
def targets():
    return {name: (p, targets_of(p)) for name, p in ((name, a_model(**of)) for name, of in TARGETS.items())}


@pytest.mark.parametrize("name", TARGETS)
def test_each_target_is_what_its_row_says(name, targets):
    """The category's rows are five numbers, and of each the definition says more than its equation: what the assets at the
    first two are from the resources alone, which of the three is the lower, and that what a household keeps once it has
    a target's resources is at most what it arrives with and expects to keep."""
    assert {r["name"] for r in SOURCE["objects"] if r["category"] == "target"} == set(targets[name][1])
    p, of = targets[name]
    m, pseudo, log, growth = of["target-value"], of["pseudo-target-value"], of["log-target-value"], p.R / p.G
    assets, rule = of["target-assets"], buffer_stock.solve(p, 1e-7)[0]
    assert assets["target-value"] == pytest.approx((m - 1) / (growth * p.E_psi_inv), abs=1e-9)
    assert assets["pseudo-target-value"] == pytest.approx((pseudo - 1) / growth, abs=1e-9)
    assert log < m - 1e-3
    if p.E_psi_inv == pytest.approx(1.0, abs=1e-12):
        assert pseudo == pytest.approx(m, abs=1e-9)
    else:
        assert (m - pseudo) * assets["target-value"] > 1e-6                                # below it with assets, above it in debt
    assert of["target-at-arrival"] > assets["target-value"] + 1e-3
    corner = rule.corner if p.binds else -math.inf
    assert m == pytest.approx(buffer_stock.target(p, rule), abs=1e-6)                      # what the core makes of a stored run
    assert of["target-at-arrival"] == pytest.approx(buffer_stock.target_assets(p, rule, corner, rule.x, 48), abs=1e-6)


def test_the_log_target_is_on_either_side_of_the_pseudo_target(targets):
    """Below it at BST's baseline, whose five numbers the README gives; above it with ϱ = 4 and all else the same."""
    of = targets["BST's baseline"][1]
    assert [round(v, 3) for v in (of["target-value"], of["pseudo-target-value"], of["log-target-value"],
                                  of["target-assets"]["target-value"], of["target-at-arrival"])] \
        == [1.402, 1.387, 1.370, 0.394, 0.411]
    readme = " ".join((HERE / "README.md").read_text(encoding="utf-8").split())
    assert "m̂ = 1.402, m̌ = 1.387, m̃ = 1.370, â = 0.394 and k̄ = 0.411" in readme
    assert of["log-target-value"] < of["pseudo-target-value"] - 0.01
    of = targets["a greater risk aversion"][1]
    assert of["log-target-value"] > of["pseudo-target-value"] + 0.001


def test_with_bst_s_seven_points_the_targets_are_those_of_its_table():
    """BST's table on a positive minimum income has its own model in the first column, solved with seven equally likely
    points for each shock, each the mean of its part: the target 1.392, the pseudo-target 1.378 and the target's assets
    0.385. So the rows' equations are the paper's."""
    z = ndtri(np.linspace(ndtr(-CUT), ndtr(CUT), 8))
    seven = math.exp(MU + SIGMA**2 / 2) * np.diff(ndtr(z - SIGMA)) / np.diff(ndtr(z))
    income, chance = np.append(seven / 0.995, 0.0), np.append(np.full(7, 0.995 / 7), 0.005)
    psi, xi = (v.ravel() for v in np.meshgrid(seven, income, indexing="ij"))
    of = targets_of(a_model(p_zero=0.005).on(psi, xi, np.outer(np.full(7, 1 / 7), chance).ravel()))
    assert [round(v, 3) for v in (of["target-value"], of["pseudo-target-value"], of["target-assets"]["target-value"])] \
        == [1.392, 1.378, 0.385]


def test_each_bst_citation_links_to_its_anchor_in_the_anchors_own_case():
    """A citation of BST's text links to its anchor on the published page. A link reaches an anchor only in the
    anchor's own case, so the same anchor without its capitals is refused."""
    table = json.loads(generate.TABLE.read_text(encoding="utf-8"))
    base = SOURCE["ontology"]["sources"]["bst"]["url"]
    cited = [(r, a) for r in table["rows"] for a in r.get("sources", {}).get("bst", [])]
    assert any(a != a.lower() for _, a in cited)
    for r, a in cited:
        assert f"{base}#{a}" in r["source_urls"], r["name"]
    broken = copy.deepcopy(SOURCE)
    sources = next(r for r in broken["results"] if r["name"] == "mst-special-case")["sources"]
    sources["bst"] = [a.lower() for a in sources["bst"]]
    with pytest.raises(generate.SourceError, match="cite-mstincfluct"):
        generate.check(broken)


def test_each_tbs_citation_links_to_its_page():
    """A citation of the Tractable model's text links to its anchor on the published page it is on: the handout's, or,
    written <page>#<anchor>, the appendix's."""
    table = json.loads(generate.TABLE.read_text(encoding="utf-8"))
    cited = [r for r in table["rows"] if "tbs" in r.get("sources", {})]
    assert cited
    base = SOURCE["ontology"]["sources"]["tbs"]["url"]
    for r in cited:
        for spec in r["sources"]["tbs"]:
            page, _, anchor = spec.rpartition("#")
            assert f"{base}{page + '/' if page else ''}#{anchor}" in r["source_urls"], r["name"]


# Bellman-SYM's terms.

def test_every_value_and_function_of_a_state_has_its_perch():
    for row in SOURCE["objects"]:
        if row["category"] == "value" or "of_state" in row:
            assert "perch" in row and "of_state" in row, row["name"]


def test_the_three_perches_and_their_states():
    perches = {r["name"]: r for r in SOURCE["objects"] if r["category"] == "perch"}
    assert set(perches) == {"perch-arrival", "perch-decision", "perch-continuation"}
    states = {r["perch"]: r["name"] for r in SOURCE["objects"] if r["category"] == "state" and "perch" in r}
    assert states == {"perch-arrival": "kapital", "perch-decision": "market-resources",
                      "perch-continuation": "end-of-period-assets"}


def test_the_formats_roles():
    roles = {fmt: spec["role"] for fmt, spec in SOURCE["ontology"]["formats"].items()}
    assert roles == {"bst": "notation", "registry": "notation", "parameter-file": "calibration",
                     "bellman-sym": "notation"}


def test_no_row_is_an_event():
    """A two-point outcome is a shock on a two-point set, as Bellman-SYM has it; the category event is gone."""
    assert "event" not in SOURCE["categories"]
    assert {r["category"] for r in SOURCE["objects"]} <= set(SOURCE["categories"])


def test_the_ontology_names_no_toolkit():
    """The ontology names no toolkit, and nothing peculiar to how a toolkit solves or simulates a model. Each toolkit's names for the terms, and its departures from them, are in its Rosetta Stone."""
    text = (HERE / "source.yaml").read_text(encoding="utf-8")
    assert "hark" not in SOURCE["ontology"]["sources"] and "realization" not in SOURCE["ontology"]["format_roles"]
    for _, row in generate.rows(SOURCE):
        assert "hark" not in row.get("written_as", {}) and "hark" not in row.get("sources", {}), row["name"]
        assert row.get("where") != "hark", row["name"]
    named = sorted({w for w in ("HARK", "Econ-ARK", "QuantEcon", "Dolo", "JAX") if w in text})
    assert named == [], named


def test_the_conditions_of_ma_stachurski_and_toda():
    """Their discounted-return factor is E[(Þ̊_𝒢/ψ)^ϱ]; it is Þ̊_𝒢^ϱ without permanent shocks, so that their condition
    is then the GIC; and the mean return times their s̄ = Þ̊_R is the GIC-Mod's factor, so that their stationarity
    condition is the RIC with the GIC-Mod."""
    rng = np.random.default_rng(20261101)
    for _ in range(200):
        sigma, rho = rng.uniform(0.05, 0.6), rng.uniform(1.01, 8.0)
        primitives = {"rho": rho, "beta": rng.uniform(0.3, 1.3), "L": rng.uniform(0.9, 1.0), "R": rng.uniform(0.9, 1.2),
                      "G": rng.uniform(0.9, 1.2), "wp": 0.0, "xi_u": 0.0, "a_Art": 0.0}
        bounds = {"psi_min": 0.0, "xi_min": 0.5, "xi_atom": 0.0, "p_worst": 0.0}
        E = lognormal(sigma)
        env = environment(primitives, E, bounds)
        assert env["g_beta_R"] == pytest.approx(E(lambda x: (env["thorn_G"] / x) ** rho), rel=1e-9)
        assert env["thorn_R"] * (env["R"] / env["G"]) * env["E_psi_inv"] == pytest.approx(env["thorn_G_mod"], rel=1e-12)
        sure = environment(primitives, discrete([1.0], [1.0]), bounds)
        assert sure["g_beta_R"] == pytest.approx(sure["thorn_G"] ** rho, rel=1e-12)
        assert (sure["g_beta_R"] < 1) == (sure["thorn_G"] < 1)
    results = {r["name"]: r for r in SOURCE["results"]}
    assert (results["mst-existence"]["assumes"], results["mst-existence"]["within"]) \
        == (["fvac", "discounted-return"], "liquidity-constrained")
    assert BY_NAME["no-borrowing"][1]["check"] == "a_min == 0 and (wp == 0 or xi_u > 0)"
