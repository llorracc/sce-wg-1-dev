---
name: feedback_approximations-with-the-method
description: "An approximation of a distribution is chosen with the method, never stated as the problem; a truncation is part of the problem; each approximation records what it converges to and inherits the ends of the distribution it approximates (2026-12-06, 2026-12-07)"
metadata:
  type: feedback
---

The owner's rulings of 2026-12-06 here, and of 2026-12-07 in Bellman's session (checked)
([the rulings](../rulings/2026-12-06_approximations-draft-11-and-the-first-merge-in-the-fork.md)):
- **The problem states the true distribution** of each shock. An approximation of it, an equiprobable discretization or
  a continuous stand-in, is chosen with the method, and how the expectation is taken follows from the approximation.
- **A truncation is part of the problem.** A truncated distribution in a parameter file is the problem's own, not an
  approximation of an untruncated one. A distribution with a shock's stated bounds is not an approximation of that
  shock.
- **Each approximation records what it converges to:** `Equiprobable(D, n)` converges to D as n grows; the jumpless
  distributions converge to the untruncated lognormal as their range widens.
- **An approximation inherits the ends of the distribution it approximates,** as information that a toolkit's code
  reads, for instance to compute minimum human wealth by backward induction on the shocks' lowest values.

**Why:** a comparison must separate what the model is from how a toolkit computes it; his rulings on Aiyagari's chain
(2026-12-04) and on the reference solution (2026-11-04) draw the same line.

**How to apply:**
- In the ontology, an approximation is an operation on a distribution, with its limit recorded and its identity naming
  the distribution approximated (draft 11, #50 [pd-equiprobable]).
- Where an approximation is named, for a run of a trellis folder: in what the adapter attaches, and in no file of the
  model ([the adapter makes the choices](feedback_the-adapter-makes-the-choices.md), on main since 2026-12-28). In an
  experiment, a level's suggestion may name it, and the files a run leaves say what was used.
- Say whether a statement holds for a stated truncated distribution or for an untruncated one; a sentence that held
  only for the first was put to him as general on 2026-12-06 ([defects](../defects.md)).
