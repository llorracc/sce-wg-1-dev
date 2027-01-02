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

## The second reading, at the ninth memorial, 2026-12-05

Bellman's public commit still d0aef6b. Read on the shared branch (ef7389f, draft 9:
[`nudge_2026-12-05_shared-branch.txt`](nudge_2026-12-05_shared-branch.txt)) and on draft 10's branch (21c560c,
[`nudge_2026-12-05_draft-10.txt`](nudge_2026-12-05_draft-10.txt)):

| | the shared branch | with draft 10 |
|---|---|---|
| the same as the ontology's own | 4 | 6: `Categorical` and `MarkovChain` join |
| differ, with the ontology's spelling to migrate to | 3 | 5: `TypeIExtremeValue` to `Gumbel(μ, s)`, `DiscreteMarkov` to `MarkovChain(Π, points)` join |
| the ontology's own format does not spell yet | 4 | 0 |
| the ontology's spellings Bellman reads | 4 of 17 | 6 of 20 |

`N` maps to `Normal(μ, σ)`, and its zero-variance form to `PointMass(x)`.

**The script was revised for this reading.** The first took the spellings to migrate to from a list written into it,
which draft 10's spellings outgrew. This one reads them from the ontology, from each chart where it records a Bellman-SYM
form, or that chart's family's canonical chart. Read with it, draft 9 gives the first reading's counts.

**The line put to the owner:** nothing changed on the shared branch; with draft 10, 6 of Bellman's 11 heads are the
ontology's, the other 5 have a spelling to migrate to, and Bellman reads 6 of the ontology's 20 spellings.

## The third reading, at the tenth memorial, 2026-12-10

Bellman's public commit still d0aef6b: nothing has been exported since 2026-11-18. Read on the fork's main after #48
[pd-operations] merged (b9f577d, draft 9: [`nudge_2026-12-10_main.txt`](nudge_2026-12-10_main.txt)) and on draft 11's
branch (6f39a7e, [`nudge_2026-12-10_draft-11.txt`](nudge_2026-12-10_draft-11.txt)):

| | the fork's main | with draft 11 |
|---|---|---|
| the same as the ontology's own | 4 | 6 |
| differ, with the ontology's spelling to migrate to | 3 | 5 |
| the ontology's own format does not spell yet | 4 | 0 |
| the ontology's spellings Bellman reads | 4 of 17 | 6 of 21: `Equiprobable` joins the spellings Bellman does not read |

Main's counts are the first reading's, since main now holds draft 9; draft 11's are the second reading's with draft 10,
plus one spelling of the ontology's.

**The line put to the owner:** Bellman's public package is unchanged, so its spellings are too; on the fork's main
Bellman reads 4 of the ontology's 17 spellings, and with draft 11 it reads 6 of 21, every one of its 11 heads having a
spelling of the ontology's, 5 of them a different one to migrate to.

## The fourth reading, at the eleventh memorial, 2026-12-10

Bellman's public commit still d0aef6b. Read at 22:26 on the fork's main (b9f577d) and on draft 11's branch (6f39a7e),
from copies made by `git archive`: both outputs are byte for byte the third reading's files, so the counts and the line
put to the owner are the third reading's.

## The fifth reading, at the twelfth memorial, 2026-12-11

Bellman's public commit still d0aef6b. Read at 01:50 on the same two commits: both outputs again the third reading's
files.

## The sixth reading, at the thirteenth memorial, 2026-12-15

Bellman's public commit is now a513b3b, its main's head on GitHub at 23:45. Read at 23:45 on the fork's main (b9f577d)
and on draft 11's branch (6f39a7e), from copies made by `git archive` (`nudge_2026-12-15_main.txt`,
`nudge_2026-12-15_draft-11.txt`). For the first time since the first reading the counts moved:

| | on main | with draft 11 |
|---|---|---|
| heads of Bellman's table | 17 (11 before) | 17 |
| the ontology's spellings Bellman reads | 10 of 17 (4 before) | 12 of 21 (6 before) |
| Bellman's heads with a different spelling of the ontology's to migrate to | 3 | 5 |
| Bellman's heads the ontology's own format does not spell yet | 4 | 0 |
| the ontology's spellings Bellman does not read yet | 7 | 9 |

The six new heads are the ontology's own: `Normal`, `PointMass`, `Truncated`, `Standardized`, `Scaled` and `MeanOne`.
Bellman's older spellings `N`, `TruncatedNormal` and `TruncatedLogNormal` are still read beside them, as the migration
asks.

**The line put to the owner:** Bellman's public package now reads six more of the ontology's spellings, keeping its old
ones readable: on main 10 of the ontology's 17, with draft 11 12 of 21; with draft 11, 5 of its 17 heads still have a
spelling of the ontology's to migrate to (`N`, `TruncatedNormal`, `TruncatedLogNormal`, `DiscreteMarkov`,
`TypeIExtremeValue`).

## The seventh reading, at the fourteenth memorial, 2026-12-20

Bellman's public commit still a513b3b. Read at 01:22 on the fork's main, now 00afd03 with draft 13, from a copy made by
`git archive` ([`nudge_2026-12-20_main.txt`](nudge_2026-12-20_main.txt)). The output is byte for byte the sixth
reading's with draft 11, since main's ontology now holds drafts 10 to 13 and drafts 12 and 13 added no spelling: on main
Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads still have a spelling of the ontology's to
migrate to (`N`, `TruncatedNormal`, `TruncatedLogNormal`, `DiscreteMarkov`, `TypeIExtremeValue`).

**The line put to the owner:** unchanged from the sixth reading; Bellman's public package has not moved since.

## The eighth reading, at the fifteenth memorial, 2026-12-21

Bellman's public commit is now b8aef36, its export of 04:46 that day. Read at 21:50 on the fork's main, 1844486, from a
copy made by `git archive` ([`nudge_2026-12-21_main.txt`](nudge_2026-12-21_main.txt)). The output is byte for byte the
seventh reading's: Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a spelling of the
ontology's to migrate to.

**Bellman's own files have begun to move, which the table does not show.** The public export's stage files, apart from
the package's tests, were searched for the older spellings. The two buffer-stock files write
`Truncated(LogNormal(μ, σ), l, u)` and `PointMass(x)`, where the export before it (9b88a21) wrote
`TruncatedLogNormal(μ, σ, l, u)` and a bare value in the mixture. Six others still write an older spelling: `N` in two,
`DiscreteMarkov` in two, and a bare value in a mixture in two.

**The line put to the owner:** Bellman's table is unchanged, 12 of the ontology's 21 spellings read and 5 of its 17
heads to migrate; its two public buffer-stock files now write the ontology's spellings, and six other stage files do not
yet.

## The ninth reading, at the sixteenth memorial, 2026-12-23

Bellman's public commit still b8aef36. Read at 00:32 on the fork's main, still 1844486, from a copy made by
`git archive`: the output is byte for byte the eighth reading's file. Bellman's stage files, being at the same commit,
are the ones the eighth reading searched.

**The line put to the owner:** unchanged from the eighth reading. Bellman reads 12 of the ontology's 21 spellings, and 5
of its 17 heads have a spelling of the ontology's to migrate to.

## The tenth reading, at the seventeenth memorial, 2026-12-27

Bellman's public repository has been exported twice since the ninth reading: 722c199 on 2026-12-24 and a05e7bd on
2026-12-25. Read at 22:40 at a05e7bd, on the fork's main, still 1844486, from a copy made by `git archive`: the output is
byte for byte the eighth reading's file. The package's table of distributions has not changed since b8aef36.

The six public stage files that the eighth reading found with an older spelling still write it. So do two in the tests
of Bellman's workbench package, the shock stages of its two pension fixtures, which wrote it at b8aef36 too; that reading
left the packages' tests out.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The eleventh reading, at the eighteenth memorial, 2026-12-28

Bellman's newest public commit is still a05e7bd. Read at 14:30 on the fork's main, now b4f4a52, from a copy made by
`git archive`: the output is byte for byte the eighth reading's file. The two merges into main that day changed no
spelling of the ontology's, and Bellman's public stage files, being at the same commit, are the ones the tenth reading
searched.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The twelfth reading, at the nineteenth memorial, 2026-12-28

Bellman's newest public commit is still a05e7bd. Read at 15:16 on the fork's main, now a6f037b, from GitHub's archive of
that commit: the output is byte for byte the eighth reading's file. The one merge into main since the eleventh reading
changed the core's README only.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The thirteenth reading, at the twentieth memorial, 2026-12-29

Bellman's newest public commit is still a05e7bd. Read at 13:03 on the fork's main, now d29f914, from a copy made by
`git archive`: the output is byte for byte the eighth reading's file. No file of the ontology has changed on main since
the twelfth reading.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The fourteenth reading, at the twenty-first memorial, 2026-12-29

Bellman's newest public commit is still a05e7bd, and the fork's main is still at d29f914. Read again at 19:52: the
output is byte for byte the eighth reading's file.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The fifteenth reading, at the twenty-second memorial, 2026-12-29

Bellman's newest public commit is still a05e7bd. Read at 21:28 on the fork's main, now 6577c76, from a copy made by `git
archive`: the output is byte for byte the eighth reading's file. The one merge into main since the fourteenth reading
changed two documents, and no file of the ontology.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The sixteenth reading, at the twenty-third memorial, 2026-12-29

Bellman's newest public commit is still a05e7bd. Read at 22:17 on the fork's main, now 87dedb8, from a copy made by `git
archive`: the output is byte for byte the eighth reading's file. The one merge into main since the fifteenth reading
changed three documents, and no file of the ontology.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The seventeenth reading, at the twenty-fourth memorial, 2026-12-29

Bellman's newest public commit is still a05e7bd, and the fork's main is still at 87dedb8. Read again at 22:37: the
output is byte for byte the eighth reading's file. The trials' branch, at ad67d54, has the same ontologies as main, file
for file.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The eighteenth reading, at the twenty-fifth memorial, 2026-12-30

Bellman's newest public commit is still a05e7bd. Read at 16:30 on the ontology as main has it, from a copy made by `git
archive`: the output is byte for byte the eighth reading's file. The two merges into main since the seventeenth reading
changed no file of an ontology.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## The nineteenth reading, at the twenty-sixth memorial, 2027-01-01

Bellman's newest public commit is still a05e7bd. Read at 23:37 on the ontology as main has it (03e7874), from a copy
made by `git archive`: the output is byte for byte the eighth reading's file. The merges into main since the eighteenth
reading changed the other two ontologies, and not this one.

**The line put to the owner:** unchanged. Bellman reads 12 of the ontology's 21 spellings, and 5 of its 17 heads have a
spelling of the ontology's to migrate to.

## What it does not show

- Which spellings Bellman's own files write, or how often: the script reads its table only. The eighth reading searched
  its public stage files by hand; those not public are Bellman's session's to read.
- Spellings in a stage file's mixture, such as a bare number for a point mass, which are not heads of the table.
- A head written in a way its table's entry does not describe, such as a Markov chain given a single row, which is a
  finite discrete distribution. The ontology does not record that one, by the owner's decision of 2026-12-05.
