---
name: feedback_say-what-tests-establish
description: "When reporting that tests pass, say what they check; the ontology's tests solve no model, and a bare count read as if they did"
metadata:
  type: feedback
---

On 2026-11-01 at 09:15:34 the owner asked whether the ontology's "46 tests that pass" meant the model had been solved
under 46 configurations, each to convergence. They meant nothing of the kind. They check the ontology's consistency, its
agreement with the schemas' checker, closed forms, and implications among conditions on sampled parameters. None solves
a model.

**Why:** in this project, "tests pass" most naturally means solutions computed and verified, as the results files and the
checker's verification do. A bare count invites that reading, and it overstates what is known about solutions.

**How to apply:**
- Report a test count with one clause on what the tests check. Say plainly when no model was solved.
- Keep the distinction the ontology keeps: a result about solutions carries its source (proved, cited, stated, deduced)
  and is untested unless a results file checks it.
- Report what the code under test does only from a step that ran it. On 2026-12-20 a commit message said that one of
  Bellman's commits calibrated a family it does not know, as though a later one did not. That was inferred from a test's
  helper, which returned before it calibrated; run through every step, all the commits did the same
  ([the defect](../defects.md)). When two versions are contrasted, run the same steps on both.

See [[project_state]].
