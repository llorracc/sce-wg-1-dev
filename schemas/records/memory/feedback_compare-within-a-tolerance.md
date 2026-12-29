---
name: feedback_compare-within-a-tolerance
description: "Two computed numbers are compared to within a stated tolerance, never by rounding both and asking that they be equal: one number can lie where the last figure kept turns over (from a test that failed on GitHub on 2026-12-29)"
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

**How to apply:**
- Compare numbers to within a tolerance, relative and absolute, and say which. In the core's tests, `unlike` in
  `core/tests/test_trellis_theory.py` does it for whole answers, to within a millionth.
- "The same numbers" on another machine, or after a change that only reorders a sum, asks for a tolerance too. Equal
  digests show that nothing changed. A digest that differs can't tell a change of rounding from a change of the answer.
- Check a tolerance by planting a mistake that it must still find.

Repaired before the merge of #58 [nodes-and-images], by 7990bc9 ([defects](../defects.md)).
