# The first sync point of the next shared work: the fork's row, 2026-12-10

A **sync point** is a recorded state of the three repositories that share the next work (Bellman, this fork and the
buffer-stock repository) from which the next step starts:
- each repository's branch for that work is at a recorded commit, with nothing uncommitted on it;
- every reference between the three is at those commits, or named as a deliberate exception with its reason;
- each session's checks run against the others' commits, and each answers "in sync";
- one table, kept by Bellman's session, holds the rows, and each repository repeats its own row in its own records.

Each step moves the sync point to the next the same way. This one, the first, is called S0. The owner asked for it on
2026-12-10 at 21:09:23 in the buffer-stock repository's session (checked here): the three repositories should each have
a branch fully in step and coordinated with the others before any of them advances. That session proposed the form at
21:12, and the three sessions agreed to it. He confirmed the form at 22:35:51 in Bellman's session (checked here)
([the memory](../../memory/feedback_advance-from-a-sync-point.md)).

## The fork's row at S0

- **The commit: b9f577d,** the fork's main, the merge commit of #48 [pd-operations]. The fork's branch for the next
  shared work is at the same commit and stays on this machine for now, by the owner's answer of 18:13:03 in Bellman's
  session (checked), which set no end; the others pin and check b9f577d as main.
- **Nothing uncommitted:** the records at 196def6, clean and pushed; the four worktrees (main,
  `cdc/harmonize-probability-distributions`, `pd-draft-10` and `pd-draft-11`) clean, each equal to its branch on
  GitHub; no stash; every local commit on GitHub.
- **Deliberate exceptions:**
  - #49 [pd-more-spellings] (d13a2d2) and #50 [pd-equiprobable] (6f39a7e), drafts stacked on
    `cdc/harmonize-probability-distributions` at ef7389f: the first step after S0. #49 changes the core's copy of the
    forms in its header, so it takes the core to 0.4.1 first; it moves to the next shared branch once that branch is on
    GitHub. The old base stays until then: GitHub's documentation says that deleting a merged pull request's head branch
    moves the open pull requests based on it to that pull request's base, which would point #49 at main.
  - Bellman's public package at d0aef6b, pinned by `ontologies/probability-distributions/test_bellman_reads.py` and the
    CI job that runs it, until Bellman's next export: the fork's CI can install only a public commit.
  - Readings of public pages, at no commit: Bellman-SYM's wiki slugs in
    `ontologies/buffer-stock-models/bellman-concepts.txt` (read 2026-10-31; every page answered on 2026-11-14), and the
    anchors of the paper's published page in `bst-anchors.txt` (read 2026-10-31 and 2026-11-16). Each is reread when
    its page changes: the wiki at Bellman's export, the anchors if the paper's rewrite changes its page.
  - The ontology of buffer-stock models names the buffer-stock repository as the home of its families `bst-natural/1`
    and `bst-artificial/1`, with their schemas' paths, at no commit: a family's version is in its name, and the
    repository is private.
- **Fixed citations outside the three,** which do not move with a sync point: HAFiscal-QE at 1afdf80, the fork's own
  schemas at d8f65e2, econ-ark's notation registry by its version 8.0.0, ProbOnto at 9a5a702c, HARK at c9f3988047 and
  Octave's statistics package at d27286c7d5. The core pins nothing.

## The other two rows

- **The buffer-stock repository's:** its code commit 2d2c608, under its branch's head 097aa26, recorded on the owner's
  word there at 21:14:52. It pins the core and copies both ontologies at b9f577d; the checks below found it in sync.
- **Bellman's:** recorded by Bellman's session on the owner's word there at 22:24:13, by its report. Its branch for the
  next shared work is at its main, with nothing merged into it and nothing uncommitted, and it pins no other repository.
  The table of the three rows is kept in its records.

## The checks

```bash
# The fork's test of Bellman's reads at S0's commit, against Bellman's development main of 2026-12-10, the commit of
# Bellman's row; both copied by git archive, nothing built inside either clone
git archive b9f577d ontologies/probability-distributions core | tar -x -C <copy>/fork
git -C <Bellman's clone> archive <its row's commit> packages/bellman | tar -x -C <copy>/bellman
cd <copy>/fork/ontologies/probability-distributions
env -u REQUIRE_BELLMAN uv run --no-project --python 3.12 --with pyyaml --with jsonschema --with numpy --with pytest \
    --with ../../core --with "bellman @ <copy>/bellman/packages/bellman" pytest -q -rs test_bellman_reads.py

# The buffer-stock repository's row, read-only in its clone: its ontology copies against the fork's trees, and every
# commit at which it names the fork or Bellman outside its records
git rev-parse 2d2c608:ontologies/probability-distributions 2d2c608:ontologies/buffer-stock-models   # there
git rev-parse b9f577d:ontologies/probability-distributions b9f577d:ontologies/buffer-stock-models   # here
git grep -h -o -I -E 'sce-wg-1-dev[^ )"]*[@/=]([0-9a-f]{7,40})' 2d2c608 -- . ':!schemas/records'
git grep -h -o -I -E 'econ-ark/bellman[^ )"]*[@=]([0-9a-f]{7,40})' 2d2c608 -- . ':!schemas/records'
```

- **Bellman's development main reads S0's forms** (21:17:56): 6 passed, 1 skipped. The skipped test checks that the
  package came from the pinned commit, and skips for a package installed from a folder. The same test on #48's tested
  head ef7389f, whose tree b9f577d has, gave the same that afternoon.
- **Bellman's public package reads them:** CI on b9f577d passed all eight jobs that ran: the core's tests on Python 3.11
  and 3.13; the ontologies' three, the probability distributions, the buffer-stock models and Bellman's reads at
  d0aef6b; and the publishing workflow's assemble, wg1 and primer. Its deploy job was skipped, since it runs only in
  the working group's repository.
- **The core did not change** between the buffer-stock repository's old pin, 6cb39e5, and b9f577d: the core's tree is
  533ff00 at both, its version 0.4.0.
- **The buffer-stock repository's row is in sync** (22:14), at its code commit 2d2c608, under its branch's head
  097aa26:
  - both its ontology copies are the fork's trees at b9f577d, 1ed19ea and adac2e5;
  - outside its records it names the fork at b9f577d 23 times, and at d8f65e2 3 times, the copied ontology's own
    citation of the schemas;
  - it pins Bellman's public package at ac243808 nine times and at d0aef6b once, in its copy of the fork's test, both
    named as exceptions until the export;
  - 40 places still name 6cb39e5, all recording what ran on 2026-12-04: 38 execution records, the comment of its
    file of runs of record, and one sentence of `schemas/shock-laws.md`. They are rightly unchanged.

## After S0: the night of 2026-12-10 to 2026-12-11

- **Four steps of Bellman's work not yet public were checked** under the owner's standing instruction of 23:35:44, at
  23:39, 00:08, 01:11 and 01:28. Against each, the fork's test of Bellman's reads at b9f577d gave 6 passed and 1
  skipped, with no warning. A reading of each step's change found nothing in the fork that names what it changes. The
  fork answered "unchanged" to each. Their content and commits are kept on the session's machine.
- **The buffer-stock repository** made its top-level folder `bellman/` the one source of the buffer-stock models'
  Bellman files (8721d99), on the owner's decision of 22:35:51. Its references to the fork were read again and are
  unchanged.

## The row read again, 2026-12-23

At 00:03:10 the owner asked whether the fork's main is fit to have a branch cut from it for the next shared work of the
three repositories. Its tests ran from 00:03 to 00:05, and its test of Bellman's reads again at 00:33.

- **The commit: 1844486,** the fork's main, the same here and on GitHub, with no pull request open and nothing
  uncommitted in any worktree.
- **Main's own tests pass,** on GitHub and here: the core's, 173 passed and 2 skipped on Python 3.11 and on 3.13; the
  ontology of probability distributions', 38 passed and 1 skipped; the ontology of buffer-stock models', 54 passed.
- **Bellman reads its forms.** Bellman's public package at the pin, b8aef36: 7 passed. Bellman's newest unpublished
  state, of 00:12 that night: 6 passed. The seventh test asks that the package come from the pinned commit, and with
  `REQUIRE_BELLMAN` set it fails for a package installed from a folder, as it should.
- **The buffer-stock repository's references to the fork,** on its main and on its working branch: the core at 7fe8e0c,
  the coordinated reference's commit, whose `core/` is the same tree as main's (e685af8); and the ontologies copied from
  93a5399, a public commit not in main, on a branch that stays for that purpose.

The next shared work was held at 00:26:52 that night, before any step from this row
([the rulings](../../rulings/2026-12-23_the-finished-branches-deleted-and-the-next-shared-work-held.md)).

## The row read again, 2026-12-27

Read at 22:40 and 22:47, at the seventeenth memorial. The next shared work has gone on since 2026-12-23 at 01:20:01, on
local branches ([the rulings](../../rulings/2026-12-27_the-next-shared-work-goes-on-and-the-techniques-database.md)).

- **The commit: 1844486,** the fork's main, unmoved, the same here and on GitHub, with no pull request open. Its own
  tests were not run again.
- **Bellman reads its forms.** Bellman's newest public export, a05e7bd: 6 passed. Bellman's newest unpublished state, of
  10:51 that day: 6 passed. The seventh test asks that the package come from the pinned commit.
- **The buffer-stock repository's references to the fork,** on its main and on its working branch: unchanged, the core
  at 7fe8e0c and the ontologies copied from 93a5399, whose three folders its copies equal.

## The row read again, 2026-12-28

Read from 14:30 to 14:31, at the eighteenth memorial, after the fork's part of the next shared work was merged
([the rulings](../../rulings/2026-12-28_the-next-shared-work-merged-in-the-fork.md)).

- **The commit: b4f4a52,** the fork's main, the same here and on GitHub, with no pull request open. GitHub ran its tests
  there: the core's on Python 3.11 and 3.13, the three ontologies' and Bellman's reads at the pin all passed.
- **Bellman reads its forms.** Bellman's newest public export, a05e7bd, and its main after the merge of its part that day:
  6 passed with each. The seventh test asks that the package come from the pinned commit. It failed with the export,
  which is newer than the pin, and was skipped with the other, which was installed from a folder.
- **The buffer-stock repository's references to the fork,** on its main and on its working branch: unchanged, the core at
  7fe8e0c and the ontologies copied from 93a5399, whose three folders its copies equal. They move when its own part is
  merged.

## The row read again, 2026-12-29

Read from 13:01 to 13:14, at the twentieth memorial, after two repairs of the core were merged
([the rulings](../../rulings/2026-12-29_two-repairs-merged-and-what-judges-two-solutions.md)).

- **The commit: d29f914,** the fork's main, the same here and on GitHub, with no pull request open. GitHub ran its tests
  of the core there, on Python 3.11 and 3.13, and all passed. The ontologies are the ones of b4f4a52, file for file.
- **Bellman reads its forms.** Bellman's newest public export, still a05e7bd, and its newest unpublished state: 6 passed
  with each. The seventh test asks that the package come from the pinned commit, and was skipped with both, since each
  was taken from a folder.
- **The buffer-stock repository's references to the fork,** on its main: the core at b4f4a52, and its copies of the
  three ontologies equal to that commit's folders. They moved when its part was merged, on 2026-12-28 at 16:27:07.

**Read again at 19:52 the same day,** at the twenty-first memorial: the fork's main and the buffer-stock repository's
pin of the core are unmoved. Bellman's newest public export and its newest unpublished state, of 16:44 that day, read
the forms: 6 passed with each. The seventh test failed with the export, which is newer than the pin, and was skipped
with the other.

**Read again at 21:28 the same day,** at the twenty-second memorial: the fork's main is at 6577c76, by a merge that
changed two documents and no file of the core or of an ontology, and the buffer-stock repository's pin of the core is
unmoved. Bellman's newest public export and its newest unpublished state, of 20:17 that day, read the forms: 6 passed
with each. The seventh test went as at 19:52.

**Read again at 22:17 the same day,** at the twenty-third memorial: the fork's main is at 87dedb8, by a merge that
changed three documents and no file of the core or of an ontology. The buffer-stock repository's pin of the core is
unmoved, and so are Bellman's newest public export and its newest unpublished state. Both read the forms: 6 passed with
each. The seventh test went as at 19:52.

## The row read again, 2026-12-30

Read from 16:30 to 16:40, at the twenty-fifth memorial, after the trials were merged
([the rulings](../../rulings/2026-12-30_the-trials-on-main-and-how-a-comparison-counts.md)).

- **The commit: bf07c90,** the fork's main, the same here and on GitHub, with no pull request open. The core there is
  0.35.2, and GitHub ran its tests on the merged commit, aff3d2e, on Python 3.11 and 3.13: all passed. The ontologies
  are still those of b4f4a52, file for file.
- **Bellman reads its forms.** Bellman's newest public export, still a05e7bd, and its newest unpublished state, of 15:46
  that day: 6 passed with each. The seventh test failed with the export, which is newer than the pin, and was skipped
  with the other.
- **The buffer-stock repository's references to the fork,** on its main: unmoved, the core at b4f4a52.

## The row read again, 2027-01-01

Read from 23:35 to 23:39, at the twenty-sixth memorial, after eight pull requests were merged
([the rulings](../../rulings/2027-01-01_names-for-starts-grids-and-targets.md)).

- **The commit: 03e7874,** the fork's main, the same here and on GitHub, with no pull request open. The core there is
  0.41.0, and GitHub ran its tests on that commit, on Python 3.11 and 3.13: all passed. Two of the three ontologies have
  changed since b4f4a52: the database of numerical techniques, from draft 6 to 9, and the ontology of buffer-stock
  models, from draft 4 to 5. That of probability distributions is the same file for file.
- **Bellman reads its forms.** Bellman's newest public export, still a05e7bd, and its newest unpublished state, of 18:16
  that day: 6 passed and 1 skipped with each. The skipped test asks that the package come from the commit that the pin
  names, and here each was read from a copy.
- **The buffer-stock repository's references to the fork,** on its main: unmoved, the core at b4f4a52.

## What it establishes, and what it does not

- **Established:** at S0, Bellman's public package at its pin and its development main at its row's commit both read
  the fork's forms; and the buffer-stock repository references the fork only at S0's commit, apart from fixed citations
  and records of runs.
- **Not established:** what Bellman means by the forms; anything of Bellman's row beyond this test, which Bellman's
  session records; and that the buffer-stock repository's runs give their old results at S0. Its session reports that
  they do: every suite at its count, and all 57,879 leaves identical at every level.

- **The rows of 2026-12-23, 2026-12-27, 2026-12-28, 2026-12-29, 2026-12-30 and 2027-01-01 show the same two things and
  no more:** the forms are read, and the references are known. None of their tests solves a model, and none shows that
  what any of the three repositories computes is right.

## Pending

**As of 2026-12-23:** the first step below was taken on 2026-12-19, when #51 [model-side] brought the commits of #49
[pd-more-spellings] and #50 [pd-equiprobable] to main, with the core's 0.4.2. The new direction of that day then took
the place of the plan that S0 began. **As of 2026-12-27:** the next step is Bellman's part merged, and then the fork's,
on the owner's word. **As of 2026-12-28:** both are merged; what remains is the buffer-stock repository's part, and the
fork's pin of Bellman after its next public export. **As of 2026-12-29:** all three parts are merged; what remains is
that pin.


- The first step from S0:
  - #49 to the next shared branch with the core's 0.4.1, and #50 on it;
  - the buffer-stock repository's copies following;
  - the next shared branch to GitHub on the owner's word.
- At each later step, the fork's row recorded the same way, with the same checks.
