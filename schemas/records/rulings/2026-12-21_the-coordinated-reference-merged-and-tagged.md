# Rulings of 2026-12-20 and 2026-12-21: the coordinated reference, merged and tagged

Decisions recorded in substance, with the times of the owner's words from the transcripts, Eastern time; his words
themselves are kept on the machine of the fork's session. They follow
[the rulings of 2026-12-16 to 2026-12-20](2026-12-19_the-model-side-merged-and-the-core-on-main.md). A word typed in
another session is marked as checked where the fork's session found it in that session's transcript.

**The coordinated reference** is one commit of each of the three repositories (Bellman, the buffer-stock repository and
this fork), with Bellman's public export, that one run of the buffer-stock comparison used. Each repository has it on a
branch of the same name, `cdc/coordinated-reference`, and in a pull request of that name.

## The coordinated reference, 2026-12-20

- **09:52:55, in Bellman's session, checked:** the commit from which the buffer-stock repository copies its ontologies
  gets a public home here. Pushed at 09:53:56 as `cdc/source-of-the-ontology-copies`, at 93a5399: 14 commits not in
  main, among them the database of numerical techniques at its draft 3. No pull request; main untouched.
- **10:07:01, in Bellman's session, checked:** the three sessions prepare the coordinated reference as local commits.
- **11:27:23, here:** the fork's part includes one line under `.github/`, so that CI installs the export of Bellman that
  the test pins.
- **11:33:02, in Bellman's session, checked:** the fork's branch pushed, at 7fe8e0c.
- **12:50:06, here:** #53 [coordinated-reference] opened as a draft.

## The working group's old addresses, 2026-12-20

- **16:35:23 and 17:27:27, in Bellman's session, checked:** a pull request to the working group's repository that keeps
  the ontologies' addresses of before its reorganization working, by two pointer files:
  econ-ark/sce-wg-1#38 [ontology-pointers], opened at 17:28:50. Merging it waits for his word.

## The merge and the tag, 2026-12-21

- **21:31:27, here:** yes to three steps, named in one question:
  1. #53 [coordinated-reference] merged into main by an ordinary merge at 7fe8e0c, its line under `.github/` included;
  2. the annotated tag `coordinated-2026-12-20` on 7fe8e0c itself, not on the merge commit;
  3. the pin moved to Bellman's export of 2026-12-21, b8aef36, by a second pull request, merged once its checks pass.

  Done by 21:40:15 ([the journal](../journal/2026-12-21_session-record.md)). His yes to the merge had been relayed at
  19:19:29 from Bellman's session and was not acted on: the question it answered did not say that the merge changes a
  line under `.github/`, which a relay cannot approve. Bellman's session agreed.
- **21:47:43, here:** this memorial, pushed with the fourteenth.

## Decided for the buffer-stock repository

How two solutions are compared, and the levels and the grid of its runs, were decided on 2026-12-20 and 2026-12-21 for
the buffer-stock repository, whose records hold those decisions. Nothing in the fork changes for them: the core's
checks can state the measure he chose as they are.

## Still open

- Whether the merged reference settles the consolidation that the new direction of 2026-12-19 waits for.
- The comparator change proposed on 2026-12-20: pairs of toolkits chosen by the discretizations they report.
- The tag in the other two repositories, each on his word in its own session.
- As before: the runner's image identity, the paper's two changed statements, the method side of the earlier local
  branches, the branches already in main, and the rulings of 9 to 15 December, kept outside these records.
