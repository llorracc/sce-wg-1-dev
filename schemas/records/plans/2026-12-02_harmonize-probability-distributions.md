# Plan: moving three repositories to a revised ontology of probability distributions

**Status: ACTIVE**, 2026-12-02. Proposed that afternoon. The owner took four of the recommendations at 15:43:15 EST
and all the rest at 15:51:37 ([the rulings](../rulings/2026-12-02_the-probability-ontology-harmonized.md)).
- **Done on the fork:**
  - draft 4, merged as #40 [pd-draft-4] (3113412);
  - draft 5, merged as #41 [pd-draft-5] (b8f25bc), with the rule for canonical charts, `canonical_basis` and the survey
    of package practice, links to Wikidata and STATO, `deprecated` on written forms, and boundaries under a condition,
    the last added on his word at 16:10:56.
- **Done in the buffer-stock repository:** its #4 merged into its branch, draft 4 taken and its test of HARK's classes
  built. These are staged, waiting on his word there.
- **Next here:**
  - draft 6: the stationary distribution, and `MarkovChain`'s state as a written form;
  - the multivariate families, planned as an extension of the ontology to draws in ℝⁿ;
  - the rename at the core's 0.3.0.
Compiled by the fork's session from its own side and the sides sent by the buffer-stock repository's session,
Bellman's session and HARK's session.

## The branches

On the owner's word of 15:17:36 and 15:18:41 EST, each repository has a branch named
`cdc/harmonize-probability-distributions`. Git does not link them: the shared name marks the changes that belong
together, and each branch is changed and merged only by its own repository's session, on the owner's word there.

| repository | starts from | holds | pushed |
|---|---|---|---|
| this fork | `main` at a9f2cfe | drafts 4 (89dd489) and 5 (8ca0b14, 8090e83), merged into `main` as #40 [pd-draft-4] and #41 [pd-draft-5] | yes |
| wg1-buffer-stock | `comparator-on-cases` at efa4052, the branch of its #2 [comparator-on-cases]* | #4 merged (6439e90); draft 4 and a test of HARK's classes staged | no |
| Bellman's development repository | private; its state is reported in Bellman's session | | |

The buffer-stock branch starts from #2's branch rather than its `main` because `main` there lacks the HARK pin, HARK's
class adapters and the core at 0.2.0, which the move builds on.

## What each side needs

**The ontology, in this fork.**
- **Draft 4, already built:** HARK's four new charts, the point mass at the infimum as an operator, the jumpless law's
  canonical chart in (μ, σ, bot), and its boundary at σ = 0.
- **Draft 5, if the owner adopts it:** the rule for canonical charts (the arguments most packages construct the family
  with, a generic operator counting; otherwise the chart the family's sources share; no promise of stability while
  the project is in alpha), links from families to Wikidata and STATO, and an optional `deprecated` mark on written
  forms.
- **The written forms that follow decisions elsewhere:**
  - the parameter files' new heads, if the rename below is adopted, with the old heads kept and marked deprecated;
  - Bellman's new spellings, recorded only once Bellman accepts them, since a written form says what a format reads.
- **Families now missing,** each for the owner's decision: the multivariate normal, the multivariate lognormal (which
  Bellman's stage files write today as a joint `LogNormal`), and the stationary distribution of a finite chain.
- **A gap found in Bellman's stage files:** they write `MarkovChain` with a third argument, the state whose row is
  taken, which makes it the chain's law from that state. The ontology records two arguments.

**The core, in this fork.** If the rename is adopted, the core 0.3.0 writes the new heads (`laws.py`, the shock-laws
schema), and its Bellman spellings follow what Bellman accepts.

**wg1-buffer-stock.**
- **Merge #4 [distribution-names]* into its branch:** one merge commit, with one conflict, in its journal. #4's four
  commits are documents only.
- **Retake the ontology at each draft,** in its two copies: the folder, and the checker's copy with its version pins.
  The checker converts each law to its family's canonical chart, so the jumpless law's conversion changes with
  draft 4. The comparisons are of means, moments and supports, so no number should move.
- **The rename of the parameter files' heads, after the core 0.3.0:** `Uniform` → `UniformMeanOne`, `LogNormal` →
  `LogNormalMeanOne`, `TruncatedLogNormal` → `LogNormalTruncatedMeanOne`, `JumplessTruncatedLogNormal` →
  `LogNormalTruncatedJumplessMeanOne`, and the two mixtures. It touches the members of both families, the checker, the
  harness's laws, the HARK adapter and two tests. Every member's hash changes, since the hash covers the heads, so
  everything runs again and a run of record is made.
- **Documents already on #4** (the names across the sources, HARK's distributions) cite draft 4's identifiers and
  become correct once the copy is retaken.

**Bellman.** Each item is a change to Bellman's table of families and its reference page, and to stage files where
named. Apart from the first, all are for decision in Bellman's session, and none is decided here. The stage files
cited are in Bellman's public repository, econ-ark/bellman, as of its commit d0aef6b of 18 November.
- **decided:** the normal with its standard deviation, `Normal(μ, σ)`, which the owner chose on 30 November. Open: whether
  the variance form `N(μ, v)` is still read, as deprecated, or refused.

**Open questions:**
- names for the multivariate normal and the multivariate lognormal;
- a family for the jumpless law, and its spelling;
- the truncated lognormal's spellings, with the bounds in the draw's units today and in standard deviations in HARK;
- mean one, as named forms or as an operator;
- a recognized spelling for the stationary distribution, which two stage files write as `Invariant`;
- smaller spellings (`Gumbel`, a finite discrete law, `MarkovChain` over `DiscreteMarkov`), and whether the owner's
  rule for the order of a name's parts reaches Bellman.

**Proposals not yet taken up:**
- **the link itself:** a table of the correspondence on Bellman's reference page, by the ontology's identifiers, and a
  test of Bellman's table against a pinned copy of the ontology's table;
- **a warning for a name Bellman does not know, at elaboration.** Today an unknown family name, such as a misspelling,
  elaborates and calibrates without a word; it is refused only at a later step. So a spelling ahead of Bellman goes
  unseen when a stage file is first read.

**HARK** stays outside the plan, with no branch of the shared name. This is the joint recommendation of HARK's session
and the buffer-stock repository's session, asked for by the owner at 15:30:50 EST.
- **Nothing to harmonize.** Draft 4 was read off HARK's main, and HARK's names already follow the owner's rule. Under
  draft 5's rule, HARK's bounds in standard deviations are a second chart with an exact conversion. That is SciPy's older
  `truncnorm` convention, while SciPy's newer `truncate` takes bounds in the draw's units.
- **The dependence runs one way.** The ontology describes what packages do. HARK citing or testing an ontology in alpha
  would turn each revision into a HARK pull request.
- **What the move needs from HARK is a release** that holds these classes and `BufferStockConsumerType`. None does: the
  latest is 0.17.2. The buffer-stock repository pins a HARK commit for that reason alone. Its rerun step takes whatever
  release or commit exists then and does not wait for one. A move of HARK's pin goes in on its own, measured on HARK's
  jobs, just before the rename, so a moved number is not blamed on the rename.
- **Fixes to HARK's distributions go by HARK's own process,** an issue before each fix, on the owner's word in HARK's
  session. They are not part of the move.
- **A test against the ontology's table belongs on this side, not in HARK.** Today the buffer-stock repository checks
  in two links, and only at its members' values: HARK's laws against the core's, in the HARK adapter, and the core's
  against the ontology, in the checker. No HARK class is compared with the table directly, and HARK's charts and the
  operator are not checked. It proposes a test in its HARK adapter, after the copy is retaken at draft 4. The test would
  build each of HARK's four truncated lognormal classes, and the point mass at the infimum, at a spread of points on
  each chart. It would compare the bounds, the mean, the conversions and the σ = 0 case with the table. It would run at
  the pin on every push, and weekly against HARK's main, to warn of drift before the pin moves. It needs nothing from
  HARK.
- **The ontology's identifiers in HARK's docstrings or classes wait** until the identifiers are stable, in the working
  group's repository.

## The order

The checker in wg1-buffer-stock finds each law's chart through the ontology's parameter-file written form, by its
head. So:
1. **Now, with no outside dependency:** draft 4 committed here; #4 merged into the buffer-stock branch, and the
   ontology copy retaken at draft 4.
2. **The owner's decisions:** draft 5, the rename, the missing families, Bellman's names.
3. **The ontology carries the new heads, the old ones marked deprecated.** A copy one draft ahead still reads the old
   heads, so nothing breaks.
4. **Bellman accepts its new spellings,** and the ontology records them.
5. **The core 0.3.0 writes the new heads and Bellman's spellings.**
6. **wg1-buffer-stock renames,** moves its pin to the core 0.3.0, runs everything again and registers a run of record.
7. **Each branch merges into its repository's `main`,** on the owner's word in that repository's session. The working
   group's repository follows once the fork has stabilized. Bellman's public repository follows Bellman's own process.

A step whose changes break nothing elsewhere can merge early. Draft 4 is such a step: the buffer-stock checker reads
its own pinned copy, not the fork's `main`.

## The decisions asked of the owner

All taken: the first, second, eighth and ninth at 15:43:15, the rest at 15:51:37, each as recommended.


- **The buffer-stock branch's base:** `comparator-on-cases`, as made (recommended), or #4's head.
- **Draft 4:** commit it on the fork's branch and merge it into the fork's `main` as soon as it is committed
  (recommended), or hold it for one merge at the end.
- **Draft 5:** the rule, the links and the `deprecated` mark.
- **The rename of the parameter files' heads at the core 0.3.0,** as listed above.
- **The missing families:** the multivariate normal, the multivariate lognormal, the stationary distribution; and
  `MarkovChain` with the row's state.
- **Bellman's names,** in Bellman's session.
- **HARK outside the plan,** with a release as HARK's part (recommended); fixes and the release are for the owner in
  HARK's session, the release with HARK's maintainers.
- **#4 after the merge:** closed, or retargeted to the buffer-stock branch.
- **The buffer-stock test of HARK's classes against the ontology's table,** after draft 4 is retaken, at the pin on
  every push and weekly against HARK's main (recommended).
