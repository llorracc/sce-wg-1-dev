# Begin a comparison of toolkits on a new model

Copy this folder into a new repository, write the model there and an adapter for each toolkit, and one command makes every run
and says whether the toolkits agree. This is a trial of 29 December 2026. Nobody has adopted its form, it has been used on two
models by its author, an AI agent, and [what is not settled](#what-is-not-settled) is at the end.

## What you write

The model stands once, in `model/`, and so does each program that runs a toolkit, in `executors/`. (A repository with more than one
model keeps each in `models/<name>/` instead, and each table of runs names its own by a path.) Each experiment has a folder of
its own in `experiments/`, with its table of runs, its adapters, the runs themselves, a report, and what brings the runs back: a
copy of each executor as it ran, and a Dockerfile. So a second question about the same model is a second folder there, and says
nothing of the model again. And a finished experiment stays as it was, whatever becomes of the executors.

The numbers are the lines that the two models took, each solved by the same three toolkits: the household of Aiyagari (1994) at
a given interest rate and wage, and then that of Huggett (1993) at a given price of a claim.

| what | where | first model | second |
|---|---|---|---|
| the model: its stage files, and the values of its parameters | `model/stages/`, `model/trellis.yml` | 82 | 74 |
| what is asked of every run: when it has converged, and how nearly it must meet the model's equations | `model/stationary-period.yml`, `model/theory-check.yml` | 10 | 6, the first alone |
| an adapter for each toolkit, made from a prompt in words, which attaches a routine and its settings to the model, and holds every choice in its own code | `experiments/<name>/adapters/` | 34 to 57 each, and 51 that all share | 35 to 56 each, and 44 that all share |
| an adapter with more points: a copy with another number, and another name | `experiments/<name>/adapters/` | 4 changed | 4 changed |
| the runs, each with its name and with what it is made | `experiments/<name>/experiment.yml` | 30, at two sets of parameter values | 19, at one |
| an executor for each toolkit, which runs the routine in a container and holds nothing of any model | `executors/` | 93 to 136 each, and 115 that all share | none new, and one of the three changed |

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
2. **Write the model** and its two questions in `model/`. The top of
   [`trellis.py`](../core/wg1core/trellis.py) says what the folder holds, and
   [`theory-check.md`](../schemas/theory-check.md) what the theory is asked, and under which names a run stores what is asked
   about. Give the methods files a name in `trellis.yml`, such as `egm`: the table of runs then says by which of them each run is
   solved.
3. **Find an executor for each toolkit, or write one.** It refuses every setting that it does not know, every stage that is not of
   its class, and every value that an adapter calls the toolkit's default where the toolkit that runs has another. Otherwise it
   solves another problem than the one it was given, and says nothing. Its `executor.yml` states these defaults, since an
   adapter runs where no toolkit is installed.
4. **Name the experiment, write a prompt for each toolkit, and have its adapter made from it,** the one with the fewest points first.
   The experiment's folder has its name, and the prompt stands in the adapter's `adapter.yml`. What it says is held fixed, such as
   the chain in the place of an AR(1), each adapter then holds in its own code.
5. **List the runs in `experiment.yml`:** for each its name, and the adapter that solves. What every run has in common stands once,
   under `fixed`, and the runs of a toolkit stand under `ladders`, from the fewest points to the most. A run can simulate too, by
   another adapter, and that can be another toolkit's. Then commit everything, and make the runs:

   ```sh
   export OPENBLAS_NUM_THREADS=1      # the core's own solutions take as long on one thread as on many
   uv run wg1core trellis-experiment experiments/<name> --bellman <a checkout of Bellman>
   ```

6. **Commit what it wrote:** the runs, `report.md`, `executors/` and `Dockerfile`, and `stage-lines.json` where the model has no
   theory in the core. Then `uv run pytest` asks what [the next section](#what-to-insist-on) insists on, and
   `./reproduce.sh experiments/<name> <a checkout of Bellman>` makes every run again and compares the numbers. `workflow.yml`, moved
   to `.github/workflows/`, asks at every push what is stored, for which it needs no toolkit, no Docker and no Bellman. Whoever has
   only Docker and the core brings the runs back with `uv run wg1core trellis-experiment experiments/<name> --bring-back`, and the top
   of the `Dockerfile` says how Docker alone does it.

To make a run takes a version of Bellman that is not public yet ([the core's page](../core/README.md#the-commands)).

## What to insist on

- **A prompt behind every adapter,** as long as it has to be, and whole in itself. It says what is asked, and what is held fixed for
  every toolkit: how the chain is built, how the points are spaced, that a rule is read along straight lines. It sends nobody to
  another file for a setting, since another configuration needs other ones. The tests ask that each adapter has one.
- **One chain, or one set of nodes, for every toolkit, number for number.** Otherwise the toolkits solve different problems, and
  what looks like a difference between them is one between their inputs. Each adapter holds its own, and the tests ask that they
  are the same.
- **At least three numbers of points for each toolkit, each twice the one before, and nothing else changed between them.** One
  run says nothing of its own error, and two don't show whether they go steadily to a limit. The experiment asks that they do,
  and compares the limits.
- **One number that the model gives a meaning.** Two rules can differ most where nobody is, or between two points of one of them.
  So the experiment compares what the population holds on average at the given prices or, where the model has such a target, the
  assets that a household expects to keep. By how much the rules differ at most it prints too, for whoever looks for a cause.
- **A mistake made on purpose.** A solver solves a wrong problem as readily as the right one. In the trial an adapter left the
  wage out of income: the solution converged, Bellman's package accepted it, and only the theory found it. The tests make each
  toolkit's consumption one percent too high, and fail if nobody notices. In the second model that takes a third from what the
  population holds.
- **A reference that no toolkit made.** Toolkits that agree can all be wrong. In the second model two probabilities were
  exchanged on purpose, in a file of which every adapter had a copy: every run converged, and no toolkit's rule differed from
  another's by more than half a percent. What finds that depends on the model. Adapters that are each made from their prompts
  alone share no file, and so fewer mistakes.
  - *A buffer-stock household, or one whose income is Aiyagari's.* Keep `theory-check.yml`. The core has a solution of its own for
    these, with a bound on how far it can be from the true one.
  - *Another household with one choice, one asset, and at most one state beside it that a finite chain moves.* Leave
    `theory-check.yml` out. The experiment then solves the problem from the lines of the stage itself, which no adapter touches,
    has the households move by these lines, and sets that beside the toolkits. It found the two exchanged probabilities: by the
    toolkits' rules the population came to hold more than two hundred times what it does hold.
  - *Any other.* The experiment says what it does not read, prints by how much each stored function differs, and gives no
    verdict. What number would judge the model, and what finds it, someone has to write.

## What is not settled

- **The form of `experiment.yml`,** which the core reads as a trial, of `stage-lines.json`, which it writes, and of this folder.
- **Where executors are kept,** so that the next model finds the one it needs. None is published yet.
- **The theory of another model.** Someone has to write it for each class. The solution from the stage's own lines serves more
  models and shows less: how nearly it is right is measured on twice as many points, and not bounded. It reads no continuous shock,
  since a solution then takes nodes that the stage does not state, and no second asset or choice.
- **A price found in equilibrium.** A run is of one problem, at given prices, and an experiment does not search for them. Where the
  model has an equilibrium, its price is a second number to compare.
- **How two simulations are compared.** An experiment holds each to the theory. It prints what the households of a simulation hold on
  average, and beside it what those hold who follow the same rule, and those who follow the core's own, found without the simulation's
  points or draws. So the report shows how much of a difference between two simulations comes from how they simulate, and how much from
  the rules that they follow. It judges by none of these: how far apart two simulations may be, nobody has settled. What it compares is
  what one program makes of each toolkit's rule.
- **How far a limit is trusted.** It is taken to be known within the last step of the toolkit's runs, or within what was added to
  the last of them where that is more. That is cautious where the error falls to a fourth with every step, and nobody has tried it
  on many models.
