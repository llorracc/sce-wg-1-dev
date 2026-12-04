# The names survey, and the checks of the revised draft 9 and of the core's 0.4.0: what was measured

Measured on the night of 2026-12-03, while the first two stages of the fork's part of
[the plan of the two merges](../../plans/2026-12-03_the-two-merges.md) were built
([the rulings](../../rulings/2026-12-03_two-merges-the-names-and-the-forks-part-pushed.md)). The scripts here are the
ones that were run, and each `.txt` is its output.

## How the packages name what the forms need

The survey itself is in the ontology, `ontologies/probability-distributions/practice.md`, since the fork's commit
c05b08e. Nineteen packages were read, each in its own source at the tag of its version or on its reference page, the
files fetched from their public addresses between 21:41 and 21:48; SciPy 1.18.1 and SymPy 1.14.0 were run
(`scipy_sympy_names.py`). "Not found" means not found in the file or page read.

| what | what the packages do |
|---|---|
| a distribution brought to a stated mean and standard deviation | none of the 19 has the operation |
| the point mass | 7 name it: `Dirac` twice, `DiracDelta`, `Delta`, `Deterministic`, a degenerate distribution, and `ConstantProcess`; no majority |
| a constant times a distribution | 11 have a way: arithmetic in 6, a transform in 3, an option of a declaration in 1, a function in 1; the multiplier is named "scale" in 6 |
| the finite discrete distribution | 8 constructors, 8 names; the points before the probabilities in 5 |
| the quantile table | 4 constructors, 4 names |
| a mixture | `Mixture` in 7 of 13; all 13 take the weights apart from the components, 8 of them the weights first |
| the Bernoulli | `Bernoulli` in 16 of 19 |
| a chain's stationary distribution | 6 compute it; 4 call it the stationary distribution |
| the multivariate normal | the two words written out in 6 of 13 |
| the exponential of a distribution | 9 have a way, all called exp: the language's own exponential in 6, a transform in 3 |

The names the owner took from it are in the rulings.

## The revised draft 9, the fork's 1d041e6

Run by hand before the push, as the fork's CI would run them; no pull request was open for the branch.

- **The ontology's suite: 32 tests pass,** and one module is skipped where Bellman is not installed. Each form of
  the ontology's own format is its chart's own measure at every sample point, as the form states it and as the text
  a file writes there, read back: 3, 15, 9, 5 and 5 sample points for the five forms a parameter file writes under
  `MeanOne`, the counts of [the earlier finding](../2026-12-03_distributions-as-operations/README.md).
- **Each text reads back to the point it was written at, and is the form of no other chart.** That test is what
  showed, while building, that four charts could not repeat their base distribution's spelling: `Uniform(0.8, 1.2)`
  is one text and has one identity.
- **Bellman's own parser gives every text of the file of sample points the tree the file records:** 154 texts of 18
  forms, against econ-ark/bellman at d0aef6b, in the job that requires the package to be the pinned one. Six tests
  pass there. `bellman_tree_probe.py` printed three of the trees first. It is parsing alone.
- **Bellman's session ran the same file against Bellman's development branch** at 22:19:40: five passed, one
  skipped, the test of the pin, and none failed.
- **Deliberate errors** (`deliberate_errors_in_the_ontology.py`): each put into a copy of the folder, the copy's
  generator and tests run.
  - The first run caught 14 of 16. The two that slipped through were both the order of a base spelling's arguments:
    the form's arguments both wrote and read the text, so either order agreed with itself.
  - A test was added that pins the spellings and the order of their numbers to the ones decided, and the reading
    of a call was made to go by the spelling's arguments.
  - The run recorded here, against the working tree that became 1d041e6: **18 of 18 caught,** 16 by a test and 2 by
    the generator.

## The core's 0.4.0, the fork's 6cb39e5

- **The core's suite: 134 tests pass** on Python 3.11 and 3.13. At every sample point the ontology's file gives for
  a form the core reads, the core's tree and identity are the file's, and the object's support is the one the
  ontology states.
- **The core's reader gives every such text the tree Bellman's parser gives it:** the seventh test of the job
  against Bellman's public package at d0aef6b, with the core installed beside it.
- **Bellman's session ran the seven tests against Bellman's development branch** at 06:08:19 on 2026-12-04, the core
  of the same commit beside it: six passed, one skipped, none failed.
- **The buffer-stock models' ontology's 43 tests pass unchanged.**
- **Deliberate errors** (`deliberate_errors_in_the_core.py`): each put into a copy of the core, the schemas and the
  ontologies, the copy's tests of the reader and of the classes run.
  - The first run caught 12 of 14.
  - One miss was real: the reader took any infinite bound as "no bound", so `inf` written as a lower bound was read
    as none. It now refuses `inf` below and `-inf` above.
  - The other was a gap in the tests: nothing asserted that a uniform whose mean is not one fails its check. A test
    of the four forms whose mean is checked, not built in, was added.
  - The run recorded here: **14 of 14 caught.**

## What this establishes

- The names rest on counts that a reader can check in the ontology's `practice.md`.
- The forms a parameter file writes state the distributions the mappings stated, at the ontology's sample points,
  and each text states one thing.
- A parameter file's text and a stage file's are parsed alike: the ontology's tree, the core's and Bellman's are the
  same for every form, on Bellman's public package and on its development branch.
- The tests of both pieces catch the errors tried.

## What it does not establish

- That Bellman gives any of the operations a meaning. It parses them and nothing more; that is the second merge.
- That a rerun of the buffer-stock models gives the numbers of its runs of record. That is the buffer-stock
  repository's stage of the first merge, not yet begun.
- That GitHub's CI passes on the branch: it runs on a pull request and on main, and no pull request was open.
- Completeness of the survey beyond the files and pages read, or of the deliberate errors beyond the ones tried.

## After the push, on GitHub, 2026-12-04

- **The fork's pull request, #48 [pd-operations],** opened at 10:17:52. Its ontology job failed: the check of the file
  of sample points compared it byte for byte, and on GitHub's runner the file's computed supports differed in their
  last digits. Every other job passed. The check was fixed in ef7389f, which compares the texts, trees and identities
  exactly and the supports to a relative 1e-12. Pushed at 10:56:38, every job has passed since.
- **The dry run of its merge,** at 11:02 EST, in a scratch clone from GitHub:
  - main at 82aae8b merged with #48's head, ef7389f, by a merge commit; the result's tree is ef7389f's;
  - 6cb39e5, which the buffer-stock repository pins, is reachable from it, and the core is the same there;
  - every Python suite of the fork's CI passes there: the core's 134 on Python 3.11 and on 3.13, the ontology's 32
    and 1 skipped, the job against Bellman's public package 7, and the buffer-stock models' ontology 43.
  - The site's jobs were not rebuilt here; #48 touches nothing they build, and they passed on GitHub on the same tree.
- **The buffer-stock repository's move,** by its session's report: its rerun of every toolkit at every level differs
  from its runs of record of 2026-12-03 in 72 of 57,879 values, which are the parameter file's and the request
  file's hashes in each of its 36 results files. No number moved, and its run of record of 2026-12-04 matches that
  rerun.

## Pending

- The merges, after Bellman's maintainer approves.
