# Rulings of the night of 2026-12-03 and the morning of 2026-12-04: two merges, the names, and the fork's part pushed

Decisions recorded in substance, with the times of the owner's words from the transcript; his words themselves are
kept on the machine of the fork's session. They follow
[the rulings of the afternoon and evening](2026-12-03_distributions-as-operations-and-what-bellman-states.md), whose
last entry is the assessment of 19:51:11. A word typed in another session is marked as reported. What was built is
in [the plan](../plans/2026-12-03_the-two-merges.md) and
[the finding](../findings/2026-12-03_names-and-the-checks-of-draft-9-and-the-core/README.md).

## Two merges, and the plan

- **21:08:58 on 2026-12-03, here: four answers** to the four things this session had asked after the assessment.
  - **Two merges, not one.** The parameter files first, as he had ordered the work at 18:13:07; then Bellman's
    reading of the operations, with the paper's stage files. It revises his word of 16:17:50, by which the three
    branches would merge together once.
  - **This session's advice asked** on whether the exponential of a distribution is written `exp(D)` or `Exp(D)`.
  - **The design goes to Bellman's maintainer on his word.** Read here as: when he says so, in Bellman's session.
    Both sessions were told that this is a reading, and Bellman's session reads it the same way.
  - **The detailed plan asked for,** the one he had said at 17:31:15 he would likely want
    ([the plan](../plans/2026-12-03_the-two-merges.md)).
- **21:37:28, here: three answers** to the plan as given.
  - **`exp(D)`.** The advice was that six of the nine toolkits read write their language's own exponential applied
    to the distribution, and that Bellman's session recommended the same, as a rule and not a new name. In Bellman
    that rule is still its maintainer's to agree to.
  - **The plan approved, with its schema changes,** which were put to him in seven lines:
    - a distribution in a parameter file becomes text, not a mapping;
    - a parameter file's hash is taken over the identifier and the numbers, so every hash moves once and the run of
      record is made again;
    - a distribution is found by its shape, a string that begins as a call;
    - no default bound;
    - request files gain a block `distributions`, and a request file's hash leaves that block out;
    - the ontology gains one operator and loses the field for a default. **As built it gained two,** beside the
      scaling to mean one of the first draft 9, and the field stays in the source's schema for the old mappings;
      he was told both when the draft was shown;
    - the core's 0.4.0 refuses the old form and gives the text to write.
  - **The income shock keeps its three fields in the parameter files, in both merges.** So no parameter file's hash
    moves in the second merge. Both sessions had recommended it.

## The names

After the survey of 19 packages ([the finding](../findings/2026-12-03_names-and-the-checks-of-draft-9-and-the-core/README.md)).

- **21:50:42, here: the nine spellings this session proposed, all taken,** each put to him with the count behind it:
  `Standardized(D, m, s)`; `Scaled(D, c)`, a call, though six of the eleven packages with a way write arithmetic;
  `FiniteDiscrete((v₁, …), (p₁, …))`; `QuantileTable((q₁, …), (u₁, …))`; `Mixture((w₁, D₁), …)`, Bellman's pairs
  kept, though all thirteen packages surveyed take the weights apart from the components; `Bernoulli(p)`;
  `Stationary(K)`; `MultivariateNormal(μ, Σ)` and `MultivariateLogNormal(μ, Σ)`. The ninth was the point mass, below.
  - Put to him in the same reply, and so covered: the uniform with mean one written `Uniform(a, b)`, its mean
    checked; and, on a question of Bellman's session's, that the jumpless form is not in Bellman's first cut and
    comes with the rest, its definition tried early in test code. That last is an answer given here about Bellman's
    work; Bellman's session puts it to him there before it plans by it.
- **21:51:00, here: the point mass is `PointMass(x)`.** This session had proposed `Dirac(x)`, the most common of the
  seven names found, with no majority, and had named `PointMass` as the alternative: HARK's word and the ontology's
  label.

## The fork's part of the first merge

- **22:54:38, here: push,** of the revised draft 9, which had been shown to him with four differences from what he
  had been told: four of the nine forms carry their base distribution's own identity; three operators more than
  draft 8, not one; the field for a default staying for the mappings; the mappings marked deprecated with the
  core's change. Pushed at 22:55:14, the fork's shared branch from 7d8466b to 1d041e6. From then the nine
  identifiers that enter a hash keep their meaning.
- **22:56:01, here, a question:** whether the three shared branches agree now. Answered: not yet. The fork's had
  moved to that night's design; the buffer-stock repository's agreed with the fork's main and not with its branch;
  Bellman's held its notes on the names of 2026-12-02.
- **06:07:06 on 2026-12-04, here: push, and tell the buffer-stock repository's session,** of the core's 0.4.0, shown
  to him the night before. Pushed at 06:07:21, from 1d041e6 to 6cb39e5, and that session was told what to pin, the
  functions, what may trip it and the proof expected.
- **Asked twice and not answered:** whether a draft pull request is opened for the fork's shared branch. None is.
- **07:10:22 on 2026-12-04, here: memorialize and push.**

**Continued in** [the rulings of 2026-12-04 from 07:16](2026-12-04_the-first-merge-readied-and-bellmans-migration.md).

**Reported from other sessions, and not checked here by the relay check:**
- in the buffer-stock repository's session, shortly before 23:05:59 on 2026-12-03, he had it consult other sessions
  on whether its draft pull request, #5 [harmonize-laws], is out of date. This session answered that it agrees with
  the fork's main and is behind the fork's shared branch by design;
- in the chain's session, at 23:03:14 on 2026-12-03, he had the three lines of the roll-call added to that
  repository's standing rules ([the plan](../plans/2026-12-03_bellmans-definitions-to-the-sessions.md)).

**What it supersedes:**
- **His word of 16:17:50,** that the three branches merge together when the ontology is ready: two merges.
- **The open item on `exp(D)` or `Exp(D)`,** and the names that waited on a survey.
- **A sentence of the earlier rulings,** that his ruling of 2026-10-20 on a truncation's bounds was reversed at
  17:31:15: it stands, and that file is corrected.
- **A sentence of the assessment,** that no parameter file's hash moves in the second merge: it holds because the
  income shock keeps its three fields, which he decided at 21:37:28.

**What stays open,** as of the seventh memorial, 2026-12-04:
- **With the owner here:** a draft pull request for the fork's shared branch; the merge of the first merge, when
  the three are proven together; the rest of the plan for getting Bellman's definitions to the sessions; the
  comparator plan's three decisions; the change of "law" to "distribution", in a pull request of its own.
- **With the owner in the buffer-stock repository's session:** each step of its move, its schemas and whether its
  families keep their versions.
- **With the owner in Bellman's session:** its pages on what Bellman states; its page on names, rewritten to the
  names taken; the note that puts the design to its maintainer; whether its first cut reads the jumpless form.
- **Between him and Bellman's maintainer:** the points of the plan's second merge.
- **Not yet reached:** the paper's session, whose machine's disk was still full on the morning of 2026-12-04.
- **Waiting on his word that the fork has stabilized:** the working group's repository and the tag.
