# Rulings of 2026-12-29, night, and 2026-12-30: the trials on main, and how a comparison counts

The owner's decisions, in substance and by time (EST). Each entry says where he gave it. Those he gave in another
repository's session were checked here, where he gave them. His words are kept outside this public repository.

## The trials on main

- **23:43:17 on the 29th, typed here:** yes to a night's work on the trials' branch, in local commits only: a check of
  the populations that a toolkit computes, and the repair of a comparison in the report that misled.
- **10:12:35, typed here:** yes to three things: the push of that work (338b921), a draft pull request of the branch
  into main, and a critical reading of the new check's arguments by one AI agent with no part in the work.
- **13:57:04, typed in the buffer-stock repository's session:** yes to the push of 5c0e8b0, which answers that reading.
- **14:28:58, typed in Bellman's session:** yes to the push of f2f792c, and to the merge into main at that commit, once
  GitHub's checks had passed and another model's first comparison had passed with it.
- **16:24:56, typed here:** yes to the push of aff3d2e, and to its merge once GitHub's checks had passed.

**Done by [#61 [experiments]](https://github.com/llorracc/sce-wg-1-dev/pull/61),** merged at 14:45:39 (main at 0f79390),
**and by [#62 [population-mean]](https://github.com/llorracc/sce-wg-1-dev/pull/62),** merged at 16:36:17 (main at
bf07c90). The core on main is 0.35.2.

**What this settles, and what it doesn't.** `trellis-theory` on main now holds two more households and the populations
that a toolkit computed to their theory. The command for comparisons, the measure of a solution's own accuracy and the
folder to start a comparison from are on main as trials, and each says so. Their form is still his to settle
([the deferred list](../deferred.md)).

## What the core is to read

- **11:47:12, typed in Bellman's session:** a stage of the buffer-stock model that states both limits on borrowing, the
  artificial and the natural one, so that one stage file can serve every household of the model. Done by afed0d2.
- **13:37:36, typed there:** a stage of Aiyagari's household with the limit on borrowing as the article states it, in
  its second equation. Done by 674b5f6.

The core still reads every stage that it read before.

## How a comparison counts

- **13:47:13, typed in Bellman's session:** no comparison in the new form weights a household by its permanent income,
  as the ontology's income measure does (BSM_0000061). Each household counts once. What is stored on that measure stays
  as it is, and the core and the ontology keep it. [The rule](../memory/feedback_each-household-counts-once.md).
- **13:45:13, typed there:** the zero-income event is separate from a shock's values. A text that gives their number
  leaves the event out, and names it beside them. [The rule](../memory/feedback_the-zero-income-event-is-separate.md).

## Telling the others what has moved

- **13:57:04, with the yes above:** each session tells the others what it has pushed or pinned, since it had been hard
  to see to it that each knew of the others' latest work and used it.
  [The rule](../memory/feedback_tell-the-others-what-moved.md).

## What is open

What the day left for him to decide is in [the deferred list](../deferred.md): the form of the trials; whether the
ontology keeps two families of buffer-stock model that differ in the limit on borrowing alone; and two small additions,
one to the form of a theory check and one to an experiment's report. What he decided that day that reaches only Bellman
or a private repository stands in their records.
