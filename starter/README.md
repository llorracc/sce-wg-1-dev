# Begin a comparison of toolkits on a new model

Copy this folder into a new repository, write the model there and an adapter for each toolkit, and one command makes every run
and says whether the toolkits agree. This is a trial of 29 December 2026. Nobody has adopted its form, it has been used on two
models by its author, an AI agent, and [what is not settled](#what-is-not-settled) is at the end.

## What you write

The numbers are the lines that the two models took, each solved by the same three toolkits: the household of Aiyagari (1994) at
a given interest rate and wage, and then that of Huggett (1993) at a given price of a claim.

| what | where | first model | second |
|---|---|---|---|
| the model: its stage files, and the values of its parameters | `trellis/stages/`, `trellis/trellis.yml` | 82 | 74 |
| what is asked of every run: when it has converged, and how nearly it must meet the model's equations | `trellis/stationary-period.yml`, `trellis/theory-check.yml` | 10 | 6, the first alone |
| an adapter for each toolkit, which attaches a routine and its settings to the model, and holds every choice in its own code | `trellis/adapters/` | 34 to 57 each, and 51 that all share | 35 to 56 each, and 44 that all share |
| an adapter with more points: a copy with another number, and another name | `trellis/adapters/` | 4 changed | 4 changed |
| what is compared, and at which points | `experiment.yml` | 11 | 12 |
| an executor for each toolkit, which runs the routine in a container and holds nothing of any model | `trellis/executors/` | 93 to 136 each, and 115 that all share | none new, and one of the three changed |

An executor is written for a class of models, so the next model of that class should need the other rows alone. In the trial one
executor of the three did not do for the second model: its toolkit's own first guess is not defined for a household that owes
more than it earns. It refused the run and said so. Now it starts from a guess that the adapter gives.

The rest is the core's ([`../core/README.md`](../core/README.md)). It makes each run in containers, has Bellman's package check
what the adapter attached, records what ran, holds the solution to the model's theory or to its stage's own equations, and
compares. So this starter has no runner, no program that measures and no report of its own.

## The steps

1. **Begin the repository.** Copy this folder, put your own page in this one's place, rename `gitignore` to `.gitignore`, write
   the core's commit into `pyproject.toml`, and run `uv lock`. Give the repository a remote named `origin` with an https
   address: every record names the repository and the commit that a run was made from, and a run is refused where there is
   none.
2. **Write the model** and its two questions in `trellis/`. The top of
   [`trellis.py`](../core/wg1core/trellis.py) says what the folder holds, and
   [`theory-check.md`](../schemas/theory-check.md) what the theory is asked.
3. **Find an executor for each toolkit, or write one.** It refuses every setting that it does not know and every stage that is
   not of its class. Otherwise it solves another problem than the one it was given, and says nothing.
4. **Write the adapters,** each toolkit's with the fewest points first. What all of them need alike, such as the chain in the
   place of an AR(1), is made in one file, `translation.py`, of which each adapter has a copy.
5. **List them in `experiment.yml`,** commit everything, and make the runs:

   ```sh
   export OPENBLAS_NUM_THREADS=1      # the core's own solutions take as long on one thread as on many
   uv run wg1core trellis-experiment experiment.yml --bellman <a checkout of Bellman>
   ```

6. **Commit the runs.** Then `uv run pytest` asks what [the next section](#what-to-insist-on) insists on, and
   `./reproduce.sh <a checkout of Bellman>` makes every run again and compares the numbers. `workflow.yml`, moved to
   `.github/workflows/`, asks at every push what is stored, for which it needs no toolkit and no Docker.

To make a run takes a version of Bellman that is not public yet ([the core's page](../core/README.md#the-commands)).

## What to insist on

- **One chain, or one set of nodes, for every toolkit, number for number.** Otherwise the toolkits solve different problems, and
  what looks like a difference between them is one between their inputs. The tests ask it.
- **At least two numbers of points for each toolkit, and nothing else changed between them.** One run says nothing of its own
  error. The experiment asks that the error falls, and that two toolkits differ by no more than their last steps moved them. So let
  each number be at least twice the one before: a short last step says too little of the error that is left.
- **Points of comparison where the model's people are.** Beyond a run's last point each toolkit goes on in its own way. The
  experiment says where the largest difference is, and whether it is beyond a run's last point.
- **A mistake made on purpose.** A solver solves a wrong problem as readily as the right one. In the trial an adapter left the
  wage out of income: the solution converged, Bellman's package accepted it, and only the theory found it. The tests make each
  toolkit's consumption one percent too high, and fail if nobody notices.
- **A reference that no toolkit made.** Toolkits that agree can all be wrong. In the second model two probabilities were exchanged
  on purpose, in the file that all adapters share: every toolkit's error fell, and all three agreed. What finds that depends on
  the model.
  - *A buffer-stock household, or one whose income is Aiyagari's.* Keep `theory-check.yml`. The core has a solution of its own for
    these, with a bound on how far it can be from the true one.
  - *Another household with one choice, one asset, and at most one state beside it that a finite chain moves.* Leave
    `theory-check.yml` out. The experiment then solves the problem from the lines of the stage itself, which no adapter touches,
    and sets that beside the toolkits. It found the two exchanged probabilities: its solution disagreed with all three.
  - *Any other.* The experiment says what it does not read. Give each toolkit three numbers of points, whose finest then stands in
    the truth's place. The answer is that each toolkit converges and that they agree, not that they are right. So have someone who
    did not write the shared file read it beside the stage.

## What is not settled

- **The form of `experiment.yml`,** which the core reads as a trial, and of this folder.
- **Where executors are kept,** so that the next model finds the one it needs. None is published yet.
- **The theory of another model.** Someone has to write it for each class. The solution from the stage's own lines serves more
  models and shows less: how nearly it is right is measured on twice as many points, and not bounded. It reads no continuous shock,
  since a solution then takes nodes that the stage does not state, and no second asset or choice.
- **A price found in equilibrium.** A run is of one problem, at given prices, and an experiment does not search for them.
- **Simulations.** The core makes and checks them one at a time (`trellis-simulate`), and an experiment does not list them yet.
- **How a population is compared.** Each toolkit's own program for it has errors of its own, so one program should serve all. The
  core has one for a buffer-stock household. For a household whose income moves along a finite chain, the REMARK on Aiyagari (1994)
  has one that takes any toolkit's rule, under the Apache License 2.0
  ([`population.py`](https://github.com/econ-ark/Aiyagari1994QJE/blob/main/src/aiyagari1994qje/population.py)). No command of the
  core uses it yet.
