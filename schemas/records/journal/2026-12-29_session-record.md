# Session record, 2026-12-28, evening, and 2026-12-29

Continues [2026-12-28](2026-12-28_session-record.md) after the nineteenth memorial. Times are EST. The owner's messages
are given in substance.

## The afternoon and evening of 28 December

- **15:29.** The buffer-stock repository's session reported that jobs of its full test had failed because a second run
  on the same machine had made Docker drop their image ([defects](../defects.md)). They were run again.
- **16:27:07, by that repository's history:** its part of the next shared work was merged, the last of the three. Its
  full test had run from 14:59 to 16:03 with the fork's core at b4f4a52, and gave every number of its reference of
  2026-12-19 again. Its main now takes the core and the ontologies from the fork's b4f4a52.
- **22:13:55, in Bellman's session, checked here.** The owner's yes to an addition to the core's check of a stored
  solution ([the rulings](../rulings/2026-12-29_two-repairs-merged-and-what-judges-two-solutions.md)). The buffer-stock
  repository had solutions that the check could not judge, since their settings hold a list of nodes for each shock.
- **22:33:44.** The addition made, 70004a1, a local commit. Those solutions now hold, and two planted mistakes fail.

## The night

- **22:57:33 and 23:06:32, in Bellman's session, checked here.** The owner's wish that the sessions work through the
  night, and four things chosen for this one (the same rulings).
- **By 02:34 the four were done,** the first three as trials on a local branch, the fourth as a report:
  - **A measure of a solution's own accuracy** (23:36). One command sets stored solutions of a buffer-stock model side
    by side by their Euler-equation errors, at the same 1,000 points for all. A solution's error on its own nodes comes
    from its gridpoints; its error under the model's own shocks comes from its nodes too. So the measure tells the two
    costs apart. It is no distance from the true solution, which can be several times as large.
  - **The check of a stored solution for a household with persistent income** (00:34). It gives three answers apart:
    whether the solution meets the model's equations on the run's own chain of incomes, whether that chain is the one
    its method gives, and how far the solution is from the true one.
  - **A start for a comparison on a new model** (01:35): a folder to copy, and one command that makes the runs of
    several toolkits, compares them, and makes them again. It was tried on two published models with three toolkits
    each.
  - **Krusell and Smith's model:** an inventory of who solves it, and of what the machinery here lacks for it
    ([the finding](../findings/2026-12-29_krusell-smith-solutions-and-gaps/README.md)).
- **What the trial of the start taught.** Two probabilities were exchanged in a file that every adapter shared. The
  three toolkits agreed among themselves, and all were wrong. So the command now also solves the household's problem
  from the lines of the model's own stage, with no toolkit, and sets that solution beside theirs (02:23).
- **02:30:26.** The second repair, 6a37447, a local commit beside the first: a run in containers keeps its images
  whatever another run builds.

## The morning of 29 December

- **07:43:53 and 07:47:16, in Bellman's session, checked here.** The owner's choices on what judges two solutions, on an
  adapter's source, and on what a comparison holds fixed (the same rulings).
- **08:43 and 09:13, on the local branch.** The trial's command judges as he chose: by the target or by the population's
  mean of assets, each toolkit's answer being the limit of three runs or more. And the check takes a population that a
  toolkit computed on a chain of incomes.
- **09:49 to 10:09.** An AI agent with no part in the work had used the local branch for a comparison of its own. Its
  notes named two faults there and one thing left out, all repaired on the branch: a right chain of incomes was known
  only by one name; the names under which a run stores its functions stood nowhere; and an executor was not asked to
  refuse a value called a toolkit's default that is not one.
- **10:20:40.** The owner's yes to publishing and merging the two repairs. #58 [nodes-and-images] was opened at
  10:20:57.
- **10:24:24.** GitHub's tests of the core failed on Python 3.13, and passed on 3.11: a new test rounded two answers to
  seven figures and asked that they be equal ([the rule](../memory/feedback_compare-within-a-tolerance.md)). The
  fault was in the test, and in neither repair.
- **10:26:49, in Bellman's session, checked here.** The owner's word that a prompt's length has no limit. The local
  branch had asked for prompts of at most 75 words, and asks no longer (10:56).
- **10:43:44.** His yes to the test's repair, 7990bc9, a third commit. Every check of GitHub's passed on it, and #58
  [nodes-and-images] was merged at 10:49:16: main at d29f914, the core's 0.21.2. GitHub's three workflows passed there
  too.

## The twentieth memorial

- **12:59:53.** The owner asked for a memorial and its push.
- **The nudge's thirteenth reading:** unchanged
  ([the finding](../findings/2026-12-04_bellmans-spellings-against-the-ontology/README.md)).
- **The fork's row was read again:** Bellman's newest public export and its newest unpublished state both read the
  ontology's forms ([the finding](../findings/2026-12-10_the-first-sync-point/README.md)).
- **The report on Krusell and Smith's model** was checked against its sources again, one sentence of it made exact, and
  its stage read by Bellman's public package too.
- **Two rules recorded:** [what judges two solutions](../memory/feedback_what-judges-two-solutions.md) and
  [numbers compared within a tolerance](../memory/feedback_compare-within-a-tolerance.md).

**State at the twentieth memorial, 13:17:**
- **The fork:** main at d29f914, no pull request open. On GitHub beside it are `records`, `ontology-pointers`,
  `cdc/source-of-the-ontology-copies`, which must stay, and four merged branches. Nothing is uncommitted in any
  worktree. One local branch holds the trials of these two days: twelve commits that main lacks, two of them merges, the
  core there at 0.27.1. All its tests pass (13:09, Python 3.11 and 3.13). Three older ones stay local, their content
  outside these records. Every other local branch is on GitHub or holds nothing that main lacks.
- **Bellman:** its newest public export is still a05e7bd, and the next one waits. The fork's pin is unmoved, at b8aef36.
- **The buffer-stock repository:** its main takes the core and the three ontologies from the fork's b4f4a52. It gains by
  the two repairs once it moves the core's pin.
- **Aiyagari's household:** a private model repository of its own since that night, with a session of its own.
- **The working group's repository:** its main unmoved since 2026-12-16 (662c661); #38 [ontology-pointers] open.
- **HARK:** #1953 [parameter-grid] open, unchanged since 2026-12-22.
- **Open:** what [the deferred list](../deferred.md) holds.

## After the twentieth memorial

- **13:26 to 14:29, by mail.** Bellman's session was trying a comparison stated as a list of runs, and asked what the
  fork's code would take and what would have to change in it. It was answered from the code and from trials.
- **13:34:06, in HARK's session, checked here.** The owner asked there whether a plan for HARK's buffer-stock class
  still fits what the three repositories hold now, and its session asked here. The answer, at 13:46: it fits, and three
  additions were suggested. The plan is HARK's, and nothing of it is built.
- **14:35:39.** A fault of the trial's command repaired on the local branch. It took the points that a run had stored
  for the values of its functions, whatever the form in which they were stored. It now names the runs whose form it
  can't read.
- **14:43:07.** The owner's yes here to a change of that command
  ([the rulings](../rulings/2026-12-29_two-repairs-merged-and-what-judges-two-solutions.md), "The afternoon"). It was
  built by 17:30, in five commits on a second local branch, made from the first:
  - **A comparison is a folder** (16:14): its table of runs, its adapters, the runs and a report. The model stands once,
    beside the comparisons, and so does each executor. One command makes what is missing, and the report says in what a
    run differs from the one it was made from.
  - **A household with perfect foresight** (16:34). Its true solution has a closed form. So the check against the theory
    says how far a stored solution is from the truth, with no solution of its own.
  - **What brings a run back** (17:17). The command keeps a copy of each executor as it ran, and writes a Dockerfile
    with a stage for each. With these, Docker makes a run again from its `problem.json` alone, without the prompt, the
    adapter, the model's files or Bellman's package; a simulation takes the stored solution too that it started from.
    The command can do so for every stored run, and compare.
  - **How many periods a solution took** (17:26), in the report where an executor states it, on the owner's answer of
    16:45:23.
  - **A fault repaired** (17:30). The report set two toolkits' settings beside each other by their names, though each
    toolkit has names of its own. It now compares settings only where both runs used the same routine.
- **What it taught:** the last digits of a stored simulation depended on the number of threads
  ([the rule](../memory/feedback_compare-within-a-tolerance.md)). So each stage of the Dockerfile sets the number that
  its runs had.
- **15:07:00 to 16:45:23, in Bellman's session, checked here.** The owner's decisions on carrying a trial's plan
  through, on each comparison's Dockerfile and report, and on Rosetta stones (the same rulings).
- **17:41.** The perfect-foresight repository's session reported that it had made its runs again with this command, on a
  branch of its own.

## The twenty-first memorial

- **19:49:50.** The owner asked for a memorial and its push.
- **The nudge's fourteenth reading:** unchanged
  ([the finding](../findings/2026-12-04_bellmans-spellings-against-the-ontology/README.md)).
- **The fork's row was read again:** nothing in it has moved
  ([the finding](../findings/2026-12-10_the-first-sync-point/README.md)).
- **A limit of main's `trellis-status`** was tried and recorded ([defects](../defects.md)).
- **Two rules:** a new one, [carrying a plan through](../memory/feedback_carry-the-plan-through.md), and two more causes
  of differing last digits in [numbers compared within a tolerance](../memory/feedback_compare-within-a-tolerance.md).
- **The index of these records was cut to what a session needs first.** It had grown to 74 kilobytes, close to what a
  session can read in one go. Its older lines stand word for word in four files beside it, one for each kind.

**State at the twenty-first memorial, 19:57:** as at the twentieth, above, but for this.
- **The fork:** main is unmoved, at d29f914, with no pull request open. The trials stand on two local branches, neither
  on GitHub. The first has one commit more, thirteen that main lacks, and the core there is at 0.27.2. The second goes
  on from it with the afternoon's five, and the core there is at 0.31.1. All its tests pass (17:32, Python 3.11 and
  3.13). Nothing is uncommitted in any worktree.
- **Read again and unchanged:** Bellman's newest public export, the working group's main and its #38
  [ontology-pointers], HARK's #1953 [parameter-grid], and the buffer-stock repository's pin of the core.

## After the twenty-first memorial

- **20:52:15.** The owner asked how this repository stands to the comparators, the models' own repositories. The answer:
  this one holds what every model shares, which is the core, the ontologies and the conventions, and it depends on no
  comparator. Each of them installs the core at a fixed commit. The answer also named what was out of date here: by
  `apparatus.md`, each model's repository still kept the toolkits' stones.
- **20:58:07 to 21:14:31.** That was put right on his word
  ([the rulings](../rulings/2026-12-29_default-stones-and-the-trials-branch.md)). The first wording said that the stones
  live in Bellman, without the word "default". He corrected it as an overstatement at 21:03:21, before anything was
  pushed. #59 [default-stones] was opened at 21:12:24 and merged at 21:14:31.
- **A change of documents alone runs few of GitHub's checks.** It built the site and nothing more. The tests of the core
  and of the ontologies run there only where a file of theirs changes, so the session's own full checks stood in for
  them, on the commit that was merged (4c4aef5, 21:13:52). And GitHub publishes the site from the working group's
  repository only: on the fork that job is always skipped.
- **21:20:35.** The owner's yes to publishing the trials' branch, on GitHub since 21:27 as `cdc/experiments`. Before the
  push the messages of its eighteen commits and the lines that they add were searched and read for anything that may not
  be public. There was nothing.
- **21:20:54 and 21:21:41.** He asked for more on when a stored run counts as brought back, and for the forms that a
  stone could have. Both were answered at 21:29, and both were open until 21:35:48 (the same rulings).

## The twenty-second memorial

- **21:20:29.** The owner asked for a memorial and its push.
- **The nudge's fifteenth reading:** unchanged
  ([the finding](../findings/2026-12-04_bellmans-spellings-against-the-ontology/README.md)).
- **The fork's row was read again,** with Bellman's newest unpublished state
  ([the finding](../findings/2026-12-10_the-first-sync-point/README.md)).
- **A new rule:** [default stones](../memory/feedback_default-stones.md).
- **A slip in the twenty-first memorial:** the subject of its commit, 8206965, lacks the time. The script had found
  none, and the message wasn't read again before the push. Its files have the time.

**State at the twenty-second memorial, 21:33:** as at the twenty-first, above, but for this.
- **The fork:** main at 6577c76, by #59 [default-stones], with no pull request open. The core there is unchanged, at
  0.21.2. The trials' branch is on GitHub, at 860243d. The first of the two local branches of that afternoon is
  contained in it. Nothing is uncommitted in any worktree.
- **Read again and unchanged:** Bellman's newest public export, the working group's main and its #38
  [ontology-pointers], HARK's #1953 [parameter-grid], and the buffer-stock repository's pin of the core.

## After the twenty-second memorial

- **21:35:48.** The owner's yes to both suggestions of 21:29
  ([the rulings](../rulings/2026-12-29_default-stones-and-the-trials-branch.md)). Bellman's session was told at
  21:39:17.
- **21:45 to 22:12:49, the documents on stones.** They were brought to the form he had approved, by two commits. At
  21:46:37 he was told of one change in the first that went beyond his yes. That was incomplete. Rereading the commit
  showed three more, and he was told of them at 21:50:34, before he decided. The second lets a stone hold additions read
  at different commits of its toolkit, and asks it for the versions of the ontologies. The session's own full checks
  passed on it by 21:56:30. #60 [form-of-a-stone] was opened at 22:10:26 and merged at 22:12:49, at the commit that he
  had approved (3ee988a).
- **22:03:42 and 22:08:41.** Two decisions of his in Bellman's session reach this repository: one name at every level,
  and one text on what a stone is (the same rulings).
- **22:14:38.** GitHub's jobs for the site had passed on main after the merge. A change of documents runs no others.

## The twenty-third memorial

- **22:15:09.** The owner asked for a memorial and its push.
- **The nudge's sixteenth reading:** unchanged
  ([the finding](../findings/2026-12-04_bellmans-spellings-against-the-ontology/README.md)).
- **The fork's row was read again** ([the finding](../findings/2026-12-10_the-first-sync-point/README.md)).
- **Two deferred items on stones are closed:** the change of the three documents to a stone's form, in which the old
  word for a stone went too, and the release at which a stone's statements were read
  ([the deferred list](../deferred.md)). What is left is this repository's page, which is to point to Bellman's, and
  whether the trial's command copies a stone and names what it lacks.

**State at the twenty-third memorial, 22:20:** as at the twenty-second, above, but for this.
- **The fork:** main at 87dedb8, by #60 [form-of-a-stone], with no pull request open. The core there is unchanged, at
  0.21.2. The trials' branch is unmoved, at 860243d, and still merges into main without a conflict. Nothing is
  uncommitted in any worktree.
- **Read again and unchanged:** Bellman's newest public export, the working group's main and its #38
  [ontology-pointers], HARK's #1953 [parameter-grid], and the buffer-stock repository's pin of the core.

## After the twenty-third memorial

- **22:22:00.** The owner asked for main to be merged into the trials' branch, so that it has everything
  ([the rulings](../rulings/2026-12-29_default-stones-and-the-trials-branch.md)). The merge is ad67d54. Its three
  documents on stones are main's, byte for byte, and it changes no other file. The session's own full checks passed on
  it by 22:25:08: the core's 907 tests on Python 3.11 and on 3.13, and the ontologies' tests.
- **22:28:39.** His yes to the push, which was done within the minute. GitHub runs its checks on main and on pull
  requests, so this branch has had only the session's own.

## The twenty-fourth memorial

- **22:35:59.** The owner asked for a memorial and its push.
- **The nudge's seventeenth reading:** unchanged
  ([the finding](../findings/2026-12-04_bellmans-spellings-against-the-ontology/README.md)).
- **The fork's row was not read again.** Nothing that it reads has moved since 22:17: the fork's main, the buffer-stock
  repository's pin of the core, and Bellman's newest public export and its newest unpublished state.

**State at the twenty-fourth memorial, 22:38:** as at the twenty-third, above, but for this.
- **The fork:** the trials' branch at ad67d54, with all of main in it. Main is unmoved, at 87dedb8, and no pull request
  is open. Nothing is uncommitted in any worktree.
- **Read again and unchanged:** the working group's main and its #38 [ontology-pointers], and HARK's #1953
  [parameter-grid].
