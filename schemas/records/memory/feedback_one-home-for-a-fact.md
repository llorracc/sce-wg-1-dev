---
name: feedback_one-home-for-a-fact
description: "A fact recorded in one place is not written again in a second: point to it, or generate the copy and have a test compare the two (the owner's decision of 2026-12-23 at 16:11:47 in Bellman's session, checked on 2026-12-27)"
metadata:
  type: feedback
---

The owner wants one source for each fact. On 2026-12-23 at 16:11:47 a session had proposed to state a toolkit's release
in a second file, with a check that the two files agree. He turned it down: what is already recorded in one place is not
to be written in another.

**Why,** as the fork's session reads it: two statements of one fact drift apart, a reader cannot tell which one is
right, and a check that they agree is one more thing to keep.

**How to apply:**
- Before writing a version, a commit, a number or a rule into a file, look for where it is already recorded, and point
  there.
- Propose no check that two copies agree before asking whether the second copy is needed.
- Where a program has to read a copy, generate the copy from its source by a command, and have a test compare the two.
  The core's copy of the forms of the ontology of probability distributions is made so: `forms_from` writes it, and a
  test fails when it is not the ontology's.
- A record of a run is no second home for what was installed. It says what one run used, and it never changes.
- In these records, an index line points to a file and does not repeat what the file holds.

See [say what tests establish](feedback_say-what-tests-establish.md) and [[project_state]].
