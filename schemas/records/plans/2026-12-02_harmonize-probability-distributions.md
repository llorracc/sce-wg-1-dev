# Plan: moving three repositories to a revised ontology of probability distributions

**Status at the sixteenth memorial, 2026-12-23: CLOSED,** as [the plan of the two merges](2026-12-03_the-two-merges.md)
is; its branch was deleted in the fork that day.

**Status at the eleventh memorial, 2026-12-10: its first merge done in the three repositories** (#48 [pd-operations], b9f577d; the buffer-stock repository's #5 [harmonize-laws] at 19:25:24 on the owner's word there); the rest of the second merge moves to the next shared branch of the three repositories, by the owner's word of 18:22:48 that day, so this plan's branch receives nothing more ([the rulings](../rulings/2026-12-06_approximations-draft-11-and-the-first-merge-in-the-fork.md)).

**Status until 2026-12-10: ACTIVE**, since 2026-12-02. **Its current stage is [the plan of the two merges](2026-12-03_the-two-merges.md),**
approved by the owner at 21:37:28 on 2026-12-03: the fork's part of the first merge was built and pushed by 06:07:21
on 2026-12-04, and the buffer-stock repository's is next. The lines below are as they stood at the sixth memorial.

**Earlier:** Corrected on 2026-12-03 at 11:17 EST, with the order of work compiled that
morning folded in, and brought current at the second memorial of that day, 12:28. Corrected at the third, 15:48:
HARK's tag had been pushed at 11:12:29, so the stage Safekeeping is complete in all four repositories. Brought
current at the fourth, 16:03: by the owner's word of 15:56:50, conflicts between the ontology and the way Bellman
reads laws now are left until the ontology's design is settled, so the stage Bellman's names holds up nothing here;
by his word of 16:00:48, a change that would remove something Bellman needs is checked with Bellman's session first
([the memory](../memory/feedback_bellman-kept-in-step.md)). Brought current at the fifth, 16:14: Bellman's session's account
of what Bellman needs from the ontology, checked against Bellman's public package. Brought current at the sixth,
20:07: by his word of 16:17:50 Bellman is updated as the ontology is and the three branches merge together, which
revises the fourth memorial's entry above; the next stage is
[distributions written as operations](2026-12-03_distributions-as-operations.md), with the assessment of what remains
that he asked for at 19:51:11.
- **The owner's decisions:**
  - on 2026-12-02, four of the first plan's recommendations at 15:43:15 and all the rest at 15:51:37
    ([the rulings](../rulings/2026-12-02_the-probability-ontology-harmonized.md));
  - that evening, the rename and the core's 0.3.0 first, at 23:01:43, and three recommendations on merging it, at
    23:23:47;
  - on 2026-12-03, the plan for the multivariate families at 11:14:43, and at 12:05:15 six recommendations, draft 7
    and the merge of the multivariate families as draft 8 among them
    ([the rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md)).
- **The drafts, renumbered.** The decisions of 2026-12-02 called the chain forms "draft 6". The rename took that
  number:
  - **draft 6:** the parameter files' new heads, the old ones deprecated;
  - **draft 7:** `MarkovChain`'s state and the stationary distribution, with the test of Bellman's spellings;
  - **draft 8:** the multivariate normal and lognormal ([the plan](2026-12-03_multivariate-families.md), done).
- **Done on the fork,** each merged by a merge commit:
  - draft 4, #40 [pd-draft-4] (3113412);
  - draft 5, #41 [pd-draft-5] (b8f25bc), with the rule for canonical charts, `canonical_basis` and the survey
    of package practice, links to Wikidata and STATO, `deprecated` on written forms, and boundaries under a condition;
  - draft 6, the rename and the core at 0.3.0, #43 [law-names-0.3.0] (4cb7345) on 2026-12-02 at 23:34:35,
    after #42 [kept-start-test], #39 [core-tests-ci] and #38 [python-and-cases];
  - draft 7, #44 [pd-draft-7] (e3bc859) on 2026-12-03 at 12:15:29;
  - draft 8, #45 [pd-multivariate] (8048ab0) at 12:19:52;
  - a paragraph in the core's README on synchronizing an environment after its pin moves, #46 [pin-sync-note]
    (82aae8b) at 12:23:41.
- **Done in the buffer-stock repository,** on the owner's word there on 2026-12-03, checked on GitHub at 11:03 and
  12:00:
  - its staged work committed (a477b9e) and its branch pushed, its #4 [distribution-names] closed, its #2
    [comparator-on-cases] merged into its main (c2ecd80), and its draft #5 [harmonize-laws] opened;
  - the rename (3a0f935): the core pinned at the fork's 4cb7345, its copy of the ontology at draft 6, the six laws
    renamed;
  - a run of record (750c86b), every number that of its run of record of 2026-11-29. It found no fault in the core's
    0.3.0, so no fix was needed in the fork.
- **Done in HARK,** on the owner's word there on 2026-12-03, as Bellman's session reports, read on GitHub at 12:29
  and 15:45: the tag `0.18.0.dev0` on 7ea1f2e7, pushed at 11:12:29. Its #1913 [changelog-heading] is open and waits
  on his word there.
- **Done in the buffer-stock repository,** as its session reports and as read in its branch at 16:13: its copies
  retaken at draft 8, the fork's 82aae8b (78d9d2a there). Its pin on HARK is kept at c9f3988.
- **Next here:** the owner's decision on what the joint merge contains, and then the detailed plan he said he
  would likely ask for ([the plan](2026-12-03_distributions-as-operations.md)). A change that would remove from the
  ontology a distribution or an operation Bellman needs is checked with Bellman's session first.

Compiled by the fork's session. The first plan, of 2026-12-02, came from its own side and the sides sent by the
buffer-stock repository's session, Bellman's session and HARK's session. The order of work of 2026-12-03 was compiled
by Bellman's session, on the owner's request there, from four sessions' reports of their own state, and corrected by
each. This file stays the plan of record.

## Terms

- **Pin:** the commit or version of another repository that a repository installs and tests against.
- **Run of record:** a registered run of the whole comparison from a clean tree, which later runs are compared with.
- **Written form:** the spelling of a family in one format, a parameter file or a Bellman stage file, as the ontology
  records it.
- **Stage:** a named step of the order of work below. A later stage names the one it follows, and within a stage the
  sessions work at the same time.

## The branches

On the owner's word of 15:17:36 and 15:18:41 EST on 2026-12-02, each repository has a branch named
`cdc/harmonize-probability-distributions`. Git does not link them: the shared name marks the changes that belong
together, and each branch is changed and merged only by its own repository's session, on the owner's word there.

| repository | starts from | holds | pushed |
|---|---|---|---|
| this fork | `main` at a9f2cfe | drafts 4 to 8, the rename and the core at 0.3.0, at 7d8466b; all of it in `main`, merged as #40 [pd-draft-4], #41 [pd-draft-5], #43 [law-names-0.3.0], #44 [pd-draft-7] and #45 [pd-multivariate]; kept open | yes |
| wg1-buffer-stock | `comparator-on-cases` at efa4052, the branch of its #2 [comparator-on-cases] | its #4 merged (6439e90); draft 4 and a test of HARK's classes (a477b9e); the rename at the core's 0.3.0 with its copy at draft 6 (3a0f935); a run of record (750c86b); its draft #5 [harmonize-laws] | yes, since 2026-12-03 |
| Bellman's development repository | private; its state is reported in Bellman's session | | |

The buffer-stock branch starts from its #2's branch rather than its `main` because `main` there lacked the HARK pin,
HARK's class adapters and the core at 0.2.0, which the move builds on. Its #2 has been in its `main` since
2026-12-03.

## Where the repositories differ, on 2026-12-03

As of the second memorial.

| subject | newest state | behind it |
|---|---|---|
| the ontology | draft 8 on the fork's `main` (8048ab0) | the buffer-stock repository's copy, at draft 6 |
| the core | 0.3.0 on the fork's `main`, not tagged, which the buffer-stock repository pins at 4cb7345 | the working group's repository at 0.2.0 (ef69b77) |
| the names in parameter files | `LogNormalMeanOne` and five more, in the core and in the buffer-stock repository's parameter files | none |
| HARK | `main` at 900744d3, taking its version from git since 7ea1f2e7, which the tag `0.18.0.dev0` names since 2026-12-03; the latest release 0.17.2 | the buffer-stock repository's pin at c9f39880 of 2026-11-28 |
| Bellman | its public repository at d0aef6b of 2026-11-18, its families' names unchanged; the fork's CI tests the ontology's stage-file forms against it | its new names, a draft proposal in Bellman's session; left until the ontology's design is settled |

## The target

- **One draft of the ontology** on the fork's `main`, in the buffer-stock repository's two copies, and in each
  document that cites a draft.
- **One core:** version 0.3.0, pinned by the buffer-stock repository, whose parameter files write its names.
- **One commit of HARK that reports its version,** pinned by the buffer-stock repository.
- **Bellman:** left until the ontology's design is settled. Until then the ontology records the spellings that
  Bellman's public package reads at d0aef6b, the fork's test stays at that pin, and nothing Bellman needs is removed
  from the ontology without its session's word.
- **Everything recorded:** each branch committed, pushed and merged, and each repository's records current.

## The order of work

Nothing here is decided by being listed: each step needs the owner's word in the session of its repository.

**Safekeeping.** **Complete in all four repositories on 2026-12-03.** No step waited on another repository. The machine of three of the sessions stopped twice on
2026-12-02, and the buffer-stock repository's staged work existed nowhere else.
- **The buffer-stock repository:** its staged files committed as they were, with its copy at draft 4, and its branch
  pushed; its #4 closed; its #2 merged into its `main`; a draft pull request opened from the shared branch. Draft 5
  is not taken on its own. **Done on 2026-12-03.**
- **The fork:** the memorial, which records the four merges of the evening of 2026-12-02, corrects this plan and
  takes in the order of work. **Done on 2026-12-03.**
- **HARK:** the checks of its `main`, then the tag `0.18.0.dev0`. **Done on 2026-12-03:** the checks passed on
  900744d3, and the tag was pushed at 11:12:29 on his word there, as Bellman's session reports; both read on GitHub.
- **Bellman:** its page's line on the ontology's version corrected. **Done on 2026-12-03,** as its session reports.

**The rename,** in the buffer-stock repository, after Safekeeping. It needs nothing from another repository.
**Done on 2026-12-03,** with HARK's pin kept.
- **HARK's pin: kept at c9f39880 through the rename.** A later move stays the owner's choice, there.
  - The first plan had the pin move before the rename, as a step of its own, measured on HARK's jobs against the run
    of record of 2026-11-29, so that a number it moves is not attributed to the rename.
  - The buffer-stock repository's session recommended keeping c9f39880 until HARK releases, with a measured move
    after the new run of record, because HARK's #1876 [max-cycles]* changes the solve loop its adapters read.
- **Then one commit:** its copy at draft 6, the core pinned on the fork's 4cb7345, its parameter files renamed, its
  checker's lookup by name, its case programs checked against the refusal the fork's #38 [python-and-cases] added (a
  study that names no program for some toolkit), a full rerun and a run of record.
- **Its report to the fork's session** on whether the core 0.3.0 reads as described. A fix in the fork comes before
  the working group's repository receives 0.3.0. **Received at 12:00: no fault, so no fix.**

**Draft 7,** in the fork, at the same time as The rename. **Done on 2026-12-03,** the buffer-stock repository's
retake included, at draft 8.
- Draft 7 and the test of Bellman's spellings, as built below.
- The multivariate normal and lognormal, in a draft of their own, draft 8
  ([the plan](2026-12-03_multivariate-families.md)).
- The buffer-stock repository then retakes its copy, at the fork's 8048ab0 or later, on the owner's word there. No run of record is needed: the copy enters no parameter file's
  hash and no solve, and its quick tests and its test of HARK's classes cover a retake.

**Bellman's names.** **Kept in step with the ontology,** by the owner's word of 2026-12-03 at 16:17:50, which
revised his word of 15:56:50. By his word of 16:25:07 Bellman's spellings for every distribution are drawn from the
ontology. The stage is now part of [distributions written as operations](2026-12-03_distributions-as-operations.md).
The steps below are kept as they were planned on 2026-12-02. This stage runs by Bellman's own process, in Bellman's session, and holds up none of the stages
above, since drafts 4 to 6 change no stage-file spelling.
- Bellman decides its families' names and exports them to its public repository.
- Bellman's session sends the fork's session the exact spellings and the public commit, and tells the buffer-stock
  repository's session of the export.
- The fork records the new spellings, marks the old ones deprecated, and moves its test's pin. The core's Bellman
  output follows.
- The buffer-stock repository moves its pin on Bellman if the stage files its forward record reads have changed.

**Releases.** Nothing here needs a decision now.
- HARK's release 0.18.0, at the owner's request to HARK's maintainers. The pins on HARK then name the release.
  - Its #1913 [changelog-heading], open since 2026-12-03, names the changelog's development section for 0.18.0 and
    waits on his word there.
  - A patch release 0.17.3 was deferred by him there that day, as reported: a 0.18.0 that holds the sympy fix would
    make it unnecessary.
- One pull request from the fork to the working group's repository, and the tag `v0.3.0`, once the owner says the
  fork has stabilized. The buffer-stock repository's pin on the core moves from the fork's commit to that tag.
- Each shared branch is merged into its repository's `main`.

## Each session's items

**The fork's session.**

| item | stage | waits for |
|---|---|---|
| The memorial, with this plan corrected | Safekeeping | done on 2026-12-03 |
| Draft 7: the state of `MarkovChain`, and the stationary distribution | Draft 7 | done on 2026-12-03, #44 [pd-draft-7] |
| The test of Bellman's spellings against the public package at d0aef6b, and the ontologies' tests in CI | Draft 7 | done on 2026-12-03, #44 [pd-draft-7] |
| The multivariate normal and lognormal, as draft 8 | Draft 7 | done on 2026-12-03, #45 [pd-multivariate] |
| A fix, if the buffer-stock repository's rename finds a fault in the core 0.3.0 | The rename | not needed: its report of 2026-12-03 found none |
| Bellman's new spellings recorded, the old ones deprecated, and the core's Bellman output | Bellman's names | the ontology's design settled |
| Each change that would remove or narrow a law or an operation, checked with Bellman's session before it is proposed | every stage | nothing |
| One pull request to the working group's repository, and the tag `v0.3.0` | Releases | his word that the fork has stabilized |
| Deleting the merged branches `kept-start-test`, `python-and-cases`, `core-tests-ci` and `pin-sync-note` | Releases | done on 2026-12-03, the last at 15:52:54 |

**The buffer-stock repository's session.**

| item | stage | waits for |
|---|---|---|
| Its staged files committed, its branch pushed, its #4 closed, its #2 merged, a draft pull request opened | Safekeeping | done on 2026-12-03 |
| HARK's pin, kept at c9f39880 through the rename; a measured move later | The rename | the owner there; the commit HARK's session names |
| The rename commit, the rerun and the run of record | The rename | done on 2026-12-03 (3a0f935, 750c86b) |
| The report to the fork's session on the core 0.3.0 | The rename | done on 2026-12-03: no fault |
| Its copy of the ontology of buffer-stock models retaken, which is behind the fork's in text only (the fork's 64aa7be dropped the Markov route) | outside the rename | the owner there |
| Its copy retaken at the fork's newest draft, draft 8 at 8048ab0 | Draft 7 | the owner there |
| Its pin on Bellman moved, if the stage files of its forward record changed | Bellman's names | Bellman's export |
| Its pins moved to HARK's release and to the core's tag | Releases | the releases |

**HARK's session.**

| item | stage | waits for |
|---|---|---|
| The checks of `main` at 900744d3 | Safekeeping | done on 2026-12-03 |
| The tag `0.18.0.dev0`, on 7ea1f2e7 | Safekeeping | done on 2026-12-03 at 11:12:29 |
| The commit to pin, named to the buffer-stock repository's session | The rename | the checks |
| Fixes to its distributions by HARK's own process, an issue first for each; the fork's and the buffer-stock repository's sessions told before a fix is proposed | The rename | the owner there |
| #1902 [bounded-default] held until the buffer-stock repository's run of record exists | The rename | the owner there |
| #1913 [changelog-heading], the changelog's development section named for 0.18.0 | Releases | the owner there |
| A patch release 0.17.3 | Releases | deferred by the owner there on 2026-12-03 |
| The release 0.18.0 | Releases | the owner's request, then HARK's maintainers |

HARK has no branch of the shared name: the ontology describes what HARK does, and HARK cites no ontology.

**Bellman's session.**

| item | stage | waits for |
|---|---|---|
| Its page's line on the ontology's version corrected to draft 6 | Safekeeping | done on 2026-12-03 |
| The public commit and two facts for the fork's test | Draft 7 | done on 2026-12-03 |
| Its families' names, with a spelling for the stationary distribution or none | Bellman's names | the owner there; the fork does not wait on it |
| What Bellman needs from the ontology, its distributions and operations, stated for the check before a removal | outside the stages | sent in a message on 2026-12-03 at 16:03; where it is kept, the owner's word |
| Word to the fork's and the buffer-stock repository's sessions at the next export | Bellman's names | the export |

## Points that cross repositories

- **The truncated lognormal at σ = 0.** Draft 5 records the family's limit there: where l ≤ exp(μ) ≤ u, the point
  mass at exp(μ). Its changelog notes that HARK's class returns that. Outside those bounds it records nothing. The
  boundary states the family's limit, not a package's behavior, so a change to HARK's classes at σ = 0 leaves it as
  it is and changes only what the buffer-stock repository's test of HARK's classes finds. HARK's session checks any
  such change against both before proposing it.
- **The point mass at the infimum.** The buffer-stock repository's test of HARK's classes holds one expected failure.
  It turns into a pass when HARK changes, and that repository's session then tells HARK's.
- **HARK's #1902 [bounded-default],** a draft, would truncate HARK's default income shocks at three standard
  deviations. That changes the numbers of the buffer-stock repository's HARK adapter, so it follows the run of record
  as a move of its own.
- **HARK's `main` moves daily.** The pin is the commit that HARK's session names when the step is taken. The
  buffer-stock repository's weekly job against HARK's `main` starts only once its workflow file is on that
  repository's `main`, since GitHub schedules a workflow from the default branch alone. Until then its test of
  HARK's classes runs at the pin on every push.
- **`Invariant`.** Draft 7 gives the stationary distribution an identifier and records no stage-file spelling,
  because a written form states what a format reads and Bellman's table does not read `Invariant`, which two of its
  public stage files write. So draft 7 settles nothing for Bellman: a spelling in its table is a question for the
  stage Bellman's names.
- **A chain's kernel with two arguments.** Bellman's reference page lets the first argument be the one row the
  previous state selects, as a stage file among its package's test inputs writes it. The ontology records the kernel
  with the state as a third argument, and not this form. **Dropped on 2026-12-03 at 15:56:50,** by the owner's word:
  a conflict with the way Bellman reads laws now, left until the ontology's design is settled. Checked that day
  against Bellman's public package at d0aef6b, in its two-node example: it reads the row written out,
  `DiscreteMarkov((0.9, 0.1), (1, 2))`, and written in the state, `DiscreteMarkov((1 - 0.1*k_d, 0.1*k_d), (1, 2))`;
  it refuses a named matrix selected at the state, `DiscreteMarkov(Π[k_d], (1, 2))`, unless Π is declared on a
  product set. The ontology's recorded form `DiscreteMarkov(Π, points)` has the same name and number of arguments,
  its first the whole matrix.
- **The test's pin.** The fork's test names four objects of Bellman's package. Bellman's session checks them, and the
  test's two assertions about Bellman's behavior, against each export of the public repository, and says so when it
  reports the export. Since 2026-12-03 at 15:56:50 the pin stays at d0aef6b until the ontology's design is settled,
  so the fork needs no such check before then.
- **What Bellman needs from the ontology.** Every family in Bellman's table at d0aef6b (`Bernoulli`, `Categorical`,
  `DiscreteMarkov`, `LogNormal`, `MarkovChain`, `Mixture`, `N`, `TruncatedLogNormal`, `TruncatedNormal`,
  `TypeIExtremeValue`, `Uniform`) has at least one form in the ontology at draft 8, checked on 2026-12-03 at 16:01.
  That covers names, not operations. Bellman's session sent, at 16:03, its account of what Bellman's package does
  with distributions, read in its code against the fork's main at 16:02:43; this session checked it against the
  public package at d0aef6b, in `packages/bellman/bellman/distributions/`.
  - **In the ontology, and needed by Bellman as they stand,** the list a removal or a narrowing is checked against:
    - the pushforward (PD_0000002) and the product with a kernel (PD_0000004): the shocks drawn on one edge have the
      product of their distributions, each conditional on the shocks its arguments name, in dependency order
      (`edges.py`);
    - truncation to an interval (PD_0000026), for `TruncatedNormal` and `TruncatedLogNormal`;
    - the finite mixture (PD_0000041), the finite discrete distribution, the categorical, and the finite Markov
      kernel with its state;
    - the normal and lognormal at zero spread, read as point masses;
    - the support (PD_0000007), from which Bellman decides a condition at calibration;
    - the multivariate normal and lognormal, and the marginals of the multivariate normal (`conditionals.py`);
    - the stationary distribution (PD_0000084), written `Invariant` in three declarations of two public stage
      files though Bellman's table lacks it;
    - the categorical's weights as the one row a previous state selects (`families.py`).
  - **Used by Bellman, and not in the ontology at draft 8:**
    - the distribution of some coordinates of a joint normal given the values of the others, which an expectation
      selects from the edge's joint distribution (`conditionals.py`); the ontology's conditioning (PD_0000003) is
      on a set of positive probability and does not cover it;
    - one scalar distribution applied independently to each member of an index set (`product_law` in
      `families.py`), which the product with a constant kernel can build but nothing names;
    - a singular covariance matrix, which Bellman admits for a joint normal, requiring a positive definite block
      only for the shocks conditioned on; draft 8 excludes it ([deferred](../deferred.md)).
  - **The expectation of a function under a distribution,** which Bellman computes, both sessions take to be outside
    an ontology of distributions.
  - Under the owner's word of 15:56:50 the three that are missing are inputs to the ontology's design, with no work
    now. Where the list is kept is open ([deferred](../deferred.md)).
- **The chain of model, solution and simulation,** which has a repository and a session of its own, is outside the
  move: its session reports that it uses neither the core nor a changed spelling.

## Draft 7, as built

Put to the owner on 2026-12-03 at about 11:07 EST, with its consequences, taken at 12:05:15, and merged at 12:15:29
as #44 [pd-draft-7] (e3bc859).

- **`MarkovChain`'s state.** The finite Markov kernel's chart records two stage-file forms,
  `DiscreteMarkov(Π, points)` and `MarkovChain(Π, points)`. Draft 7 adds the state as a third argument of each: with
  it, a declaration is the kernel's law from that state.
  - **Settled while building:** the third argument is the previous point's value, not its position. Bellman's
    reference page, in its public repository at d0aef6b, calls it a field of the stage on whose value the draw is
    conditioned, and its public stage files write a state there. So the form's third argument is the formula
    `points[i]`, the point in the state's position. Bellman's session confirmed the reading that day.
  - A written form's arguments were formulas in the chart's coordinates alone; the source's schema and the generator
    now let a form of a kernel's chart name the kernel's state.
- **The stationary distribution** (PD_0000084). An operator: from a kernel to the law that the product with the kernel
  carries to itself.
  - It is defined only where that law is unique; for a finite kernel, where the chain has one recurrent class.
  - **Settled while building:** on a finite kernel it is a finite discrete law on the points it gives positive mass,
    or a point mass where there is one such point.
  - It has no spelling in any format: Bellman's table reads none, and the parameter files have none.
- **The test of Bellman's spellings,** `test_bellman_reads.py`. Each of the 23 stage-file forms the ontology records
  is checked against public econ-ark/bellman at d0aef6b: its name is in Bellman's table with its number of arguments,
  and declarations written from it, 117 in all, elaborate and calibrate
  ([the finding](../findings/2026-12-03_what-the-tests-of-drafts-7-and-8-establish.md)).
  - It is a job of its own in the fork's CI, which installs the public package at the pin and may not skip there.
    Elsewhere it is skipped where the package is absent.
- **The ontologies' tests in CI,** in a new workflow: this ontology's, and the ontology of buffer-stock models'.
- **What it changed elsewhere:** nothing. The core stays at 0.3.0, no parameter-file form changed, and Bellman is
  unchanged.
- **Identifiers:** one new, PD_0000084; PD_0000074 to PD_0000083 are draft 8's.

## What each side needs, as compiled on 2026-12-02

Kept as compiled, with what has since been done marked.

**The ontology, in this fork.**
- **Draft 4, built and merged:** HARK's four new charts, the point mass at the infimum as an operator, the jumpless
  law's canonical chart in (μ, σ, bot), and its boundary at σ = 0.
- **Draft 5, adopted and merged:** the rule for canonical charts (the arguments most packages construct the family
  with, a generic operator counting; otherwise the chart the family's sources share; no promise of stability while
  the project is in alpha), links from families to Wikidata and STATO, and an optional `deprecated` mark on written
  forms.
- **The written forms that follow decisions elsewhere:**
  - the parameter files' new heads, with the old heads kept and marked deprecated: **done in draft 6**;
  - Bellman's new spellings, recorded only once Bellman accepts them, since a written form says what a format reads.
- **Families then missing:** the multivariate normal and the multivariate lognormal (which Bellman's stage files
  write today as a joint `LogNormal`), now draft 8; and the stationary distribution of a finite chain, now draft 7.
- **A gap found in Bellman's stage files:** they write `MarkovChain` with a third argument, the state whose row is
  taken, which makes it the chain's law from that state. The ontology records two arguments. Now draft 7.

**The core, in this fork.** The core 0.3.0 writes the new heads (`laws.py`, the shock-laws schema): **done.** Its
Bellman spellings follow what Bellman accepts.

**wg1-buffer-stock.**
- **Its #4 [distribution-names] merged into its branch:** done, and the pull request closed on 2026-12-03.
- **Retake the ontology at each draft,** in its two copies: the folder, and the checker's copy with its version pins.
  The checker converts each law to its family's canonical chart, so the jumpless law's conversion changes with
  draft 4. The comparisons are of means, moments and supports, so no number should move.
- **The rename of the parameter files' heads, after the core 0.3.0:** `Uniform` → `UniformMeanOne`, `LogNormal` →
  `LogNormalMeanOne`, `TruncatedLogNormal` → `LogNormalTruncatedMeanOne`, `JumplessTruncatedLogNormal` →
  `LogNormalTruncatedJumplessMeanOne`, and the two mixtures. It touches the members of both families, the checker, the
  harness's laws, the HARK adapter and two tests. Every member's hash changes, since the hash covers the heads, so
  everything runs again and a run of record is made. **Under way since 2026-12-03.**
- **Documents on its #4** (the names across the sources, HARK's distributions) cite draft 4's identifiers and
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
and the buffer-stock repository's session, asked for by the owner at 15:30:50 EST on 2026-12-02.
- **Nothing to harmonize.** Draft 4 was read off HARK's main, and HARK's names already follow the owner's rule. Under
  draft 5's rule, HARK's bounds in standard deviations are a second chart with an exact conversion. That is SciPy's older
  `truncnorm` convention, while SciPy's newer `truncate` takes bounds in the draw's units.
- **The dependence runs one way.** The ontology describes what packages do. HARK citing or testing an ontology in alpha
  would turn each revision into a HARK pull request.
- **What the move needs from HARK is a release** that holds these classes and `BufferStockConsumerType`. None does: the
  latest is 0.17.2. The buffer-stock repository pins a HARK commit for that reason alone.
- **Fixes to HARK's distributions go by HARK's own process,** an issue before each fix, on the owner's word in HARK's
  session. They are not part of the move.
- **A test against the ontology's table belongs on this side, not in HARK.** The buffer-stock repository built it on
  2026-12-02, in its HARK adapter: each of HARK's four truncated lognormal classes, and the point mass at the
  infimum, at a spread of points on each chart, compared with the table in the bounds, the mean, the conversions and
  the σ = 0 case. It runs at the pin on every push, and weekly against HARK's main once its workflow is on that
  repository's main. It needs nothing from HARK.
- **The ontology's identifiers in HARK's docstrings or classes wait** until the identifiers are stable, in the working
  group's repository.

## The order as planned on 2026-12-02

Superseded by the stages above. What became of each step:
1. **Draft 4 committed here; the buffer-stock repository's #4 merged into its branch, and its copy retaken at
   draft 4.** Done.
2. **The owner's decisions:** draft 5, the rename, the missing families, Bellman's names. Taken on 2026-12-02;
   Bellman's names are for Bellman's session.
3. **The ontology carries the new heads, the old ones marked deprecated.** Done in draft 6.
4. **Bellman accepts its new spellings,** and the ontology records them. Moved after the core's 0.3.0, to the stage
   Bellman's names.
5. **The core 0.3.0 writes the new heads.** Done, with its Bellman output unchanged until Bellman's names.
6. **wg1-buffer-stock renames,** moves its pin to the core 0.3.0, runs everything again and registers a run of
   record. Under way.
7. **Each branch merges into its repository's `main`,** on the owner's word in that repository's session. The working
   group's repository follows once the fork has stabilized. Bellman's public repository follows Bellman's own process.

A step whose changes break nothing elsewhere can merge early: the buffer-stock repository's checker reads its own
pinned copy, not the fork's `main`.

## The decisions asked of the owner

**On 2026-12-02,** all taken: four at 15:43:15, the rest at 15:51:37, each as recommended.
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

**On 2026-12-03,** put to him here at about 11:07:
- **The memorial:** taken at 11:08:10, with a push.
- **Draft 7,** as proposed: build it, and merge it once its tests and the CI pass (recommended), or build it
  and show it first. Taken at 12:05:15, as recommended.
- **[The plan for the multivariate families](2026-12-03_multivariate-families.md):** taken at 11:14:43.

**On 2026-12-03 at 12:04,** six recommendations, all taken at 12:05:15: draft 7 built and merged first; the
multivariate draft merged as built, as draft 8; the README's paragraph on synchronizing an environment; the three
merged branches deleted; one memorial at the end; and the comparator plan's decisions and the suggestions on accuracy
measures and Krusell–Smith left until the four repositories are in step.
