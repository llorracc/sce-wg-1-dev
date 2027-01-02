---
name: feedback_what-judges-two-solutions
description: "Two solutions of one model are judged at the target where the model has one, and by the population's aggregates where it has none, each toolkit's answer being the limit of its own refinements; the largest difference between two rules is printed for diagnosis and judges nothing (the owner's rule of 2026-12-20 and his choice of 2026-12-29)"
metadata:
  type: feedback
---

**The rule,** in substance ([the rulings](../rulings/2026-12-29_two-repairs-merged-and-what-judges-two-solutions.md)):
- **The model has a target:** compare the assets with which a household enters a period and expects to end it. Since
  2027-01-01 they have a name, the target at arrival (BSM_0000254), beside the three targets of the paper on
  buffer-stock saving. They are found from the solution and the stated distributions of the shocks, with no simulation.
- **It has none,** as Aiyagari's household has none: compare the population's aggregates, the mean of assets at given
  prices, and the equilibrium's price where there is one.
- **What is compared is each toolkit's limit,** read from a ladder of its own refinements, the same solution at finer
  and finer settings, with an error estimate from how steadily the ladder converges. Two solutions are the same answer
  when their limits agree within those estimates. A ladder that doesn't converge steadily gives no verdict.
- **How far two rules differ point by point** is printed for diagnosis and judges nothing.

**Why,** as he gave it on 2026-12-20: the largest difference between two rules depends on where the gridpoints are and
on how the shocks are discretized.

**How to apply:**
- Never report that two toolkits disagree, or agree, on the strength of a largest pointwise difference.
- Run each toolkit at three refinements or more before giving a verdict. That number is the session's proposal, which
  main has as a trial: with two, nothing shows whether the steps shrink.
- Where the true solution is known exactly, as for a household with perfect foresight, set each solution beside it, and
  ask no ladder. That too is the session's proposal, which main has as a trial.
- One program finds the population for every toolkit's rule, on the same points. The points of a simulation can cost
  more than the choice of toolkit does. What the program's own points cost is taken off the mean since 2026-12-30
  ([the finding](../findings/2026-12-30_what-points-cost-a-mean/README.md)).
- Each household counts once ([the rule](feedback_each-household-counts-once.md)).
- Agreement is not correctness. In a trial on 2026-12-29 three toolkits agreed on a wrong answer, since the mistake was
  in a file that all their adapters shared. Set beside them a solution that no toolkit made, from the model's own
  statement or from theory ([say what tests establish](feedback_say-what-tests-establish.md)).
- What this rule judges is whether answers are the same. How accurate one of them is, is another question
  ([the plan](../plans/2026-11-29_accuracy-measures-and-krusell-smith.md)).
