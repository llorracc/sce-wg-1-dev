# The core at f56d46e, for a repository on the contract's first form

What changes for a model repository whose adapters write the results file themselves when its pin of the core moves
from 9fc7d27 to f56d46e (the fork's #22 through #32), read from the core's code on 2026-11-27 between 08:38 and 08:41
for the buffer-stock repository's session, and what that session then measured. That repository is private; no number
of its results is repeated here.

## What changes

- **The registry file.** `command` is optional, by default `python {adapter}`, and when stated a list of words with
  `{adapter}` once as a word of its own. `contract` is optional, by default 1; on contract 1 `levels` is required as
  before, on contract 2 it must be left out. The model block gains `solution_schema`, `suggestions_schema` and `bench`,
  all optional; `anchors` may map each source's key to its file, a single path still read as BST's. A file of the
  first form loads unchanged.
- **The experiment.** The schema only adds: optional `suggestions` and `bench`, and a level's name a pattern
  (`^[a-z][a-z0-9]*(-[a-z0-9]+)*$`) where it was the enum low, medium, high. An experiment now names its own levels,
  from coarsest to finest. The message for a missing anchor names its source.
- **The records.** New records name draft 9 of the registry schema; a first-form record carries draft 8's fields and
  no `step`. The core holds draft 8 among its earlier drafts and `status` checks each record against the draft it names,
  so registered records stay valid; `$schema` is constrained only to a string, so `verify` and `compare` can rewrite a
  draft-8 record. An environment's hash, now listed with `git ls-tree -z`, is unchanged for names with no byte outside ASCII, no quote, backslash or control character.
  A signal is recorded by its name (`SIGKILL`, by Linux's numbering in a container) where it was `signal 9`, and a
  process on the host ended by a signal is recorded as such where it was `exited` with a negative code.
- **The commands.** No argument changed. For the first form, `run`'s lines and the manifest are as before; `register`
  copies a measure record only where one exists; `status` adds the count of steps to each cell, and counts verification
  and comparison over the records that carry a results file, which on the first form is every record.
- **The container.** The same words, mounts and environment.
- **The fingerprint** of an entry without `command` is as before; an adapter's environment that pins the core changes
  its lock file, so every job runs again.
- **The core's version** reads 0.1.0 at both commits, so a record's `core_version` cannot tell them apart; only the pin
  can. The tag `v0.1.0` (the working group's d66f54b) holds the core of the fork's 4e90bb1, before #31 and #32.

## The documents

Since the 8b34952 the buffer-stock repository cited, `rosetta/README.md` gained the links to Bellman's public
documentation (a cited title Bellman's documentation no longer has replaced), the command in place of the command
line, the bench of the second form, and a sentence that holds under either form: a stone records how its adapter
answers each suggestion, and every reading of the toolkit's internals, with the reason. `apparatus.md`,
`schemas/experiments.md`, `schemas/execution-record.md` and `vocabulary.md` changed to match.

## What the buffer-stock session measured

In a scratch copy with the core at f56d46e in all five of its environments, each lock file changing in the core's
entry alone:
- every suite passed once one test of its own, which expected a level outside the old enum to be refused, was revised
  to the refusals the core keeps (a name outside the pattern, suggestions or bench settings for an undeclared level);
- `wg1core status` gave the table it gave at 9fc7d27, every registered record valid under draft 8;
- its smoke run, its three toolkits at the three levels under uv (36 jobs), and two toolkits at the low level in
  containers, each verified and identical leaf for leaf to its last reproduction, provenance included.

**What it establishes:** the first form works unchanged at f56d46e, so a repository can move its pin there and take the
second form as a separate step. **What it does not:** the agreement check between toolkits still fails where two
toolkits agree to rounding at every level, as before the move ([the plan](../plans/2026-11-20_bench-outside-the-adapter.md)).
