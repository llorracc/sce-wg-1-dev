---
name: feedback_say-what-tests-establish
description: "When reporting that tests pass, say what they check; the ontology's tests solve no model, and a bare count read as if they did; matching outputs show that programs agree, not that a result is right (2026-12-23); tests show only what they ask (2026-12-27); toolkits that share a file share its mistakes (2026-12-29); a reader with no part in the work finds what its author's planted mistakes do not (2026-12-30)"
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
- Matching outputs show that two programs agree, which they also do when both are wrong in the same way. On 2026-12-23
  the owner decided that the next shared work's results are merged once there is confidence in what they rest on, not
  only on tests that see the programs from outside
  ([the rulings](../rulings/2026-12-23_the-finished-branches-deleted-and-the-next-shared-work-held.md)).
  Minutes before, the fork's session had called two repositories ready for that work on passing tests and files that
  came out the same.
- So when saying that a result is right, name what it rests on: a published result that gives its formula, a derivation,
  or an algorithm's published steps followed in the code. The ontology of buffer-stock models records the first kind,
  with sources, for the limits of the marginal propensity to consume, for human wealth and for the targets. What counts
  for the next shared work is the owner's to say; this list is the session's reading.
- Tests show only what they ask. On 2026-12-27 a new draft of the database of numerical techniques was tried and every
  test passed, although the core's check of a technique's values refused two of the draft's own and took a malformed
  one. No test had asked. When a table that a check reads gains values, try the new ones by hand, right and malformed,
  and add a test for each before saying that the two agree.
- Toolkits that read one file share its mistakes. In a trial on 2026-12-29 two probabilities were exchanged in a file
  that the adapters of three toolkits shared. The three agreed, and all were wrong. A solution made without that file,
  from the model's own statement, showed it ([what judges two solutions](feedback_what-judges-two-solutions.md)).
- Mistakes that an author plants test what the author has thought of. On 2026-12-30 all of 40 planted in a new check had
  been noticed in the end. Within two hours a reader with no part in the work showed that wrong results passed it and
  right ones failed ([defects](../defects.md)). Before others rely on a new check, have its argument read by somebody
  who isn't told where it may be weak, and who can try it on copies.

See [[project_state]].
