---
name: feedback_upstream-only-when-stable
description: "The work is done on the fork; the working group's repository gets it only once the fork has stabilized, as one pull request from the fork's main, on the owner's word; working-group merges and the version tag are not listed as waiting on him (2026-11-29)"
metadata:
  type: feedback
---

The owner does all the work on the fork, llorracc/sce-wg-1-dev, and wants it merged into the working group's
repository, econ-ark/sce-wg-1, only when things have stabilized on the fork (2026-11-29, 11:32:53).

**Why:** the fork keeps changing. Copies of fork pull requests opened in the working group's repository go stale as
the fork moves (the fork's #37 changed a schema description that the working group's #29 carried within hours), and
the people who read the work can read the fork: it is public, and the collaborator the copies of 2026-11-28 were opened
for has write access to it. Listing working-group merges and the version tag as waiting on him made them look like
decisions he owed.

**How to apply:**
- Fork pull requests are opened and merged on his word, as before. Nothing goes to the working group's repository per
  change.
- When he says the fork has stabilized, one pull request brings the working group's repository to the fork's main,
  with its main merged into the branch first, as before; the version and its tag follow it.
- Don't list working-group pull requests, their merges or the version tag among what waits on him; ask whether the fork
  has stabilized only when it matters, such as before the working group meets.
- Changing the state of a pull request in the working group's repository (opening, merging, closing, marking draft)
  still needs his word. The copies #28 and #29 were closed on his word on 2026-11-29.
- Supersedes, for later changes, the practice of 2026-11-16 and 17 of taking each fork change to the working group at
  once ([[feedback_upstream-series-tracks-main]]).

Related: [[project_state]], [[feedback_merge-commits-keep-pins]].
