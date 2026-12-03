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
  [the memory](../memory/feedback_bellman-conflicts-wait.md)).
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
