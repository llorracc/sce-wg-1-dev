# Rulings of 2026-12-06 to 2026-12-10: approximations, draft 11, and the first merge in the fork

Decisions recorded in substance, with the times of the owner's words from the transcript; his words themselves are
kept on the machine of the fork's session. They follow
[the rulings of 2026-12-04 from 16:24](2026-12-04_draft-10-and-the-single-row-chain.md). A word typed in another
session is marked as reported, and as checked where the fork's session found it in that session's transcript.

## Approximations, 2026-12-06

- **16:58:54: an "approximates" relation is needed in the methods, not in the problem.** The problem states the true
  distribution of each shock, truncated lognormals in his example. The approximation is chosen with the method: an
  equiprobable discretization, or a two-sided jumpless continuous lognormal. How the expectation is taken, a sum over
  points or an integral, then follows from the approximation chosen and is not stated separately.
- **17:06:04: the two-sided jumpless lognormal added to the ontology,** as HARK defines it; **17:48:50: added to #49
  [pd-more-spellings] and pushed,** with a note to Bellman's session. Committed as d13a2d2 and pushed by 17:53
  ([the finding](../findings/2026-12-06_the-two-sided-jumpless-and-draft-11/README.md)).
- **17:56:58: the route this session proposed for where an approximation is chosen.** The adapter chooses, as now, and
  declares its choice in its toolkit's methods file, a Bellman methods file by the ruling of 2026-11-11. That file names
  the approximation in the ontology's spellings; Bellman parses and checks the entries and implements nothing; the core
  checks each declaration against what the toolkit used; the vocabulary grows only with what the toolkits use; an
  experiment that prescribes an approximation would be a decision of his of its own. He asked for the proposal of a
  spelling for the equiprobable discretization.
- **18:08:43, a correction:** this session had said that the two-sided jumpless with a shock's stated bounds converges
  to nothing by any setting. It does converge with a widening range, as its lower bound in levels goes to zero and its
  upper bound to infinity, to the untruncated lognormal ([defects](../defects.md)).
- **18:11:09: a truncation is part of the problem, and each approximation records what it converges to.** So a
  truncated distribution stated in a parameter file is the problem's distribution, not an approximation of another;
  the two-sided jumpless with a shock's stated bounds is not an approximation of that shock, and is stated as the
  problem when it is wanted.
- **18:12:53: yes to all eight points of the proposal, and draft 11 built:** `Equiprobable(D, n)`, the means over n
  intervals of equal probability, each of probability 1/n; HARK's and the adapters' choice of the mean, where dolo
  takes the median; arguments by position and no defaults; its identity the operation's, then the distribution's, then
  n; the limits recorded, `Equiprobable(D, n)` converging to D as n grows on the operation, and the jumpless families'
  limits as boundaries ([the finding](../findings/2026-12-06_the-two-sided-jumpless-and-draft-11/README.md)).
- **18:42:57, a question:** whether the ontology has the regular continuous truncated lognormal too. It has, since its
  early drafts, and it is the distribution the parameter files state.

## The ends of an approximation, 2026-12-07

- **10:35:28, reported from Bellman's session and checked: an approximation inherits the ends of the distribution it
  approximates, as information.** The ends belong to the true distribution; the approximation must make them known, for
  instance so that minimum human wealth can be computed by backward induction on the lowest values of the shocks.
  Draft 11 needs no change for it: an approximation's identity names the distribution approximated, whose lowest and
  highest values the ontology records. A sentence saying so in draft 11's README was offered and not asked for.

## Draft 11's pull request, 2026-12-08

- **21:57:25: commit, push and open draft 11's pull request against draft 10.** Committed as 6f39a7e, pushed and
  opened as #50 [pd-equiprobable], a draft into `pd-draft-10`, green on GitHub.

## Rulings received from Bellman's session, 2026-12-10

- **At 00:21 Bellman's session sent, on his choice there, his rulings of 9 and 10 December** on what Bellman states and
  what a toolkit, its stone and the ontology state. The message said that nothing of it goes into this public
  repository without his word in the fork's session, so their substance is kept on the session's machine
  ([deferred](../deferred.md)). They bear on where an approximation is named, and so on the route of 17:56:58 on
  2026-12-06.

## The first merge in the fork, 2026-12-10

- **18:13:03, reported from Bellman's session and checked: five of six questions answered yes.**
  - The condition of 2026-12-04 is met: Bellman's maintainer has merged Bellman's two pull requests of the first merge,
    which is the approval the first merge waited on.
  - The fork's #48 [pd-operations] merges now, alone; #49 [pd-more-spellings] and #50 [pd-equiprobable] stay out of
    it.
  - The buffer-stock repository's wording that follows his rulings of 9 and 10 December goes into its #5
    [harmonize-laws] before it merges.
  - The fork's branch for the next shared work stays on this machine for now.
  - The fork pushes its records and removes two old branches.
  - The sixth, on which branch the rest of the second merge goes, he asked to have explained better.
- **18:22:48, reported from Bellman's session and checked: the rest of the second merge goes on the next shared
  branch** of the three repositories, not on `cdc/harmonize-probability-distributions`: in the fork, draft 10; in the
  buffer-stock repository, its move to a newer Bellman with the paper's rewritten stage files, a rerun and a run of
  record. Bellman's part is done, by its session's account. Bellman's session read his rule of 2026-12-04, that changes
  about distributions go on the harmonize branch, as ended in all three repositories; his answer did not contradict
  that reading, which is put to him here to confirm.
- **18:23:31, here: merge #48, then memorialize and push, and delete the two branches.**
  - #48 merged at 18:25:50 by a merge commit, b9f577d, its tree #48's tested head ef7389f's, the session's link removed
    from the description first and kept out of the merge's message. CI passed on main: the core's tests, the
    ontologies' tests and the publishing job. The buffer-stock repository's pin 6cb39e5 is in main.
  - `cdc/harmonize-probability-distributions` kept at ef7389f, the base of #49.
  - `ontology-value-variable` removed: local only, all of it in main. `core-version-0.2.0` deleted on GitHub and
    locally, after a check that no model repository pins a commit found only on it; its head was merged in the working
    group's repository as its #27.
  - The fork's branch for the next shared work made locally from b9f577d; its name and subject are kept outside these
    records while it stays on this machine, where his answer of 18:13:03 keeps it for now, with no end set.
    (Corrected at the eleventh memorial: this line first gave an end, Bellman's side of that work made public, which
    was this session's recommendation, not his word; [defects](../defects.md).)
- **18:38:11, here, after the memorial: the rule of 2026-12-04 has ended for the fork.** Distribution work goes on the
  next shared branch with the rest of the second merge ([the rule](../memory/feedback_which-branch-a-change-goes-on.md)).

**What it supersedes:**
- **The ruling of 2026-12-04 at 16:32:11** that #49 merges into the shared branch once #48 has merged, and that draft 10
  reaches main with the second merge on that branch: draft 10 now goes with the rest of the second merge on the next
  shared branch.
- **The plan's line** that each shared branch takes its main back after the first merge and goes on to the second
  merge.
- **The rule of 2026-12-04** that changes about distributions go on `cdc/harmonize-probability-distributions`: ended for
  the fork on his word of 18:38:11, as Bellman's session had read his word of 18:22:48.

**What stays open,** as of the eleventh memorial, 2026-12-10:
- #49: the first step after the sync point below. Retargeted to the next shared branch once that branch is on GitHub,
  with #50 stacked on it; the core to 0.4.1 when #49 reaches a main.
- #50: a draft; its sentence on where an approximation is named, and the README sentence on inherited ends.
- The rulings of 9 and 10 December: their substance in these records on his word.

**Done since the tenth memorial:** in the buffer-stock repository, on his word there and by its session's report, #5
[harmonize-laws] merged at 19:25:24 (166bf0df8), and its copies of the ontology retaken at b9f577d for the sync point.

## A sync point before the next work, 2026-12-10

- **21:09:23, typed in the buffer-stock repository's session, checked here:** the three repositories (Bellman, this
  fork and the buffer-stock repository) each to have a branch fully in step and coordinated with the others before any
  of them advances. At 21:11:50 he had that session ask the fork for its answer. That session proposed the form of a
  sync point at 21:12, and the three sessions agreed to it
  ([the memory](../memory/feedback_advance-from-a-sync-point.md)).
- **21:14:52, typed there, found by the same check:** his answers to that session's proposals for its row. By its
  report it then pinned the core and took both ontology copies at the fork's b9f577d.
- **The fork's row at the first sync point, S0:** b9f577d, nothing uncommitted. #49 and #50 are the first step after
  S0, and the exceptions are named with their reasons
  ([the finding](../findings/2026-12-10_the-first-sync-point/README.md)). It needed no change to the fork's code.

- **22:35:51, typed in Bellman's session, checked here:**
  - the form of the sync point is his;
  - Bellman's branch for the next shared work goes to GitHub, in its development repository;
  - until things are settled, the buffer-stock models' Bellman files have one source, in the buffer-stock repository,
    and the paper's folder of them is a copy of it or links to it.
  The last leaves the fork as it is: nothing here reads those files, and the ruling of 2026-11-29 that the ontology of
  buffer-stock models stays in this fork stands. The buffer-stock repository carried it out that night (8721d99).
- **22:46:20, typed in Bellman's session, by its report:** the first sync point reached, by his plan there.
- **23:35:44, here: a standing instruction for the night,** put to him at his request of 23:33:14 in Bellman's session
  (checked here):
  - check each step of Bellman's work not yet public that Bellman's session sends, with the fork's test of Bellman's
    reads at b9f577d and a reading of the step's change for names the fork uses;
  - answer "unchanged" or "needs this change", and make no change a "needs this change" would call for;
  - record in these records only that a step was checked and the answer, keeping its content and commits on the
    session's machine;
  - memorialize and push after the last step;
  - leave #49, #50 and the fork's branch for the next shared work as they are.
  Four steps came that night; each was answered "unchanged" ([the journal](../journal/2026-12-11_session-record.md)).

**What it supersedes:** nothing; it adds a step before the next work moves.

**What stays open:** the first step from S0, as above. Bellman's row was recorded by its session on his word there at
22:24:13, by its report, so S0 is recorded in the three repositories.
