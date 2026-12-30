# What it costs a population's mean to be held on points

**Measured on 2026-12-30 by the fork's session, an AI agent.** Where a household has no target, `trellis-experiment`
judges its solutions by the mean assets of the population that follows them. The core finds that population on 2,001
points. This measures how much too high the mean is for that reason, and how much of the error the core takes off since
its 0.35.2 ([#62 [population-mean]](https://github.com/llorracc/sce-wg-1-dev/pull/62)). It was the ground for that
change.

## What was measured

- **The households** are those of Aiyagari (1994): labor income moves on a chain, nobody may owe, and the interest
  factor R and the wage are given. The discount factor is 0.96. For 24 of them the relative risk aversion μ is 2, 3 or
  5, the autocorrelation ρ of the log of income is 0, 0.3, 0.6 or 0.9, and its standard deviation σ is 0.2 at R = 1.0388
  or 0.4 at R = 1.03, on seven states by Tauchen's method. Three more, at μ = 3, ρ = 0.6 and σ = 0.2, have two, three
  and five states by Rouwenhorst's.
- **The rules.** Each household follows the core's own solution. All those with seven states, and the one with two, also
  follow that solution read off 60 points, linear between them, as a toolkit stores a rule. That makes 52 populations.
- **The estimate.** A household between two points is put on both, in the shares that keep the mean. That spreads the
  households a little, and those who are spread more keep more on average. The error falls with the square of the
  points' distance. With half as many points it is four times as large, so a third of what halving the points changes is
  taken off.
- **What stands for the true mean:** the one on 16,001 points, with the same estimate taken off.

## What came out

| as a share of the mean | |
|---|---|
| on 2,001 points, too high in all 52 | by 0.0008 to 0.024 percent |
| with the estimate taken off, nearer in all 52 | within 0.011 percent |
| what is left, as a share of what was taken off | at most 0.38, in the middle 0.11 |
| the same on 4,001 points, what is left | within 0.0012 percent |

- **Most is left at μ = 5 with ρ = 0.6 and σ = 0.2, where the interest factor is 1.0388.** There the estimate takes off
  half as much again as it should, and the mean ends below the true one.
- **The cost is nearly the same for two rules of one household.** It differs by at most 0.003 percent of the mean,
  though here each rule had points of its own. In a report all runs share their points, so the difference of two runs is
  known more closely than either number.

Each population has its row in [`what_points_cost.txt`](what_points_cost.txt).

## What it establishes, and what it does not

- **Established:** for these households, what the points cost the mean, and that taking the estimate off brings it
  nearer each time.
- **An estimate and no bound.** A report says that the mean is known within what was taken off. In these 52 populations
  that was true with room to spare. Nothing here proves it for another household.
- **One program found all of these populations,** the true ones among them, so a mistake that it makes on any number of
  points would not show here. The core's tests find populations by another program, as the solution of a system of
  linear equations, and the two agree.
- **Nothing about a toolkit,** and nothing about the check of a toolkit's own population, in which what its points cost
  is printed and judges nothing.

## Pending

Nothing. If the core's number of points changes (`POINTS` in `core/wg1core/population.py`), run the script again.

## How to run it again

[`what_points_cost.py`](what_points_cost.py), from a checkout of the fork with the core's requirements installed:

    PYTHONPATH=core python what_points_cost.py 26

The number is of processes. The table was made with the core of aff3d2e, on Python 3.14.10 with numpy 2.5.4 and scipy
1.18.1, in 90 seconds with 26 processes on an Intel i9-13900K.
