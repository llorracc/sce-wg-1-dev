"""Write the database's two generated files from its source, or check that they are current.

    uv run --with pyyaml --with jsonschema python generate.py            # write the Turtle file and the table
    uv run --with pyyaml --with jsonschema python generate.py --check    # exit 1 if either is out of date

The source, source.yaml, is validated against source.schema.json; then the generator checks what JSON Schema cannot:
identifiers unique, permanent and never retired; names unique within each kind of row; every reference by name
resolving to a row of the right kind; no task taking one thing twice; every imported identifier an approximation or a
stand-in of the ontology of probability distributions, read from that ontology's table at the version this source
names; every argument a limit names one of the row's own; and every section of practice.md a row points to present. It
writes numerical-techniques.json, a flat table of rows, and numerical-techniques.ttl, the same rows in OWL 2 as Turtle.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import jsonschema
import yaml

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source.yaml"
SCHEMA = HERE / "source.schema.json"
PRACTICE = HERE / "practice.md"
TABLE = HERE / "numerical-techniques.json"
TURTLE = HERE / "numerical-techniques.ttl"

KINDS = {  # the source's list, the kind a row of it has, and its OWL class
    "tasks": ("task", "Task"),
    "roles": ("role", "Role"),
    "finished_objects": ("finished-object", "FinishedObject"),
    "techniques": ("technique", "Technique"),
}


class SourceError(Exception):
    pass


def load_source(path: Path = SOURCE) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def source_digest(path: Path = SOURCE) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def anchors(markdown: str) -> set[str]:
    """The anchors of a Markdown file's headings, as GitHub forms them: lower case, punctuation other than hyphens and
    spaces dropped, spaces made hyphens."""
    found = set()
    for line in markdown.splitlines():
        m = re.match(r"^#{1,6}\s+(.*?)\s*$", line)
        if m:
            text = re.sub(r"[^\w\- ]", "", m.group(1).lower(), flags=re.UNICODE)
            found.add(text.replace(" ", "-"))
    return found


def tasks_at(role: dict) -> list[str]:
    """The names of the tasks a role is at: a source writes one name, or a list of several."""
    return [role["at"]] if isinstance(role["at"], str) else role["at"]


def pd_table(source: dict) -> dict:
    """The table of the ontology of probability distributions that the source imports, checked against its version."""
    (pd,) = [i for i in source["ontology"]["imports"] if i["prefix"] == "pd"]
    folder = (HERE / pd["folder"]).resolve()
    table = json.loads((folder / "probability-distributions.json").read_text(encoding="utf-8"))
    if table["ontology"]["version"] != pd["version"]:
        raise SourceError(f"the source imports the ontology of probability distributions at {pd['version']}, "
                          f"and its table is at {table['ontology']['version']}")
    return table


def check(source: dict) -> list[str]:
    """Everything wrong with the source, as sentences; empty when it is sound."""
    problems = [f"schema: {e.message} at {'/'.join(map(str, e.absolute_path)) or 'the top'}"
                for e in jsonschema.Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
                .iter_errors(source)]
    if problems:
        return problems
    retired = set(source["retired"])
    seen_ids: dict[str, str] = {}
    names: dict[str, dict[str, dict]] = {kind: {} for kind, _ in KINDS.values()}
    for key, (kind, _) in KINDS.items():
        for row in source[key]:
            if row["id"] in seen_ids:
                problems.append(f"{row['id']} is used twice, by {seen_ids[row['id']]} and {row['name']}")
            seen_ids[row["id"]] = row["name"]
            if row["id"] in retired:
                problems.append(f"{row['id']} ({row['name']}) is retired and may not be used again")
            if row["name"] in names[kind]:
                problems.append(f"the {kind} name {row['name']} is used twice")
            names[kind][row["name"]] = row
    try:
        pd = {row["id"]: row for row in pd_table(source)["rows"]}
    except SourceError as e:
        return problems + [str(e)]
    sections = anchors(PRACTICE.read_text(encoding="utf-8"))
    for row in source["tasks"]:
        taken = [t["name"] for t in row["takes"]]
        if len(taken) != len(set(taken)):
            problems.append(f"the task {row['name']} takes one thing twice")
    for row in source["roles"]:
        for at in tasks_at(row):
            if at not in names["task"]:
                problems.append(f"the role {row['name']} is at {at}, which is no task")
    for row in source["techniques"]:
        where = f"the technique {row['name']}"
        if row["task"] not in names["task"]:
            problems.append(f"{where} approximates {row['task']}, which is no task")
        if "finished_object" in row and row["finished_object"] not in names["finished-object"]:
            problems.append(f"{where} builds {row['finished_object']}, which is no finished object")
        own = [a["name"] for a in row["arguments"]]
        if len(own) != len(set(own)):
            problems.append(f"{where} names an argument twice")
        for side in ("grows", "shrinks"):
            for name in row["limit"].get(side, []):
                if name not in own:
                    problems.append(f"{where}'s limit {side} {name}, which is none of its arguments")
        for pid in row.get("imports", []):
            target = pd.get(pid)
            if target is None:
                problems.append(f"{where} imports {pid}, which the ontology of probability distributions does not hold")
            elif target.get("kind") != "operator" or ("limit" not in target and "stands_in" not in target):
                problems.append(f"{where} imports {pid}, which is no approximation or stand-in of that ontology")
        takes_pd = any(a["domain"] == "pd-discretization" for a in row["arguments"])
        if takes_pd and not row.get("imports"):
            problems.append(f"{where} takes a discretization and imports none")
        if row["practice"] not in sections:
            problems.append(f"{where} points to the section {row['practice']}, which practice.md does not have")
    return problems


def table(source: dict) -> dict:
    """The flat table: the header, then every row with its kind, references by identifier where they are rows."""
    ids = {kind: {row["name"]: row["id"] for row in source[key]} for key, (kind, _) in KINDS.items()}
    rows = []
    for key, (kind, _) in KINDS.items():
        for row in source[key]:
            out = {"id": row["id"], "kind": kind, **{k: v for k, v in row.items() if k != "id"}}
            if kind == "role":
                at = [ids["task"][name] for name in tasks_at(row)]
                out["at"] = at if isinstance(row["at"], list) else at[0]
            if kind == "technique":
                out["task"] = ids["task"][row["task"]]
                if "finished_object" in row:
                    out["finished_object"] = ids["finished-object"][row["finished_object"]]
                out["practice"] = f"practice.md#{row['practice']}"
            rows.append(out)
    rows.sort(key=lambda r: r["id"])
    header = {**source["ontology"], "source_sha256": source_digest()}
    return {"ontology": header, "retired": source["retired"], "rows": rows}


def literal(text: str) -> str:
    return json.dumps(" ".join(str(text).split()), ensure_ascii=False)


def turtle(source: dict) -> str:
    o = source["ontology"]
    p = o["prefix"]
    ids = {row["name"]: row["id"] for key in KINDS for row in source[key]}
    lines = [
        f"# {o['title']}, version {o['version']}. Generated by generate.py from source.yaml; do not edit.",
        f"@prefix {p}: <{o['namespace']}> .",
        *(f"@prefix {i['prefix']}: <{i['namespace']}> ." for i in o["imports"]),
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix skos: <http://www.w3.org/2004/02/skos/core#> .",
        "@prefix dcterms: <http://purl.org/dc/terms/> .",
        "",
        f"<{o['namespace'].rstrip('/')}>",
        "    a owl:Ontology ;",
        f"    rdfs:label {literal(o['title'])}@en ;",
        f"    owl:versionInfo {literal(o['version'])} ;",
        f"    dcterms:license <{o['license']}> ;",
        *(f"    owl:imports <{i['namespace'].rstrip('/')}> ;" for i in o["imports"]),
        *(f"    rdfs:seeAlso <{c['iri']}> ;" for c in o["cross_references"]),
        f"    {p}:sourceDigest \"sha256:{source_digest()}\" .",
        "",
        "skos:definition a owl:AnnotationProperty .",
        "skos:notation a owl:AnnotationProperty .",
        "",
    ]
    for _, cls in KINDS.values():
        lines += [f"{p}:{cls} a owl:Class .", ""]
    for key, (kind, cls) in KINDS.items():
        for row in source[key]:
            body = [
                f"    a owl:NamedIndividual, {p}:{cls} ;",
                f"    rdfs:label {literal(row['label'])}@en ;",
                f"    skos:notation {literal(row['name'])} ;",
                f"    skos:definition {literal(row['definition'])}@en ;",
                f"    {p}:status {literal(row['status'])} ;",
            ]
            for n, t in enumerate(row.get("takes", []), start=1):
                body.append(f"    {p}:takes [ {p}:position {n} ; {p}:name {literal(t['name'])} ; "
                            f"{p}:meaning {literal(t['meaning'])}@en ] ;")
            if "gives" in row:
                body.append(f"    {p}:gives {literal(row['gives'])} ;")
            if "exact_object" in row:
                body.append(f"    {p}:exactObject {literal(row['exact_object'])}@en ;")
            if "bellman_kind" in row:
                body.append(f"    {p}:bellmanKind {literal(row['bellman_kind'])} ;")
            if "at" in row:
                body.append(f"    {p}:at {', '.join(f'{p}:{ids[name]}' for name in tasks_at(row))} ;")
            if "written_as" in row:
                body.append(f"    {p}:writtenAs {literal(row['written_as'])} ;")
            if kind == "technique":
                body.append(f"    {p}:approximates {p}:{ids[row['task']]} ;")
                for pid in row.get("imports", []):
                    body.append(f"    {p}:imports pd:{pid} ;")
                for n, a in enumerate(row["arguments"], start=1):
                    domain = a["domain"] if isinstance(a["domain"], str) else " | ".join(a["domain"])
                    body.append(f"    {p}:argument [ {p}:position {n} ; {p}:name {literal(a['name'])} ; "
                                f"{p}:domain {literal(domain)} ; {p}:meaning {literal(a['meaning'])}@en ] ;")
                lim = row["limit"]
                parts = [f"{p}:grows {literal(x)}" for x in lim.get("grows", [])]
                parts += [f"{p}:shrinks {literal(x)}" for x in lim.get("shrinks", [])]
                if "as" in lim:
                    parts.append(f"{p}:as {literal(lim['as'])}@en")
                parts.append(f"{p}:limitTo {literal(lim['to'])}@en")
                body.append(f"    {p}:limit [ {' ; '.join(parts)} ] ;")
                if "finished_object" in row:
                    body.append(f"    {p}:builds {p}:{ids[row['finished_object']]} ;")
                body.append(f"    rdfs:seeAlso {literal('practice.md#' + row['practice'])} ;")
            body[-1] = body[-1][:-2] + " ."
            lines += [f"{p}:{row['id']}", *body, ""]
    return "\n".join(lines)


def outputs(source: dict) -> dict[Path, str]:
    return {TABLE: json.dumps(table(source), ensure_ascii=False, indent=1) + "\n", TURTLE: turtle(source)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="exit 1 if a generated file is out of date")
    args = parser.parse_args(argv)
    source = load_source()
    problems = check(source)
    if problems:
        print("the source has problems:", *problems, sep="\n  ", file=sys.stderr)
        return 1
    stale = []
    for path, text in outputs(source).items():
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(path.name)
        else:
            path.write_text(text, encoding="utf-8")
    if stale:
        print("out of date:", ", ".join(stale), file=sys.stderr)
        return 1
    rows = sum(len(source[k]) for k in KINDS)
    print(("current" if args.check else "wrote") + f" {TABLE.name} and {TURTLE.name}: {rows} rows, "
          f"version {source['ontology']['version']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
