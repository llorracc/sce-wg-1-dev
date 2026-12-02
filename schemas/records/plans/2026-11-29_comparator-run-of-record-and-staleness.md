# Plan: the comparator fixed, a command for the run of record, and stale runs noticed

**Status: PROPOSED**, 2026-11-29, for the owner's decision; nothing built. The owner took the comparator survey's
recommendations that day ([the finding](../findings/2026-11-20_comparator-projects/README.md)); these three change
the record and registry schemas or what reports say, so they are put to him first, with their consequences.

## One draft, one rerun

Every change below to the record or registry schemas goes into draft 10, which only the fork has, and ships with the
core's version 0.3.0. A model repository then reruns its runs of record once, when it moves to 0.3.0. It would have
to anyway, since the move changes each toolkit environment's lock, which every job's fingerprint covers.

## First: stale runs and empty patterns noticed (no schema change)

- **A pattern that matches nothing is an error before any job runs.** Today a registry file's `code` pattern that
  matches no file is dropped silently (`Model._files` in `runner.py`). A model repository's worktree without its
  submodules started a run that way, and every job of one toolkit failed.
- **`status` notes a run of record whose toolkit's code has changed since.** Today it notes a changed experiment but
  not changed code, so a run whose code hashes have all changed is shown as current.
- **The runner notes toolkit environments that pin different cores,** read from each environment's `uv.lock`.

Consequence: none for stored files. A run that today starts with an empty pattern is refused.

## Second: the comparator

- **Compare files of the same shape, or refuse.** Today `numbers` in `comparator.py` flattens a quantity's numbers in
  order and drops nulls, strings and booleans without a word. Two files of different shapes are then compared
  position by position, the wrong numbers against each other, with no error. Proposed: a quantity is compared only
  where both files have the same keys and list lengths along its path, and a mismatch is an error naming the quantity
  and the place. Matching by the request's points, the survey's fuller form, needs each quantity's points named. It
  waits on the quantity catalog that the plan for other models proposes.
- **An undefined value is "not compared".** A value one file gives as null, or as a status where the other gives a
  number, is counted and shown as not compared, never dropped and never an error. Schema: the record's comparison
  block gains a count, `not_compared`.
- **NaN is refused on every path.** Python's JSON reader accepts NaN, and a distance with NaN in it is meaningless.
  Proposed: `verify` fails a results file that holds NaN, and the comparator refuses one. This changes earlier
  reports only where a file held NaN.
- **The largest distance for each quantity.** Today one largest distance is taken across quantities with different
  metrics and units, in the comparator's `largest_distance` and in `status`'s largest by level. Proposed: one for
  each quantity, with its metric. Schema: the record's comparison block gains `largest_distances`, keyed by quantity.
  `status` reads either form, so earlier records still show.
- **Distances between entries, without verdicts.** `comparison.json` gains, for every reported quantity, each pair of
  entries' distance, so that a model repository's page stops computing them outside the core. No record change.

Consequences:
- A comparison that passes today by comparing mismatched files becomes an error. That is the point of the change.
- Bellman's comparator reads the core's comparison, if it reads `largest_distance`, and would follow the new form.
- A reader of an earlier core shows no largest distance for a record of the new form. REMARK's status reader is
  pinned to `v0.2.0`, so it would need to move with 0.3.0.

## Third: the run of record as a command

`wg1core record <experiment or study>`, which:
- starts from an empty folder and reuses no result from another commit;
- refuses a tree with uncommitted changes in a file the jobs depend on, but not merely an untracked file elsewhere;
- runs `verify` and `compare`;
- registers the run, checking each file's hash against its record as it copies it:
  - the records, the results, method and settings files, and the case files;
  - the verification, the comparison and the manifest;
- registers a failed run too, marked failed, and names each run uniquely;
- appends a row to `runs-of-record.yaml` with the date, the reason and the run it supersedes.

Results files also gain a hash of their numbers alone, without the provenance block, which names the machine. Then
one commit's results hash alike on two machines.

Schema:
- the record gains `numbers_sha256`;
- a `runs-of-record.yaml` row gains `date`, `reason` and `supersedes`, all optional.

Consequences:
- **Older readers refuse the new row keys.** The reader at `v0.2.0` refuses any key it does not know, so the new
  keys should be written only by repositories whose readers have moved to 0.3.0, REMARK's among them.
- **The registry holds results files,** not only records, so a run of record no longer lives on the machine that
  made it.
- **`register` stays,** for a run made by hand.

## Not here

These wait for later:
- the quantity catalog, and matching by the request's points;
- typed dependencies read from the locks, with "solved-from" and "recorded";
- `wg1core diff`;
- a pinned buffer-stock reference;
- the level names, until what #34 built is checked against the survey's proposal.

## Order, and the decisions asked

The order would be the first part, then the second, then the third, one pull request each on the fork, with the schema
changes landing in draft 10.

The decisions asked of the owner:
1. Adopt the three parts as proposed, or only some.
2. The command's name. `wg1core record` is recommended over the survey's `wg1core run --record`, since it does more
   than run.
3. The new `runs-of-record.yaml` keys: add them in 0.3.0, with REMARK's reader moving to 0.3.0 (recommended), or
   leave the file as it is.
