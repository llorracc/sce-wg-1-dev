# The checks of draft 10: the ontology's own spellings for the Gumbel, the categorical distribution and the Markov chain

Draft 10 adds spellings in the ontology's own format for the three distributions Bellman-SYM writes that had none, on
the owner's words of 2026-12-04 from 16:32:11 to 16:32:54 ([the rulings](../../rulings/2026-12-04_draft-10-and-the-single-row-chain.md)).
It was built on a branch of its own, `pd-draft-10`, off the shared branch at ef7389f: commit 89838e8, then 21c560c,
the pull request #49 [pd-more-spellings], a draft into the shared branch.

## What was run

From `ontologies/probability-distributions` at each commit, with the commands of the fork's CI:

| suite | result |
|---|---|
| the ontology's tests | 32 passed, 1 skipped (the module that needs Bellman) |
| the job against Bellman's public package at d0aef6b, with the core beside it | 7 passed |
| the core's tests, on Python 3.11 and 3.13 | 134 passed each |
| the ontology of buffer-stock models | 43 passed |
| `generate.py --check`, `samples.py --check` | current |

GitHub's CI on #49 passed every job at 89838e8 and again at 21c560c, which changes only prose.

**Deliberate errors.** Ten errors were put, one at a time, into a copy of the folder, whose generator and tests were then
run ([the script](deliberate_errors_in_draft_10.py), [its output](deliberate_errors_in_draft_10.txt)). All ten are caught:
four by the generator and six by a test. On the first run one was caught only by a crash of the module that writes the
file of sample points, and one, the identity of a kernel at a state without its current point, was not caught. A
check in the generator and a test were added for them before the commit.

**Bellman's development branch.** Bellman's session ran the fork's test of Bellman's spellings at 89838e8 against the
package of Bellman's shared branch, whose package files are those of its main: 6 passed, and the seventh, which checks
the commit the package was installed from, was skipped (its report, 2026-12-04 at 16:53).

## What it establishes

- Each new form is its chart's own measure at its sample points: the Gumbel at 9, the categorical distribution at 4,
  and the Markov chain at 13 states of its sample points.
- Each text reads back to its point, the current point included, and is the form of no other chart. A current point
  that is none of the points is refused.
- Bellman's public parser gives each of the 185 texts of the file of sample points the tree the file records.
- No parameter-file form changed, so no parameter file's hash moves.

## What it does not establish

- That Bellman gives the new spellings a meaning: it parses them, and gives `Gumbel` and the kernel at a state no
  meaning yet. That is the second merge.
- That Bellman checks what the format requires. By its session's probe, Bellman accepts a Markov chain's current point
  that is none of its points ([deferred](../../deferred.md)).

## Pending

- #49 merges into the shared branch after #48 [pd-operations] has merged and the shared branch has taken main back.
