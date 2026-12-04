# Journal of 2026-12-03

Times are EST, from the clock, the transcript, git or GitHub
([the rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md)).

- **09:29: the buffer-stock repository's session read the two messages of the night before.** Its branch was
  unchanged at 6439e90. It proposed one commit for its rename: its copy of the ontology taken straight to draft 6, the
  core pinned on the fork's 4cb7345, its members renamed, and its checker's lookup changed. The lookup takes each
  chart's only parameter-file form, and draft 6 gives six charts two.
- **09:30:28, from HARK's session:** HARK's main at 900744d3 since 09:28, by two merges on the owner's word there,
  reported as typed at 09:23 and checked on GitHub.
  - #1876 [max-cycles]* (4d78a38a): the cap on cycles a setting, and a warning when the cap stops an infinite-horizon
    solve that has not converged.
  - #1815 [markov-shuffle-seeds]* (900744d3).
  Nothing in the fork pins HARK.
- **09:49:09, from Bellman's session, on the owner's request there, reported as typed at 09:47:22:** a list of open
  items for each of four sessions, and an order of work that brings their repositories into step. This session's
  state and items went at 09:49:59.
- **09:54:09 to 09:57:05: the compilation, and this session's corrections.** Three corrections and a clarification
  went at 09:55:32, and were applied.
  - **The multivariate families have no plan yet.** On 2026-12-02 the owner chose the approach and asked for a plan,
    which the memorial of that afternoon interrupted.
  - **The stationary distribution gets no stage-file spelling in draft 7,** since Bellman's table reads none and a
    written form says what a format reads.
  - **At σ = 0 the ontology records the truncated lognormal's limit,** not a package's behavior.
  - **Every step in the fork waits on the owner's word here,** the later ones too.
  Bellman's session answered two questions for the test of its spellings:
  - public econ-ark/bellman is still at d0aef6b;
  - its table reads a third argument, the current state, for both `MarkovChain` and `DiscreteMarkov`;
  - `Invariant` is not in its table.
- **11:00:49, from Bellman's session, on the owner's request there, reported as typed at 10:59:37:** each session to
  put its decisions to him. Preparing this session's found two things:
  - the fork's CI runs the core's tests and no ontology's ([the defects](../defects.md));
  - the test of Bellman's spellings must check that each name is in Bellman's table, since an unknown name elaborates
    and calibrates without a word ([the finding](../findings/2026-12-02_how-packages-construct-the-families.md)).
- **11:01 to 11:10, reported through Bellman's session:**
  - **The buffer-stock repository,** on the owner's word there, reported as typed at 10:52:26: its fifteen files
    committed as a477b9e and its shared branch pushed; its #4 [distribution-names] closed; its #2
    [comparator-on-cases] merged into its main as c2ecd80; its draft #5 [harmonize-laws] opened from the shared
    branch; its rename under way against the fork's 4cb7345. Checked on GitHub at 11:03.
  - **HARK:** its decisions put to the owner in its session; no step taken.
  - **Bellman:** its page on its families' names corrected to name draft 6, on the owner's word there, reported as
    typed at 11:02:58.
- **About 11:07: three decisions put to him here.** The memorial; draft 7 with the test of Bellman's spellings and
  the ontologies' tests in CI ([the joint plan](../plans/2026-12-02_harmonize-probability-distributions.md)); and
  [the plan for the multivariate families](../plans/2026-12-03_multivariate-families.md).
- **11:08:10, his word here: memorialize and push.**
- **11:14:43, his word here: pursue the plan for the multivariate families.** Given while the memorial was being
  written. The work starts after it, with the survey of package practice.

**State at the memorial, 11:17.**
- **Mains:** the fork's at 4cb7345, with the ontology of probability distributions at 0.1.0-draft.6 and the core at
  0.3.0, not tagged. The working group's unchanged at ef69b77, with the tags `v0.1.0` and `v0.2.0`.
- **The shared branch:** at 0c83f51 in the fork, all of it in main. In the buffer-stock repository, pushed at a477b9e
  with a draft pull request, the rename under way. Bellman's as Bellman's session reports.
- **Open here:** no pull request. Nothing uncommitted in any worktree.
- **Taken, and starting here:** the plan for the multivariate families.
- **With the owner here:** draft 7.
- **Waiting on others:** the buffer-stock repository's report on the core 0.3.0, after its rerun; Bellman's names.

## After the memorial of 11:17

- **11:17 to 11:28: the multivariate families built,** on a local branch, `pd-multivariate`, from main at draft 6
  (c39004f, 11:28).
  - **The survey was already there.** The survey of package practice has listed the multivariate normal by its mean
    vector and covariance matrix since draft 5, which the plan of that morning overlooked. What was added is the
    constructors by a Cholesky factor and by the precision matrix, read that day in the sources of PyTorch 2.15.0,
    NumPyro 0.22.0, TensorFlow Probability 0.25.0, PyMC 6.4.0 and Distributions.jl 0.25.136, and in Stan 2.40's
    functions reference. TensorFlow Probability's covariance constructor turned out to be deprecated since 2019
    ([the defects](../defects.md)).
  - **Links checked:** ProbOnto's three parameterizations of the multivariate normal, in its file of record;
    Wikidata's item, in its live data. STATO has no class for the family, and neither Wikidata nor ProbOnto has the
    multivariate lognormal.
  - **Beyond the plan as put to him:** charts by the Cholesky factor and by the precision matrix; marginals recorded
    as data, with a projection operator; and `sum` of a matrix as the sum of its rows.
  - **Tests:** 23 passed, 17 before. Ten deliberate errors in the new rows were each caught
    ([the finding](../findings/2026-12-03_what-the-tests-of-drafts-7-and-8-establish.md)).
- **11:29: the built draft put to him,** with what went beyond the plan. Not pushed.
- **12:00, from the buffer-stock repository's session: its report on the core's 0.3.0.** On the owner's word there,
  reported as typed at 10:52:26:
  - the core pinned at the fork's 4cb7345 in all five of its environments, its copy of the ontology at draft 6, the
    six laws renamed (its 3a0f935);
  - a run of record of 36 jobs, none failed (its 750c86b), every number that of its run of record of 2026-11-29 and
    only the parameter and request hashes differing, with its HARK adapter's version;
  - **no fault found in the core's 0.3.0,** so no fix is needed here.
  Checked on GitHub at 12:00: its branch at 750c86b, its draft #5 [harmonize-laws] with that head, the checks passed
  on 3a0f935. Its three notes:
  - an environment whose Python is started by its path needs `uv sync --frozen` after the pin moves;
  - its test of HARK's classes now checks the σ = 0 boundary's condition at every class;
  - its copy of the ontology of buffer-stock models is behind the fork's, in text only.
- **12:04:36, his request here: recommendations.** Six were given.
- **12:05:15, his word here: all six taken.**
  - **Draft 7 built and merged first.**
    - Bellman's reference page, in its public repository at d0aef6b, says the third argument of `MarkovChain` and
      `DiscreteMarkov` is a field of the stage holding the previous point, on whose value the draw is conditioned. So
      the form's third argument is the point in the state's position, not the position.
    - The probe of 2026-12-02 was recovered from the earlier conversation and rewritten as a test that reads the
      forms from the table. The public package installs alone, without its companion.
    - Wikidata's item named "stationary distribution" carries no statement that identifies it, so the operator
      links to none.
    - 0643970 (12:12:30); [#44 [pd-draft-7]](https://github.com/llorracc/sce-wg-1-dev/pull/44) opened at 12:12:45,
      its checks passing, the new job against Bellman among them, and merged at 12:15:29 as e3bc859.
  - **The multivariate families merged as draft 8.** `pd-multivariate` merged onto draft 7 on the shared branch
    (7d8466b, 12:17:01), both drafts' rows, tests and text kept;
    [#45 [pd-multivariate]](https://github.com/llorracc/sce-wg-1-dev/pull/45) opened at 12:17:18 and merged at
    12:19:52 as 8048ab0.
  - **The note on synchronizing an environment,** in the core's README (7d47f31):
    [#46 [pin-sync-note]](https://github.com/llorracc/sce-wg-1-dev/pull/46) opened at 12:21:06 and merged at 12:23:41
    as 82aae8b.
  - Each merge is a merge commit, and each description's session link was removed and read back first.
  - **The merged branches deleted at 12:24,** `kept-start-test`, `python-and-cases` and `core-tests-ci`, on the fork
    and here with their worktrees, after checking that every commit of each is in main, so that no model repository
    can pin a commit only on them. The local branch `pd-multivariate`, never pushed and all of it in main, went too.
    `pin-sync-note` remains.
  - **The buffer-stock repository's and Bellman's sessions told** the three merges and what a retake of the copy
    meets.
  - **The comparator plan's decisions and the suggestions on accuracy measures and Krusell–Smith left** until the four
    repositories are in step.
- **After 12:25, from Bellman's session, while this memorial was written:**
  - the reading of the third argument confirmed: the previous state, whose value is one of the chain's points, the
    draw being from the row at that point's position;
  - a further form its reference page admits, a chain's kernel with two arguments, the first the one row the previous
    state selects, which the ontology does not record ([deferred](../deferred.md));
  - it checks the four objects the fork's test imports, and the test's two assertions about Bellman's behavior,
    against each export of Bellman's public repository.

**State at the second memorial, 12:28.**
- **Mains:** the fork's at 82aae8b, with the ontology of probability distributions at 0.1.0-draft.8 (84 rows) and the
  core at 0.3.0, not tagged. The working group's unchanged at ef69b77.
- **CI on the fork:** the core's tests, both ontologies' tests, and the test of Bellman's spellings against
  econ-ark/bellman at d0aef6b.
- **The shared branch:** at 7d8466b in the fork, all of it in main. In the buffer-stock repository at 750c86b, with
  its rename and run of record, in its draft #5 [harmonize-laws].
- **Open here:** no pull request. Nothing uncommitted in any worktree.
- **With the owner here:** nothing from this stretch. From before: the comparator plan's decisions and the
  suggestions.
- **Waiting on others:** Bellman's names, for their spellings; the buffer-stock repository's retake of its copy at
  draft 8, on his word there.

## After the memorial of 12:28

- **12:29:17, from Bellman's session: a correction of the joint plan.** HARK's tag was pushed before both of the
  day's memorials, which gave it as waiting ([the defects](../defects.md)).
  - The tag `0.18.0.dev0` names 7ea1f2e7, the merge commit of HARK's #1890 [version-from-git]*. HARK's session pushed
    it at 11:12:29, on the owner's word there, reported as typed at 11:11:34.
  - HARK's main at 900744d3 builds as `0.18.0.dev6+g900744d3`, by HARK's session's account.
  - HARK's #1913 [changelog-heading], which names the changelog's development section for 0.18.0, is open with its
    checks passing, and waits on his word there.
  - A patch release 0.17.3 is deferred by him there: a release 0.18.0 that holds the sympy fix would make it
    unnecessary.
  - So the stage Safekeeping is complete in all four repositories.
  The report of HARK that this session held, of 11:01 to 11:10, predated the push.
- **12:29:26: read on GitHub.** The tag names the commit 7ea1f2e7, and #1913 is open and not a draft. Put to the
  owner at 12:29:32, with the places in the records that the correction reaches.
- **15:44:32 and 15:44:51, his words here: memorialize and push, and update all the records.**
- **15:44:57 to 15:46:14: the four repositories read again on GitHub.**
  - **HARK:** main at 900744d3, the 11 check runs on it passed; the tag on 7ea1f2e7; #1913 open since 11:13:34, its
    4 checks passed; #1902 [bounded-default] still a draft; the latest release 0.17.2.
  - **The buffer-stock repository:** unchanged since 12:00, its shared branch at 750c86b in its draft #5
    [harmonize-laws], its main at c2ecd80.
  - **Bellman's public repository:** main at d0aef6b.
  - **The working group's repository:** main at ef69b77, with the tags `v0.1.0` and `v0.2.0`.
  - **The fork:** main at 82aae8b, its checks passed; the shared branch at 7d8466b; no pull request open.
  Nothing was built or merged here after 12:24. In the joint plan, #1913 and the deferred patch release are listed
  under the stage Releases, which is this session's placing.

**State at the third memorial, 15:48.**
- **Mains:** the fork's at 82aae8b, with the ontology of probability distributions at 0.1.0-draft.8 and the core at
  0.3.0, not tagged. The working group's unchanged at ef69b77.
- **The order of work:** Safekeeping and The rename complete. Draft 7 done in the fork, the buffer-stock
  repository's retake of its copy remaining. Bellman's names and Releases ahead.
- **Open here:** no pull request. Nothing uncommitted in any worktree.
- **With the owner here:** deleting the merged branch `pin-sync-note`; a proposal on a chain's kernel written with
  two arguments ([deferred](../deferred.md)); from before, the comparator plan's decisions and the suggestions.
- **With the owner in the other sessions:** HARK's #1913, its fixes and its release; the buffer-stock repository's
  retake of its copy at draft 8 and its pin on HARK; Bellman's names.
- **Waiting on others:** Bellman's names in its public repository, for their spellings.

## After the memorial of 15:48

- **15:52:27, his word here: delete the merged branch.** At 15:52:38 `pin-sync-note` was at 7d47f31 on the fork and
  here, every commit of it in main, no pull request open on it, its worktree clean. Deleted on the fork at 15:52:50
  with its worktree, and here at 15:52:54. Git's own check compares a branch with the one checked out, `records`, so
  the local deletion was forced after the check against main. The fork's branches now are `main`, `records`, the
  shared branch and ten older branches.
- **15:53:06, his request here: an explanation of the open item on a chain's kernel written with two arguments.**
  Bellman's reference page lets the first argument of `DiscreteMarkov` and `MarkovChain` be the one row the previous
  state selects; a stage file among its package's test inputs writes it so. It has the name and number of arguments
  of the recorded form `DiscreteMarkov(Π, points)`, whose first argument is the whole matrix. Checked against
  Bellman's public package at d0aef6b, in its two-node example: the row written out and the row written in the state
  elaborate and calibrate, and a named matrix selected at the state is refused unless declared on a product set. This
  session recommended leaving it for the draft that records Bellman's names.
- **15:56:50, his word here: conflicts between the ontology and the way Bellman reads laws now are not fixed until the
  ontology's design is settled.** The proposal is dropped ([the rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md),
  [the memory](../memory/feedback_bellman-kept-in-step.md)).
- **15:58:25, his word here: two recommendations taken, then memorialize and push.** The decision is stated in these
  records as above. Bellman's session was sent his words at 15:58:55, as information, its own work left to his word
  there.
- **16:00:48, his word here, while this memorial was written: Bellman's session is still checked with, so that no
  change removes from the ontology an operation Bellman needs;** and his question whether that argues for continuing
  the work on the shared branch in Bellman's development repository.
  - Checked at 16:01: every family in Bellman's table at d0aef6b has at least one form in the ontology at draft 8.
    That covers names, not operations ([the joint plan](../plans/2026-12-02_harmonize-probability-distributions.md)).
  - Bellman's session was sent his words at 16:01:52, with that check, as information.

**State at the fourth memorial, 16:03.**
- **Mains:** the fork's at 82aae8b, unchanged since 12:24. The working group's unchanged at ef69b77.
- **The order of work:** Safekeeping and The rename complete; Draft 7 done in the fork, the buffer-stock
  repository's retake of its copy remaining; Bellman's names left until the ontology's design is settled; Releases
  ahead.
- **Open here:** no pull request. Nothing uncommitted in any worktree.
- **With the owner here:** whether the shared branch in Bellman's development repository goes on, to state what
  Bellman needs from the ontology; the comparator plan's decisions and the suggestions, left until the four
  repositories are in step.
- **With the owner in the other sessions:** HARK's #1913 [changelog-heading], its fixes and its release; the
  buffer-stock repository's retake of its copy at draft 8 and its pin on HARK.

## After the memorial of 16:03

- **16:03:41, from Bellman's session: an account of what Bellman's package does with distributions beyond its eleven
  family names,** set against the ontology at draft 8, read in the package's code against the fork's main at
  16:02:43 (a correction of that time followed at 16:04:23). Nothing was asked.
  - Checked here against Bellman's public package at d0aef6b: the joint normal's conditional distributions in
    `conditionals.py`, with a positive definite block required only for the shocks conditioned on; `product_law` in
    `families.py`; an edge's shocks in dependency order in `edges.py`; `Invariant` in three declarations of two
    public stage files; the categorical's row selected by a previous state in `families.py` and a stage file among
    the package's test inputs.
  - Put to the owner with the three things Bellman uses that draft 8 lacks, and the expectation of a function, which
    both sessions take to be outside the ontology. It is in
    [the joint plan](../plans/2026-12-02_harmonize-probability-distributions.md).
- **16:08:13, his word here: he strongly dislikes "law" for a probability distribution.** The word was counted in the
  fork's live documents at 16:08: about 560 lines across the two ontologies, the core and the schemas, and the names
  `schemas/shock-laws.*`, `core/wg1core/laws.py` and the buffer-stock ontology's fields `law` and `law_property`. No
  parameter file has a key that contains it. Put to him: the text and the names, with the names' consequences.
- **16:10:00, his question here: whether the work was on the shared branch or on main.** On the shared branch: the
  shell had been left in the checkout of main by read-only commands. Nothing was edited or committed on main or on the
  shared branch after 12:24, and the shared branch is behind main only by #46's paragraph in the core's README.
- **16:11:45, his word here: the change made later, in one pull request of its own, and "distribution" in this
  session from then on.** Added to [the deferred list](../deferred.md) and committed at 16:12:06 (986b802)
  ([the rule](../memory/feedback_distribution-not-law.md)).
- **16:12:41, his word here: memorialize and push.**

**State at the fifth memorial, 16:14.**
- **Mains:** the fork's at 82aae8b, unchanged since 12:24. The working group's unchanged at ef69b77.
- **Open here:** no pull request. Nothing uncommitted in any worktree.
- **With the owner here:** whether the shared branch in Bellman's development repository goes on, to hold the list of
  what Bellman needs; the change of "law" to "distribution", at a later date; the comparator plan's decisions and the
  suggestions, left until the four repositories are in step.
- **With the owner in the other sessions:** as at the fourth memorial.

## After the memorial of 16:14

Every time is from the transcript or from a commit. The owner's words are paraphrased
([the rulings](../rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md)).

**Bellman kept in step.**
- **16:14:04, his question here: whether the multivariate distributions had changed what the ontology already
  held.** Answered at 16:15:27, from a comparison of draft 7 (e3bc859) with draft 8 (8048ab0) row by row: 74 rows
  before and 84 after, none removed, and two definitions widened to cover vectors without changing what they say on
  the line, the exponential pushforward's and the mean's.
- **16:17:50, his word here: Bellman is updated as the ontology is,** so that the three branches of one name can be
  merged together when the ontology is ready. At 16:18:38 he asked whether some repositories were at a later draft.
  Answered with each branch's draft: the two ontologies are numbered separately, and every copy of the ontology of
  probability distributions was at draft 8 but the buffer-stock repository's main, at draft 3 until its pull request
  merges. At 16:19:38 he took this session's recommendation on how the three keep in step. Both sessions were told
  at 16:20.
- **16:21:15, his question here: whether the three could be merged together then.** Answered at 16:22:26: not yet.
  The fork's test of Bellman's spellings would fail the day its pin moved; Bellman's table lacked the stationary
  distribution its own stage files write, a name for either multivariate distribution and the jumpless truncated
  lognormal; its proposal on names waited on its maintainer.
- **16:25:07, his word here: three instructions,** sent to Bellman's session at 16:26:57. Its answer at 16:27:36
  corrected two errors in this session's table of names ([defects](../defects.md)).

**Names, and operations.**
- **16:29:08 and 16:37:29, his words here:** a name follows the toolkits, and a new thing is named the way naming
  works elsewhere, so operations on a base distribution.
- **16:42:44, his word here: yes to operations, on condition that both sessions were asked first.** Asked at 16:43.
  The buffer-stock repository's session answered at 16:45:42 with two conditions; Bellman's at 16:47:28 with three
  earlier rulings that Bellman's reading the operations would reverse. At 16:48:47 he took the recommendation.
- **16:49:33 to 17:00:03, draft 9 built on the shared branch,** after a merge of main into it (3ad8e36). Not pushed.
  - aab8977: version `0.1.0-draft.9`, 85 rows. A format `ontology` for the ontology's own spellings; `Normal(μ, σ)`,
    `LogNormal(μ, σ)` and `Uniform(a, b)`; `Truncated`, `Jumpless` and `Mixture` as spellings of three operators; a
    new operator, scaling to mean one (PD_0000085), `MeanOne(D)`; each family built from these stating its
    composition; four tests. No existing measure, parameterization, written form or identifier changed.
  - **It is to be revised:** its named bounds and its default were withdrawn at 18:13:07.
- **17:11:48, from the buffer-stock repository's session:** his word there of 17:11:21, checked by the relay check,
  that an option of that session's on how a parameter file states a distribution be put here. Put to him.
- **17:16:19 and 17:18:27, his words here: one grammar for the parameter files and the stage files, and the form he
  wanted,** a call naming the result's numbers. Both sessions were asked at 17:20. Bellman's session's answer of
  17:22:18 caught an error of this session's on a lognormal's location under scaling to mean one
  ([defects](../defects.md)).
- **17:24:20, his word here: a default for a lower bound left out.** Built into draft 9 with a test (1bace97,
  17:25:15), 29 tests passing. This session took the default's value from his ruling of October; his words had named
  none ([defects](../defects.md)).
- **17:31:15, his word here: yes to five questions, and a deeper analysis before anything is built.** Both sessions
  were asked between 17:43:53 and 17:49:12. Delivered at 17:50:39:
  - the five choices hold, and nothing breaks in the buffer-stock repository, at the cost of every hash changing
    once more and about an hour of runs;
  - seven problems in Bellman, all arising only if Bellman itself reads the form: its rule for a call must change;
    defaults would be new to it; the lowest value the paper's stage files use is never written; fourteen modules
    read its table of distributions, several by the outermost name; it integrates nothing numerically; it warns of
    nothing; and bounds in two units under one name;
  - four alternatives set beside the form.
- **17:56:04, his word here: the default's value, and a question on the grammar's change.** An experiment on a copy
  of Bellman's public grammar, parse only, ran at 18:00: named arguments and a call with no argument enter the rule
  for a call with no conflict, and all 229 public `.bl` files keep their tree. Bellman's session repeated it on its
  development grammar at 18:01:40 ([the finding](../findings/2026-12-03_distributions-as-operations/README.md)).
- **18:13:07, his word here: six decisions.** No defaults; the parameter files first; a result's number an
  operation; the hash over the ontology's identifier and numbers; the request files with the tree; the grammar's
  change a pull request of its own, later, and everything designed in the existing grammar.
- **18:19 to 18:23:53, spellings in the existing grammar.** Both sessions were asked at 18:19:46 and 18:19:56. This
  session had recommended a lognormal with a third argument before they answered; Bellman's session's objection,
  that a scalar family takes real numbers alone, changed the recommendation to operations only, written as calls
  ([defects](../defects.md)). At 18:27:35 he took it, and asked how the exponential's name is reconciled with
  Bellman's function `exp`. Bellman's session was asked at 18:31:19 and answered at 18:33:03: `exp(D)` is workable
  and is the right target on his principle, and its real cost is the maintainer's appendix on types. Proposed to him:
  `exp(D)`. **Not yet answered.**

**What Bellman states.**
- **18:38:20, his word here: this session did not have the boundary clear.** This session conferred with Bellman's
  session from 18:40:52 to 19:19:56, and with him at 18:52:11, 18:57:08 and 19:10:02.
  - The rule was found in Bellman's public page on parameters and settings. Three pages, all inside the calculus,
    link to that page; the overview does not.
  - Bellman's session sent a common statement at 19:01:03, and at 19:18:14 and 19:19:56 its draft of a change to
    Bellman's pages: six files, 34 lines added and 6 removed. It is uncommitted there, and waits on his word in that
    session and on the maintainer's agreement.
  - What was agreed is in [the memory](../memory/project_what-bellman-states.md).
- **19:28:01 and 19:28:56, his words here: no statement of it in the instructions common to every project.** Nothing
  had been written there.
- **19:29:47, his word here: a better plan for getting the definitions to the sessions.** At 19:31:51 he asked
  whether a method and its settings come strictly after the parameter values. Both were answered at 19:33:07: the
  plan ([here](../plans/2026-12-03_bellmans-definitions-to-the-sessions.md)), and that the three are independent, by
  Bellman's pages and by Bellman's session's run of all six orders.

**The memorial, the roll-call and the assessment.**
- **19:45:33, his word here: memorialize and push.**
- **19:46:11, his word here: the paper's session can be reached.** Found at 19:47 on another machine, where it is
  reached by mail and not directly.
- **19:49:26, the four checks rerun** from the records' folder, against the shared branch at 1bace97 and Bellman's
  public package at d0aef6b ([the finding](../findings/2026-12-03_distributions-as-operations/README.md)).
- **19:49:48, his word here: run the roll-call.** Sent at 19:52 and 19:53 to the sessions of six repositories on
  this machine: the buffer-stock repository's, the perfect-foresight repository's, the chain's, HARK's, HAFiscal's
  and the Aiyagari replication's. Each was sent the two addresses, what he settled that day, four cases to place on
  one side of the line or the other, and a request for the lines it would add to its repository's standing rules.
  - **The mail to the paper's session failed at 19:53:40:** the disk of that session's machine was full, so the
    message was created empty there and not written. Nothing was deleted there. The owner was told.
  - **All six had answered by 20:00:53.** All six placed the four cases the same way: a bound a stage file states
    and a finite horizon's terminal values are the problem's; gridpoints, nodes and a toolkit's own truncation are a
    method's. Five of them pointed out that Bellman's pages say terminal values are supplied when the model is
    realized, against his word of 19:10:02. Each named things in its own repository that sit on the wrong side, and
    proposed its lines, for his word in that session
    ([the plan](../plans/2026-12-03_bellmans-definitions-to-the-sessions.md)).
  - The fork's own are in [the plan](../plans/2026-12-03_distributions-as-operations.md).
- **19:51:11, his word here: assess what remains before the three repositories can merge together.** The
  buffer-stock repository's session was asked at 19:52:49 and Bellman's at 19:55:34, and their accounts came at
  19:59 and 20:01. The three branches were read here. The assessment is in
  [the plan](../plans/2026-12-03_distributions-as-operations.md): nothing of Bellman's part is built, its maintainer
  has not seen the design, and the pins force an order on the merges.

**State at the sixth memorial, 20:07.**
- **Mains:** the fork's at 82aae8b, unchanged since 12:24. The working group's unchanged at ef69b77.
- **The shared branch here:** on the fork at 7d8466b. Six commits ahead of that in this session's worktree, not
  pushed, ending at 1bace97: draft 9 as first built, to be revised.
- **The other two shared branches:** the buffer-stock repository's at b7ba9d0, with its draft pull request; Bellman's
  holds documents only, its proposal on names, and no change to its package.
- **Open here:** no pull request. Nothing uncommitted in any worktree.
- **With the owner here:** `exp(D)` or `Exp(D)`; what the joint merge is to contain, and the detailed plan for it;
  the rest of the plan for getting Bellman's definitions to the sessions; the comparator plan's decisions.
- **With the owner in the other sessions:** each repository's lines for its standing rules; Bellman's pages; the
  buffer-stock repository's draft pull request; HARK's #1913 [changelog-heading], its fixes and its release.
- **A machine's disk is full:** the paper's session's. Mail to it waits on that.

## After the memorial of 20:07

- **21:08:58, his word here: two merges; advice on the exponential's spelling; the design to Bellman's maintainer on
  his word; and the detailed plan** ([the rulings](../rulings/2026-12-03_two-merges-the-names-and-the-forks-part-pushed.md)).
  - A disk on another machine, the paper's session's, was read at 21:12:05: still full.
  - The fork's core, draft 9 as first built and the buffer-stock repository's files were read here; both other
    sessions were asked for their parts between 21:13 and 21:16. The two messages head themselves "about 21:25",
    a time written without reading the clock ([defects](../defects.md)).
  - The buffer-stock repository's session answered its seven questions before 21:23; Bellman's stamped its answer
    21:29. Each corrected its part of the draft afterward.
  - The plan was written by 21:32 and given to him: [the plan of the two merges](../plans/2026-12-03_the-two-merges.md).
    Its advice on the exponential: `exp(D)`.
- **21:37:28, his word here: `exp(D)`; the plan, with its schema changes; the income shock's three fields kept.**
  Both sessions were told.
- **The names survey, 21:41 to 21:48.** Nineteen packages read in their sources and on their pages, SciPy and SymPy
  run; written into the ontology's `practice.md` and committed on the shared branch as c05b08e at 21:48:48
  ([the finding](../findings/2026-12-03_names-and-the-checks-of-draft-9-and-the-core/README.md)). Nine spellings
  were proposed to him with their counts.
- **21:50:42, his word here: yes to all; 21:51:00: the point mass is `PointMass`.** Both sessions were told.
- **Draft 9 revised, 21:52 to 22:17.**
  - The generator's check of a composition, the source's new rows and forms, a module of sample points with the file
    it writes, and the tests.
  - Found while building: a text must have one identity, so four charts took no form of their own; and a core test
    requires the core's names to be forms the ontology still writes, so the mappings were left to be marked
    deprecated with the core's change.
  - Sixteen deliberate errors were tried and fourteen caught; a test pinning the decided spellings was added, and
    eighteen of eighteen were caught.
  - Every job of the fork's CI was run by hand by 22:17:39, and the draft committed as 1d041e6 at 22:17:50.
  - It was shown to him. Bellman's session ran the test of Bellman's spellings at that commit against its own
    branch at 22:19:40: five passed, one skipped. It also corrected a point of its own on the ruling of 2026-10-20,
    which the rulings here had repeated.
- **22:54:38, his word here: push.** The fork's shared branch went from 7d8466b to 1d041e6, confirmed at 22:55:14.
- **22:56:01, his question here: whether the three shared branches agree now.** The other two were read at
  22:56:44, at b7ba9d0 and at Bellman's notes on names, and he was told: not yet, and what each needs.
- **The core's 0.4.0, 22:56 to 23:12.**
  - A new module with the core's own reader, what a text states, the two hashes and a request file's block; the
    classes without a default; the validator, the documents, and the ontology's mark of deprecation on the nine
    mappings; the fork's CI job with the core beside Bellman.
  - Fourteen deliberate errors were tried and twelve caught. One miss was real: `inf` written as a lower bound was
    read as no bound. It was fixed, a test was added for the other, and fourteen of fourteen were caught.
  - Every job was run by hand by 23:12:20, and the core committed as 6cb39e5 at 23:12:30. It was shown to him.
- **A question from the buffer-stock repository's session,** which he had asked there, shortly before 23:05:59 by
  its account, to consult the others: whether its draft pull request is out of date. Answered: it agrees with the fork's main, and the first
  merge brings it up to the shared branches.
- **Reported by the chain's session:** its three lines of the roll-call, added on his word there of 23:03:14.
- The day's last events are in [the journal of 2026-12-04](2026-12-04_session-record.md).

