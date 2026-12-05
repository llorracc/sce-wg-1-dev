"""The nudge: Bellman's spellings at its public commit against the ontology's own format.

Run from ontologies/probability-distributions, with Bellman's public package installed; the argument is the ontology's
generated JSON. A head of Bellman's table that the ontology's own format does not share is listed with the spellings to
migrate to: for each chart where the ontology records the head as a Bellman-SYM written form, the ontology's own
spellings on that chart, or, where it has none, on its family's canonical chart (an operator's own spelling, where it
records the head on an operator). Revised at the ninth memorial, 2026-12-05: the first reading took the spellings to
migrate to from a list written into the script, which draft 10's new spellings outgrew; read with this version, draft 9
gives the first reading's counts.
"""
import json
import sys

from bellman.distributions.families import FAMILY_ARGUMENTS

rows = {r["id"]: r for r in json.load(open(sys.argv[1]))["rows"]}


def own_forms(row):
    return row.get("written_as", {}).get("ontology", [])


own = sorted({f["head"] for r in rows.values() for f in own_forms(r) if "composition" not in f})
charts_of: dict[str, list] = {}
for r in rows.values():
    if r.get("kind") == "chart":
        charts_of.setdefault(r["family"], []).append(r)


def spellings_for(row):
    """The ontology's own spellings for what a row with a Bellman-SYM form states."""
    same = [g["spelling"] for g in own_forms(row)]
    family = rows.get(row.get("family")) if row.get("kind") == "chart" else None
    if same or family is None:
        return same
    canonical = rows.get(family.get("canonical_chart"))  # the generated table names it by its identifier
    return [g["spelling"] for g in own_forms(canonical)] if canonical else []


targets: dict[str, set] = {}
for r in rows.values():
    for f in r.get("written_as", {}).get("bellman-sym", []):
        targets.setdefault(f["head"], set()).update(spellings_for(r))
bellman = sorted(FAMILY_ARGUMENTS)
shared = [h for h in bellman if h in own]
differ = [h for h in bellman if h not in own and targets.get(h)]
unspelled = [h for h in bellman if h not in own and not targets.get(h)]
missing = [h for h in own if h not in bellman]
print(f"Bellman's table: {len(bellman)} heads: {bellman}")
print(f"the ontology's own format: {len(own)} spellings: {own}")
print(f"shared: {len(shared)} {shared}")
print(f"Bellman's that differ, with the ontology's spellings to migrate to: {len(differ)} "
      f"{['%s -> %s' % (h, '; '.join(sorted(targets[h]))) for h in differ]}")
print(f"Bellman's that the ontology's own format does not spell yet: {len(unspelled)} {unspelled}")
print(f"the ontology's that Bellman does not read yet: {len(missing)} {missing}")
