---
name: feedback_default-stones
description: "Bellman keeps each toolkit's default Rosetta Stone, and a model's repository can keep its own augmentation of it; a stone is rosetta/<toolkit>.yaml, entries for the ontologies' terms, from which a program writes its page; no stone is a default before a reader who has seen no adapter has built one from it; adapters, executors and settings stay with the model's repository; the word is 'stone', never 'card' (the owner, 2026-12-29)"
metadata:
  type: feedback
---

**The rule stands on main,** in `rosetta/README.md`, `apparatus.md` and `vocabulary.md`, by
[#59 [default-stones]](https://github.com/llorracc/sce-wg-1-dev/pull/59) and
[#60 [form-of-a-stone]](https://github.com/llorracc/sce-wg-1-dev/pull/60). The decisions behind it are in
[the rulings](../rulings/2026-12-29_default-stones-and-the-trials-branch.md).

**Why:** the owner wants each toolkit's stone to grow as models are solved with it, so that the next comparison starts
from more. What belongs to one comparison stays with that comparison.

**How to apply:**
- Never write that the stones live in Bellman, which he corrected as an overstatement. Its stone of a toolkit is the
  *default* one, and a comparator's own is an *augmentation* of it. Where Bellman has no stone of a toolkit, a model's
  repository writes the first.
- Write "stone", never "card", and "entry" for what a stone says of one term.
- Keep stones in a folder `rosetta/`, under the same file names, in Bellman and in a model's repository, with the
  toolkit's name as one lowercase word. `<toolkit>.yaml` is the source. Never edit `<toolkit>.md`, which a program
  writes from it.
- Call no stone a default before its test has passed: a reader who has seen no adapter builds one from it, and the
  results pass the checks. That an experiment used an entry doesn't show what the entry says.
- The hand-written stones of the buffer-stock repository are older than this form, and are still to be put into it.
