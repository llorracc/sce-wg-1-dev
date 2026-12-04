# Bellman's spellings against the ontology's own format: the nudge at each memorial

The owner wants Bellman's spellings migrated to the ontology's, gently and persistently, with a nudge that repeats
([the memory](../../memory/feedback_bellman-kept-in-step.md)). This folder holds the reading that each memorial
repeats, and its first result.

```bash
# from ontologies/probability-distributions on the fork's shared branch, Bellman's public package at its newest commit
uv run --no-project --python 3.12 \
    --with "bellman @ git+https://github.com/econ-ark/bellman@<its newest public commit>#subdirectory=packages/bellman" \
    python -I <this folder>/nudge.py probability-distributions.json
```

`nudge.py` sets the heads of Bellman's table of distributions beside the ontology's own spellings. A head of Bellman's
whose distribution the ontology spells in its own format another way is listed with the spelling to migrate to.

## The first reading, at the eighth memorial, 2026-12-04

Bellman's public commit d0aef6b, its newest that day; the ontology at the fork's ef7389f (`nudge.txt`).

| | count | heads |
|---|---|---|
| Bellman's table | 11 | |
| the same as the ontology's own | 4 | `LogNormal`, `Uniform`, `Bernoulli`, `Mixture` |
| differ, with the ontology's spelling to migrate to | 3 | `N` to `Normal(μ, σ)`; `TruncatedNormal` and `TruncatedLogNormal` to `Truncated(…)` |
| the ontology's own format does not spell yet | 4 | `Categorical`, `DiscreteMarkov`, `MarkovChain`, `TypeIExtremeValue` |
| the ontology's that Bellman does not read yet | 13 of 17 | `Normal`, `PointMass`, `FiniteDiscrete`, `QuantileTable`, `MultivariateNormal`, `MultivariateLogNormal`, `Truncated`, `Jumpless`, `exp`, `Standardized`, `Scaled`, `MeanOne`, `Stationary` |

**The line put to the owner:** of Bellman's 11 heads, 4 are the ontology's; 3 have the ontology's spelling to migrate
to; 4 wait on the ontology; and Bellman reads 4 of the ontology's 17.

## What it does not show

- Which spellings Bellman's own files write, or how often; that is Bellman's session's to read.
- Spellings in a stage file's mixture, such as a bare number for a point mass, which are not heads of the table.
