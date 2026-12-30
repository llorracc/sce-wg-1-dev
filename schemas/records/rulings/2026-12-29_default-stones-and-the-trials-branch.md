# Rulings of 2026-12-29, evening: the default stones and their form, and the trials' branch made public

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

**22:22:00 and 22:28:39, typed here:** main merged into the branch, so that it has everything, and the push once the
checks passed. It is at ad67d54 since 22:28, with 860243d still in it. The merge brought it the three documents on
stones that main had gained, and no code: its core stays at 0.31.1, and main's at 0.21.2. This adopts none of the trials
either.

**Since 2026-12-30** main has the branch, by #61 [experiments] and #62 [population-mean]
([the rulings](2026-12-30_the-trials-on-main-and-how-a-comparison-counts.md)).

## When a stored run counts as brought back, and the form of a stone

Both questions were put to him at 21:29, each with what speaks for and against the alternatives. **21:35:48, typed
here:** yes to what the session suggested for each.

- **A stored run counts as brought back** when its numbers agree with the stored ones within the tolerance of the run's
  own test of convergence. The command says each time whether the bytes are the same too. The two alternatives asked for
  the same bytes, one of them always, and the other wherever a toolkit repeats itself exactly, which a single run can't
  show. The trial's command follows the rule already.
- **A stone is a file of entries,** each for one term of an ontology, and a program writes the page for a reader from
  it. The alternatives were a page written by hand, as the convention here had it, and such a page with marked entries
  that a program copies out. The yes covers two additions:
  - Before a stone becomes a toolkit's default, an AI that has seen no adapter builds one from it. In
    [the test of 6 November](../findings/2026-11-06_stone-regeneration-test/README.md) this found 24 wrong or stale
    statements in two stones, and 25 facts that they lacked.
  - Each routine is described as a whole: its timing, the order of its steps, and what it does when it fails.

**22:09:54, typed here:** yes to the documents that say so, to the push, and to the merge once the checks passed. **Done
by [#60 [form-of-a-stone]](https://github.com/llorracc/sce-wg-1-dev/pull/60),** merged at 22:12:49: main at 87dedb8. It
changes `rosetta/README.md`, `apparatus.md` and `vocabulary.md`, and no code. Some of it goes beyond his yes of
21:35:48. He was told of that before he answered:

- A stone maps a toolkit to the ontologies, and no longer to one model's stage file.
- It names the commits of the toolkit at which its statements were read, and the versions of the ontologies. Which
  version runs is stated by the environment of the executor's container alone.
- What no ontology names stays in the stone under the toolkit's own name, and is reported here, where a term can be
  added. The convention had said, by his decision of 22 December, that no form for settings is required.
- Each statement cites the toolkit's source or documentation: a recorded run alone is no longer enough. An entry also
  names the experiments whose runs used it and passed their checks.

## One name at every level, and one text on what a stone is

Both were typed in Bellman's session and checked here.

- **22:03:42:** `rosetta` is the name at every level, in Bellman, here and in a model's repository: the folder
  `rosetta/`, a toolkit's stone `rosetta/<toolkit>.yaml` and its page `rosetta/<toolkit>.md`, with the toolkit's name as
  one lowercase word.
- **22:08:41:** yes to that session's plan for bringing the stones into the form. The default stones come first, in
  Bellman, and each model's repository then takes a copy. Bellman's page is to say what a stone is. This repository's
  page is to keep the working group's own procedure and to point there ([the deferred list](../deferred.md)).

## What is open

- What is adopted of the trials, and in what form ([the deferred list](../deferred.md)).
- When this repository's page gives way to Bellman's. The plan of 22:08:41 has it at once. This session suggests waiting
  for Bellman's next public export, which is put off, since this repository's readers can't see Bellman's page before
  it.

What he decided that evening that reaches only Bellman or a private repository stands in their records.
