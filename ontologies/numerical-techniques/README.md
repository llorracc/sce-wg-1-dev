# Numerical techniques

The working group's database of numerical techniques: the ways a toolkit approximates the tasks of a model's
solution and simulation, each with its arguments, what it converges to, and the evidence of how packages carry it out.
It is the third of the working group's ontologies, in the form of the other two, and imports the
[ontology of probability distributions](../probability-distributions/) for every approximation of a distribution
and every stand-in for one, restating none.

Version 0.1.0-draft.9. Three techniques are shared names; every other row is proposed (the section "How a name
becomes shared"). The draft holds the techniques that the working group's buffer-stock comparison uses.

It is a vocabulary. The reasons an adapter gives and the record of a run may cite its names, and nothing that runs a
trellis folder needs it.

## Words

- **Task.** A part of a run that a toolkit carries out and a technique can approximate: an expectation, a function kept
  at finitely many points, a maximization, a fixed point. A task may be made of others: one period's rule is made of the
  expectations, maximizations and functions of the period's stages, and the stationary rule of one period's rule,
  repeated. A stage's tasks are those Bellman's `stage.tasks()` lists, `stage.places()` before its
  revision of December 2026, each a part of the stage that a methods file can name by its written address, such as
  `E_ψ_ξ`, the buffer-stock stage's expectation wherever it occurs, or `dcsn_to_arvl.E_ψ_ξ`, its occurrences in one
  block; Bellman's pages called them places before that revision. A solution also has three that no methods file can name,
  one period's rule, the stationary rule and a target, a number that is found from the rule with no simulation. A
  simulation, the layer after the solution, has the next period's population, the stationary population and a
  simulation's sample.
- **Kind of task.** A class of tasks defined by its **exact object**, what the task gives with
  unbounded resources: the integral itself, the function on its whole domain, the fixed point. It is an operator, and
  its row says what it takes and what it gives. A kind names Bellman's kind where one corresponds, as a cross-reference
  only; the database stands without Bellman.
- **Technique.** A way to approximate one kind of task, with its arguments. The definition fixes the result:
  two constructions of the same technique with the same arguments give the same numbers, up to rounding.
- **Representation.** The distribution that a run uses in place of a stated one, for one use of it: the distribution a
  solution integrates against, or the distribution a simulation draws from. It is continuous, discrete or mixed. A
  stated distribution may be its own representation.
- **Discretization.** A discrete representation: a distribution on finitely many points, each with its probability, so
  that its weights are nonnegative and sum to one.
- **Method of integration.** A technique at an expectation. Each applies to one nature of representation: the weighted
  sum to a discretization, and a method of continuous integration, such as Gauss–Legendre quadrature in pieces, to a
  continuous one. A numerical rule whose points and weights form a distribution is a discretization, integrated by
  the weighted sum; any other rule, such as one with a negative weight, is a method of continuous integration. Every
  technique of an expectation names the representation it integrates against in one argument, `representation`.
- **Setting.** An argument of a technique, such as a count of points, a bound of a grid, a tolerance, the starting point
  of an iteration, or a choice among finitely many. A solution method takes no setting.
- **Starting point.** What a run gives a repeated one-period map the first time: a starting solution or a starting
  population. It is a role, whose concrete form in a run is a setting.
- **Run.** One solution or one simulation of a parameterized model by one toolkit.
- **Adapter** and **executor.** As the working group's [vocabulary](../../vocabulary.md) defines them.
- **Record of a run.** The files that say how a run was carried out: which method was run, a solution method or a
  simulation method, which technique or routine computed each task, and every setting it used, with its source.
- **Finished object.** An object built once, such as an approximating distribution's points and probabilities or a
  starting solution, and handed to each toolkit that accepts one in place of its own.

## The rules this database serves

The owner's decisions of 9, 10, 12, 13, 15, 23 and 27 December 2026, which the working group's texts follow:

1. **A parameterized model is stated exactly.** Its files, with every parameter's value, state the problem whose
   solution, the true solution, every valid solution procedure reaches as its resources grow. A fixed bound, such as a
   truncation's, is a parameter of the model. Points, grids, rules between points, tolerances and sample sizes are a
   toolkit's.
2. **The files of a parameterized model are a closed list:** its model's stage files, the file that joins the stages
   into periods, the methods files the model's author writes, one for each solution method, and its parameter file. A
   methods file holds its method's entry and what the method needs that the stage files lack. An experiment and
   a record of a run are no files of a model, also where they are kept beside one.
3. **No file of a model names a technique or a handler, writes a grid or declares a setting.** By these decisions a
   model's files name solution methods only, and no numerical technique: no quadrature, root-finder, search,
   interpolation, grid or approximation of a shock. Bellman's table of methods still holds rows of techniques; they
   leave it in the last step of its revision. Every setting is an argument of a technique.
   So a model has no file of settings and no file of techniques: both belong to the adapter.
4. **An adapter makes the choices, and this database names them.** An adapter chooses the technique and every setting
   at each task, as its prompt asks or as its author decides, and holds them in its own code. The reasons it gives, and
   the record of a run, may name a technique of this database with its arguments. Neither has to, and nothing that runs
   a trellis folder reads the database. Only the core's older form of an experiment does: it checks the techniques
   that a level lists against these names.
5. **A stone describes; it never prescribes.** A toolkit's stone says what the toolkit offers, and its lexicon maps the
   toolkit's own settings to this database's names, with their conversions. It never prescribes which option an
   adapter or a handler uses.
6. **One name for a technique several toolkits offer,** a term of this database, kept in each stone's lexicon and never
   in Bellman's table of methods. The name becomes shared only under the rule of the next section.
7. **Two roles of a distribution at a draw:** the distribution a solution integrated against, and the distribution a
   simulation drew from. Each is a representation, stated for its use, and the two may differ. A record of a run
   states both. An approximation shared by several toolkits belongs to a
   comparison's files, never to a model's description.
8. **The database begins with the techniques of the buffer-stock comparison,** and grows as comparisons need it.

## How a name becomes shared

A technique's row begins `proposed`. It becomes `shared` when:

- two independent constructions of it agree under a recorded check, one of which may be the working group's own;
- a second toolkit can use the result, by its own routine or as a finished object; and
- the check is recorded in each stone that uses the name.

A shared row carries its `check`: the constructions, how far they agree, the toolkits that can use the result and the
stones that record it. The generator refuses a shared row without one.

In draft 4, on the checks the buffer-stock comparison recorded on 14 December 2026, three techniques are shared:
- `weighted-sum`, against `Equiprobable(D, n)`;
- `multi-exponential-grid`;
- `linear-interpolation`, between the points; beyond them the check does not reach.

The other rows stay `proposed`:
- `iteration-to-a-tolerance`: its distance is each toolkit's own, so two constructions with the same arguments are not
  expected to give the same numbers, and the rule as written cannot be met. Whether such a row can become shared, and
  on what check, is undecided.
- `gauss-legendre-in-pieces` and `cubic-hermite-interpolation`: only the comparison's reference entry uses each, and
  no second toolkit does.
- `exponential-grid`: it is the multi-exponential grid, which is shared, with no nesting, but no stone records a check of
  it yet.
- `grid-independence`: no stone records a check of it yet. Two constructions given the same rule and the same draws should
  report the same digits, but their points, and every further digit, may differ.
- the kinds of task, the roles and the finished objects: the rule speaks of techniques only, and how such a row becomes
  shared is undecided.

## The rows

Four kinds of row, each with an `id`, a `name`, a `label`, a `status` and a `definition`:

- **Tasks,** each with what it `takes` and what it `gives`, in the words of the table below; its `exact_object`; and,
  where one corresponds, Bellman's kind as `bellman_kind`. What a task takes fixes its exact object, so no setting is
  among it.
- **Roles,** each `at` one kind of task or several: what a run uses there and its record states, such as the
  distribution integrated against or the starting point.
- **Finished objects,** each with how it is `written_as`.
- **Techniques,** each with the `task` it approximates; its `arguments`, each with a `domain` and a `meaning`;
  its `limit`, the arguments that grow or shrink, or the condition, and what it converges `to`; the `finished_object`
  it builds, where one is handed over; the identifiers it `imports` from the ontology of probability distributions;
  and the section of [practice.md](practice.md) that is its evidence.

**Table: the things that tasks take and give.** Each word means the same in every task.

| word | what it is |
|---|---|
| `period` | a period of a model: its equations, with the value of every parameter and the stated distribution of every draw |
| `solution` | the solution of a period: its rule, which gives the best choice at each state, its value and its marginal value, each wherever in the period it is defined, all fitting one another by the period's equations |
| `population` | the distribution of the state across a population's members |
| `distribution` | a probability distribution, as a model states it |
| `function` | a function on its whole domain, or a number where nothing is left for it to depend on |
| `values` | a function's values at finitely many points of its domain, and its slopes there where they are kept |
| `sample` | finitely many draws |

**Table: the techniques of this draft.** A row is one technique with its arguments.

| technique | approximates | arguments | converges as |
|---|---|---|---|
| weighted sum (NT_0000012) | an expectation against a discretization | `representation`, a discretization such as `Equiprobable(D, 7)` | the discretization's own arguments grow |
| Gauss–Legendre quadrature in pieces (NT_0000013) | an expectation against a continuous distribution | `representation`, a continuous distribution: `D` where none is written, or the stand-in `Jumpless(D)`; `n`, the nodes on each piece | `n` grows, to the expectation under the distribution integrated against |
| exponential grid (NT_0000022), also called logarithmically spaced | the points at which a function is computed | `count`, `least`, `top` | `count` and `top` grow, `least` shrinks |
| multi-exponential grid (NT_0000014) | the points at which a function is computed | `count`, `least`, `top`, `nesting` | `count` and `top` grow, `least` shrinks |
| linear interpolation (NT_0000015) | the rule between the points | `below`: none, linear or constant; `above`: the same, or limiting-line, with `intercept` and `slope` | the points become dense |
| cubic Hermite interpolation (NT_0000016) | the rule between the points | `below`: none, linear or constant; `above`: the same, or limiting-line, with `intercept` and `slope` | the points become dense |
| iteration to a tolerance (NT_0000017) | the stationary rule | `tolerance`, `most`, `start` | `tolerance` shrinks, `most` grows |
| grid independence (NT_0000023) | the stationary population, where points hold it | `most` | the numbers are reported to more digits, and `most` grows |

A ladder of levels need not move every argument toward the limit. An argument it holds leaves an error that no level
removes, so a ladder holds one only where that error lies below what the comparison resolves. A ladder
that holds the multi-exponential grid's `least`, for example, converges to the rule above the lowest point only.

The maximization has no technique: the solution method carries it out, and a model's methods file names the method,
in Bellman's name where Bellman names it; a method that Bellman does not name is admitted. One period's rule has none of
its own either, since it is made of tasks that have. Nor has a target, the root of an equation that holds one
expectation; its kinds are terms of the [ontology of buffer-stock models](../buffer-stock-models/README.md#the-targets). A
simulation is a layer of its own after the solution, parallel to it, and names its simulation method: the owner proposes
that Bellman name two, by transition matrix, also called Markov, and by Monte Carlo, and a toolkit may use one that
Bellman does not name. The adapter of a simulation chooses its techniques and their settings, such as a grid, the
number of simulated individuals and the seed, as a solution's adapter does. This draft names one technique for the
stationary population, grid independence, which says how many points hold it and leaves the rest to the simulation
method. It names none for the next period's population or a simulation's sample. The rows of all three kinds call each a
task of the simulation layer, which a simulation method carries out.

A technique may be named without some of its arguments. Nothing is then said of those, but for the representation of a
method of continuous integration, which is the stated distribution, `D`, where none is written.

**A stand-in** is a distribution used in place of the stated one, with its departure from it fixed: no argument
shrinks it, so it is no approximation. The ontology of probability distributions states the first, `Jumpless(D)` at a
truncated lognormal D, the jumpless truncated lognormal with D's bounds, standard deviation of the logarithm and mean.
Gauss–Legendre quadrature in pieces takes it as its representation, and its limit has two cases: against D, the
expectation under the stated distribution; against the stand-in, the expectation under the stand-in. A solution that
integrates against a stand-in is a valid solution of the parameterized model whose distribution the stand-in is, and
not of the one it replaces; a toolkit's Rosetta Stone lists such a run among its departures.

**Above the last point**, both interpolations can also approach a limiting line, `above: limiting-line` with its
`intercept` b and `slope` m: f(x) = b + m·x − g·exp(k·(x − xₙ)), with g = b + m·xₙ − yₙ, and k = (m − sₙ)/g where that
is negative, k = 0 otherwise, sₙ being the slope at the last point. It passes through the last point, keeps its slope
there where it decays, and tends to the line; where it cannot decay it is the line moved to pass through the last
point. It is the rule of HARK's cubic classes, read at the buffer-stock comparison's pin of HARK, and of the
comparison's reference entry, whose interpolation it now states in full. HARK's linear class applies the exponential
whatever the sign of k, which its stone records. `iteration-to-a-tolerance` takes the
tolerance as its argument and leaves the distance to each toolkit, since every package surveyed measures its own.

## Files

| file | what it is |
|---|---|
| `source.yaml` | the one source; everything else that describes a row is generated from it |
| `source.schema.json` | validates the source |
| `generate.py` | writes the two files below from the source, or checks that they are current |
| `numerical-techniques.json` | the rows as a flat table, generated |
| `numerical-techniques.ttl` | the rows in OWL 2 as Turtle, generated |
| `definitions.py` | each technique's definition written as code, to show that it fixes its result |
| `test_ontology.py` | the tests |
| `practice.md` | the survey of practice the rows point to |
| `CHANGELOG.md` | the changes, draft by draft |
| `LICENSE` | Creative Commons Attribution 4.0 International |

Never edit a generated file; edit the source and run the generator. The tests fail when a generated file is out of date.
Everything runs with `uv`, from this folder:

```bash
uv run --with pyyaml --with jsonschema python generate.py            # write the Turtle file and the table
uv run --with pyyaml --with jsonschema python generate.py --check    # exit 1 if either is out of date
uv run --with pyyaml --with jsonschema --with numpy --with rdflib --with pytest pytest -q
```

The generator reads the ontology of probability distributions' table from its folder beside this one, and refuses a
table at another version than the one `source.yaml` imports.
