---
name: feedback_bellman-conflicts-wait
description: "Conflicts between the ontology and the way Bellman reads laws now are not fixed until the ontology's design is settled, and nothing in the fork waits on Bellman's names; but a change that would remove or narrow a law or an operation Bellman needs is checked with Bellman's session first (2026-12-03)"
metadata:
  type: feedback
---

Two words of the owner's on 2026-12-03 ([the rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md)):
- **15:56:50:** conflicts between the ontology of probability distributions and the way Bellman reads laws now are not
  fixed until the ontology's design is settled. He said it in answer to an explanation of a Bellman spelling the
  ontology does not record, a chain's kernel whose first argument is the one row the previous state selects; that
  proposal was dropped.
- **16:00:48:** Bellman's session is still checked with, so that no change removes from the ontology an operation
  Bellman needs.

**Why:** the ontology's design is not yet settled, so a change made now to match Bellman would be made against a
design that is still moving (this session's reading). What Bellman needs must stay expressible in it all the same.

**How to apply:**
- A conflict with the way Bellman reads laws now is noted, in the deferred list or the joint plan, and not proposed
  as a change. The ontology's design is not argued for or against by what Bellman does now.
- Before proposing a change that removes or narrows a law, an operator, a chart or a property, ask Bellman's session
  whether Bellman needs it, and say in the proposal what it answered.
- The `bellman-sym` written forms stay as the record of what Bellman's public package reads at d0aef6b. The test of
  Bellman's spellings stays at that pin, with no upkeep against Bellman's exports; its two assertions about Bellman's
  behavior no longer call for a move of the pin.
- Nothing in the fork waits on Bellman's names: the joint plan's stage Bellman's names and the deferred items that
  waited on them wait instead on the ontology's design being settled.
