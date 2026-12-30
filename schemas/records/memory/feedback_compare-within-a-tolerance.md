---
name: feedback_compare-within-a-tolerance
description: "Two computed numbers are compared to within a stated tolerance, never by rounding both and asking that they be equal: one number can lie where the last figure kept turns over (from a test that failed on GitHub on 2026-12-29); a stored run comes back byte for byte only with the number of threads it had, and not from every toolkit"
metadata:
  type: feedback
---

A test of the core rounded two answers to seven figures and asked that they be equal. It passed on the session's
machine, and on GitHub with Python 3.11. With Python 3.13 it failed on GitHub, on one number: 0.0001938959 from one
answer and 0.0001938958 from the other. Both were right. They held the same nodes in another order, so their sums were
rounded otherwise, and the number itself, 0.00019389584972, lies 1.4 parts in a billion from where its seventh figure
turns over.

**What was measured then:** the same nodes were given in 400 orders. That one figure changed in 123 of them, no other
figure changed in any, and no number moved by more than 3 parts in a billion.

**Why it matters:** no number of figures makes such a test safe, since some number can always lie at an edge. A failure
of that kind looks like a fault of the code. It costs a search, and a rerun can hide it again.

**A second cause, the number of threads.** In a trial on the same day a stored simulation was made again by the same
program from the same file. With the two threads that the stored run had had, its result came back byte for byte. With
one, or with all that the machine has, other last digits came back.

**A third, a random start.** HARK's `find_steady_state` calls SciPy's `eigs` without a starting vector, which SciPy then
draws at random (`HARK/simulator.py`, read on its main on 2026-12-29). A population found that way can differ in its
last digits from one run to the next.

**A fourth, the processor.** On 2026-12-30 a stored run was made again on GitHub's machines, by the same program with
the same number of threads. One number of its result, a slope, came back with another last digit.

**How to apply:**
- Compare numbers to within a tolerance, relative and absolute, and say which. In the core's tests, `unlike` in
  `core/tests/test_trellis_theory.py` does it for whole answers, to within a millionth.
- "The same numbers" on another machine, or after a change that only reorders a sum, asks for a tolerance too. Equal
  digests show that nothing changed. A digest that differs can't tell a change of rounding from a change of the answer.
- Check a tolerance by planting a mistake that it must still find.
- To make a stored run again, give it the number of threads that its record names. Equal bytes can be asked for only
  then, and not of every toolkit.
- Hold a number that stands by itself to the same tolerance as those in a list. Until 2026-12-30 the core asked for its
  last digit, and refused a run that was right ([defects](../defects.md)).
- So a stored run counts as brought back when its numbers agree with the stored ones within the tolerance of its own
  test of convergence. Say each time whether the bytes are the same too (the owner, 2026-12-29, 21:35:48;
  [the rulings](../rulings/2026-12-29_default-stones-and-the-trials-branch.md)).

Repaired before the merge of #58 [nodes-and-images], by 7990bc9 ([defects](../defects.md)).
