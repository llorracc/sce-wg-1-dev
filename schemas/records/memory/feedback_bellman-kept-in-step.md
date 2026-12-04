---
name: feedback_bellman-kept-in-step
description: "Bellman is updated as the ontology of probability distributions is updated, on the three branches named cdc/harmonize-probability-distributions, which merge together when the ontology is ready (2026-12-03 16:17:50, revising 15:56:50); a change that would remove or narrow something Bellman needs is checked with Bellman's session first"
metadata:
  type: feedback
---

Three words of the owner's on 2026-12-03
([the earlier rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md),
[the later ones](../rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md)):
- **15:56:50:** conflicts between the ontology and the way Bellman reads distributions now are not fixed until the
  ontology's design is settled. **Revised at 16:17:50.**
- **16:00:48:** Bellman's session is still checked with, so that no change removes from the ontology an operation
  Bellman needs. **This stands.**
- **16:17:50:** Bellman is updated as the ontology is updated, so that when the ontology is ready he can ask the
  three sessions together to merge their branches.

**Why:** a joint merge works only if each branch has been tested against the others' as they change (this session's
reading). Leaving Bellman until the end would leave the largest part untested until the day of the merge.

**How to apply:**
- A new draft of the ontology is built on the fork's shared branch, not on main, and Bellman's session and the
  buffer-stock repository's session are told each commit.
- Before proposing a change that removes or narrows a distribution, an operator, a parameterization or a property,
  ask Bellman's session whether Bellman needs it, and say in the proposal what it answered.
- The fork's CI can reach only Bellman's public repository. Until Bellman's change is public, Bellman's session runs
  the fork's test of Bellman's spellings against Bellman's own branch, and the fork's test stays at its public pin.
- What Bellman does on its branch is the owner's word in Bellman's session, and its maintainer's agreement. Nothing
  said here approves it.
- Bellman's design is not a constraint on the ontology's: Bellman's names follow the ontology's
  ([the rule on names](feedback_names-follow-the-toolkits.md)).
