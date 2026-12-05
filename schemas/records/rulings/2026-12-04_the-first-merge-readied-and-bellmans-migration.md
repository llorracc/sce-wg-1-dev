# Rulings of 2026-12-04 from 07:16: the first merge readied, and Bellman's migration

Decisions recorded in substance, with the times of the owner's words from the transcript; his words themselves are
kept on the machine of the fork's session. They follow
[the rulings of the night and the morning](2026-12-03_two-merges-the-names-and-the-forks-part-pushed.md). A word typed
in another session is marked as reported, and as checked where the fork's session found it in that session's
transcript.

## What Bellman states

- **07:17:44, reported from the chain's session and checked: an initial distribution is part of the problem's
  statement for a finite horizon, and not for an infinite one, as with terminal values.** With his word of 19:10:02 on
  2026-12-03: a finite-horizon problem states its terminal values and its initial distribution; an
  infinite-horizon problem states neither ([the memory](../memory/project_what-bellman-states.md)).
- **13:37:33, reported from the Aiyagari session and checked: Aiyagari's problem is the AR(1) income process, and
  the seven-state chain is its discretization.** So the chain, its points and its bound are a method and that
  method's settings, and the process's persistence and spread are the problem's parameters. It is a worked case of
  the line between the problem and a method.

## Which branch a change goes on

- **07:44:44, 07:46:31 and 07:49:01, reported from Bellman's session; the second checked.**
  - Anything directly related to probability distributions goes on the branch named
    `cdc/harmonize-probability-distributions`.
  - For anything with no apparent relation to them, the session asks him whether it goes on that branch or is a
    pull request to main, and does not choose.
  - His first answer, at 07:44:44, had been read by Bellman's session as "other changes go on a branch of their
    own", and this session repeated that reading to him before his correction came ([defects](../defects.md)).
  - At 07:49:01 he had Bellman's change to its pages split: the part about distributions onto Bellman's shared
    branch, the rest a pull request to Bellman's main ([the memory](../memory/feedback_which-branch-a-change-goes-on.md)).
- **07:59:41, here, a question:** whether the rest is now on the shared branch. Answered: only the part about
  distributions, as he had asked at 07:49:01.

## The first merge readied

- **08:01:37, here, a question:** whether the three shared branches agree. Answered: not yet. The buffer-stock
  repository was a step behind the fork, and Bellman's page on names behind the names taken; both were known and
  waited on his word in each session. Two of his rulings of the morning had not reached the buffer-stock repository's
  session, and were sent to it.
- **Reported from the buffer-stock repository's session:** at 08:04:28 its recommendations for the move to the core's
  0.4.0 taken; at 10:15:07 its push. Its run of record followed, and its pull request was retitled for the first
  merge.
- **Reported from Bellman's session:** at 07:37:43 its pull request for the pages opened, then split at 07:49:01; at
  08:31:33 "go ahead" to three things, among them that Bellman's first cut comes without the jumpless form and the
  note that puts the design to its maintainer, which this session checked before he read it.
- **10:16:15 and 10:16:21, here:** he had done the buffer-stock repository's push, and he asked for the fork's pull
  request, ready for review. Opened at 10:17:52 as #48 [pd-operations].
- **10:19:59, here: he will not merge until Bellman's maintainer approves.** He asked whether CI had passed on every
  pull request, what he does when the approvals come, and whether the three are ready and checked so that the joint
  merge breaks nothing. Answered: one job of #48 had failed, on a check of this session's that could not pass on
  another machine ([defects](../defects.md)); the fix; and the merge, by a merge commit, in an order
  ([the plan](../plans/2026-12-03_the-two-merges.md)).
- **10:56:32, here: push** of the fix, ef7389f. CI on #48 has been green since.
- **10:56:57, here, a question:** why #47 should not be merged, and whether it should be a pull request at all.
  - #47 was opened that morning by a collaborator, from `records` into `main`.
  - Answered: it would merge cleanly and put the records into main, against his ruling of 2026-11-14 that they be
    kept apart, and it would delete 40 files of main.
  - Recommended: close it, with a comment asking what was wanted. **Not yet answered.**
- **13:58:20, here, a question:** whether the tests had finished. Answered: every pull request of the three
  repositories green.

## Bellman's migration

- **13:57:54, here: the chain's session asked to evaluate** what its repository needs for the new way of writing
  distributions. Its answer: nothing in the first merge. In the second, one real break: if Bellman stops reading a
  mixture's bare number, its copy of Bellman's buffer-stock application is refused.
- **14:19:53, here, a question:** whether there is an easy fix. Answered: Bellman keeps reading today's spellings
  beside the new ones, a mixture's bare number and a zero spread included; and the chain enforces its pin of Bellman.
- **14:22:53, here: both passed on, and Bellman's spellings migrated to the ontology's, gently and persistently,** with
  a note and a repeating nudge recorded. Asked whether anything else is needed in the fork: nothing; the ontology
  already holds the spellings Bellman migrates to ([the memory](../memory/feedback_bellman-kept-in-step.md),
  [the nudge](../findings/2026-12-04_bellmans-spellings-against-the-ontology/README.md)).
- **14:43:41, here: memorialize.**

**Continued in** [the rulings from 16:24](2026-12-04_draft-10-and-the-single-row-chain.md).

**What it supersedes:**
- **The plan's account of Bellman's pages** as a patch not yet committed: a paragraph on Bellman's shared branch, and
  a pull request to Bellman's main.
- **The open question whether Bellman's first cut reads the jumpless form:** it does not.

**What stays open,** as of the eighth memorial, 2026-12-04:
- **Bellman's maintainer's approval,** which every merge of the first merge waits on, by his word of 10:19:59.
- **With the owner here:** #47; the merges, after that approval.
- **In other sessions, on his word there:** the chain's pin of Bellman; whether the buffer-stock repository retakes
  the fork's ef7389f; Bellman's note to its maintainer and its open points, among them whether today's spellings
  stay readable.
