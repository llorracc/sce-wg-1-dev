"""The tests of the laws' classes, and of the jumpless truncated lognormal, the class LogNormalTruncatedJumplessMeanOne:
its numbers against HARK's, its closed forms against quadrature of the density it states, and the rules of its
written form. Since version 0.4.0 a law is text; each class is reached through `distributions.distribution`, and a
mapping of version 0.3.0 is refused with the text to write. The validator and the ontology of probability
distributions are checked where this repository holds them beside the package.

    uv run --project core --with pytest pytest -q core/tests

HARK's numbers are those of HARK.distributions.LogNormalTruncatedJumplessMeanOne.from_sd_log(sd_log, bot) at the tag
pin-buffer-stock-continuous-2026-11-25 of llorracc/HARK (aca90ba8), printed with repr and copied here, so that the
core's tests need no HARK. The class has been on econ-ark/HARK's main since its pull request 1882 (c9f39880, on
2026-11-28); the same calls there give the same numbers, except two infima that differ in the last digit.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import jsonschema
import pytest
from scipy import integrate
from scipy.stats import norm

from wg1core import laws
from wg1core.distributions import DistributionError, distribution, forms
from wg1core.laws import FLOOR_LINEAR, LAWS, RENAMED, law_from_mapping, written_form

REPOSITORY = Path(__file__).resolve().parents[2]
VALIDATOR = REPOSITORY / "schemas" / "shock-laws.schema.json"
ONTOLOGY = REPOSITORY / "ontologies" / "probability-distributions" / "probability-distributions.json"

TOLERANCE = 1e-13

# (sd_log, bot): HARK's sigma and mu, the infimum of its support, and its moment(k)
HARK = {
    (0.1, -3.0): (0.10112525005925814, -0.00582995231649257, 0.7340297627424461,
                  {2.0: 1.0100994156589491, -1.0: 1.0100492491448236, -2.0: 1.0303893059810971,
                   0.5: 0.9987475562895811, -4.0: 1.1044214351051067, 3.0: 1.0306467365170675}),
    (0.2, -2.0): (0.21876346531232807, -0.04121550527303182, 0.6195620410848565,
                  {2.0: 1.0429289342410593, -1.0: 1.0407818188451126, -2.0: 1.1247113086766811,
                   0.5: 0.9948794671086928, -4.0: 1.454455436642706, 3.0: 1.1363154890026825}),
    (0.05, -1.0): (0.06662219702163302, -0.0322275597216057, 0.9058787999809832,
                   {2.0: 1.0025749656947645, -1.0: 1.0025031831504703, -2.0: 1.007456894029768,
                    0.5: 0.9996830820822377, -4.0: 1.0245928631772148, 3.0: 1.0078174792151124}),
}


def jumpless(sd_log, bot="-3"):
    return distribution(f"MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), {bot}, inf)), 0, {sd_log})))")


def close(a, b, tolerance=TOLERANCE):
    return abs(a - b) <= tolerance * max(1.0, abs(a), abs(b))


@pytest.mark.parametrize("sd_log, bot", sorted(HARK))
def test_the_law_is_hark_s(sd_log, bot):
    sigma, mu, infimum, moments = HARK[(sd_log, bot)]
    law = jumpless(sd_log, bot)
    assert law.check() == []
    assert close(law.normal.scale, sigma) and close(law.normal.location, mu)
    assert close(law.infimum, infimum) and law.supremum == math.inf and law.mass_at_infimum == 0.0
    assert close(law.moment(1.0), 1.0)
    for k, value in moments.items():
        assert close(law.moment(k), value), k
        assert close(law.log_moment(k), math.log(value)), k


@pytest.mark.parametrize("sd_log, bot", [(0.1, -3.0), (0.2, -2.0), (0.05, -1.0), (0.3, -0.25)])
def test_the_closed_forms_are_the_density_s(sd_log, bot):
    """Every expectation the regularity conditions read, against quadrature of the density the law states: the
    standard normal density less its reflection in the bound."""
    law = jumpless(sd_log, bot)
    n = law.normal

    def expect(f):
        g = lambda z: f(n.location + n.scale * z) * (norm.pdf(z) - norm.pdf(2 * bot - z)) / n.mass
        near = integrate.quad(g, bot, bot + 1, epsabs=1e-16, epsrel=1e-13, limit=200)[0]
        return near + integrate.quad(g, bot + 1, 40.0, epsabs=1e-16, epsrel=1e-13, limit=200)[0]

    mean_log, second = expect(lambda y: y), expect(lambda y: y * y)
    assert close(expect(lambda y: 1.0), 1.0, 1e-12)
    assert close(math.sqrt(second - mean_log ** 2), sd_log, 1e-12)  # sd_log is the standard deviation of ln X
    assert close(mean_log, law.mean_log, 1e-12)
    assert close(expect(lambda y: math.exp(y) * y), law.mean_x_log_x, 1e-12)
    for k in (-3.0, -1.0, 0.5, 1.0, 2.0, 4.0):
        assert close(expect(lambda y: math.exp(k * y)), law.moment(k), 1e-12), k


def test_the_written_form():
    assert "LogNormalTruncatedJumplessMeanOne" in LAWS
    law = jumpless(0.1)
    assert type(law).__name__ == "LogNormalTruncatedJumplessMeanOne" and law.check() == []
    assert law.identity == ["PD_0000068", 0.1, -3.0] and law.params == {"sd_log": 0.1, "bot": -3.0}
    assert jumpless(0.1, "-inf").check() == [
        "the bound may not be none: a lognormal with no bound is written MeanOne(LogNormal(0, s))"]
    assert jumpless(0.1, 0.0).check() == ["bot must be finite and below zero, the center of the normal"]
    assert jumpless(0.1, 0.5).check() == ["bot must be finite and below zero, the center of the normal"]
    assert jumpless(0.0).check() == ["sd_log must be positive"]
    # the form has no bound above: it fixes inf there, and nothing is left out
    with pytest.raises(DistributionError, match="2 is written where the form fixes inf"):
        distribution("MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -3, 2)), 0, 0.1)))")
    with pytest.raises(DistributionError, match="Truncated takes 3 argument"):
        distribution("MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -3)), 0, 0.1)))")


def test_the_floor_and_bellman():
    law = jumpless(0.1)
    assert law.floor_kind == FLOOR_LINEAR
    assert law.bellman() is None  # Bellman-SYM has no family for it


# One written law for each class, well formed: the text a parameter file writes since version 0.4.0.
EXAMPLES = {
    "Degenerate": "PointMass(1)",
    "LogNormalMeanOne": "MeanOne(LogNormal(0, 0.1))",
    "LogNormalTruncatedMeanOne": "MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, inf), 0, 0.0548)))",
    "LogNormalTruncatedJumplessMeanOne": "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -3, inf)), 0, 0.1)))",
    "UniformMeanOne": "Uniform(0.8, 1.2)",
    "Discrete": "FiniteDiscrete((0.8, 1.2), (0.5, 0.5))",
    "LogNormalMixtureMeanOne": "MeanOne(Mixture((0.1, LogNormal(-0.9, 0.3)), (0.9, LogNormal(0.1, 0.05))))",
    "LogNormalTruncatedMixtureMeanOne": (
        "MeanOne(Mixture((0.1, exp(Standardized(Truncated(Normal(0, 1), -3, 3), -0.9, 0.3))), "
        "(0.9, exp(Standardized(Truncated(Normal(0, 1), -inf, 2), 0.1, 0.05)))))"),
    "Tabulated": "QuantileTable((0.5, 0.5, 1, 1.6), (0, 0.1, 0.5, 1))",
}

# The same nine as version 0.3.0 wrote them, mappings with one key, three of them with a bound left out, which stood
# for three standard deviations then; and, for each, the class's parameters that 0.3.0 built from it.
MAPPINGS = {
    "Degenerate": ({}, {}),
    "LogNormalMeanOne": ({"sd_log": 0.1}, {"sd_log": 0.1}),
    "LogNormalTruncatedMeanOne": ({"sd_log": 0.0548, "top": None}, {"sd_log": 0.0548, "bot": -3.0, "top": None}),
    "LogNormalTruncatedJumplessMeanOne": ({"sd_log": 0.1}, {"sd_log": 0.1, "bot": -3.0}),
    "UniformMeanOne": ({"half_width": 0.2}, {"a": 0.8, "b": 1.2}),
    "Discrete": ({"values": [0.8, 1.2], "probs": [0.5, 0.5]}, {"values": [0.8, 1.2], "probs": [0.5, 0.5]}),
    "LogNormalMixtureMeanOne": (
        {"components": [{"weight": 0.1, "mean_log": -0.9, "sd_log": 0.30}, {"weight": 0.9, "mean_log": 0.1, "sd_log": 0.05}]},
        {"components": [{"weight": 0.1, "mean_log": -0.9, "sd_log": 0.30}, {"weight": 0.9, "mean_log": 0.1, "sd_log": 0.05}]}),
    "LogNormalTruncatedMixtureMeanOne": (
        {"components": [{"weight": 0.1, "mean_log": -0.9, "sd_log": 0.30},
                        {"weight": 0.9, "mean_log": 0.1, "sd_log": 0.05, "bot": None, "top": 2.0}]},
        {"components": [{"weight": 0.1, "mean_log": -0.9, "sd_log": 0.30, "bot": -3.0, "top": 3.0},
                        {"weight": 0.9, "mean_log": 0.1, "sd_log": 0.05, "bot": None, "top": 2.0}]}),
    "Tabulated": ({"points": [[0.0, 0.5], [0.1, 0.5], [0.5, 1.0], [1.0, 1.6]]},
                  {"points": [[0.0, 0.5], [0.1, 0.5], [0.5, 1.0], [1.0, 1.6]]}),
}


def test_each_class_is_reached_by_its_text():
    """Version 0.4.0 reads each law as text, and builds the class that answered for its mapping at 0.3.0: the same
    name, which the adapters of a model repository tell the laws apart by, and a mean of one."""
    assert set(LAWS) == set(EXAMPLES) == set(MAPPINGS)
    for name, text in EXAMPLES.items():
        law = distribution(text)
        assert type(law).__name__ == name == law.name and law.check() == [], name
        assert close(law.moment(1.0), 1.0, 1e-12), name
        assert law.text == text
    # A law keeps its numbers: the mean-one lognormal's second moment is exp(sd_log^2).
    assert close(distribution("MeanOne(LogNormal(0, 0.1))").moment(2.0), math.exp(0.01))


def test_a_mean_that_a_form_does_not_build_in_is_checked():
    """Four forms are their base distribution's own spelling, with nothing in the text that makes the mean one. The
    class's check requires it, and the other rules of each law."""
    assert distribution("Uniform(0.8, 1.2)").check() == []
    assert distribution("Uniform(0.8, 1.3)").check() == ["the mean is 1.05, not 1"]
    assert distribution("Uniform(-0.5, 2.5)").check() == ["the endpoints must satisfy 0 < a < b"]
    assert distribution("Uniform(1.2, 0.8)").check() == ["the endpoints must satisfy 0 < a < b"]
    assert distribution("FiniteDiscrete((0.8, 1.2), (0.5, 0.5))").check() == []
    assert [p[:11] for p in distribution("FiniteDiscrete((0.8, 1.2), (0.25, 0.75))").check()] == ["the mean is"]
    assert distribution("QuantileTable((0.5, 0.5, 1, 1.6), (0, 0.1, 0.5, 1))").check() == []
    assert any(p.startswith("the mean is") for p in distribution("QuantileTable((0.5, 0.5, 1, 2), (0, 0.1, 0.5, 1))").check())
    assert distribution("PointMass(1)").check() == []


def test_a_mapping_is_refused_with_the_text_to_write():
    """A mapping of version 0.3.0 is not read, under its name or the name 0.2.0 gave it; the refusal gives the text
    that states what the mapping stated, a bound left out written as the three standard deviations it stood for.
    That text, read, builds the class 0.3.0 built, with the same parameters, so every number is the same."""
    old_names = {new: old for old, new in RENAMED.items()}
    assert set(RENAMED.values()) <= set(LAWS) and not set(RENAMED) & set(LAWS)
    for name, (mapping, parameters) in MAPPINGS.items():
        text = written_form(name, mapping)
        for head in filter(None, (name, old_names.get(name))):
            with pytest.raises(ValueError) as refused:
                law_from_mapping({head: mapping})
            assert str(refused.value) == f"the mapping {head!r} is written {text} since the core's version 0.4.0"
        law, before = distribution(text), LAWS[name](parameters)
        assert type(law) is type(before) and law.params == before.params, name
        for k in (-2.0, 0.5, 1.0, 2.0, 3.0):
            assert law.moment(k) == before.moment(k), (name, k)
        assert (law.infimum, law.supremum, law.mass_at_infimum) == (before.infimum, before.supremum, before.mass_at_infimum)
    assert written_form("LogNormalTruncatedMeanOne", {"sd_log": 0.1}) == \
        "MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))"
    with pytest.raises(ValueError, match="unknown or reserved law 'Formula'"):
        law_from_mapping({"Formula": {}})
    assert not hasattr(laws, "filled") and not hasattr(laws, "DEFAULT_BOUND")  # nothing fills a default in


@pytest.mark.skipif(not VALIDATOR.exists(), reason="the package's tests run outside the repository")
def test_the_validator_accepts_text_and_no_mapping():
    """shock-laws.schema.json admits a string that begins as a call, which the reader then reads, and refuses the
    mappings of version 0.3.0."""
    validator = jsonschema.Draft202012Validator(json.loads(VALIDATOR.read_text(encoding="utf-8")))
    for name, text in EXAMPLES.items():
        assert validator.is_valid(text), name
        assert not validator.is_valid({name: MAPPINGS[name][0]}), name
    for wrong in ("tiny/1", "0.1", "", 0.1, None, ["PointMass(1)"]):
        assert not validator.is_valid(wrong), wrong


@pytest.mark.skipif(not ONTOLOGY.exists(), reason="the package's tests run outside the repository")
def test_the_classes_and_the_forms_are_the_ontology_s():
    """Each class names the chart of the ontology whose parameter-file mapping bore its name, and that mapping is
    deprecated there since the draft that came with version 0.4.0, as the names of 0.2.0 were before it. Each form
    the reader reads is the form, in the ontology's own format, of the chart it is listed under."""
    rows = {row["id"]: row for row in json.loads(ONTOLOGY.read_text(encoding="utf-8"))["rows"]}
    renamed = {}
    for name, cls in LAWS.items():
        mappings = rows[cls.ontology]["written_as"]["parameter-file"]
        assert all("deprecated" in f for f in mappings), name
        assert [f["head"] for f in mappings if "replaced_by" not in f["deprecated"]] == [name]
        renamed.update({f["head"]: f["deprecated"]["replaced_by"] for f in mappings if "replaced_by" in f["deprecated"]})
    assert renamed == RENAMED
    for form in forms():
        written = rows[form["chart"]]["written_as"]["ontology"]
        assert [f.get("composition") or f"{f['head']}({', '.join(f['arguments'])})" for f in written] == [form["form"]]
        assert form["coordinates"] == [c["name"] for c in rows[form["chart"]]["coordinates"]]
