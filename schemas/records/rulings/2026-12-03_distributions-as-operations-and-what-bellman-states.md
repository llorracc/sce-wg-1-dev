# Rulings of the afternoon and evening of 2026-12-03: distributions written as operations, and what Bellman states

Decisions recorded in substance, with the times of the owner's words from the transcript; his words themselves are
kept on the machine of the fork's session. They follow
[the rulings of the morning and early afternoon](2026-12-03_the-rename-first-and-four-repositories-in-step.md), whose
last entry is the memorial of 16:14. A word typed in another session is marked as reported. Nothing here was built
on the fork's main: what was built is on the shared branch, unpushed
([the plan](../plans/2026-12-03_distributions-as-operations.md)).

**Continued in** [the rulings of the night of 2026-12-03 and the morning of 2026-12-04](2026-12-03_two-merges-the-names-and-the-forks-part-pushed.md):
two merges, the names, and the fork's part pushed.

## Bellman kept in step, and one merge of the three branches

- **16:14:04, here, a question:** whether adding the multivariate distributions had changed what the ontology
  already held. Answered from the changelogs of drafts 7 and 8.
- **16:17:50, here: Bellman is updated as the ontology is updated,** so that when the ontology is ready he can ask
  the three sessions together to merge their branches named `cdc/harmonize-probability-distributions`.
  - **It revises his word of 15:56:50,** by which conflicts with the way Bellman reads distributions now waited until
    the ontology's design was settled. They are now worked on as the ontology changes, on Bellman's branch.
  - **It settles the open item of 16:00:48:** the shared branch in Bellman's development repository goes on.
  - **His word of 16:00:48 stands:** a change that would remove something Bellman needs is checked with Bellman's
    session first.
- **16:19:38, here: this session's recommendation on how to do that, taken.** A new draft of the ontology is built
  on the fork's shared branch and not on main. Bellman's session and the buffer-stock repository's session are told
  each commit. The buffer-stock repository takes its copies from the shared branch's commits. Bellman's session runs
  the fork's test of Bellman's spellings against Bellman's own branch at each draft, since the fork's CI can reach
  only Bellman's public repository.
- **16:21:15, here, a question:** whether the three branches could be merged together then, with everything working.
  Answered: not yet, and why ([the plan](../plans/2026-12-03_distributions-as-operations.md)).
- **16:25:07, here: three instructions.**
  - **The ontology gains the three things Bellman uses that draft 8 lacks:** the distribution of some coordinates of
    a joint normal given the others, one distribution applied over an index set, and a singular covariance matrix.
  - **Bellman's spellings for every distribution, the multivariate ones included, are drawn from the ontology.**
    Where the ontology's name differs from Bellman's, Bellman's changes.
  - **The jumpless truncated lognormal is added** to what Bellman reads.

## Names

- **16:29:08, here: a name follows the toolkits.** Where the packages and toolkits surveyed agree on what a
  distribution is called, or most of them do, that name is used. Said in correction of a sentence of this session's
  that claimed every package writes `MultivariateNormal`; 6 of the 13 surveyed do
  ([the rule](../memory/feedback_names-follow-the-toolkits.md), [defects](../defects.md)).
- **16:37:29, here: a new thing is named the way naming works elsewhere.** For the jumpless truncated lognormal and
  its member with mean one, that means operations applied to a base distribution, as most packages build a variant,
  and not one flat name.
- **18:27:35, here: Bellman's choices match the ontology, and the ontology matches the toolkits' practice.** Said in
  asking how the name of the exponential of a distribution should be reconciled with Bellman's function `exp`.
  Proposed in answer: `exp(D)`, the same word, since all nine toolkits read that day call it exp
  ([the finding](../findings/2026-12-03_distributions-as-operations/README.md)). **Not yet answered.**

## Distributions written as operations

- **16:42:44, here: operations, on condition** that Bellman's session and the buffer-stock repository's session were
  asked first whether it would cause problems. Both were asked at 16:43 and answered by 16:47.
- **16:48:47, here: this session's recommendation taken, with three adjustments.** A draft of the ontology with the
  operations, built on the shared branch and shown to him before any push; Bellman to read the operations on his
  word in Bellman's session, keeping today's names as deprecated spellings; the buffer-stock repository to adjust
  when it next moves its pins. The draft is draft 9, built at 17:00:03 (aab8977). Two parts of it were later
  withdrawn, as the entries below say.
- **17:16:19, here: one grammar for the parameter files and the stage files.**
- **17:18:27, here: the form he wanted,** a call that names the result's numbers:
  `MeanOne(Truncated(LogNormal(), bot=-3, top=3), sd_log=0.1)`. Bellman's grammar does not read it: named arguments
  and a call with no argument are refused by its parser.
- **17:24:20, here: a default for a bound left out,** below only. **Withdrawn at 18:13:07.**
- **17:31:15, here: yes to five questions, and a deeper analysis before anything is built.**
  - **The five:** bounds in standard deviations return to Bellman's language, which this session then read as
    reversing his ruling of 2026-10-20 (it does not: see what this supersedes, below); the
    meaning of a number that describes the result (settled differently at 18:13:07, below); the stage file declares
    the permanent shock's lowest value beside its distribution, and Bellman checks at calibration that the two
    agree; a point mass and a scaling operation for the income shock, named after a survey of packages; one spelling
    for each model, the core changing in one step and refusing today's names.
  - **The analysis asked:** whether these choices make deeper problems in Bellman or the buffer-stock repository,
    and whether another way would be better, more canonical or easier to use. He said a detailed plan for the three
    branches would likely follow. **That plan has not been asked for.**
- **17:56:04, here: the default's value,** three standard deviations below, and a question on what changing
  Bellman's rule for a call involves. **The default was withdrawn at 18:13:07.**
- **18:13:07, here: six decisions.**
  - **No defaults.** Bellman has nothing numerical built in; a default is a toolkit's or a comparison's. Every bound
    is written.
  - **The order of work:** the parameter files first. Whether Bellman's reading of the operations belongs inside the
    same work is not yet put to him ([the plan](../plans/2026-12-03_distributions-as-operations.md)).
  - **The meaning:** a number that describes the result is an operation on the distribution, a rescaling. It does
    not select a member of a family. The example's 0.1 is an example, not a number that appears anywhere but in a
    document.
  - **The hash** is taken over the ontology's identifier of the parameterization and its numbers, not over the
    spelling.
  - **A mean stated by name** would replace a scaling operation, once named arguments exist. Until then the
    operation is `MeanOne(D)`.
  - **The request files** carry each distribution's parsed tree and its identifier with its numbers.
  - **The grammar's change is a pull request of its own, later.** Everything is designed for now in Bellman's
    existing grammar, to be brought in line if the change is approved.
- **18:27:35, here: operations only, written as calls,** as this session's revised recommendation had it:
  `MeanOne(Exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))`, the exponential's name still open, as above.

## What Bellman states

- **18:38:20, here: this session did not have the boundary clear.** Bellman states completely and rigorously what
  the problem is, with nothing about how it is solved or simulated. A number may be part of the problem's
  definition, and a solution method then cannot change it. He asked that this session, Bellman's session and he
  confer until all three understood Bellman the same way.
- **18:52:11, here: the layers.** A purely abstract mathematical description; then the values of the mathematical
  parameters; then, apart from those, the choice of a solution method; then that method's settings.
  - He asked for a proposed change to Bellman's descriptions, pages and comments that would have made this session's
    question unnecessary.
  - A method and its settings can in principle be given before the parameter values.
  - Truncation is Bellman's.
  - The abstract layer states how the distribution of the states evolves; how it is simulated is chosen much later.
- **18:57:08, here: the conception.** For a model with a unique solution, every valid method, given ever larger
  computational resources, converges to the same solution. The most efficient method, given extreme resources,
  computes a reference solution, and a comparator measures the methods against it.
- **19:10:02, here: four answers.**
  - **Terminal values:** for a finite horizon they are a third part of the problem's statement; for an infinite
    horizon there are none.
  - **A comparator's parameter file** is only a copy of a Bellman statement and its parameterization.
  - **A statement in the instructions read by every session on every machine: yes, reversed at 19:28:56,** below.
  - **Bellman's session drafts the change to Bellman's pages,** for his word there, and the fork states the same at
    its next memorial ([the memory](../memory/project_what-bellman-states.md)).
- **19:28:01 and 19:28:56, here: no statement of what Bellman is in the instructions common to every project.** That
  is too specific for them. He had answered yes at 19:10:02 to a line that named the proposal by a label of this
  session's own, which he did not understand ([defects](../defects.md)). Nothing had been written there.
- **19:29:47, here: a better plan asked for,** for getting the improved definitions to the sessions that need them.
  Proposed at 19:33:07 ([the plan](../plans/2026-12-03_bellmans-definitions-to-the-sessions.md)).
- **19:31:51, here, a question:** whether a method and its settings come strictly after the parameter values.
  Answered from Bellman's pages and from Bellman's session's run: they can be given in any order.
- **19:45:33, here: memorialize and push.**
- **19:46:11, here: the paper's session can be reached.** This session's plan had listed the paper's repository as
  having no session on this machine. Its session runs on another machine and is reached by mail.
- **19:49:48, here: run the roll-call,** the plan's last part. Sent at 19:52 and 19:53, and answered by six
  sessions by 20:00:53 ([the plan](../plans/2026-12-03_bellmans-definitions-to-the-sessions.md)).
- **19:51:11, here: assess what remains** before the three repositories can each open a pull request that, merged
  together, work together. Assessed from both sessions' accounts and a reading of the three branches
  ([the plan](../plans/2026-12-03_distributions-as-operations.md)). This session recommends two merges, the
  parameter files first. **Not yet answered.**

**Reported from another session, and checked there by the relay check:** in the buffer-stock repository's session at
17:11:21, that its second option on readjusting a scale be sent here. It approved nothing in this repository.

**What it supersedes:**
- **His word of 15:56:50,** that conflicts with Bellman wait: revised at 16:17:50.
- **His ruling of 2026-10-19,** a bound left out being three standard deviations on each side: no default at all,
  by his word of 18:13:07. The core's default stays until the core changes.
- **His ruling of 2026-10-20,** which took bounds in standard deviations out of Bellman's language: **not reversed.**
  This file said until the seventh memorial that it was, at 17:31:15. His yes then was to bounds given by name in
  standard deviations, a form he withdrew at 18:13:07. In the design as built a truncation's bounds are in the
  draw's own units, as that ruling has them, and the paper's shocks truncate the standard normal, whose units are
  standard deviations. Bellman's session pointed it out on seeing the revised draft, at 22:19 on 2026-12-03.
- **His choice of 2026-12-02 of the names `LogNormalTruncatedMeanOne` and the like for the parameter files:** the
  parameter files are to be written in the stage files' grammar, as operations. The names stay until the core
  changes.
- **The joint plan's stage Bellman's names,** which waited on the ontology's design: Bellman is kept in step.

**What stays open,** as of the sixth memorial of 2026-12-03:
- **With the owner here:**
  - `exp(D)` or `Exp(D)`;
  - whether Bellman's reading of the operations is part of the three branches' work;
  - the detailed plan for the three branches, which he said he would likely ask for;
  - the rest of the plan for getting Bellman's definitions to the sessions;
  - whether draft 9, once revised, is pushed;
  - the comparator plan's three decisions, left by his word of 12:05:15 until the four repositories are in step;
  - the change of "law" to "distribution", in one pull request of its own, at a later date.
- **Between him and Bellman's maintainer:** where a finite-horizon problem's terminal values are supplied; the
  change to Bellman's rule for a call; a place in Bellman for the choice of a simulation method.
- **Waiting on his word that the fork has stabilized:** the working group's repository and the tag `v0.3.0`.
- **In the other sessions,** each on his word there: Bellman's pages; the lines each repository's session proposed
  for its standing rules; the buffer-stock repository's draft pull request; HARK's #1913 [changelog-heading], its
  fixes and its release.
