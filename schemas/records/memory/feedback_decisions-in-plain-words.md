---
name: feedback_decisions-in-plain-words
description: "Put a decision to the owner in plain words that say what would be written and where, never under a label this session made up; and a project's facts go in that project's repository and the repositories that build on it, never in instructions common to every project (2026-12-03)"
metadata:
  type: feedback
---

On 2026-12-03 at 19:10:02 the owner answered yes to a one-line decision that named a proposal by a label of this
session's own. At 19:28:01 he asked what the label meant, and at 19:28:56 he reversed the yes: a statement of what
Bellman is does not belong in the instructions that every session on every machine reads, because it is too specific
for them ([the rulings](../rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md),
[defects](../defects.md)). Nothing had been written there.

**Why:** a yes to words he did not understand is no decision, and it cost a reversal. The proposal itself was wrong
too: it put one project's facts where every unrelated project would read them.

**How to apply:**
- State each decision as what would be done, in which file or repository, and what it changes for him. A reader who
  has seen nothing else must be able to answer it.
- Never name a proposal by a term coined in the session, in a list of decisions or anywhere else he is asked to
  choose.
- A project's facts go in its own repository, with a pointer from each repository that builds on it
  ([the plan](../plans/2026-12-03_bellmans-definitions-to-the-sessions.md)).
