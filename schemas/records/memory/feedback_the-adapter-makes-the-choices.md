---
name: feedback_the-adapter-makes-the-choices
description: "For a run of a trellis folder the adapter makes every choice of a technique or a setting and holds it in its own code: no file of the model holds one, the executor refuses to run where one is missing, and a stone only describes (the owner's decisions of 2026-12-09 to 2026-12-27, public on main since 2026-12-28); an adapter's one source is its stored prompt, which has no limit of length and says once what a comparison holds fixed (2026-12-29)"
metadata:
  type: feedback
---

**The rule stands on main,** and is read there:
- in [the README of the database of numerical techniques](https://github.com/llorracc/sce-wg-1-dev/blob/main/ontologies/numerical-techniques/README.md),
  "The rules this database serves": what a model's files may hold, who makes the choices, what a stone is for;
- in [`vocabulary.md`](https://github.com/llorracc/sce-wg-1-dev/blob/main/vocabulary.md), under **Adapter,** **Executor**
  and **Rosetta Stone**;
- in [`schemas/execution-record.md`](https://github.com/llorracc/sce-wg-1-dev/blob/main/schemas/execution-record.md),
  "The record of a run of a trellis folder": another value of a setting is a run of a copy of the adapter, under a name
  of its own.

**Decided since, and not on main**
([the rulings](../rulings/2026-12-29_two-repairs-merged-and-what-judges-two-solutions.md), 2026-12-29):
- **An adapter's one source is its stored prompt.** Many adapters that are nearly alike are fine, since a run's record
  says what ran. One with no prompt behind it is the fault to repair.
- **What a comparison holds fixed for every toolkit is said once, in the prompt, in words.** Each adapter then holds it
  in its own code, and a test checks that the adapters agree.
- **A prompt's length has no limit.**
- **An executor has to work with the adapter and the prompt gone, and both stay in the repository all the same.** Taking
  them away is a test, and no way to keep a run.

**Why,** in substance, as the owner gave it on 2026-12-27: one model is run under many configurations. A file among the
model's own that changed with each of them would keep changing what is said to be solved.

**How to apply:**
- Propose no file of settings or of techniques among a model's files, and no way to hand an adapter a configuration from
  outside. On 2026-12-27 the sessions had proposed one, and he turned it down.
- Propose no general machinery for adapters before several have been written, each for one model and one toolkit, and
  work.
- Write in a stone what a toolkit offers, with the evidence, and never which method or setting a run should use.
- A technique's name from the database may stand in an adapter's reasons or in a run's record. Nothing that runs a
  trellis folder may need it.
- An experiment's runs keep their older form: there the level suggests settings, and one program sets a toolkit up and
  runs it. Say which of the two forms a sentence is about.

See [approximations with the method](feedback_approximations-with-the-method.md),
[one home for a fact](feedback_one-home-for-a-fact.md) and
[the rulings](../rulings/2026-12-28_the-next-shared-work-merged-in-the-fork.md).
