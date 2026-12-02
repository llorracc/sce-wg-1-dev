---
name: feedback_alpha-charts-may-move
description: "No promise of stability while the project is in alpha: a canonical chart, an identifier's meaning or a written form may still move on the owner's word, recorded in the changelog; never write 'released, so it never changes'"
metadata:
  type: feedback
---

The project is in its alpha phase, and the owner ruled out any promise that a canonical chart, once released, never
changes (2026-12-02, 15:03:34). A canonical chart may still move, on his word, and the move is recorded in the
ontology's changelog. The ontology's README says so in its section on canonical charts.

**Why:** a stability promise made in alpha either binds design choices before they have been tested, or is broken
quietly. The proposal it answered would have fixed canonical charts at a first release.

**How to apply:** don't write stability clauses into the ontology, the schemas or the core while the project is in
alpha, and don't argue for or against a change by appeal to "it was released". Record each move with its reason in the
changelog. Where a written form stops being written, keep it with `deprecated` ([[project_harmonize-branch]]).
