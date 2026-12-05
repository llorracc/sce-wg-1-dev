---
name: feedback_bellman-kept-in-step
description: "Bellman is updated as the ontology of probability distributions is, on the branches named cdc/harmonize-probability-distributions, merged in two steps; its spellings migrate to the ontology's, gently and persistently: today's stay readable as old spellings, new texts are written in the ontology's, and each memorial here puts to the owner one line of what still differs (2026-12-03 16:17:50; 2026-12-04 14:22:53)"
metadata:
  type: feedback
---

Three words of the owner's on 2026-12-03
([the earlier rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md),
[the later ones](../rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md)):
- **15:56:50:** conflicts between the ontology and the way Bellman reads distributions now are not fixed until the
  ontology's design is settled. **Revised at 16:17:50.**
- **16:00:48:** Bellman's session is still checked with, so that no change removes from the ontology an operation
  Bellman needs. **This stands.**
- **16:17:50:** Bellman is updated as the ontology is updated, so that when the ontology is ready he can ask the
  three sessions together to merge their branches.

**Why:** a joint merge works only if each branch has been tested against the others' as they change (this session's
reading). Leaving Bellman until the end would leave the largest part untested until the day of the merge.

**How to apply:**
- A new draft of the ontology is built on the fork's shared branch, not on main, and Bellman's session and the
  buffer-stock repository's session are told each commit.
- Before proposing a change that removes or narrows a distribution, an operator, a parameterization or a property,
  ask Bellman's session whether Bellman needs it, and say in the proposal what it answered.
- The fork's CI can reach only Bellman's public repository. Until Bellman's change is public, Bellman's session runs
  the fork's test of Bellman's spellings against Bellman's own branch, and the fork's test stays at its public pin.
- What Bellman does on its branch is the owner's word in Bellman's session, and its maintainer's agreement. Nothing
  said here approves it.
- Bellman's design is not a constraint on the ontology's: Bellman's names follow the ontology's
  ([the rule on names](feedback_names-follow-the-toolkits.md)).

**The migration, since 2026-12-04 at 14:22:53.** The owner wants Bellman migrated, gently but persistently, so that
its spellings become the ontology's, with a note and a repeating nudge recorded to that effect. He said so on being
told that bellman-chain, which copies one of Bellman's applications byte for byte, would break if Bellman stopped
reading a mixture's bare number.
- **Gently:** today's spellings stay readable beside the ontology's, as old spellings: `N(μ, v)`,
  `TruncatedLogNormal(μ, σ, l, u)`, a mixture's bare number as the point mass at it, `LogNormal(μ, 0)` and `N(μ, 0)`
  as point masses. A file written before keeps working. An old spelling is retired only on his word and Bellman's
  maintainer's, after the files that write it have moved.
- **Persistently:** new texts, Bellman's applications included, are written in the ontology's spellings, and the gap
  is put to him until it is closed.
- **The nudge:** at every memorial here, read Bellman's spellings at its newest public commit against the ontology's
  own format, and put to him in one line what still differs, with the count. The reading is
  [`nudge.py`](../findings/2026-12-04_bellmans-spellings-against-the-ontology/README.md); the first, at the eighth
  memorial, found that Bellman reads 4 of the ontology's 17 spellings. Bellman's session keeps the same note in
  Bellman's records, since it does the migrating ([the deferred list](../deferred.md)).
- **Nothing else is needed in the fork:** the ontology already holds the spellings Bellman migrates to.

**A Bellman shorthand the ontology does not need is not recorded,** by the owner's decision of 2026-12-05 at 06:56:02 on
the single-row chain: where Bellman writes, in one of its files, a distribution the ontology already spells, the
migration rewrites the file, and the ontology's record of Bellman's spellings stays as it is. Applying it beyond that
case is this session's reading ([the rulings](../rulings/2026-12-04_draft-10-and-the-single-row-chain.md)).

