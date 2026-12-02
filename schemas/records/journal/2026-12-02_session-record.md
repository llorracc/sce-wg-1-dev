# Journal of 2026-12-02

Times are EST, from the clock, the transcript, git or GitHub
([the rulings](../rulings/2026-12-02_the-probability-ontology-harmonized.md)).

- **About 14:56, from Bellman's session, on the owner's word there at 14:55:50:** two proposed edits to the ontology of
  probability distributions:
  - a rule for canonical charts from the packages' constructors, instead of ProbOnto's order;
  - links to Wikidata and STATO on families.
  Weighed here and put to the owner at 14:59. Both were adopted with changes, among them a fallback to "the chart the
  family's sources share", which keeps the owner's (μ, σ, bot) for the jumpless law.
- **15:03:34, his word here:** no promise that a released canonical chart never changes, the project being in alpha.
  - STATO checked through EBI's OLS4 (release 2026-04-20, 1,053 terms): 42 distribution classes, of which the normal,
    the lognormal, the Bernoulli and the mixture are ours.
  - Wikidata's item for the normal read: about fifty external identifiers and formulas as text.
  - Both linked, not adopted ([the finding](../findings/2026-12-02_how-packages-construct-the-families.md)).
- **15:10:23 and 15:15:12, his questions here:** `records` against `main`. They share no files: 186 commits only on
  `records` and 87 only on `main`, kept apart by the rulings of 2026-11-13 and 2026-11-14. Worktrees allow both at once.
- **15:17:36 and 15:18:41, his words here: the shared branch.** `pd-draft-4` renamed to
  `cdc/harmonize-probability-distributions`, with its upstream unset and its worktree moved to
  `.worktrees/harmonize-probability-distributions`. The buffer-stock repository's session made its branch at 15:21
  from `comparator-on-cases` at efa4052. Bellman's development repository already had one.
  [The joint plan](../plans/2026-12-02_harmonize-probability-distributions.md) was compiled from the three sides.
- **15:30:50, his request here:** a joint recommendation, with the HARK and buffer-stock sessions, on a pull request to
  HARK. Both sessions advised none under the move's name: HARK's names already follow his rule, and what the move needs
  is a release that holds the classes. The buffer-stock session corrected one point: its checks reach HARK's classes
  only at its members' values, so a direct test against the table was proposed for its side.
- **15:43:15, his word here: decisions 1, 2, 8 and 9 taken.**
  - Draft 4 committed as 89dd489 at 15:45:08, after its changelog's adoption line was corrected. Tests: the ontology
    12, the buffer-stock ontology 43, the core 115.
  - [#40 [pd-draft-4]](https://github.com/llorracc/sce-wg-1-dev/pull/40) opened at 15:45:22, its session link removed,
    and merged at 15:45:49 as 3113412, the branch kept.
- **15:51:37, his word here: all the remaining recommendations taken.** Relayed to the buffer-stock and Bellman
  sessions. Draft 5 built on the shared branch.
  - The package survey was rechecked row by row against each package's documentation or source. Corrections:
    - dolo puts σ, and Σ, first;
    - SciPy's `rv_discrete` is documented for integer points;
    - MATLAB's `truncate` page does not state its bounds' units;
    - NumPyro has no truncated lognormal;
    - EnvStats takes its bounds in the draw's units.
  - Every Wikidata identifier was checked against Wikidata's live data.
- **From Bellman's session:**
  - the check of the ontology's Bellman-SYM spellings against public econ-ark/bellman at d0aef6b, reproduced here: all
    16 accepted;
  - an unknown family name elaborates and calibrates without a word, and is refused only when the forward measures are
    built;
  - the three-argument `MarkovChain(P, points, state)` accepted and documented;
  - a joint `LogNormal` accepted but undocumented.
- **From the buffer-stock repository's session:**
  - its #4 merged into its shared branch as 6439e90;
  - draft 4 taken and a test of HARK's classes against the ontology's table built: 39 passed, 3 skipped, 1 expected
    failure;
  - these and the commit and push wait on his word there.
  - It found that the truncated lognormal lacked a σ = 0 boundary.
- **16:09:36 and 16:10:56, his words here:** a boundary may carry a condition, `when`. The truncated lognormal's
  boundary at σ = 0 holds where l ≤ exp(μ) ≤ u. Three wrong conditions are caught by the test.
- **16:17:37: draft 5 committed as 8ca0b14 and pushed.** Tests: the ontology 16, the buffer-stock ontology 43, the
  core 115.
- **16:20:05, his request here:** GNU Octave's statistics package at d27286c7d5 read where MATLAB's pages are silent.
  - Its normal and lognormal objects take truncation bounds in the draw's units, added to the survey as Octave's
    reading (8090e83).
  - Its extreme-value density is the law of a minimum, though its class's text says maxima.
- **In the same turn, his word: merge draft 5.**
  [#41 [pd-draft-5]](https://github.com/llorracc/sce-wg-1-dev/pull/41) opened at 16:21:29 and merged at 16:21:41 as
  b8f25bc, the branch kept at 8090e83.
- **16:22:24 and 16:24:11, his questions here:** the design choice for multivariate families, and a plan to extend the
  ontology properly for draws in ℝⁿ. Planning begun:
  - the formula syntax has no matrix product;
  - a measure's support is an interval;
  - the properties are scalar;
  - the test's quadrature is one-dimensional.
- **16:25:11, his word here: memorialize and push.**

**State at the memorial.**
- **Mains:** the fork's at b8f25bc, with drafts 4 and 5 of the ontology of probability distributions (version
  0.1.0-draft.5). The working group's unchanged at ef69b77.
- **The shared branch:** at 8090e83 in the fork. In the buffer-stock repository, at 6439e90 with work staged. Bellman's
  as Bellman's session reports.
- **Open here:** #38 [python-and-cases] and #39 [core-tests-ci].
- **Next:**
  - the multivariate plan;
  - draft 6's chain forms;
  - the rename at the core's 0.3.0.
