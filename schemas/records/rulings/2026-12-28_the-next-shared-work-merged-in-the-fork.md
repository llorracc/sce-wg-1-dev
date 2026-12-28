# Rulings of 2026-12-28: the next shared work merged in the fork

The owner's decisions, in substance and by time (EST), typed in this session unless it says otherwise. His words are
kept outside this public repository.

## Both pull requests merged

**14:20:48.** In answer to one question that named each branch and commit, he approved publishing and merging two pull
requests, in this order:
1. [#55 [adapters-executors]](https://github.com/llorracc/sce-wg-1-dev/pull/55) at c280979: runs of trellis folders, a
   check of them against the theory, and the repairs of three faults of the core.
2. [#56 [numerical-techniques]](https://github.com/llorracc/sce-wg-1-dev/pull/56): the database of numerical techniques,
   draft 6, at 5588b72 and one commit more, a GitHub job for the database's tests. The question named that change under
   `.github/`, so his yes covers it.

The question also said what had not been run: the buffer-stock comparison's full test, which by his order of 2026-12-23
comes once all three parts are merged.

**Of the three parts he put in order on 2026-12-23 at 09:30:18, two are merged:** Bellman's, on 2026-12-28 at 13:54:35,
and the fork's. The buffer-stock repository's comes last, on his word in its session.

## What is public with the merge

The design of the next shared work was kept outside these records until now. It stands in main's documents, and these
records point there and do not repeat it:
- **Who makes which choice.** His decisions of 9 to 27 December 2026 on this are listed in
  [the README of the database of numerical techniques](https://github.com/llorracc/sce-wg-1-dev/blob/main/ontologies/numerical-techniques/README.md),
  "The rules this database serves", in the wording he approved on 2026-12-27 at 22:31:45
  ([the rule in short](../memory/feedback_the-adapter-makes-the-choices.md)).
- **What an adapter and an executor are:** [`vocabulary.md`](https://github.com/llorracc/sce-wg-1-dev/blob/main/vocabulary.md).
  The question showed him what the entry on the executor now says: one's own solution code can be one.
- **What a run of a trellis folder is, and what its record holds:**
  [`schemas/execution-record.md`](https://github.com/llorracc/sce-wg-1-dev/blob/main/schemas/execution-record.md).
- **The check against the theory:** [`schemas/theory-check.md`](https://github.com/llorracc/sce-wg-1-dev/blob/main/schemas/theory-check.md).
  By his choice of 2026-12-23 at 09:34:13, in Bellman's session, a trellis folder can ask for it, the core makes it, and
  the answer is kept in the run's record. The distance from the true solution is reported and not judged.

The form of a run's record is provisional, as its document says.

## Bellman's unpublished version for now

**14:42:48, typed in Bellman's session and checked here.** He asked whether the fork and the buffer-stock repository can
use Bellman's unpublished version in place of its public one for now, and go back to the public one when all the work is
ready to go upstream. Bellman's session puts its next public export off until then, and what the fork was to do after
that export waits with it ([the deferred list](../deferred.md)).

He asked a question, and approved no change here. The fork needs none
([the journal](../journal/2026-12-28_session-record.md), "After the eighteenth memorial").

## A sentence in the core's README

**15:05:20.** He approved adding one sentence to `core/README.md` on main, by a small pull request to be merged once its
checks passed: `trellis-solve`, `trellis-simulate` and `trellis-status` need a version of Bellman that is not public
yet. Done by [#57 [unreleased-bellman]](https://github.com/llorracc/sce-wg-1-dev/pull/57), merged at 15:16:13.

## What stays outside, and what is open

- His rulings of 9 to 15 December that the documents above do not hold stay outside these records until he says.
- What follows from the merge, and what waits, is in [the deferred list](../deferred.md).
