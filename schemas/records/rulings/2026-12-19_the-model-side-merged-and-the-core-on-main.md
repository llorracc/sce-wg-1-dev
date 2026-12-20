# Rulings of 2026-12-16 to 2026-12-20: the record of a run, the model side merged, the core on main

Decisions recorded in substance, with the times of the owner's words from the transcript; his words themselves are
kept on the machine of the fork's session. They follow
[the rulings of 2026-12-06 to 2026-12-10](2026-12-06_approximations-draft-11-and-the-first-merge-in-the-fork.md); the
rulings of 9 to 15 December stay outside these records. A word typed in another session is marked as checked where the
fork's session found it in that session's transcript.

## The record of a run, 2026-12-17

Typed in Bellman's session from 16:08:20 to 18:21:21, checked here on 2026-12-18:
- **A setting's source.** Where a toolkit chose a setting's value itself, the record names the adapter, with its
  version, as the value's source.
- **A simulation has steps of its own,** apart from those of the solution it starts from.
- **An adapter writes nothing into the files that belong to the model's author.** On 2026-12-19 (below) he settled
  that a run's folder inside the model's folder is not such a write.

## The model side merged, 2026-12-19

- **17:16:34, here:** the model side of the fork's local work split onto a branch of its own from main.
- **17:29:09, in Bellman's session, checked:** that branch pushed and merged: #51 [model-side], merged at 766fb9b.
- **17:40:57, here:** #49 [pd-more-spellings] and #50 [pd-equiprobable] closed, each with a note that its commits are
  in main through #51.

## The next shared work, 2026-12-19

All typed in Bellman's session and checked here.
- **16:54:36: a new direction,** on coordinated local branches of the three repositories, merged together once he
  approves, with the examples built from the fork and the buffer-stock repository. Its content is kept outside these
  records with the local branches.
- **23:08:30:** a run's results go in a folder of the run inside the model's own folder, not in a copy of it; the first
  simulation example is HARK's Monte Carlo simulation under Harmenberg's measure.
- **23:19:00 and 23:20:31: the first priority is a consolidated solution,** working with all three repositories at the
  heads of their main branches. The new direction's work begins only once that is nailed down.

## The core on main, 2026-12-19 and 2026-12-20

- **23:30:34 on 2026-12-19, in Bellman's session:** his choice in a menu to bring the fork's main forward to 00afd03,
  the merge of `core-0.6.0` into main, once its checks pass. Recorded as his decision. Not acted on: a choice in a menu
  is not a typed word that a relay can carry for a push to a public repository.
- **01:09:37, here:** yes to pushing 00afd03 as #52 [core-on-main] and, once every check passed on it, moving main
  forward to it without a merge commit. Done by 01:12.
- **01:17:18, here:** the sessions continue to completion overnight while he sleeps.
- **01:21:56, here:** this memorial, as a local commit, not pushed.

## Still open

- Whether the runner builds images so that an unchanged image keeps its identifier ([defects](../defects.md)).
- The corrections for the paper's two changed statements, proposed on 2026-12-15.
- What becomes of the method side of the earlier local branches, which the new direction sets aside.
- Deleting the branches already in main.
