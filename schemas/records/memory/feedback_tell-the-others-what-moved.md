---
name: feedback_tell-the-others-what-moved
description: "After a push, a merge or a change of a pin, a session tells the sessions whose repositories depend on it what stands where, with the commit to name; and it asks itself whether it uses the others' latest (the owner, 2026-12-30)"
metadata:
  type: feedback
---

**The rule:** whoever pushes, merges or moves a pin tells the sessions of the repositories that depend on it
([the rulings](../rulings/2026-12-30_the-trials-on-main-and-how-a-comparison-counts.md), 13:57:04).

**Why:** the owner had found it hard to see to it that each repository's session knew of the others' latest work and
used it.

**How to apply:**
- Tell them right after the step, in one short message: the commit to name, what changes for them, and whether anything
  is asked.
- Say too when nothing changes for them. Then a pin can stay, and nobody has to find that out.
- Before a merge that others will pin, have them try that very commit. On 2026-12-30 three model repositories had done
  so before #61 [experiments] was merged, and one of them had found a fault that the core's own tests had not
  ([defects](../defects.md)).
- Before planning on another repository, look at where it stands now, and not at what a record or an older message says.

The recorded points at which all three agree are another thing:
[advance from a sync point](feedback_advance-from-a-sync-point.md).
