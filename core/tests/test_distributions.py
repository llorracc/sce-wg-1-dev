"""The tests of a distribution written as text: the core's reader, what a text states, the hash that identifies a
model, and a request file's block.

    uv run --project core --with pytest pytest -q core/tests

Where this repository holds the ontology of probability distributions beside the package, the reader is checked
against the ontology's file of sample points: each of the nine forms a parameter file writes, at every sample point
the file gives for it. The package's copy of the forms must be the ontology's.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
import yaml

from wg1core import canonical, distributions, experiment
from wg1core.distributions import (DistributionError, distribution, distributions_in, identified, identity, member_hash,
                                   request_block, request_hash, request_problems, tree)

REPOSITORY = Path(__file__).resolve().parents[2]
SAMPLES = REPOSITORY / "ontologies" / "probability-distributions" / "probability-distributions.samples.json"
beside_the_ontology = pytest.mark.skipif(not SAMPLES.exists(), reason="the package's tests run outside the repository")

PERMANENT = "MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))"
MEMBER = {"family": "tiny/1", "crra": 2.0,
          "income": {"growth": 1.03, "permanent_shock": PERMANENT, "unemployment": {"prob": 0.005, "income": 0.0},
                     "employed_shock": "MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.2)))"}}


def close(a, b, tolerance=1e-12):
    if a is None or b is None or math.isinf(a) or math.isinf(b):
        return (a is None or math.isinf(a)) and (b is None or math.isinf(b))
    return abs(a - b) <= tolerance * max(1.0, abs(a), abs(b))


def later(a: str, b: str) -> bool:
    """Whether version `a` of the ontology is later than version `b`, a version's drafts coming before it."""
    def key(version):
        head, _, draft = version.partition("-draft.")
        return tuple(int(x) for x in head.split(".")), (int(draft) if draft else math.inf)
    return key(a) > key(b)


@beside_the_ontology
def test_the_package_s_forms_are_the_ontology_s():
    """The forms inside the package are those of the ontology's file of sample points today: the same forms, for the
    same charts and coordinates, in the same format."""
    copy, today = json.loads(distributions.FORMS_FILE.read_text(encoding="utf-8")), distributions.forms_from(SAMPLES)
    assert (copy["format"], copy["forms"]) == (today["format"], today["forms"])
    assert [f["chart"] for f in distributions.forms()] == list(distributions.READS)


@beside_the_ontology
def test_the_package_s_forms_name_the_ontology_s_source():
    """The copy names the draft and the source of the ontology beside it. A tree that holds the core without the
    draft its copy names, as when the core is published ahead of its ontology, holds an earlier draft; the forms are
    checked above, and the copy's source where its draft is."""
    copy, today = json.loads(distributions.FORMS_FILE.read_text(encoding="utf-8")), distributions.forms_from(SAMPLES)
    if later(copy["ontology"]["version"], today["ontology"]["version"]):
        pytest.skip(f"the copy names the ontology's {copy['ontology']['version']}, later than the "
                    f"{today['ontology']['version']} beside it")
    assert copy["ontology"] == today["ontology"]


@beside_the_ontology
def test_every_sample_text_is_read_as_the_ontology_writes_it():
    """At every sample point the ontology gives for a form the core reads: the core's tree is the file's, the
    identity the core finds is the file's, and the object's support is the one the ontology states."""
    content = json.loads(SAMPLES.read_text(encoding="utf-8"))
    checked = {}
    for entry in content["forms"]:
        if entry["chart"] not in distributions.READS:
            with pytest.raises(DistributionError):  # a form of the ontology's that a parameter file does not write
                identity(entry["points"][0]["text"])
            continue
        for point in entry["points"]:
            assert tree(point["text"]) == point["tree"], point["text"]
            try:
                law = distribution(point["text"])
            except DistributionError as refused:  # a point mass elsewhere than at one
                assert entry["chart"] == "PD_0000021" and point["identity"][1] != 1.0, refused
                continue
            assert law.identity == point["identity"] == identity(point["text"])
            if law.check():  # a point of a base distribution's chart whose mean is not one, or not positive
                assert entry["chart"] in ("PD_0000035", "PD_0000043", "PD_0000061"), (point["text"], law.check())
                continue
            support = point["support"]
            assert close(law.infimum, support["infimum"]), point["text"]
            assert close(law.supremum, support["supremum"]), point["text"]
            assert close(law.mass_at_infimum, support["mass_at_infimum"]), point["text"]
            assert close(law.moment(1.0), 1.0), point["text"]
            checked[entry["chart"]] = checked.get(entry["chart"], 0) + 1
    # the five forms with mean one by construction, at every sample point; the others where the mean is one
    assert {c: checked.get(c, 0) for c in ("PD_0000019", "PD_0000032", "PD_0000068", "PD_0000054", "PD_0000058")} == {
        "PD_0000019": 3, "PD_0000032": 15, "PD_0000068": 9, "PD_0000054": 5, "PD_0000058": 5}
    assert checked.get("PD_0000043", 0) >= 1 and checked.get("PD_0000061", 0) >= 1


def test_the_reader_reads_calls_numbers_and_pairs_and_nothing_else():
    assert tree(PERMANENT) == ["MeanOne", ["exp", ["Standardized", ["Truncated", ["Normal", 0, 1], -3, 3], 0, 0.1]]]
    assert tree("Truncated(Normal(0, 1), -inf, inf)") == ["Truncated", ["Normal", 0, 1], None, None]
    assert tree("Mixture((0.25, PointMass(0.3)), (0.75, LogNormal(-0.5, 2e-1)))") == [
        "Mixture", [0.25, ["PointMass", 0.3]], [0.75, ["LogNormal", -0.5, 0.2]]]
    assert tree("  MeanOne ( LogNormal( 0 ,0.10 ) ) ") == ["MeanOne", ["LogNormal", 0, 0.1]]
    for text, refusal in (
            ("MeanOne(LogNormal(0, sigma))", "the name 'sigma'"),
            ("Truncated(Normal(0, 1), bot=-3, top=3)", "'=' is no part of a distribution"),
            ("MeanOne(LogNormal(0, 2*0.05))", r"'\*' is no part of a distribution"),
            ("MeanOne(LogNormal(0, 0.1 + 0.1))", r"'\+' is no part of a distribution"),
            ("MeanOne(LogNormal(0, .1))", r"'\.' is no part of a distribution"),
            ("MeanOne(LogNormal(0, (0.1)))", "a number in parentheses"),
            ("MeanOne(LogNormal(0, 0.1)", r"the end where '\)' is expected"),
            ("MeanOne(LogNormal(0, 0.1)) and more", "'and' where the end is expected"),
            ("MeanOne()", r"'\)' where a distribution, a number"),
            ("MeanOne(-LogNormal(0, 0.1))", "'LogNormal' where a number is expected"),
            ("0.1", "does not begin as a call"),
            ("MeanOne(LogNormal(0, 1e999))", "too large"),
            ("MeanOne(LogNormal(0, '0.1'))", "is no part of a distribution")):
        with pytest.raises(DistributionError, match=refusal):
            tree(text)
    with pytest.raises(DistributionError, match="is not text"):
        tree({"LogNormalMeanOne": {"sd_log": 0.1}})


def test_a_text_states_the_form_it_is_and_no_other():
    assert identity(PERMANENT) == ["PD_0000032", 0.1, -3.0, 3.0]
    assert identity("MeanOne(exp(Standardized(Truncated(Normal(0, 1), -inf, 2), 0, 0.1)))") == ["PD_0000032", 0.1, None, 2.0]
    assert identity("MeanOne(Mixture((0.1, LogNormal(-0.9, 0.3)), (0.9, LogNormal(0.1, 0.05))))") == [
        "PD_0000054", [0.1, 0.9], [-0.9, 0.1], [0.3, 0.05]]
    for text, refusal in (
            (PERMANENT.replace("0, 0.1", "0.5, 0.1"), "0.5 is written where the form fixes 0"),
            (PERMANENT.replace("Normal(0, 1)", "Normal(0, 2)"), "2 is written where the form fixes 1"),
            ("MeanOne(LogNormal(0.7, 0.1))", "0.7 is written where the form fixes 0"),
            ("MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3), 0, 0.1)))", "Truncated takes 3 argument"),
            ("MeanOne(Exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))", "Exp is written exp"),
            ("MeanOne(Gamma(2, 3))", "none of the forms a parameter file writes; the nearest are: MeanOne"),
            ("LogNormalTruncatedMeanOne(0.1, -3, 3)", "is none of the forms a parameter file writes"),
            ("Truncated(LogNormal(0, 0.1), 0.7, 1.3)", "is none of the forms a parameter file writes"),
            ("MeanOne(Mixture((0.5, LogNormal(0, 0.1))))", "mixes two components or more"),
            (PERMANENT.replace("-3, 3", "inf, 3"), "a lower bound is written inf; no bound below is written -inf"),
            (PERMANENT.replace("-3, 3", "-3, -inf"), "an upper bound is written -inf; no bound above is written inf"),
            ("PointMass(2)", "at one")):
        with pytest.raises(DistributionError, match=refusal):
            distribution(text)
        with pytest.raises(DistributionError, match=refusal):
            identity(text)


def test_the_hash_is_over_what_the_file_states():
    """A spelling, a space or the way a number is written moves no hash; any number does. A string that is no call
    is a string still, and one that begins as a call and cannot be read is an error, never hashed as text."""
    respelled = json.loads(json.dumps(MEMBER))
    respelled["income"]["permanent_shock"] = "MeanOne( exp(Standardized(Truncated(Normal(0.0,1.0),-3.0,3.0),0,1e-1)) )"
    assert member_hash(respelled) == member_hash(MEMBER) != canonical.model_hash(MEMBER)
    for path, text in (("permanent_shock", PERMANENT.replace("0.1", "0.11")), ("permanent_shock", PERMANENT.replace("-3", "-2")),
                       ("employed_shock", PERMANENT)):
        other = json.loads(json.dumps(MEMBER))
        other["income"][path] = text
        assert member_hash(other) != member_hash(MEMBER), (path, text)
    assert identified(MEMBER)["income"]["permanent_shock"] == ["PD_0000032", 0.1, -3.0, 3.0]
    assert identified(MEMBER)["family"] == "tiny/1"
    assert identified({"family": "tiny/1", "beta": 0.9}) == {"family": "tiny/1", "beta": 0.9}
    assert member_hash({"family": "tiny/1", "beta": 0.9}) == canonical.model_hash({"family": "tiny/1", "beta": 0.9})
    assert distributions_in(MEMBER) == {"income/permanent_shock": PERMANENT,
                                        "income/employed_shock": MEMBER["income"]["employed_shock"]}
    broken = json.loads(json.dumps(MEMBER))
    broken["income"]["permanent_shock"] = PERMANENT[:-1]
    with pytest.raises(DistributionError, match=r"income/permanent_shock: .*the end where '\)' is expected"):
        member_hash(broken)
    old = json.loads(json.dumps(MEMBER))
    old["income"]["permanent_shock"] = {"LogNormalTruncatedMeanOne": {"sd_log": 0.1}}
    with pytest.raises(DistributionError, match=r"income/permanent_shock: the mapping 'LogNormalTruncatedMeanOne' is written "
                                                r"MeanOne\(exp\(Standardized\(Truncated\(Normal\(0, 1\), -3, 3\), 0, 0.1\)\)\) since"):
        member_hash(old)
    assert json.dumps(identified(MEMBER), allow_nan=False)  # no infinity enters what is hashed


def test_a_request_file_s_block_is_the_parameter_file_s_text_read():
    block = request_block(MEMBER)
    assert block["income/permanent_shock"] == {"text": PERMANENT, "tree": tree(PERMANENT), "identity": identity(PERMANENT)}
    assert sorted(block) == ["income/employed_shock", "income/permanent_shock"]
    request = {"family": "tiny/1", "parameter_file_sha256": member_hash(MEMBER), "points": [1.0, 2.0]}
    with_block = {**request, distributions.BLOCK: block}
    # the block stands outside the request file's hash: it repeats what the parameter file states
    assert request_hash(with_block) == request_hash(request) == canonical.model_hash(request)
    assert request_problems(MEMBER, with_block) == []
    assert request_problems(MEMBER, yaml.safe_load(yaml.safe_dump(with_block))) == []  # as a YAML file holds it
    assert request_problems(MEMBER, request) == [
        "the request file has no distributions block, and the parameter file states "
        "['income/employed_shock', 'income/permanent_shock']"]
    for change in (lambda b: b["income/permanent_shock"].update(text=PERMANENT.replace("0.1", "0.2")),
                   lambda b: b["income/permanent_shock"].update(identity=["PD_0000032", 0.2, -3.0, 3.0]),
                   lambda b: b["income/permanent_shock"]["tree"].append(0),
                   lambda b: b.pop("income/employed_shock"),
                   lambda b: b.update({"income/another": b["income/permanent_shock"]})):
        edited = json.loads(json.dumps(block))
        change(edited)
        assert request_problems(MEMBER, {**request, distributions.BLOCK: edited}) == [
            "the request file's distributions block is not what the parameter file's text reads to"]
    assert request_problems({"family": "tiny/1"}, {"family": "tiny/1"}) == []  # a file that states no distribution


def _experiment(folder: Path, member: dict, request: dict) -> dict:
    (folder / "m1.yaml").write_text(yaml.safe_dump(member, sort_keys=False))
    (folder / "m1.request.yaml").write_text(yaml.safe_dump(request, sort_keys=False))
    return {"experiment": "tiny/1", "title": "A tiny experiment", "statement": "One member at one level.",
            "members": [{"id": "m1", "parameter_file": "m1.yaml", "parameter_file_sha256": member_hash(member),
                         "request_file": "m1.request.yaml", "request_file_sha256": request_hash(request)}],
            "levels": ["low"], "reports": ["types[].kink"],
            "checks": [{"id": "rules_converge", "statement": "The rule moves less at each finer level.",
                        "compare": "levels", "quantity": "types[].kink", "metric": "max_abs_difference",
                        "expect": "falls_with_level"}]}


def test_the_experiment_s_checker_reads_the_distributions(tmp_path):
    """The checker of an experiment takes a parameter file's hash over what its distributions state and a request
    file's over all but its block, and refuses a block that is not the parameter file's."""
    request = {"family": "tiny/1", "parameter_file_sha256": member_hash(MEMBER), "points": [1.0, 2.0],
               distributions.BLOCK: request_block(MEMBER)}
    exp = _experiment(tmp_path, MEMBER, request)
    assert experiment.problems(exp, tmp_path) == []
    # the same model respelled is the same member: no hash differs
    respelled = json.loads(json.dumps(MEMBER))
    respelled["income"]["permanent_shock"] = PERMANENT.replace("-3, 3", "-3.0, 3.0")
    (tmp_path / "m1.yaml").write_text(yaml.safe_dump(respelled, sort_keys=False))
    assert experiment.problems(exp, tmp_path) == [
        "m1: the request file's distributions block is not what the parameter file's text reads to"]
    # another number is another model
    other = json.loads(json.dumps(MEMBER))
    other["income"]["permanent_shock"] = PERMANENT.replace("0.1", "0.2")
    (tmp_path / "m1.yaml").write_text(yaml.safe_dump(other, sort_keys=False))
    assert "m1: the parameter file's hash differs" in experiment.problems(exp, tmp_path)
    # a mapping of version 0.3.0 is refused with the text to write
    old = json.loads(json.dumps(MEMBER))
    old["income"]["permanent_shock"] = {"LogNormalTruncatedMeanOne": {"sd_log": 0.1, "bot": -3.0, "top": 3.0}}
    (tmp_path / "m1.yaml").write_text(yaml.safe_dump(old, sort_keys=False))
    problems = experiment.problems(exp, tmp_path)
    assert len(problems) == 1 and "the mapping 'LogNormalTruncatedMeanOne' is written MeanOne(exp(" in problems[0]
    # a request file without the block, for a member that states distributions
    (tmp_path / "m1.yaml").write_text(yaml.safe_dump(MEMBER, sort_keys=False))
    bare = {k: v for k, v in request.items() if k != distributions.BLOCK}
    (tmp_path / "m1.request.yaml").write_text(yaml.safe_dump(bare, sort_keys=False))
    assert experiment.problems(exp, tmp_path) == [
        "m1: the request file has no distributions block, and the parameter file states "
        "['income/employed_shock', 'income/permanent_shock']"]
