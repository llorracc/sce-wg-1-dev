# Rulings of 2026-12-31 and 2027-01-01: where an iteration starts, and names for grids and targets

The owner's decisions, in substance and by time (EST). Each entry says where he gave it. Those he gave in another
repository's session were checked here, where he gave them. His words are kept outside this public repository.

## Where an iteration starts

All on 31 December, typed in Bellman's session:

- **11:12:13:** every solution that is computed by iteration has a well-defined starting point. It stands in for the
  last period.
- **11:19:05:** the start has to be one from which the iteration converges, and that proposition belongs to the
  definition of the model.
- **11:26:49:** what an iteration starts from is a whole solution of some kind, and not data alone.
- **15:51:42:** the ontology is to have the starting point as an abstract term, whose concrete form in a run is a
  setting.

**Done by [#64 [starting-point]](https://github.com/llorracc/sce-wg-1-dev/pull/64),** on his words of 17:44:21, for a
local commit of the texts, and of 18:05:16, for the push and the merge, both typed here. It was merged at 18:12:42, at
the commit that he had approved (6508991). The database of numerical techniques has the starting point as a role
(NT_0000020). It has the starting solution as an object, a whole solved period and never a rule alone (NT_0000021). By
`start`, an iteration to a tolerance says where it began. In the same draft, the seventh, every task says what it takes
and what it gives. [The rule](../memory/feedback_state-where-an-iteration-starts.md).

**What it doesn't settle:** which starts will do. The ontology of buffer-stock models says it of one, the last period
of a finite horizon (BSM_0000093). A text on the others is his to approve ([the deferred list](../deferred.md)).

## Two smaller changes of the same day

- **15:47:35, typed in Bellman's session:** references that have gone stale are to be brought up to date. Here there was
  one, the database's reference to Bellman's tasks. **16:09:23, typed there:** yes to the push and the merge of 093dc52.
  Done at 16:22:08 by [#63 [bellman-reference]](https://github.com/llorracc/sce-wg-1-dev/pull/63).
- **18:23:51, typed here:** yes to what the perfect-foresight repository's session had asked for, that `wg1core status`
  read the experiments which a repository keeps in folders of their own. **18:29:47 and 18:29:51, typed here:** it is to
  be merged and pushed. Done at 18:47:13 by [#65 [experiment-status]](https://github.com/llorracc/sce-wg-1-dev/pull/65)
  (221406b).

## What the check against the theory takes

All on 1 January:

- **12:55:46, typed in Bellman's session:** yes to the repair that this session had proposed, by which a shock without
  spread is read as the point that it is.
- **13:15:52, typed here:** yes to its push and its merge, and to the building of a second repair, by which a stored
  simulation is asked on the values of the shocks that it used itself. The first was merged at 13:27:39 by
  [#66 [constant-shock]](https://github.com/llorracc/sce-wg-1-dev/pull/66) (92bf07b).
- **13:39:17, typed in the buffer-stock repository's session:** yes to three changes, by which the check takes a
  solution whose method reads the marginal value between its points.

## Names for a grid, for a standard and for the targets

All on 1 January, typed in Bellman's session:

- **13:31:23 to 13:37:41:** the grid whose points are equally spaced in the logarithm of their distance above a bound
  gets a short name of its own, the exponential grid. Until then the database had it only as the multi-exponential grid
  with no nesting.
- **13:57:22:** a name for the standard by which a population stands on points enough: twice as many change no number
  that the run reports. The database calls it grid independence.
- **14:41:21:** the targets of the paper on buffer-stock saving become terms by which two solutions can be compared with
  no simulation.

## The push and the merges

- **17:29:26, typed in Bellman's session:** yes to a proposal that named four branches, each with its commit: the push
  of each, a pull request for each, and their merges in order once GitHub's checks had passed.

**Done on 1 January from 17:42:30 to 17:42:43:** [#67 [whose-values]](https://github.com/llorracc/sce-wg-1-dev/pull/67)
(1999848), [#68 [exponential-grid]](https://github.com/llorracc/sce-wg-1-dev/pull/68) (405770b), [#69
[between-points]](https://github.com/llorracc/sce-wg-1-dev/pull/69) (faf10c6) and [#70
[targets]](https://github.com/llorracc/sce-wg-1-dev/pull/70) (5224e67). Main is at 03e7874, with the core's 0.41.0, the
database of numerical techniques at its draft 9 and the ontology of buffer-stock models at its draft 5.

## For one night

- **23:46:53 on 1 January, typed here:** that night and the next morning this session carries out what Bellman's session
  asks of it, without asking him first.

## What is open

- **The set of choices under perfect foresight.** The check knows that household's stage only where the set leaves its
  end out. Whether it is also to take a stage that includes the end was put to him at 19:21:46 on 31 December, and he
  has not answered.
- **Which starts will do,** as above.
- **Proposition 2 of the paper** in the ontology of buffer-stock models, his since 2026-12-15, and what else these two
  days left ([the deferred list](../deferred.md)).
