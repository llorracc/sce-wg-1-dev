---
name: feedback_advance-from-a-sync-point
description: "Before the next shared work advances, Bellman, the fork and the buffer-stock repository reach a recorded sync point, and each step moves it to the next the same way (the owner's words of 2026-12-10 at 21:09:23 in the buffer-stock repository's session, checked); the fork's row at the first, S0, is b9f577d; since 2026-12-23 each repository is prepared before the work goes on, and its results are merged together, Bellman's part first"
metadata:
  type: feedback
---

**The rule:** the three repositories' branches for the next shared work are brought to a sync point before any of
them advances. Each step then moves the sync point to the next the same way. The owner's decision, typed on
2026-12-10 at 21:09:23 in the buffer-stock repository's session and checked here: the three should each have a branch
fully in step and coordinated with the others before any of them advances. At 21:11:50 he had that session ask the fork
for its answer.

**A sync point:**
- each repository's branch is at a recorded commit, with nothing uncommitted on it;
- every reference between the repositories is at those commits, or named as a deliberate exception with its reason;
- each session's checks run against the others' commits, and each answers "in sync";
- one table, kept by Bellman's session, holds the rows, and each repository repeats its own row in its own records.

The buffer-stock repository's session proposed this form, and the three sessions agreed to it. He confirmed it as his
at 22:35:51 that night in Bellman's session (checked here), and by his plan in Bellman's records the first sync point
was reached that night (22:46:20, by that session's report).

**Since 2026-12-23, 00:26:52, preparation comes first and the merge is joint.** The three repositories are prepared to
work together before the next shared work goes on, and its results are merged together, once there is confidence that
they are right from what they rest on (the owner's decision in Bellman's session, checked here;
[the rulings](../rulings/2026-12-23_the-finished-branches-deleted-and-the-next-shared-work-held.md)).
A step had been taken in two repositories within hours of his yes to its plan, and he found that it had gone ahead too
soon. A sync point shows that the three agree on one state. It does not show that they are ready for a step, nor that
anything in them is right. So a yes to a plan starts nothing here by itself: ask first what each repository is to have
ready, this one included.

**The hold ended at 01:20:01 that night,** on his word in Bellman's session (checked here): the work was to be built, as
local commits, once the three sessions had agreed its order. At 09:30:18 he chose the order of the merges, Bellman's part
first and the other two after it
([the rulings](../rulings/2026-12-27_the-next-shared-work-goes-on-and-the-techniques-database.md)).

**On 2026-12-28 the three parts were merged,** Bellman's first, then the fork's
([the rulings](../rulings/2026-12-28_the-next-shared-work-merged-in-the-fork.md)), and the buffer-stock repository's
last, at 16:27:07 ([the journal](../journal/2026-12-29_session-record.md)).

**Why:** the work spans three repositories with pins between them. A step taken by one against another's moving
branch leaves the pins and the checks naming different states.

**How to apply,** at each step:
1. Record the fork's row in a finding: its commit, what stands uncommitted, its references and exceptions.
2. Run the fork's test of Bellman's reads against the commit of Bellman's row, from copies made by `git archive`.
3. Read the buffer-stock repository's references to the fork, read-only: its ontology copies' trees and its pins.
4. Answer "in sync" to both sessions, or say what differs.

The fork's public row names neither the next shared branch nor Bellman's development repository while that branch
stays on this machine.

The fork's row at S0, with its checks and exceptions: [the finding](../findings/2026-12-10_the-first-sync-point/README.md).
Related: [which branch a change goes on](feedback_which-branch-a-change-goes-on.md) and
[the shared branch](project_harmonize-branch.md).
