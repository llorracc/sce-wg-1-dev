# Rulings of 2026-12-29, evening: the default stones, and the trials' branch made public

The owner's decisions, in substance and by time (EST). Each entry says where he gave it. Those he gave in Bellman's
session were checked here, where he gave them. His words are kept outside this public repository.

## Where stones, adapters and executors live

- **19:59:47, typed in Bellman's session:** adapters, executors and their settings are kept with the comparison that
  uses them, in the model's repository, and not in Bellman's. Bellman's part is a Rosetta Stone for each toolkit, which
  gives the toolkit's terms in those of the ontologies and grows as models are solved with it. A comparison that needs
  more than the stone says copies it and adds to the copy. Once its adapter and its executor work, an owner of Bellman
  can offer the copy back, to take the stone's place.
- **20:07:33, typed there:** the same structure in both places. If Bellman keeps its stones in a folder `rosetta/`, so
  does a model's repository, and the files have the same names.
- **20:47:58, typed there:** the word is "stone", and not "card".
- **20:50:58, typed there:** where a stone is two files, a page for a reader and a file for programs, one of them is the
  source, and the other is derived from it.
- **20:58:07 and 21:03:21, typed here:** this repository's documents are to say where the stones live. What Bellman
  keeps is a toolkit's *default* stone. A comparator that needs a translation between the ontology and the toolkit that
  no stone has yet can make its own augmentation of the default stone.
- **21:11:48, typed here:** yes to the same change in the stone convention, to the push, and to the merge once the
  checks passed.

**Done by [#59 [default-stones]](https://github.com/llorracc/sce-wg-1-dev/pull/59),** merged at 21:14:31: main at
6577c76. It changes `apparatus.md` and the first paragraph of `rosetta/README.md`, and no code.
[The rule in short](../memory/feedback_default-stones.md).

## The trials' branch made public

**21:20:35, typed here:** yes to publishing it. It is `cdc/experiments`, on GitHub since 21:27 at 860243d, with eighteen
commits that main lacks.

So others can read the trials, and a model's repository can fetch the commit that it pins. Publishing them adopts none.
There is no pull request, main has nothing of them, and what is adopted stays his to decide
([the deferred list](../deferred.md)).

## What is open

Both were put to him at 21:29, each with what speaks for and against the alternatives.

- **When a stored run counts as brought back.** Three rules: only with the same bytes; with the same bytes where the
  toolkit repeats itself exactly, and otherwise within the tolerance of the run's own test of convergence; or within
  that tolerance, with a statement whether the bytes are the same. The session suggests the third, which the trial's
  command follows. A single run can't show whether a toolkit repeats itself.
- **The form of a stone.** Three forms: a page written by hand, as the convention here has it; a file of entries, each
  for a term of an ontology, from which a program writes the page; or a page written by hand, with marked entries that a
  program copies out. The session suggests the second, with two additions:
  - Before a stone becomes a toolkit's default, an AI that has seen no adapter builds one from it. In
    [the test of 6 November](../findings/2026-11-06_stone-regeneration-test/README.md) this found 24 wrong or stale
    statements in two stones, and 25 facts that they lacked.
  - Each routine is described as a whole: its timing, the order of its steps, and what it does when it fails.

What he decided that evening that reaches only Bellman or a private repository stands in their records.
