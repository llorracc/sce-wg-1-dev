# Plan: measures of a solution's own accuracy, and Krusell–Smith as a model

**Status: TRIED IN PART** (2026-12-29), and on main as a trial since 2026-12-30. On 2026-12-28 at 23:06:32 the owner
chose a trial of suggestion one and the inventory of the third decision
([the rulings](../rulings/2026-12-29_two-repairs-merged-and-what-judges-two-solutions.md)):
- **Suggestion one:** Euler-equation errors at common points, as a trial, on main since 2026-12-30 by #61
  [experiments], the points drawn from a lognormal fitted to the model's own population
  ([the journal](../journal/2026-12-29_session-record.md)). Not tried: the Bellman equation's residual, and the tests of
  a law of motion. The first decision below is still his.
- **Suggestion two:** the inventory is made
  ([the finding](../findings/2026-12-29_krusell-smith-solutions-and-gaps/README.md)), and nothing is built. The second
  decision is still his.
- **Settled since, by his choice of 2026-12-29:** two solutions are judged by the target, or by the population's
  aggregates where a model has none ([the rule](../memory/feedback_what-judges-two-solutions.md)). By the session's
  reading, the measures here would then say how accurate one solution is, and not whether two are the same.

Suggested on 2026-11-29, for this repository, on the owner's word that day. Both come from comparing econ-ark/HARK's
closed pull request #1573 [model-comparison-sdg]* with the core. The owner's rule on where the error measures are
evaluated, the same locations for every toolkit, was added the same evening.

## Where these come from

- **#1573, Alan Lujan's `HARK.comparison`.** Opened 2025-06-26 and closed unmerged by its author on 2026-08-11, reviewed
  only by bots. Nothing of it is on any of econ-ark/HARK's branches or tags, as checked on 2026-11-29. It compared
  dynamic programming, deep learning (Maliar, Maliar and Winant 2021) and sequence-space Jacobians on Krusell–Smith and
  Aiyagari. It judged each solution by its own errors and saved a "baseline" solution as a Python pickle.
- **Its plan.** econ-ark/OverARK's
  [`SDG-Detailed-Project-Scope-and-Plan_20241219.md`](https://github.com/econ-ark/OverARK/blob/master/Development/Model-Comparison-Infrastructure/SDG-Detailed-Project-Scope-and-Plan_20241219.md),
  2024-12-20, makes Krusell–Smith the marquee comparison and asks for at least three solutions in each comparison set.
- **The comparison.** On how a model is stated, on reproducibility and on neutrality among toolkits, the core already
  does more than #1573 aimed at. It lacks two things #1573 had: measures of one solution's own accuracy, and a model with
  aggregate risk.
- **The comparator survey's catalog** ([the finding](../findings/2026-11-20_comparator-projects/catalog.md)) describes
  two earlier comparisons. The JEDC computational suite (Den Haan, Judd, Juillard) judged algorithms by such measures
  alone, with no reference solution. Aruoba, Fernández-Villaverde and Rubio-Ramírez measured Euler errors against a
  benchmark that turned out less accurate than some of what it judged.

## Suggestion one: measures of a solution's own accuracy

**What.** Measures that judge one solution without another:
- **Euler-equation errors:** the error in consumption implied by the rule, relative and unit-free, conventionally its
  log10, given at each of the common locations below and summarized over them (the largest and the mean).
- **The Bellman equation's residual,** where a toolkit exports a value function, at the same locations.
- **For a model with an aggregate law:** the Den Haan–Marcet statistic, and Den Haan's dynamic test of the law of motion.

**Where they are evaluated: the same locations for every toolkit compared.** The owner's rule, 2026-11-29:
- **For a policy rule:** a lognormally distributed set of points below a common maximum, the same for every toolkit.
- **For a distribution:** the 5th, 10th, …, 95th percentiles, the same nineteen probabilities for every toolkit.

So no toolkit's error is weighted by its own grid or by its own stationary distribution. The survey's catalog shows why:
Aruoba, Fernández-Villaverde and Rubio-Ramírez's integrated Euler error put their benchmark first, while its pointwise
errors put it behind, and the weighting distribution was the benchmark's own. The locations belong in what the
experiment pins for each member, its request file, whose hash every results file carries, so that they cannot differ
between toolkits. This is the same principle as matching two files' numbers by the request's points, in the comparator
proposal of the same day ([the plan](2026-11-29_comparator-run-of-record-and-staleness.md)). What is left to settle: the
lognormal's two parameters, the common maximum and the number of points, for each model; and how a percentile is read
from a toolkit's distribution (the reference design's convention was the interpolated distribution function with the
half-mass rule).

**Why.** The core's checks measure agreement between toolkits and convergence as a toolkit's settings are refined. A
residual measures how far one solution is from satisfying the model's own equations, which a toolkit's convergence only
approaches. The two complement each other:
- agreement without accuracy can be two toolkits sharing an error, as the survey found of the shared nodes;
- accuracy without agreement is what the JEDC suite had.

**Where in the apparatus.**
- **Who computes them.** The model's bench, from each toolkit's exported rule, by one code for every entry, as under
  contract 2. The bench holds the model's equations, as the stage file states them; the core stays free of any model.
- **Where they are reported.** As quantities of the results file, named in the quantity catalog that the plan for other
  models proposes.
- **How they are checked.** The experiment schema already has `compare: levels` with `falls_with_level`: the errors fall
  as the level is refined. A bound on a single entry's value, such as "the largest Euler error below 10⁻⁶", is not a
  form today, since `at_most` bounds a metric between pairs. It would be an addition to the experiment schema, put to
  the owner first.

**Lessons the survey's catalog gives:**
- In the JEDC suite, participants proposed normalizations of the residual that lowered every error. Keep one
  normalization, and offer the rest as named options.
- An error summarized over a distribution is weighted by it; under the rule above it is the common locations' weighting,
  never a toolkit's own.
- An R² above 0.9999 coexisted with inaccurate laws of motion. For a law of motion, use Den Haan's dynamic test, not R².

## Suggestion two: Krusell–Smith as a model

**What.** The incomplete-markets model with aggregate risk of Krusell and Smith (1998), the working group's first model
with an aggregate state.

**Why.** The core's models so far have no aggregate state. With aggregate risk, every solution carries an approximate
aggregate law, a perceived law of motion. That law is the solver's device, not a part of the model. This puts the
project's own question, whether a definition can be exact enough for independent toolkits to agree, at its hardest.
The JEDC suite found that accuracy without aggregate uncertainty "did not carry over" to the full model.

**What it would need**, to be worked out, not proposed in detail here:
- **A model repository of its own,** as the buffer-stock and perfect-foresight models have, with its stage files in
  Bellman-SYM: an aggregate state, a two-state Markov aggregate shock, and the employment chain conditional on it.
- **Quantities over simulated time series.** The experiment states the shock sequence (seeded files, as the JEDC suite
  shared shock files), the burn-in and the sample's length, and the bench simulates every entry with them. The comparator
  then compares the moments, the law of motion's coefficients and the accuracy measures of suggestion one.
- **Entrants:**
  - HARK's `KrusellSmithType` and `KrusellSmithEconomy` (in `ConsAggShockModel.py`, with a guide and an example
    notebook);
  - a sequence-space Jacobian entrant, whose linearized aggregate dynamics are a different solution concept and would be
    a mode of solution of their own;
  - a deep-learning entrant (Maliar, Maliar and Winant 2021).
  
  At least three, as the OverARK plan asks.
- **A ruling on the perceived law.** Its form, say log aggregate capital linear in its lag by aggregate state, is a
  toolkit's convention. The experiment must say whether that form is part of the definition, or only reported.
- **Suggestion one first,** since Den Haan's test is how a law of motion is judged.

## Order, and the decisions asked

The order would be suggestion one first, on the buffer-stock model, whose bench exists; then suggestion two, as a model
repository of its own, when the owner chooses.

The decisions asked of the owner:
1. Adopt suggestion one: Euler errors, and the Bellman residual where there is a value function, computed by the
   buffer-stock bench at the common locations and reported as quantities. And whether to add a bound on a single
   entry's value to the experiment schema.
2. Krusell–Smith as the working group's next model, and where its repository lives.
3. Whether the OverARK plan's other steps carry over: an inventory of the Krusell–Smith solutions in Econ-ARK's
   resources, and at least three solutions in each comparison set.
