---
name: feedback_state-where-an-iteration-starts
description: "A stationary solution found by iteration says where its iteration began: at a whole solution, from which the iteration converges, named as a setting; which starts will do belongs to the definition of the model (the owner's rulings of 2026-12-31)"
metadata:
  type: feedback
---

**The rule,** in substance ([the rulings](../rulings/2027-01-01_names-for-starts-grids-and-targets.md)):
- Every solution that is computed by iteration has a starting point, which stands in for the last period.
- The start is a whole solution of some kind: one period's rule, with the values and marginal values that go with it. A
  rule alone is not enough, and neither is a list of numbers.
- The iteration has to converge from it. Which starts do so is a property of the model, and belongs to its definition.
- Which one a run used is a setting, and is stated with the others.

**Why,** as this session reads it: an iteration stops at a tolerance, so what it gives depends on where it began, and
the toolkits begin in different places. HARK's own start is the solution of the last period. dolo's is to consume the
same at every state, which solves no period
([`practice.md`](https://github.com/llorracc/sce-wg-1-dev/blob/main/ontologies/numerical-techniques/practice.md)).

**How to apply:**
- The words are in the database of numerical techniques: the starting point, a role (NT_0000020); the starting solution,
  an object (NT_0000021); and `start`, an argument of iteration to a tolerance (NT_0000017).
- Of each stored solution ask where its iteration began. Where its settings don't say, say that they don't.
- Before calling two toolkits' answers the same, see that both iterations converged, each from its own start.
- Which starts will do is stated for one only, the last period of a finite horizon (BSM_0000093). The rest waits for a
  text of its own ([the deferred list](../deferred.md)).
