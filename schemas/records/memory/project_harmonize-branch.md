---
name: project_harmonize-branch
description: "cdc/harmonize-probability-distributions: one branch name in three repositories (this fork, wg1-buffer-stock, Bellman's development repository) for the coordinated move to a revised ontology of probability distributions; each changed and merged only by its own session, on the owner's word there"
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
draft 8 as #45 [pd-multivariate] (2026-12-03). It is at 7d8466b, all of it in `main`. The branch is kept open after each merge. A step merges early when nothing elsewhere breaks, since the
buffer-stock repository reads its own pinned copy of the ontology, not the fork's `main`. A step the owner wants shown
before it is pushed, as the multivariate families were, is built on a branch of its own and merged into this one
when he takes it.

The buffer-stock repository's branch has been pushed since 2026-12-03, with a draft pull request there that holds its
rename at the core's 0.3.0 and a run of record. The order of
work across the repositories is in the plan, in named stages.

**How to apply:**
- Change only this fork's branch.
- Tell the other sessions each commit, so they can retake the ontology.
- Never treat one repository's merge as covering another's.
- Keep the private details of Bellman's side (issue numbers, how its changes are agreed) out of this repository.
