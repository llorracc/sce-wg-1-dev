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

## After the memorial of 16:30

Recorded at the memorial of 2026-12-03
([the rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md)).

- **17:21 and 22:18: the machine of the fork's session stopped twice.** Its logs end at 17:21:11 and at 22:18:24, the
  second after three presses of its power key from 22:16:46, and it was running again at 22:29. The cause was not
  established: the logs show no shortage of memory, and the wired network link dropped ten times at about 22:13.
  Nothing committed was lost here. The buffer-stock repository's staged work survived in its working tree and nowhere
  else.
- **22:41: a new conversation of this session,** begun from these records rather than resumed from the earlier one.
- **22:42:56 and 22:48:56, his words here: the sessions that were open before the stop.** They were found from the
  conversations kept on the machine. Seven that were down were restored at 22:49 with a script Bellman's session had
  written, each checked against its conversation.
- **22:56:14, his request here: confer with three sessions on where the project stands and the path forward.** Asked
  at 22:57 and answered by 23:00.
  - **The buffer-stock repository's session:** its shared branch local only, at 6439e90, with fifteen staged files at
    draft 4; its #2 [comparator-on-cases] passing its checks; its #4 [distribution-names] merged into the branch and
    not closed; its core pinned at ef69b77, the working group's `v0.2.0`.
  - **HARK's session:** a release 0.18.0 some weeks away.
  - **The session of a repository that builds a chain of model, solution and simulation on Bellman:** a first build
    in a draft pull request, which uses neither the core nor a changed spelling. Its questions on its relation to the
    core are the owner's, in that session.
- **23:01:43, his word here: the rename and the core's 0.3.0 first,** ahead of the chain forms and the multivariate
  families. Built on the shared branch by 23:14:
  - **7124d41 (23:13:06): the ontology at 0.1.0-draft.6.** Six charts' parameter-file forms renamed, the earlier forms
    kept and marked deprecated. A new test checks that a deprecated form and its replacement sit on one chart and
    differ in the head alone. So draft 6 is the rename's written forms, and the chain forms move to a later draft.
  - **12d4e62 (23:13:16): the rename.** The format's text and its validator (`schemas/shock-laws.md`,
    `shock-laws.schema.json`), the core's `laws.py` and `conventions.md`. The core reads only the new names and
    refuses an earlier one with a message that names its replacement. Three new tests tie the core's names to the
    validator and to the ontology's table.
  - **e32b901 (23:14:10): the core at 0.3.0.**
  - **The rule for a name:** the base law, then each modification in the order applied, then `MeanOne`. HARK's class
    names follow it, read at econ-ark/HARK c9f39880.
- **A defect found while the merges were tried in a scratch clone:** the test of the jobs a solve keeps turned on the
  clock, and failed in three runs of seven ([the defects](../defects.md)).
- **23:23:47, his word here: three recommendations taken.** The timing test fixed in a pull request of its own, #38
  and #39 merged before the rename, and the rename pushed, opened and merged. Each merge is a merge commit, and each
  description's session link was removed and read back first.
  - [#42 [kept-start-test]](https://github.com/llorracc/sce-wg-1-dev/pull/42): b799116, opened at 23:26:02 and merged
    at 23:28:41 as 7e03021.
  - [#39 [core-tests-ci]](https://github.com/llorracc/sce-wg-1-dev/pull/39) merged at 23:29:09 as 118f0bf.
  - [#38 [python-and-cases]](https://github.com/llorracc/sce-wg-1-dev/pull/38) merged at 23:29:28 as 7d466f9.
  - Main merged into the shared branch (b3a2292), and the core's entry for 0.3.0 extended with what #38 brought
    (0c83f51). The core's 125 tests and the ontology's 17 passed.
  - [#43 [law-names-0.3.0]](https://github.com/llorracc/sce-wg-1-dev/pull/43) opened at 23:30:41, its checks passing
    on Python 3.11 and 3.13, and merged at 23:34:35 as 4cb7345.
  - **The pin, checked by installing it:**
    `wg1-core @ git+https://github.com/llorracc/sce-wg-1-dev@4cb7345b3c8a139ad0bd555cd3c1c0d65d0821c6#subdirectory=core`
    reports 0.3.0, reads the nine laws' names, and refuses `TruncatedLogNormal` with a message naming
    `LogNormalTruncatedMeanOne`.
  - **No tag:** `v0.3.0` waits for the working group's repository.
- **23:35:31 and 23:36:57: the buffer-stock repository's session and the chain's session told** the commit and the
  pin.
- **23:35:46, his question here: whether the sessions are in step.** The chain's session was. The buffer-stock
  repository's session had read nothing since 23:00: it was waiting on his answer to a question of its own.
- **23:38:00, from HARK's session:** HARK's #1890 [version-from-git]* merged at 23:37:00 (7ea1f2e7), checked on
  GitHub, so HARK's main takes its version from git. The tag `0.18.0.dev0` was not pushed: it waits on his word there.

**State at midnight.**
- **The fork's main:** at 4cb7345, with the ontology of probability distributions at 0.1.0-draft.6 and the core at
  0.3.0. No pull request open.
- **The shared branch:** at 0c83f51 in the fork, all of it in main, kept open.
- **The records:** unchanged since the memorial of 16:30.
