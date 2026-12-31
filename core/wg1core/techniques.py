"""Suggestions in the names of the database of numerical techniques, and a run's answers to them.

An experiment's suggestions at a level are an object in the model's own terms, which the model's suggestions schema
checks. From the core's version 0.5.0 the object may also hold a list under `techniques`: suggestions in the names of
the working group's database of numerical techniques (../../ontologies/numerical-techniques), each

    {at: <task>, technique: <the database's name>, arguments: {<argument>: <value>, ...}}

`at` is where the technique is suggested: a task's written address in the stage, such as `E_ψ_ξ` or `policy`,
or, for a task no stage file holds, the database's name of its kind, such as `stationary-rule`. The arguments are
those the suggestion cares for; an argument left out is the toolkit's. `suggestion_problems` checks a list against the
database: the technique is the database's, each argument is one of its own and its value is in the argument's domain,
and a kind named at `at` is the kind the technique approximates. A name the database has replaced is refused with the
name that replaced it: `RENAMED` holds the technique's name of the core's 0.5.0 that 0.6.0 replaced, and
`RENAMED_ARGUMENTS` its argument's. A technique of an expectation names the distribution it integrates against in its
argument `representation`: a discretization written with D for the stated distribution, such as Equiprobable(D, 7), at
the weighted sum; a continuous distribution, D itself where a suggestion writes none, at a method of continuous
integration, or from the core's 0.21.0 a stand-in for D that the technique imports, such as Jumpless(D), which is not
the stated distribution. The argument `start` of an iteration says in words which solution it starts from, such as the
model's last period.

The adapter answers each suggestion in its settings file. The outcomes are one set for every suggestion:

    taken            the toolkit used the technique with every argument the suggestion names
    adapted          the toolkit used it with other values, which the answer gives under `used`
    declined         the toolkit did not use it; the answer gives the reason, under `reason`
    not_applicable   the suggestion does not apply, as to an exact entry, which has no settings

Answers to suggestions in the model's own terms stay under the settings file's `suggestions`, each an outcome, or a
mapping with its `outcome` and, for one declined, its `reason`. Answers to suggestions in the database's names are a
list under `answers`, each `{at, technique, outcome}` with `reason` or `used` where its outcome asks for one.
`answer_problems` checks both against what was suggested. The runner keeps its verdict in the job's file, job.json,
under the solve step; an unsound answer is reported there, and fails no job.

The database is copied into the package as `schemas/numerical-techniques.json`, pinned with it, in the form this module
reads: the kinds of task, and each technique's kind, arguments and domains, with the heads of the approximations, and
of the stand-ins, of the ontology of probability distributions that an argument may name. `main` rewrites the copy
from the two ontologies' tables.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

TECHNIQUES_FILE = Path(__file__).resolve().parent / "schemas" / "numerical-techniques.json"
KEY = "techniques"      # the key of a level's suggestions that holds suggestions in the database's names
ANSWERS = "answers"     # the key of a settings file that answers them
OUTCOMES = ("taken", "adapted", "declined", "not_applicable")
SUGGESTION_KEYS = {"at", "technique", "arguments"}
ANSWER_KEYS = {"at", "technique", "outcome", "reason", "used"}
RENAMED = {"integration-against-an-approximation": "weighted-sum"}  # the database's draft 2 names that draft 3 replaced
RENAMED_ARGUMENTS = {("weighted-sum", "approximation"): "representation"}

_DATABASE: dict | None = None


def techniques_from(techniques_table: Path, distributions_table: Path) -> dict:
    """The package's copy of the database, from the database's table and the table of the ontology of probability
    distributions it imports."""
    nt = json.loads(Path(techniques_table).read_text(encoding="utf-8"))
    pd = {row["id"]: row for row in json.loads(Path(distributions_table).read_text(encoding="utf-8"))["rows"]}
    rows = nt["rows"]
    kinds = {row["id"]: row["name"] for row in rows if row["kind"] == "task"}
    out = {"database": {"title": nt["ontology"]["title"], "version": nt["ontology"]["version"],
                        "source_sha256": nt["ontology"]["source_sha256"]},
           "tasks": sorted(kinds.values()), "techniques": {}}
    for row in sorted((r for r in rows if r["kind"] == "technique"), key=lambda r: r["name"]):
        def heads(of_kind: str) -> list[str]:
            return sorted({w["head"] for pid in row.get("imports", []) if of_kind in pd[pid]
                           for w in pd[pid]["written_as"]["ontology"]})
        entry = {"id": row["id"], "task": kinds[row["task"]], "status": row["status"],
                 "arguments": {a["name"]: a["domain"] for a in row["arguments"]}}
        if heads("limit"):
            entry["approximations"] = heads("limit")
        if heads("stands_in"):
            entry["stand_ins"] = heads("stands_in")
        out["techniques"][row["name"]] = entry
    return out


def database() -> dict:
    global _DATABASE
    if _DATABASE is None:
        _DATABASE = json.loads(TECHNIQUES_FILE.read_text(encoding="utf-8"))
    return _DATABASE


_APPROXIMATION = re.compile(r"^\s*([A-Za-z][A-Za-z0-9]*)\(\s*D\s*((?:,\s*[-+0-9.eE]+\s*)*)\)\s*$")


def value_problems(domain, value, approximations=(), stand_ins=()) -> list[str]:
    """What is wrong with a value for an argument of the domain given; empty when it is in the domain. A continuous
    distribution may be D, an approximation of it, or, from the core's 0.21.0, a stand-in for it such as Jumpless(D):
    a distribution used in place of the stated one, its departure fixed."""
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    if isinstance(domain, list):
        return [] if value in domain else [f"{value!r} is none of {domain}"]
    if domain == "positive-integer":
        return [] if number and float(value).is_integer() and value > 0 else [f"{value!r} is no whole number from one"]
    if domain == "integer-from-minus-one":
        return [] if number and float(value).is_integer() and value >= -1 else [f"{value!r} is no whole number from -1"]
    if domain == "positive-real":
        return [] if number and math.isfinite(value) and value > 0 else [f"{value!r} is no positive number"]
    if domain == "real":
        return [] if number and math.isfinite(value) else [f"{value!r} is no finite number"]
    if domain == "pd-discretization":
        m = _APPROXIMATION.match(value) if isinstance(value, str) else None
        if m is None:
            return [f"{value!r} is not a discretization written with D for the distribution, such as Equiprobable(D, 7)"]
        if m.group(1) not in approximations:
            return [f"{m.group(1)} is none of the approximations the technique takes, {list(approximations)}"]
        return []
    if domain == "pd-continuous":
        if isinstance(value, str) and value.strip() == "D":
            return []
        m = _APPROXIMATION.match(value) if isinstance(value, str) else None
        if m is not None and (m.group(1) in approximations or m.group(1) in stand_ins and not m.group(2).strip()):
            return []
        return [f"{value!r} is no continuous distribution the technique takes: D, the stated distribution"
                + (f", or one of the approximations {list(approximations)}" if approximations else "")
                + (f", or one of the stand-ins {[f'{h}(D)' for h in stand_ins]}" if stand_ins else "")]
    if domain == "solution":
        return [] if isinstance(value, str) and value.strip() else [f"{value!r} does not say in words which solution"]
    return [f"the database states an unknown domain {domain!r}"]


def suggestion_problems(suggested, db: dict | None = None) -> list[str]:
    """What is wrong with a level's suggestions in the database's names, checked against the database."""
    db = db or database()
    if not isinstance(suggested, list):
        return [f"{KEY} is a list of suggestions"]
    out, seen = [], set()
    for i, s in enumerate(suggested):
        where = f"{KEY}[{i}]"
        if not isinstance(s, dict):
            out.append(f"{where} is no mapping")
            continue
        out += [f"{where} has an unknown key {k}" for k in sorted(set(s) - SUGGESTION_KEYS)]
        at, name = s.get("at"), s.get("technique")
        if not isinstance(at, str) or not at:
            out.append(f"{where} names no task at `at`")
        if name not in db["techniques"]:
            now = f"; since the core's 0.6.0 it is named {RENAMED[name]!r}" if name in RENAMED else ""
            out.append(f"{where}: {name!r} is no technique of the database{now}")
            continue
        t = db["techniques"][name]
        where = f"{where} ({name} at {at})"
        if (at, name) in seen:
            out.append(f"{where} is suggested twice")
        seen.add((at, name))
        if at in db["tasks"] and at != t["task"]:
            out.append(f"{where}: {name} approximates {t['task']}, not {at}")
        arguments = s.get("arguments", {})
        if not isinstance(arguments, dict):
            out.append(f"{where}: its arguments are no mapping")
            continue
        for arg, value in arguments.items():
            if arg not in t["arguments"]:
                now = RENAMED_ARGUMENTS.get((name, arg))
                hint = f"; since the core's 0.6.0 it is named {now!r}" if now else ""
                out.append(f"{where}: {arg} is none of its arguments, {sorted(t['arguments'])}{hint}")
            else:
                out += [f"{where}: {arg}: {p}" for p in
                        value_problems(t["arguments"][arg], value, t.get("approximations", ()), t.get("stand_ins", ()))]
    return out


def split(level_object: dict) -> tuple[list, dict]:
    """A level's suggestions as the suggestions in the database's names and the rest, in the model's own terms."""
    level_object = level_object or {}
    return level_object.get(KEY, []), {k: v for k, v in level_object.items() if k != KEY}


def _outcome_problems(where: str, answer) -> list[str]:
    outcome = answer.get("outcome") if isinstance(answer, dict) else answer
    if outcome not in OUTCOMES:
        return [f"{where}: {outcome!r} is none of the outcomes {list(OUTCOMES)}"]
    if outcome == "declined" and not (isinstance(answer, dict) and isinstance(answer.get("reason"), str)
                                      and answer["reason"].strip()):
        return [f"{where}: declined, and gives no reason"]
    return []


def answer_problems(settings: dict | None, suggested: dict | None) -> list[str]:
    """What is wrong with a settings file's answers to a level's suggestions: every suggestion answered once, in the
    one set of outcomes, a declined one with its reason, and nothing answered that was not suggested."""
    settings, (techniques, terms) = settings or {}, split(suggested or {})
    out = []
    given = settings.get("suggestions") or {}
    if not isinstance(given, dict):
        out.append("the settings file's suggestions are no mapping")
        given = {}
    for key in terms:
        if key not in given:
            out.append(f"the suggestion {key} is not answered")
        else:
            out += _outcome_problems(f"the answer to {key}", given[key])
    out += [f"{key} is answered and was not suggested" for key in given if key not in terms]
    answers = settings.get(ANSWERS)
    if not techniques:
        return out + ([f"{ANSWERS} answer suggestions in the database's names, and none was made"] if answers else [])
    if not isinstance(answers, list):
        return out + [f"the settings file answers none of the {len(techniques)} suggestions in the database's names"]
    asked = {(s.get("at"), s.get("technique")) for s in techniques if isinstance(s, dict)}
    seen = set()
    for i, a in enumerate(answers):
        if not isinstance(a, dict):
            out.append(f"{ANSWERS}[{i}] is no mapping")
            continue
        pair = (a.get("at"), a.get("technique"))
        where = f"the answer to {pair[1]} at {pair[0]}"
        out += [f"{where} has an unknown key {k}" for k in sorted(set(a) - ANSWER_KEYS)]
        if pair not in asked:
            out.append(f"{where}: it was not suggested")
        elif pair in seen:
            out.append(f"{where} is given twice")
        seen.add(pair)
        out += _outcome_problems(where, a)
        if a.get("outcome") == "adapted" and not isinstance(a.get("used"), dict):
            out.append(f"{where}: adapted, and gives no `used`, the arguments it used")
    out += [f"the suggestion of {t} at {at} is not answered" for at, t in sorted(asked - seen, key=str)]
    return out


def main(argv: list[str] | None = None) -> int:
    """Rewrite the package's copy of the database of numerical techniques from the two ontologies' tables."""
    import argparse
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("techniques", type=Path, help="the database's numerical-techniques.json")
    parser.add_argument("distributions", type=Path, help="the ontology's probability-distributions.json")
    args = parser.parse_args(argv)
    copy = techniques_from(args.techniques, args.distributions)
    TECHNIQUES_FILE.write_text(json.dumps(copy, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {TECHNIQUES_FILE.name}: {len(copy['techniques'])} techniques")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
