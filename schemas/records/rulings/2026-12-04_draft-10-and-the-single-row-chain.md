# Rulings of 2026-12-04 from 16:24 to 2026-12-05 at 06:56: #47 closed, draft 10, and the single-row chain

Decisions recorded in substance, with the times of the owner's words from the transcript; his words themselves are
kept on the machine of the fork's session. They follow
[the rulings of 2026-12-04 from 07:16](2026-12-04_the-first-merge-readied-and-bellmans-migration.md).

## #47

- **16:24:35: close #47.** Closed at 16:24:52, without a comment, since none had been approved; its branch, `records`,
  is untouched.

## Draft 10

- **16:26:12, a request:** add to the ontology the four distributions Bellman uses that it lacks, perhaps by Bellman's
  session. Answered: the four are in the ontology, with Bellman's spellings recorded; what they lack is a spelling in
  the ontology's own format. That is the fork's work, with Bellman's session consulted.
  - Proposed: `Gumbel(μ, β)` for `TypeIExtremeValue` (9 of the 12 packages that state it as the distribution of a
    maximum), `Categorical((p₁, …, pₙ))` (4 of 6), and `MarkovChain(Π, points)` for `DiscreteMarkov` and `MarkovChain`
    (no majority; 5 of the packages surveyed). The Markov chain written at a state is a schema change, put to him with
    the names.
  - A branch of its own, off the shared branch, merged into it after #48 [pd-operations] merges.
- **16:32:11: "recs",** his word to take the recommendations.
- **16:32:50: yes to the proposed names.** The spellings keep the ontology's symbols: `Gumbel(μ, s)` and
  `Categorical((f₁, …, fₙ))`.
- **16:32:54: make the pull request.** Built and pushed as 89838e8 at 16:41:35, opened as #49 [pd-more-spellings], a
  draft, at 16:41:53 ([the finding](../findings/2026-12-04_the-checks-of-draft-10/README.md)). The Markov chain's
  count was 5 of 11 packages, not the 5 of 12 he had been told ([defects](../defects.md)).
- **2026-12-05 at 06:31:38: push,** of the change of "law" to "distribution" in draft 10's new prose, pushed as 21c560c
  at 06:31:52 ([defects](../defects.md)).

## A page for Bellman's maintainer

- **16:40:37:** a page explaining the ontology's revisions to Bellman's maintainer, asked for by the owner. It was
  written that afternoon on claude.ai, in his voice, and checked against the ontology, the survey and Bellman's notes
  before he read it. It cites Bellman's private files, so it is kept outside these records. It is his to share.

## The single-row chain

- **Bellman's session's answer to the consultation:** a Bellman stage that writes a Markov chain with a single row,
  `DiscreteMarkov(p, y_pts)`, means one independent draw over the points, a finite discrete distribution. The
  ontology's record of Bellman's `DiscreteMarkov` takes a matrix.
- **2026-12-05, 06:33:44 and 06:34:45, his questions here:** the alternatives, and what other packages call it.
  Answered: four alternatives, recording it as Bellman's spelling of `FiniteDiscrete(points, p)` recommended; and the
  survey's eight constructors, with eight names.
- **06:41:27, his question:** why he needs it at all, if existing tools cover it. Answered: they do; the distribution is
  covered by every package surveyed and by the ontology's `FiniteDiscrete`; the single row is a Bellman shorthand; the
  recommendation to record it was withdrawn.
- **06:56:02: agreed. The ontology does not record the single-row form.** Bellman's migration rewrites the one stage
  that writes it to `FiniteDiscrete(y_pts, p)` once Bellman reads `FiniteDiscrete`; Bellman's session was asked to
  list it.

**What it supersedes:** the plan's line that the four heads' spellings come in the second merge's draft; they are
draft 10, on a branch of its own, and still reach main with the second merge.

**What stays open,** as of the ninth memorial: Bellman's maintainer's approval, which the first merge waits on; #49,
after #48; the page, his to share.
