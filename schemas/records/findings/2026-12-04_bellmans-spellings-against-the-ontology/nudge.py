"""The nudge: Bellman's spellings at its public commit against the ontology's own format."""
import json, sys
from bellman.distributions.families import FAMILY_ARGUMENTS
rows = json.load(open(sys.argv[1]))["rows"]
own = sorted({f["head"] for r in rows for f in r.get("written_as", {}).get("ontology", []) if "composition" not in f})
bellman = sorted(FAMILY_ARGUMENTS)
# Bellman's heads the ontology records as spellings of a distribution it also spells in its own format
replaced = {"N": "Normal(μ, σ)", "TruncatedNormal": "Truncated(Normal(μ, σ), l, u)", "TruncatedLogNormal": "Truncated(LogNormal(μ, σ), l, u)"}
shared = [h for h in bellman if h in own]
differ = [h for h in bellman if h not in own and h in replaced]
unspelled = [h for h in bellman if h not in own and h not in replaced]
missing = [h for h in own if h not in bellman]
print(f"Bellman's table: {len(bellman)} heads: {bellman}")
print(f"the ontology's own format: {len(own)} spellings: {own}")
print(f"shared: {len(shared)} {shared}")
print(f"Bellman's that differ, with the ontology's spelling to migrate to: {len(differ)} {[f'{h} -> {replaced[h]}' for h in differ]}")
print(f"Bellman's that the ontology's own format does not spell yet: {len(unspelled)} {unspelled}")
print(f"the ontology's that Bellman does not read yet: {len(missing)} {missing}")
