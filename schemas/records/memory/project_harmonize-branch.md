---
name: project_harmonize-branch
description: "cdc/harmonize-probability-distributions: one branch name in three repositories (this fork, wg1-buffer-stock, Bellman's development repository) for the coordinated move to a revised ontology of probability distributions; each changed and merged only by its own session, on the owner's word there; wholly in main since #48 merged on 2026-12-10 (b9f577d), kept only as #49's base, the rest of the second merge on the next shared branch"
metadata:
  type: project
---

On the owner's word of 2026-12-02 (15:17:36 and 15:18:41), the fork, the buffer-stock repository and Bellman's
development repository each have a branch named `cdc/harmonize-probability-distributions`. Git does not link them:
the name marks the changes that belong to one move, to a revised ontology of probability distributions
([the plan](../plans/2026-12-02_harmonize-probability-distributions.md)). HARK stays outside it, with a release as
HARK's part.

In this fork the branch is the former `pd-draft-4`, in `.worktrees/harmonize-probability-distributions`. It merges
into `main` step by step, each step as its own pull request: draft 4 as #40 [pd-draft-4], draft 5 as #41 [pd-draft-5],
draft 6 with the rename and the core at 0.3.0 as #43 [law-names-0.3.0] (2026-12-02), draft 7 as #44 [pd-draft-7] and
draft 8 as #45 [pd-multivariate] (2026-12-03). It is at 7d8466b on the fork, all of it in `main`. The branch is kept open after each merge. A step merges early when nothing elsewhere breaks, since the
buffer-stock repository reads its own pinned copy of the ontology, not the fork's `main`. A step the owner wants shown
before it is pushed, as the multivariate families were, is built on a branch of its own and merged into this one
when he takes it.

**Since the owner's word of 2026-12-03 at 16:17:50, the three branches merge together,** and since his word of
21:08:58 in two merges: the parameter files first, then Bellman's reading of the operations
([the plan of the two merges](../plans/2026-12-03_the-two-merges.md)). Bellman is updated as the ontology is, and a
new draft is built on this branch and not merged into `main` step by step: each merge is a joint one, each
repository's pull request proven against the other two beforehand.

**Draft 10 is on a branch of its own,** `pd-draft-10`, cut from this branch at ef7389f: #49 [pd-more-spellings], a
draft into this branch, merged after #48 has merged and this branch has taken main back (the owner's word of
2026-12-04 at 16:32:11).

**Since 2026-12-10 the branch is wholly in main and receives nothing more.** #48 [pd-operations] merged at 18:25:50
by a merge commit, b9f577d, on the owner's word here, so 6cb39e5, which the buffer-stock repository pins, is reachable
from main. By his word of 18:22:48 in Bellman's session (checked), the rest of the second merge goes on the next shared
branch of the three repositories, draft 10 with it. The branch stays on the fork at ef7389f only as the base of #49
[pd-more-spellings], until #49 is retargeted to the next shared branch once that branch is on GitHub. Deleting it
before then would move #49's base to main, since GitHub's documentation says that deleting a merged pull request's
head branch moves the open pull requests based on it to that pull request's base (corrected at the eleventh memorial
from "would close #49")
([the rulings](../rulings/2026-12-06_approximations-draft-11-and-the-first-merge-in-the-fork.md)).

**As of 2026-12-04 the branch is on the fork at ef7389f,** four commits past main's last: the names survey
(c05b08e), draft 9 revised (1d041e6), the core's 0.4.0 (6cb39e5) and a fix to the check of the file of sample points
(ef7389f), each pushed on the owner's word. Its pull request is #48 [pd-operations], opened at 10:17:52, green on
GitHub, and merged only after Bellman's maintainer approves, by a merge commit. Only changes directly related to
distributions go on it ([the rule](feedback_which-branch-a-change-goes-on.md)). The buffer-stock repository pins a commit of this branch for the first merge, which the merge commit keeps
reachable.

The buffer-stock repository's branch has been pushed since 2026-12-03, with a draft pull request there that holds its
rename at the core's 0.3.0 and a run of record. The order of
work across the repositories is in the plan, in named stages.

**How to apply:**
- Change only this fork's branch.
- Tell the other sessions each commit, so they can retake the ontology.
- Never treat one repository's merge as covering another's.
- Keep the private details of Bellman's side (issue numbers, how its changes are agreed) out of this repository.
