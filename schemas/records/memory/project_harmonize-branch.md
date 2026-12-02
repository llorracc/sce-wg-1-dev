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
into `main` step by step, each step as its own pull request: draft 4 as #40 [pd-draft-4], draft 5 as #41 [pd-draft-5].
The branch is kept open after each merge. A step merges early when nothing elsewhere breaks, since the buffer-stock
repository reads its own pinned copy of the ontology, not the fork's `main`.

**How to apply:**
- Change only this fork's branch.
- Tell the other sessions each commit, so they can retake the ontology.
- Never treat one repository's merge as covering another's.
- Keep the private details of Bellman's side (issue numbers, how its changes are agreed) out of this repository.
