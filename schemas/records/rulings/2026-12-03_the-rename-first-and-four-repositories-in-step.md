# Rulings of the evening of 2026-12-02 and of 2026-12-03: the rename and the core's 0.3.0 first, and four repositories brought into step

Decisions recorded in substance, with the times of the owner's words from the transcripts; his words themselves are
kept on the machine of the fork's session. Words typed in another session are marked as reported: none of them was
checked here, and none approved a step in this repository.

## The evening of 2026-12-02, after the memorial of 16:30

- **22:48:56, here: restore the sessions that were open before the machine stopped.** Seven were restored at 22:49
  ([the journal](../journal/2026-12-02_session-record.md)).
- **22:56:14, here: confer with the buffer-stock repository's session, HARK's session and the session of the chain of
  model, solution and simulation,** on where the project stands and the path forward.
- **23:01:43, here: the rename of the parameter files' law names and the core's 0.3.0 first,** ahead of the chain
  forms and the multivariate families, as this session recommended. The buffer-stock repository's rename, rerun and
  run of record wait on it, and by its session's account nothing there uses the other two.
- **23:23:47, here: three recommendations taken.**
  - **The rename pushed, opened and merged by a merge commit,** as
    [#43 [law-names-0.3.0]](https://github.com/llorracc/sce-wg-1-dev/pull/43) (4cb7345), and the buffer-stock
    repository's session told the commit.
  - **#38 and #39 merged first,** so that 0.3.0 holds them:
    [#39 [core-tests-ci]](https://github.com/llorracc/sce-wg-1-dev/pull/39) (118f0bf) and
    [#38 [python-and-cases]](https://github.com/llorracc/sce-wg-1-dev/pull/38) (7d466f9).
  - **The test that turned on the clock fixed in a pull request of its own, before #39:**
    [#42 [kept-start-test]](https://github.com/llorracc/sce-wg-1-dev/pull/42) (7e03021).

## 2026-12-03

- **Reported by HARK's session, typed there at 09:23: merge HARK's #1876 [max-cycles]* and #1815
  [markov-shuffle-seeds]*.** HARK's main at 900744d3, checked on GitHub.
- **Reported by Bellman's session, typed there at 09:47:22: a list of open items for each of four sessions, and an
  order of work that brings their repositories into step.** The four are Bellman's session, HARK's, the buffer-stock
  repository's and this one. The compilation, corrected by each session, is folded into
  [the joint plan](../plans/2026-12-02_harmonize-probability-distributions.md), which stays the plan of record.
- **Reported by Bellman's session, typed in the buffer-stock repository's session at 10:52:26: commit and push its
  staged work, close its #4 and merge its #2, and make the rename in one step on the fork's commit.** Done there by
  11:01 but for the rename, which is under way; checked on GitHub at 11:03.
- **Reported by Bellman's session, typed there at 10:59:37: each session to put to him the decisions the order of work
  proposes he make in it.** Put to him here at about 11:07: the memorial, draft 7 and the plan for the multivariate
  families. The first and the last were taken that morning, as below.
- **Reported by Bellman's session, typed there at 11:02:58: Bellman's page on its families' names corrected** to name
  draft 6 of the ontology.
- **11:08:10, here: memorialize and push.**
- **Reported by Bellman's session at 12:29:17, typed in HARK's session at 11:11:34: two of three steps put to him
  there taken, HARK's tag `0.18.0.dev0` among them, and the third, a patch release 0.17.3, deferred.** The tag was
  pushed at 11:12:29, on 7ea1f2e7; read on GitHub at 12:29:26. The memorials of 11:17 and 12:28 gave it as waiting
  ([the defects](../defects.md)).
- **11:14:43, here: pursue the plan for the multivariate families,**
  [as proposed](../plans/2026-12-03_multivariate-families.md): its design, the canonical chart from a survey of
  package practice, and the built draft shown to him before it is pushed.
- **12:04:36 and 12:05:15, here: recommendations asked for, and all six taken.**
  - **Draft 7 built and merged first,** so that its number is the one the joint plan and Bellman's page already
    use: [#44 [pd-draft-7]](https://github.com/llorracc/sce-wg-1-dev/pull/44) (e3bc859).
  - **The multivariate draft merged as built, as draft 8,** with its charts by the Cholesky factor and by the
    precision matrix: [#45 [pd-multivariate]](https://github.com/llorracc/sce-wg-1-dev/pull/45) (8048ab0).
  - **A line in the core's README on synchronizing an environment after its pin moves,** in a pull request of its
    own: [#46 [pin-sync-note]](https://github.com/llorracc/sce-wg-1-dev/pull/46) (82aae8b).
  - **The three merged branches deleted,** after checking that no model repository can pin a commit only on them.
  - **One memorial at the end, pushed.**
  - **The comparator plan's three decisions and the suggestions on accuracy measures and Krusell–Smith left** until the
    four repositories are in step.
- **15:44:32 and 15:44:51, here: memorialize and push, with all the records updated.** The correction on HARK's
  tag recorded.
- **15:52:27, here: delete the merged branch `pin-sync-note`.** Done at 15:52:54, on the fork and here with its
  worktree, after checking that every commit of it is in main.
- **15:56:50, here: conflicts between the ontology and the way Bellman reads laws now are not fixed until the
  ontology's design is settled.** Said in answer to the explanation of a chain's kernel written with two arguments,
  its first the one row the previous state selects; that proposal is dropped
  ([the memory](../memory/feedback_bellman-kept-in-step.md)).
- **15:58:25, here: two recommendations taken, on how these records state the decision above and on word of it to
  Bellman's session; then memorialize and push.** Bellman's session was sent his words at 15:58:55, as information.
- **16:00:48, here, while this memorial was written: Bellman's session is still checked with, so that no change
  removes from the ontology an operation Bellman needs.** He asked whether that argues for continuing the work on
  the shared branch in Bellman's development repository; the question is open. Bellman's session was sent his
  words at 16:01:52.
- **16:08:13 and 16:11:45, here: "distribution", not "law", for a probability distribution, in this session from
  then on; the fork's documents and names changed at a later date, in one pull request of its own.** The item was
  added to [the deferred list](../deferred.md) and committed at 16:12:06 (986b802)
  ([the memory](../memory/feedback_distribution-not-law.md)).
- **16:12:41, here: memorialize and push.**

**What it supersedes:**
- **"Draft 6" as the chain forms and the multivariate families,** in the rulings of 2026-12-02 at 15:51:37. Draft 6
  as merged is the rename's written forms. `MarkovChain`'s state and the stationary distribution are draft 7, and the
  multivariate families a draft of their own after it.
- **The joint plan's order in which Bellman accepts its new spellings before the core's 0.3.0.** The core's 0.3.0
  came first, with its Bellman output unchanged; that output follows Bellman's names when Bellman publishes them.
- **The stage Bellman's names as one the fork waits on,** in the joint plan, and the deferred items that waited on
  Bellman publishing its names, by the word of 15:56:50. They wait instead on the ontology's design being settled.
- **A move of the test's pin at each export of Bellman,** in the design of draft 7. The test stays at d0aef6b.

**Continued in** [the rulings of the afternoon and evening](2026-12-03_distributions-as-operations-and-what-bellman-states.md),
which revise the entry of 15:56:50: since 16:17:50 Bellman is kept in step with the ontology.

**What stays open,** as of the fifth memorial of 2026-12-03:
- **With the owner here:**
  - the comparator plan's three decisions, and the suggestions on accuracy measures and Krusell–Smith, left by his
    word of 12:05:15 until the four repositories are in step;
  - whether the shared branch in Bellman's development repository goes on, to state what Bellman needs from the
    ontology ([deferred](../deferred.md)); Bellman's session sent its account of that at 16:03, in a message;
  - the change of "law" to "distribution" in the fork's documents and names, in one pull request of its own, at a
    later date.
- **Left until the ontology's design is settled:** Bellman's names, and the conflicts between the ontology and the
  way Bellman reads laws now.
- **Settled without a decision:** the buffer-stock repository's rename found no fault in the core 0.3.0, so no fix
  was needed here.
- **Waiting on his word that the fork has stabilized:** the working group's repository and the tag `v0.3.0`.
- **In the other sessions,** each on his word there: the buffer-stock repository's pin on HARK, kept at c9f39880
  through its rename, and its retake of the ontology's copy at draft 8; HARK's #1913 [changelog-heading], its fixes
  and its release; Bellman's own names. HARK's tag `0.18.0.dev0`, listed here until the third memorial, had been pushed
  at 11:12:29.
