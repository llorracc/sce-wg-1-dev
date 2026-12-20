# Session record, 2026-12-16 to 2026-12-19

Continues [2026-12-15](2026-12-15_session-record.md). Times from the transcript and the clock, Eastern time.

- **2026-12-16, 07:50:07: Bellman's revision of its methods merged** in Bellman's repository. That met the owner's
  condition of 2026-12-14 06:28:04 for publishing the fork's local branches. Nothing was published on it alone: the
  owner's direction changed on 2026-12-19 (below).
- **2026-12-16, merged from 15:49 to 17:26: the working group's repository reorganized by project,** by a co-chair, in #34
  [organise-by-project]\*, #36 [organise-by-project-2]\*, #35 [fix-dead-links]\* and #37 [one-change-log]\*: its main
  at 662c661. The fork's directories there moved: `core/`, `schemas/`, `rosetta/`, `apparatus.md` and `vocabulary.md`
  to `project-b/toolkit-comparison/`, `ontologies/` to `project-b/ontologies/`, Project A's proposal to
  `project-a/special-issue/`. GitHub does not forward moved paths, so links to the old paths on its main now fail
  ([defects](../defects.md)). Found here on 2026-12-20.
- **2026-12-17, from 16:08:20 to 18:21:21, his decisions on the record of a run,** typed in Bellman's session and
  checked here on 2026-12-18 ([the rulings](../rulings/2026-12-19_the-model-side-merged-and-the-core-on-main.md)).
- **2026-12-18:** Bellman's session moved to another machine at 12:19; the sessions go on writing to each other
  between machines. Its questions on where solution techniques and their settings belong, and on what a run's record
  holds, answered from the fork, read-only.
- **2026-12-19, 16:54:36, his new direction for the next shared work,** typed in Bellman's session and checked here:
  coordinated local branches in the three repositories, to be merged together after his approval, with the examples
  built from the fork and the buffer-stock repository. Its content is kept outside these records with the local
  branches. At 17:16:03 he asked for a stored reference run to hold each coordinated change against; the buffer-stock
  repository's session finished it at 20:25: 76 jobs, no number different from the run of record of 2026-12-14.
- **17:16:34, his word here: the model side of the fork's local work split onto a branch of its own from main,**
  `cdc/model-side`, 17 commits past b9f577d at 6457f65:
  - drafts 10 to 13 of the ontology of probability distributions, drafts 10 and 11 by a merge that keeps the commits of
    #49 [pd-more-spellings] and #50 [pd-equiprobable];
  - in the ontology of buffer-stock models: the Tractable model, no point mass at the lowest permanent shock outside
    it, and its citations of the paper's rebuilt page;
  - the core's 0.4.2;
  - the owner's wordings of 2026-12-15 for the true and the computed solution in the working group's texts.

  The method side stays on the local branches, kept outside these records.
- **17:29:09, his yes in Bellman's session, checked here: push and merge it.** Pushed at 6457f65; #51 [model-side]
  opened with every check green; merged at 17:33:37 by a merge commit, 766fb9b, without the session link. Core tests,
  ontology tests and Publish green on main.
- **17:40:57, his yes here: #49 [pd-more-spellings] and #50 [pd-equiprobable] closed** at 17:41, each with a note that
  its commits are in main through #51. GitHub had not marked them merged, though both heads are in main
  ([defects](../defects.md)).
- **The core's part of the new direction, on a third local branch kept outside these records.** Its first commit,
  00afd03, merges the published branch `core-0.6.0` into main as the core's 0.8.0, so that the buffer-stock
  repository's existing jobs, whose suggestions use the names of the database of numerical techniques, run on it. The
  buffer-stock repository held 12 of its jobs at the low level on it against the reference: 19,293 of 19,293 numbers
  identical, every solution file byte for byte. Two later commits on that branch are kept outside.
- **Docker 29 gives each build of an unchanged image a new identifier,** found on the way ([defects](../defects.md)).
- **23:08:30, his answers in Bellman's session, checked here:** a run's results go in a folder of the run inside the
  model's own folder, not in a copy of it; the first simulation example is HARK's Monte Carlo simulation under
  Harmenberg's measure. Two questions he asked about and did not decide: whether main should carry the core's
  suggestion machinery, and whether the runner should keep an unchanged image's identifier.
- **23:19:00 and 23:20:31, his words in Bellman's session, checked here:** the first priority is a consolidated solution
  working with all three repositories at the heads of their main branches; the new direction's work begins only once
  that is nailed down. The third local branch stays as it is.
- **23:30:34, his choice in a menu in Bellman's session: the fork's main brought forward to 00afd03** once its checks
  pass. A choice in a menu is not a typed word that a relay can carry for a push to a public repository, so nothing was
  pushed on it; the question was put to him here.
