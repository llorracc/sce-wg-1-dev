# Rulings of 2026-11-29 to 2026-12-02: the probability ontology harmonized across three repositories, accuracy measures and Krusell–Smith suggested, and no stability promise while in alpha

Decisions recorded in substance, with the times of the owner's words from the transcripts; his words themselves are
kept on the machine of the fork's session. Words typed in another session are marked as reported or as checked here.

## 2026-11-29, after the memorial of 11:50

- **12:39:07, here: the ontology stays in this fork for now.** The question was whether the ontology of buffer-stock
  models should take its single source from BST's Bellman files.
- **12:41:10, here: delete the merged branches, and recommend on the items marked "ready whenever".**
  `within-own-convergence`, `cases-in-the-core` and `the-markov-route-removed` were deleted at 12:42:04, after
  checking that no model repository pins a commit only on them.
- **13:24:25, here: the recommendations taken, then the holds revisited.**
  - Opened that afternoon:
    - [#38 [python-and-cases]](https://github.com/llorracc/sce-wg-1-dev/pull/38): the interpreter each step ran under,
      with four fixes to cases;
    - [#39 [core-tests-ci]](https://github.com/llorracc/sce-wg-1-dev/pull/39): the core's tests in CI.
  - Written: the comparator plan, proposed ([the plan](../plans/2026-11-29_comparator-run-of-record-and-staleness.md)).
- **19:17:00 and 19:19:45, here: HARK's new distributions into the ontology of probability distributions,** as a joint
  proposal of the HARK session, the buffer-stock repository's session and this one, rather than by this session alone.
  The handoff went at 19:21:05.
- **19:22:09, here: whether HARK's unmerged model-comparison project reached HARK on any branch.** Traced: it did
  not ([the plan](../plans/2026-11-29_accuracy-measures-and-krusell-smith.md)).
- **19:41:47, here: the accuracy measures and Krusell–Smith as suggestions for this repository,** not for the
  buffer-stock repository's session.
- **19:53:21, here: error measures at the same locations for every toolkit compared.** For a distribution, the 5th to
  the 95th percentiles; for a policy rule, lognormally distributed points below a common maximum. Written into
  [the plan](../plans/2026-11-29_accuracy-measures-and-krusell-smith.md).
- **20:00:49 and 21:23:58, here: the jumpless truncated lognormal unified on bot.** Its three parameters are μ, σ and
  bot, the number of standard deviations below the center at which the density reaches zero. The ontology's canonical
  chart for the family moved from (μ, σ, l) to (μ, σ, bot), with (μ, σ, l) kept as a second chart. That became draft 4.

## 2026-11-30

- **Reported by Bellman's session, typed there at 08:38:10: the normal with its standard deviation, `Normal(μ, σ)`,**
  for the ontology and for Bellman. It is already the ontology's canonical chart for the normal (PD_0000014). Open:
  whether Bellman still reads `N(μ, v)`, as deprecated, or refuses it.

## 2026-12-02

- **Reported by Bellman's session, typed there at 14:55:50: two proposed edits to the ontology sent here,** the rule
  for canonical charts and links to Wikidata and STATO, for this session to weigh and put to the owner.
- **15:03:34, here: no promise that a canonical chart never changes.** The project is in its alpha phase, so a
  canonical chart may still move on his word, recorded in the changelog
  ([the memory](../memory/feedback_alpha-charts-may-move.md)). Asked at the same time and at 15:05:11 what STATO and
  Wikidata are: both are linked from the ontology and neither is adopted, since neither states parameterizations or
  conversions ([the finding](../findings/2026-12-02_how-packages-construct-the-families.md)).
- **15:10:23 and 15:15:12, here: `records` and `main`.** They stay apart, as ruled on 2026-11-13 and 2026-11-14.
  Worktrees let the main checkout stay on `records` while work goes on another branch.
- **15:17:36 and 15:18:41, here: the fork and the buffer-stock repository on branches named
  `cdc/harmonize-probability-distributions`,** the name Bellman's development repository already used, for the
  coordinated move of three repositories to a revised ontology ([the memory](../memory/project_harmonize-branch.md),
  [the plan](../plans/2026-12-02_harmonize-probability-distributions.md)). Here, `pd-draft-4` was renamed to it.
- **15:30:50 and 15:34:39, here: a joint recommendation, with the HARK and buffer-stock sessions, on whether a pull
  request to HARK should join the move.** Their answers agreed: none.
- **15:43:15, here: four of the plan's recommendations taken:**
  - the buffer-stock branch's base stays on `comparator-on-cases`;
  - draft 4 committed and merged at once, as [#40 [pd-draft-4]](https://github.com/llorracc/sce-wg-1-dev/pull/40)
    (3113412);
  - HARK stays outside the plan, with a release holding its new classes as its part;
  - the buffer-stock repository tests HARK's classes against the ontology's table, at its pin on every push and weekly
    against HARK's main.
- **15:51:37, here: all the remaining recommendations taken,** asked for at 15:49:38:
  - **draft 5:**
    - the rule for canonical charts, without the stability promise;
    - `canonical_basis` and a public survey of package practice;
    - links on families and operators;
    - `deprecated` on written forms;
    - ProbOnto at a commit;
  - **the parameter files' law names renamed in one step at the core's 0.3.0,** to `UniformMeanOne`,
    `LogNormalMeanOne`, `LogNormalTruncatedMeanOne`, `LogNormalTruncatedJumplessMeanOne` and the mixtures' names.
    The core 0.3.0 reads only the new names, and the ontology keeps the old ones as deprecated written forms;
  - **draft 6:**
    - the multivariate normal and lognormal;
    - the stationary distribution of a finite chain;
    - `MarkovChain`'s row at a state;
  - **this session's view on Bellman's names, for decision in Bellman's session:**
    - `Normal(μ, σ)` with `N(μ, v)` deprecated;
    - `MultivariateNormal` and `MultivariateLogNormal`;
    - the jumpless law as `LogNormalTruncatedJumpless` in (μ, σ, bot);
    - truncation and mean one left as they are;
    - a warning for an unknown family name;
    - the check of Bellman's spellings in the fork's tests;
  - **the buffer-stock repository's pull request #4** merged into its branch and then closed, and its #2 merged into
    its main first, both on his word in that session.
- **16:09:36 and 16:10:56, here: the truncated lognormal's boundary at σ = 0, under a condition, added to draft 5.**
  A boundary may carry `when`. The limit outside the bounds, a point mass at the nearer bound, is not recorded.
- **16:20:05, here: check GNU Octave's pages where MATLAB's are silent.** Octave's statistics package takes
  truncation bounds in the draw's units, cited in the survey as Octave's reading.
- **In the same turn, here: merge draft 5,** as [#41 [pd-draft-5]](https://github.com/llorracc/sce-wg-1-dev/pull/41)
  (b8f25bc).
- **16:22:24 and 16:24:11, here: the multivariate families by extending the ontology properly,** for draws in ℝⁿ,
  rather than as families without a measure or by waiting. A plan was asked for.
- **16:25:11, here: memorialize and push.**

**What it supersedes:**
- **ProbOnto's order as the rule for canonical charts:** from draft 5, the arguments most packages construct a family
  with.
- **"Released canonical charts never change",** as proposed at 14:55: dropped.
- **Moving the truncated lognormal's canonical chart to its chart in standard deviations once Bellman takes HARK's
  name,** which this session proposed on 2026-11-30: withdrawn, since under the new rule the draw's units stay.
- **`MVNormal` for the joint normal,** reported as chosen on 2026-11-30 on a mistaken premise: this session's view is
  now `MultivariateNormal`, for decision in Bellman's session.

**What stays open:**
- draft 6, and the plan for multivariate families;
- the rename's pull request on the fork, at the core's 0.3.0;
- the comparator plan's three decisions, and the suggestions on accuracy measures and Krusell–Smith;
- #38 and #39;
- in the buffer-stock repository: the commit and push of its staged work, closing its #4 and merging its #2, each on
  his word there;
- Bellman's names, in Bellman's session;
- HARK's release and fixes, on his word in HARK's session.
