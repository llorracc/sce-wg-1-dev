# Euler-equation errors at the same points for every toolkit: a trial

    wg1core trellis-accuracy <trellis folder>/solutions/<solution> ... [--points 1000] [--lognormal MEAN DEVIATION TOP] [--json]

**A trial, made on 2026-12-28.** It builds the first part of
[the plan of 2026-11-29](https://github.com/llorracc/sce-wg-1-dev/blob/records/schemas/records/plans/2026-11-29_accuracy-measures-and-krusell-smith.md),
measures of a solution's own accuracy, for consumption functions. The owner has not adopted it. It writes nothing and judges
nothing, and nothing else in the core rests on it. The arithmetic is in `core/wg1core/accuracy.py`, which knows no model, and
the command in `core/wg1core/trellis_accuracy.py`.

**Why.** `trellis-theory` says how far a stored solution is from the true one. It can, because the core solves the
buffer-stock model itself with a bound on its own error. For most models nobody has such a solution. But any solution can be
asked whether it satisfies its model's Euler equation where its toolkit never asked: between its gridpoints, and with the
model's own shocks in place of the nodes that stand for them.

## What is measured

At a given state a rule consumes c. If the household goes on to follow the same rule, the Euler equation asks for the
consumption ĉ whose marginal utility is the expected marginal value of what is left, and never for more than may be spent:

    ĉ = min{ the most that may be spent, u′⁻¹(Σ weight · u′(c′)) }        error = ĉ/c − 1

The sum is over what can happen next. A weight is a probability times the discount factor times the return on what is left,
and in a model whose units grow, times what the growth does to marginal utility.

The error is a share of consumption, so it has no units. It is the measure that Judd proposed in 1992, with the opposite
sign. Two numbers are given, each as a share and as its base-10 logarithm: the largest error in size, and the mean size. A
logarithm of −3 is a mistake of $1 for every $1,000 spent. The mean is taken before the logarithm, because an error can be
exactly zero: where the constraint binds, and the rule spends all it may. Those points count like the others.

Each solution is asked twice: under the distributions its stage states, and on the nodes it was itself computed on, where
they are known.

## Where it is asked

The owner's rule of 2026-11-29 is that a consumption function is asked at a lognormally distributed set of points below a
common maximum, the same for every toolkit. So no solution's error is weighted by its own grid or by its own population. The
rule leaves four numbers open. The trial chose these:

| what | the trial's choice | why |
|---|---|---|
| the lognormal's mean and standard deviation | those of the logarithm of resources in the model's own population | the points are then where households are. The core's own solution gives the population, so no toolkit has a part in it |
| the common maximum | the resources that all but 1 in 10,000 of that population stay below | a mistake above it touches almost nobody |
| the number of points | 1,000, each standing for an equal share of the lognormal | ten times as many move the numbers of the first table below by 0.02 at most |

Resources are counted from the least assets allowed. The first two numbers are rounded to three decimals and the maximum to
four figures, so that an experiment can state them, and `--lognormal` takes them. A model whose population nobody knows needs
that.

## What the trial shows

The household is that of the core's tests: β = 0.96, ϱ = 2, R = 1.04, 𝒢 = 1.03, no borrowing, and two truncated lognormal
shocks whose logarithms have a standard deviation of 0.1. The solutions come from an endogenous grid method written for
those tests, on a grid that ends at assets of 30. Each cell has the logarithm of the largest error and of the mean one.

| gridpoints | nodes for each shock | under the stage's shocks | on its own nodes | distance from the true solution |
|---|---|---|---|---|
| 25 | 5 | −2.46, −2.78 | −2.78, −3.43 | −2.32, −2.58 |
| 100 | 5 | −2.47, −2.70 | −3.75, −4.61 | −2.22, −2.49 |
| 400 | 5 | −2.46, −2.70 | −4.46, −5.79 | −2.21, −2.48 |
| 100 | 15 | −3.17, −3.41 | −3.95, −4.59 | −2.93, −3.19 |
| 400 | 15 | −3.17, −3.39 | −5.10, −5.81 | −2.88, −3.16 |

- **It tells the cost of the grid from the cost of the nodes.** On its own nodes a solution's error falls with every
  gridpoint added. Under the stage's shocks it stops falling, and only more nodes lower it.
- **It finds nodes that stand for the wrong distribution.** With nodes of ψ spread half as much again as the stage says, a
  solution satisfies every equation on its own nodes. With 200 gridpoints and nine nodes for each shock its largest error under
  the stage's shocks is 1.7 percent, twelve times that of the right solution, and its consumption is up to 10 percent off.
- **Two errors can offset each other.** On average the first solution has a smaller error than the second, on a coarser
  grid. It is in fact nearer the true one, because its grid's error runs against its nodes'. Its error on its own nodes
  shows that.

The choice of points matters little for this household. A lognormal with a standard deviation half as large again moves the
largest error by 0.02 and the mean by 0.12, and it changes no solution's place among the others.

## What it does not say

**How far the rule is from the true one.** The error compares a rule with itself one period later, so a mistake made in both
periods nearly disappears. A household without income that always spends 1 percent too much shows this exactly. With the
return patience factor Þ_R = 0.96, its error is (1 − Þ_R)/Þ_R times as large as its mistake, or 0.04 percent. If an error is
at most ε at every m, the rule is within about ε/(1 − Þ_R) of the true one, which is 25 times ε, and no less can be promised
([the argument](theory-check.md#how-far-a-rule-can-be-from-the-true-one)). In the table the distance is 1.4 to 2 times the
error. Santos (2000) shows, for models of another kind, that the two are of one order of magnitude, and that the discount factor
and the curvature of utility decide how far apart they can be.

**What happens above the maximum.** At resources of 100 the solution with 100 gridpoints and 15 nodes has an error of 0.4 percent
and is 4 percent off.

**What happens to households after a rare event.** The tests have a second household, whose income is zero in 2 percent of
periods. After such an event it has little, and 1.5 percent of its population stand below the lowest of the points. A
lognormal has no place for them. The population's own percentiles would.

**A largest error by itself.** For that second household it is found at the lowest point, and more points put the lowest
one lower. A solution with 25 gridpoints has a largest error of −1.71 with 1,000 points and of −1.54 with 10,000. So the
number of points is part of the measure, and has to be stated with it.

It also says nothing of a value function, for which the plan suggests the residual of the Bellman equation, and nothing of
whether the stage states the model its author meant.

## What is left to decide

- whether a comparison should report these numbers;
- whether the points should follow the plan's lognormal, or the percentiles of the model's own population, which are the same for
  every toolkit too and leave nobody out;
- which numbers to report: the error under the stage's shocks alone, or both, which tells the grid's cost from the nodes'.

## What was read for this page

| paper | where it was read |
|---|---|
| Aruoba, Fernández-Villaverde and Rubio-Ramírez, "Comparing solution methods for dynamic equilibrium economies", 2004, for Judd's measure and its reading in dollars | [the working paper](https://economics.sas.upenn.edu/sites/default/files/filevault/working-papers/04-003.pdf), in its section on Euler equation errors |
| Santos, "Accuracy of numerical solutions using the Euler equation residuals", Econometrica, 2000 | [the abstract](https://ideas.repec.org/a/ecm/emetrp/v68y2000i6p1377-1402.html) alone |
| Judd, "Projection methods for solving aggregate growth models", Journal of Economic Theory, 1992 | not read; the first paper attributes the measure to it |
