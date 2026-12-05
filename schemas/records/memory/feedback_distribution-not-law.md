---
name: feedback_distribution-not-law
description: "Write \"distribution\" for a probability distribution, never \"law\"; \"law of motion\", a transition equation, stays; the fork's documents and names that say \"law\" are changed later, in one pull request of its own (2026-12-03)"
metadata:
  type: feedback
---

On 2026-12-03 the owner said, at 16:08:13, that he strongly dislikes "law" used to mean a probability distribution,
and asked, at 16:11:45, that "distribution" be used in its place. The change to the fork's documents and names is
deferred, to be made in one pull request of its own ([deferred](../deferred.md),
[the rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md)).

**Why:** his preference. The word had spread through the fork's documents, from probability theory's "the law of X"
and from Bellman's reference page, which calls its page on distributions "laws".

**How to apply:**
- Replies, messages to other sessions, records and new documents say "distribution": "the lognormal distribution",
  "the distribution of the shock", "a joint distribution", "distributions on ℝⁿ". New names of files, fields and
  functions do the same.
- "Law of motion" means a transition equation, not a distribution, and stays.
- A quotation keeps its wording, Bellman's "laws" page among them.
- Until the pull request, the fork's existing text and names keep "law" (`schemas/shock-laws.*`,
  `core/wg1core/laws.py`, the buffer-stock ontology's fields `law` and `law_property`), and records are not rewritten
  for it.
- **Check new text before showing it,** with a search for the word, since the habit returns: on 2026-12-04 "law" came
  back in draft 10's new prose, a commit's message, a pull request's title and a page for Bellman's maintainer, and
  was caught only on a review ([defects](../defects.md)).

