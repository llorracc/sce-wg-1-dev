---
name: feedback_default-stones
description: "Bellman keeps each toolkit's default Rosetta Stone, and a model's repository can keep its own augmentation of it; adapters, executors and settings stay with the model's repository; the word is 'stone', never 'card' (the owner, 2026-12-29)"
metadata:
  type: feedback
---

**The rule stands on main,** in `apparatus.md`, "The toolkits' Rosetta Stones", and in `rosetta/README.md`, by
[#59 [default-stones]](https://github.com/llorracc/sce-wg-1-dev/pull/59). The decisions behind it are in
[the rulings](../rulings/2026-12-29_default-stones-and-the-trials-branch.md).

**Why:** the owner wants each toolkit's stone to grow as models are solved with it, so that the next comparison starts
from more. What belongs to one comparison stays with that comparison.

**How to apply:**
- Never write that the stones live in Bellman, which he corrected as an overstatement. Its stone of a toolkit is the
  *default* one, and a comparator's own is an *augmentation* of it. Where Bellman has no stone of a toolkit, a model's
  repository writes the first.
- Write "stone", never "card", and "entry" for one of a stone's statements. Three documents on main still have the old
  word ([the deferred list](../deferred.md)).
- Keep stones in a folder `rosetta/`, under the same file names, in Bellman and in a model's repository. Of a stone's
  page and its file for programs, only one is written by hand. Which one is open.
