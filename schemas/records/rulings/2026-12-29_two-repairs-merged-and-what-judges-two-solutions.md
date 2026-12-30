# Rulings of 2026-12-28, evening, and 2026-12-29: two repairs merged, and what judges two solutions

The owner's decisions, in substance and by time (EST). Each entry says where he gave it. Those he gave in Bellman's
session were checked here, where he gave them. A choice from a menu shows what he decided and approves no change in this
repository. His words are kept outside this public repository.

## Two repairs of the core

- **2026-12-28, 22:13:55, typed in Bellman's session:** yes to an addition to the core's check of a stored solution, as
  a local commit. A solution whose settings hold a list of nodes for each shock is to be asked what the others are
  asked.
- **2026-12-29, 10:20:40, typed here:** yes to pushing that repair with a second one, at 6a37447, to one pull request
  for both, and to its merge once GitHub's checks passed. The second repair keeps the Docker images of a run whatever
  another run builds.
- **10:43:44, typed here:** yes to a third commit, 7990bc9, and to the merge once the checks passed on it. At 6a37447
  GitHub's check had failed on a test of the first repair, and on neither repair.

**Done by [#58 [nodes-and-images]](https://github.com/llorracc/sce-wg-1-dev/pull/58),** merged at 10:49:16: main at
d29f914, the core's 0.21.2.

## What judges two solutions of one model

**2026-12-29, 07:47:16, chosen from a menu in Bellman's session.** Where a model has no target, two solutions are judged
by the population's aggregates: the mean of assets at given prices, and the equilibrium's price where there is one. How
far two rules differ point by point is printed for diagnosis and judges nothing.

**Where a model has a target, his rule of 2026-12-20 stands.** He gave it that evening in the buffer-stock repository's
session and in Bellman's, and it is in that repository's records. The fork's work now rests on it, so its substance is
put here:
- Two solutions are compared at the target, the assets with which a household enters a period and expects to end it.
  They are not compared by the largest difference between their rules, which depends on the gridpoints and on how the
  shocks are discretized.
- They are the same answer when their limits agree within their error estimates. A toolkit's limit is read from a ladder
  of its own refinements, the same solution at finer and finer settings, and the error from how steadily that ladder
  converges.
- A ladder that doesn't converge steadily gives no verdict.

[The rule in short](../memory/feedback_what-judges-two-solutions.md).

## An adapter's source, and what a comparison holds fixed

**2026-12-29, 07:43:53, chosen from a menu in Bellman's session:**
- **An adapter's one source is its stored prompt.** Many adapters that are nearly alike are fine, since a run's record
  says what ran. An adapter with no prompt behind it is the fault to repair.
- **What a comparison holds fixed for every toolkit is said once, in the prompt, in words.** Each adapter then holds it
  in its own code, and a test checks that the adapters agree.

**10:26:49, typed there:** a prompt's length has no limit. The sessions had set one of their own, and he turned it down.

All three are in [the rule on adapters](../memory/feedback_the-adapter-makes-the-choices.md).

**07:47:16, from the menu that also settled what judges two solutions:**
- His rule of 28 December, that interpolation is piecewise linear and never cubic, is for the toolkits. The core's own
  solution, from which the check against the theory measures a distance, keeps its cubic and says so.
- The fork goes on building on the present form of a trellis folder, though that form is provisional.

## The night's work

- **2026-12-28, 22:57:33, typed in Bellman's session:** his wish that the sessions work through the night on comparing
  solutions of standard models by different toolkits, Aiyagari's first.
- **23:06:32, chosen from a menu there:** four things for the fork's session, all in local commits, with nothing pushed:
  - a trial of the accuracy measures of
    [the plan of 29 November](../plans/2026-11-29_accuracy-measures-and-krusell-smith.md), whose adoption stays his to
    decide;
  - a check of stored solutions for a household with persistent income;
  - a common start for a comparison on a new model;
  - an inventory of the solutions of Krusell and Smith's model, with nothing built.

All four were done that night ([the journal](../journal/2026-12-29_session-record.md)). He has adopted none of them.

## The afternoon: a comparison as a table of runs, and what a trial owes its plan

All of this concerns the trials, which were on local branches then and are public since that evening
([the evening's rulings](2026-12-29_default-stones-and-the-trials-branch.md)). He has adopted none of them, and nothing
of them is on main. The plan that they follow is kept outside these records.

- **14:43:07, typed here:** yes to a change of the trial's command that makes and judges the runs of a comparison. Its
  file is now a table of runs with names. Five things state a run: the parameters, the methods of the solution, the
  adapter that solves, the methods of the simulation, and the adapter that simulates. So one of them can be changed
  while the others are held fixed.
- **15:07:00, typed in Bellman's session and checked here:** where a trial departs from its plan, the departures are
  repaired before the next step, on the session's own initiative. He had been given a list of them instead.
- **16:06:32, typed there and checked here:** each comparison has a Dockerfile of its own, which brings its runs back.
  And once a trial is done, its plan is changed, so that whoever followed it would have built the final form to start
  with. With the decision above, this is
  [the rule on carrying a plan through](../memory/feedback_carry-the-plan-through.md).
- **16:24:24 and 16:30:00, typed there and checked here:** Rosetta stones grow. A comparison starts from the stone as
  Bellman has it, adds what it needed and didn't find there, and offers the addition back, so that the next one starts
  from more. What follows for this repository began that evening
  ([the evening's rulings](2026-12-29_default-stones-and-the-trials-branch.md)).
- **16:45:23, typed there and checked here:**
  - An executor has to work with the adapter and the prompt gone. Both stay in the repository all the same: they had
    been taken away only to test that.
  - A comparison's report shows how many periods a solution took. It leaves out the limit and the slope of the stored
    rule beside the true ones.

## What is open

- Which of the trials are adopted, in what form, and what is published of them; and which version of Krusell and Smith's
  model would come first ([the deferred list](../deferred.md)).
- Whether a stored run must come back byte for byte. That was settled the same evening: its numbers have to agree with
  the stored ones within its own test of convergence
  ([the evening's rulings](2026-12-29_default-stones-and-the-trials-branch.md)).
- What he decided in these two days that reaches only Bellman or a private repository stands in their records.
