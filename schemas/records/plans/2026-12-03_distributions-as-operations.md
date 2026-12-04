# Plan: distributions written as operations, in the parameter files and the stage files

**Status: DESIGN SETTLED; CARRIED OUT BY [the plan of the two merges](2026-12-03_the-two-merges.md),** which the
owner asked for at 21:08:58 on 2026-12-03 and approved at 21:37:28. This file keeps the design as it stood at the
sixth memorial and the assessment of that evening. **Four things in it were corrected afterward:**
- the exponential is written `exp(D)`, and the names not then surveyed are taken
  ([the later rulings](../rulings/2026-12-03_two-merges-the-names-and-the-forks-part-pushed.md));
- no parameter file's hash moves in the second merge because the income shock keeps its three fields, which he
  decided; the assessment's sentence did not give that condition;
- Bellman's pages on what Bellman states are not in its pull request on names: they are a patch of their own;
- the fork's part took a night, not the four to six days estimated here.

Opened on 2026-12-03 from the owner's decisions of that afternoon
and evening ([the rulings](../rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md)). He said
at 17:31:15 that he would likely ask for a detailed plan for the three branches named
`cdc/harmonize-probability-distributions`; this is not that plan. It holds the
design as it stands, what was built, and the assessment he asked for at 19:51:11 of what remains before the three
repositories can each merge a pull request that works with the other two. It belongs to
[the joint plan](2026-12-02_harmonize-probability-distributions.md), as that plan's next stage.

## The design as it stands

- **A distribution is written as operations applied to a base distribution, each operation a call.** The permanent
  shock of the paper's model, with a standard deviation of the logarithm of 0.1 after truncation at three standard
  deviations each side:

  ```
  MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))
  ```

  - `Truncated(D, l, u)` conditions D on [l, u]. On the standard normal the bounds are in standard deviations, the
    one unit the forms use.
  - `Standardized(D, m, s)` is D moved and scaled to mean m and standard deviation s.
  - `exp(D)` is the exponential of a draw. Whether it is written `exp` or `Exp` is with the owner.
  - `MeanOne(D)` divides every draw by the mean. Under it the m above makes no difference and is required to be 0.
  - The jumpless form puts `Jumpless(Truncated(Normal(0, 1), bot, inf))` in the place of the truncated normal. A
    mixture's component is `exp(Standardized(Truncated(Normal(0, 1), b, t), m, s))`.
- **It is text Bellman's existing grammar parses.** Calls take arguments by position, at least one. Named arguments
  and a call with no argument would need the grammar to change: a pull request of its own to Bellman, later.
- **One grammar for the parameter files and the stage files.** A parameter file states a distribution in the same
  text a stage file does.
- **No defaults.** Every bound is written, `inf` or `-inf` for none.
- **The hash is taken over the ontology's identifier of the parameterization and its numbers,** such as
  `["PD_0000032", 0.1, -3, 3]`, not over the spelling. So a spelling can change without a hash moving. Three
  conditions, the buffer-stock repository's session's:
  - an identifier that has entered a hash never changes its meaning; a change of coordinates, order or units is a
    new identifier;
  - the core carries the table from an expression to its identifier, pinned with the core;
  - a bound that is none is `null` in that list, since the canonical JSON refuses `inf`.
- **The request files carry each distribution's parsed tree and its identifier with its numbers.**
- **The meaning was checked:** these spellings state the distributions that the parameter files' names state today,
  at every sample point of the ontology ([the finding](../findings/2026-12-03_distributions-as-operations/README.md)).

## What is built

- **Draft 9 of the ontology, on the fork's shared branch, not pushed** (aab8977 and 1bace97): the ontology's own
  spellings, a new operator for scaling to mean one, each family's composition, five tests.
- **It is to be revised.** Its bounds by name and its default for a bound left out were withdrawn by the owner at
  18:13:07, and it has neither `Standardized` nor a spelling of the exponential.
- **Nothing else.** The core, the schemas, Bellman's package, the buffer-stock repository's parameter files and the
  paper's stage files are as they were.

## What remains before the three can merge together: the assessment of 2026-12-03

Asked by the owner at 19:51:11. The buffer-stock repository's session sent its account at 19:59 and Bellman's at
20:01; the three branches were read here between 19:55 and 20:02. **Sizes are estimates. Bellman's session says its
own could be off by a factor of two, and nothing below has been built.**

### Where each branch stands

| repository | its shared branch | what it holds | what it pins |
|---|---|---|---|
| the fork | 7d8466b on the fork, all of it in main; six commits more in the session's worktree | draft 8; unpushed, draft 9 as first built | Bellman's public package at d0aef6b, in one test |
| the buffer-stock repository | b7ba9d0, with a draft pull request | the rename at the core's 0.3.0, a run of record, the ontology's copies at draft 8 | the core at the fork's 4cb7345 in five environments; Bellman's public package at ac24380 in two; the ontology at the fork's 82aae8b; HARK at c9f3988; the paper's stage files as a submodule |
| Bellman | three commits of notes, with a draft pull request on names that has had no review | no change to its package, its pages or any stage file | nothing of the other two |

Bellman's public repository is at d0aef6b, its export of 2026-11-18.

### In the fork

1. **Draft 9 revised** to the design above: `Standardized`, the exponential's spelling, no named bound, no default,
   the mixture with a point mass that the income shock needs, and the two checks of the finding made tests. About a
   day. The identifiers can be frozen before the names are settled, since the hash does not read the names.
2. **The core, a new minor version:**
   - a parser from the text to a tree, the core's own, so that the core still does not depend on Bellman;
   - a validator of what the tree may hold;
   - the table from a tree to the ontology's identifier and numbers, and the hash over those;
   - the default bound and the filling-in of defaults removed;
   - the request files' schema with the tree and the identifier;
   - its distribution classes kept behind the parser, as the buffer-stock repository's session recommends, so that
     no adapter changes in this step.

   Two to three days. Each schema change is put to the owner with its consequences before it is made.
3. **A test of parity:** the core's tree for each spelling equals the tree Bellman's parser gives for the same text.
   Bellman's public package at d0aef6b already parses these calls, so this test can run in the fork's CI before
   Bellman changes anything.
4. **The fork's documents** that state a default or the old names: `conventions.md`, `schemas/shock-laws.md` and its
   schema.
5. **Asked for by the owner at 16:25:07, and independent of the rest:** the distribution of some coordinates of a
   joint normal given the others, one distribution applied over an index set, and a singular covariance matrix. A
   day or two. No model of the working group uses them.
6. **After Bellman's change is public:** the pin of the test of Bellman's spellings moved, the operations recorded as
   Bellman-SYM written forms, and the test strengthened.

### In the buffer-stock repository, by its session's account

- Its copies of the ontology retaken at the fork's frozen draft. HARK's class test reads eight of the ontology's
  identifiers, which must keep their meaning.
- The core repinned in five environments.
- Its seven parameter files rewritten, every bound written. The income shock's mixture needs the fork's spelling of
  a point mass, and the family schemas a new version: both proposed to the owner there first.
- The default's tests and documents, with a ruling that records the reversal of 2026-10-19.
- The hash moved to the core's. Every parameter file's hash moves once, and no number moves.
- Its four request files rewritten, with the program that writes them.
- Its adapters unchanged, if the core keeps its classes behind the parser.
- The full rerun, about an hour, and a run of record.
- **If the paper's stage files are in the merge:** its translation of a parameter file into the stage file's
  names, three tests and its forward record follow them.
- Its pin on Bellman moved, if Bellman's change is in the merge.

Its session gave no sizes but the rerun's hour.

### In Bellman, by its session's account

**Nothing is built, and its maintainer has seen none of the design.**
- **What must be ruled on first, by its maintainer:** an amendment that states the design and replaces the record on
  the truncated lognormal; the part of his appendix on types that covers what stands on the right of `~`; refusing
  text that is accepted today, such as arithmetic on a distribution; the check of a declared lowest value against the
  distribution's lower end; a new version of the encoding's schema.
- **What must be built:** the table's entries; a definition of each operation as a symbolic measure, `Jumpless` not
  yet tried; elaboration, and about seven modules that assume a family with real arguments, the largest unknown; the
  conditions at calibration; the support of a composite, in closed form; the forward record for a nested
  declaration, whose shape needs the buffer-stock repository's session's agreement; refusals; pages; tests.
- **Its size:** six to ten working days once the design is ruled on, or three to five for a first cut limited to
  the compositions the buffer-stock models use. Its yardstick is the truncated lognormal, one family built in a day
  in October.
- **Old and new together: yes.** Bellman can read `TruncatedLogNormal` and `N` beside the new entries, so the
  paper's stage files and the pins need not move in the same hour. It has no way to warn of an old spelling.

### In the paper's repository, a fourth

The stage files are the paper's, by the owner's word of 2026-11-29, and the buffer-stock repository reads them as a
submodule. For a stage file to state mean one and the bounds, the paper's two stage files are rewritten once Bellman
reads the operations. The result's form does not write the shock's lowest value, which those files use for the
natural borrowing limit; the owner's answer of 17:31:15 is that the stage file declares it and Bellman checks it.
That repository's session runs on another machine, whose disk was full on the evening of 2026-12-03.

### The order the pins force

- **The three cannot merge at one instant.** The fork's CI and the buffer-stock repository's environments install
  Bellman from its public repository, at a commit. That repository receives commits only by an export of the
  development repository, which its maintainer runs, and which publishes everything on Bellman's main that day. An
  export writes new commits, so a pin on Bellman moves once after it in every case.
- **A commit of the fork's branch stays reachable** after the fork merges, since the fork merges by a merge commit.
  The buffer-stock repository can therefore pin the fork's branch before either merges.
- **So, where Bellman's change is in the merge:** the three are proven together beforehand, and then merged in a
  short window in this order: Bellman's pull request; the export; the fork's pin moved, and its merge; the paper's
  stage files; the buffer-stock repository's pins moved, its run of record, and its merge.
- **Before anything of Bellman's is public,** Bellman's session runs the fork's tests against its own branch, and
  the buffer-stock repository's session installs Bellman from a copy of that branch on its machine. A public branch
  of Bellman ahead of its main is possible with the export script, and would need the owner's word and the
  maintainer's agreement.

### What would show that the three work together

1. **Parity of the parse:** for every distribution of every parameter file, the core and Bellman give the same tree.
2. **Identity:** the core's identifier, numbers and hash equal what the request file carries, and, once Bellman
   reads the operations, what its forward record reports.
3. **Supports:** at each of the ontology's sample points, Bellman's closed-form support equals the ontology's. It is
   the one number Bellman computes about a distribution.
4. **Measures:** an evaluator of Bellman's definition in test code, against the ontology's measure at its sample
   points. A day, by Bellman's session's account, which does not yet know how hard a general evaluator is.
5. **The rerun:** every number equal to the run of record of 2026-12-03, and only hashes moved. The distributions
   are the same distributions, so a number that moves is a defect.
6. **Every suite's count** at the three branches' heads, and again at the merge commits, with CI passing on each
   main.

### What is the owner's to decide first

- **What the joint merge contains.** Either the parameter files alone, or also Bellman's reading of the operations
  and the paper's stage files. The recommendation is below.
- **`exp(D)` or `Exp(D)`.**
- **The names not yet surveyed:** `Standardized`, the point mass, the multivariate spellings.
- **The design put to Bellman's maintainer,** in Bellman's session: it is the path everything of Bellman's waits on,
  and its time is unknown.
- **Who builds Bellman's part,** and whether a public branch of Bellman ahead of its main is wanted.

### This session's recommendation: two merges

- **First, the parameter files,** as the owner agreed at 18:13:07. The fork's ontology and core, and the
  buffer-stock repository's parameter files, hashes, request files and rerun. Bellman's pull request then holds its
  pages on what Bellman states and its notes on names, and no change to its package.
  - It waits on nothing of Bellman's maintainer but those pages: neither pin on Bellman moves, and no export is
    needed.
  - The three are shown to work together by the parity of the parse against Bellman's public package, and by the
    rerun.
  - The stage files keep `TruncatedLogNormal`, and the buffer-stock repository keeps its translation.
- **Second, Bellman's reading of the operations and the paper's stage files.** The pins on Bellman move once, with
  a rerun. No hash of a parameter file moves, since the hash is over the identifier.
- **Why not one merge:** Bellman's part is the largest and the least known, and has not started. One merge would
  hold the buffer-stock repository's pull request open, with the rename and draft 8 in it, for as long as that
  takes.
- **What the first merge leaves open:** a parameter file would state mean one and the bounds while the Bellman
  statement it copies does not yet. That is so today; the second merge closes it.

Earlier that evening this session, and both of the others, leaned toward putting Bellman's reading inside the one
piece of work. With the sizes known, this session's recommendation is the owner's order of 18:13:07 unchanged.

## What the fork itself has on the wrong side of Bellman's line

The fork's own answer to the roll-call of that evening ([the plan](2026-12-03_bellmans-definitions-to-the-sessions.md)),
read in its main at 82aae8b:
- **A default bound of three standard deviations,** a number that neither a problem nor a method states: in
  `core/wg1core/laws.py`, which fills it in before hashing; in `conventions.md`; in `schemas/shock-laws.md` and its
  schema. No parameter file relies on it. It goes with the core's change.
- **Part of a distribution's meaning lives in the parameter files and not in the statement Bellman holds.** Mean one,
  and a standard deviation measured after truncation, are conditions the parameter files' names carry; the checker
  solves them for the stage file's free parameters (`schemas/shock-laws.md`, "Bellman-SYM counterparts"). The second
  merge closes it.
- **The jumpless truncated lognormal can be stated in a parameter file and in no stage file,** since Bellman has no
  form for it. A parameter file that states it is a copy of no Bellman statement.
- `apparatus.md` was searched for a default and for Bellman's terms, and not read line by line for this.

## Kept from the analysis of 17:50

Problems that arise only if Bellman itself reads a form with named arguments, which the owner set aside for a later
pull request: Bellman's rule for a call would change; its fourteen modules that read its table of distributions,
several by the outermost name; bounds in two units under one name. The experiment on the rule for a call is in
[the finding](../findings/2026-12-03_distributions-as-operations/README.md).
