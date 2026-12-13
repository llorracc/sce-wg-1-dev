# Numerical techniques

The working group's database of numerical techniques: the ways a toolkit approximates the tasks of a model's
solution and simulation, each with its arguments, what it converges to, and the evidence of how packages carry it out.
It is the third of the working group's ontologies, in the form of the other two, and imports the
[ontology of probability distributions](../probability-distributions/) for every approximation of a distribution,
restating none.

Version 0.1.0-draft.3. Every row is proposed: none is yet a shared name (the section "How a name becomes shared"). The
draft holds the techniques of the working group's buffer-stock comparison that a suggestion can name.

## Words

- **Task.** A part of a run that a technique can approximate: an expectation, a function kept at finitely many
  points, a maximization, a fixed point. A stage's tasks are those Bellman's `stage.places()` lists, each a part
  of the stage that a methods file can name by its written address, such as `E_ψ_ξ`, the buffer-stock stage's
  expectation wherever it occurs, or `dcsn_to_arvl.E_ψ_ξ`, its occurrences in one block; Bellman's pages call them
  places. A run also has tasks that no stage file holds: the stationary rule, the stationary population and a
  simulation's sample.
- **Kind of task.** A class of tasks defined by its **exact object**, what the task gives with
  unbounded resources: the integral itself, the function on its whole domain, the fixed point. A kind names Bellman's
  kind where one corresponds, as a cross-reference only; the database stands without Bellman.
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
- **Setting.** An argument of a technique, such as a count of points, a bound of a grid, a tolerance, or a choice among
  finitely many. A solution method takes no setting.
- **Run.** One solution or one simulation of a model by one toolkit.
- **Suggestion.** A request that a run carries for a technique and its arguments at a task, in this database's
  names. The toolkit's adapter reads it and Bellman does not.
- **Record of a run.** The files that say how a run was carried out: which solution method was run, which technique
  or routine computed each task, and every setting it used, with its source.
- **Finished object.** An object built once, such as an approximating distribution's points and probabilities, and
  handed to each toolkit that accepts one in place of its own construction.

## The rules this database serves

The owner's decisions of 9, 10, 12 and 13 December 2026, which the working group's texts follow:

1. **A model is stated exactly.** Its files, with every parameter's value, state the problem whose solution every valid
   solution procedure reaches as its resources grow. A fixed bound, such as a truncation's, is a parameter of the
   model. Points, grids, rules between points, tolerances and sample sizes are a toolkit's.
2. **The files of a model are a closed list:** its stage files, its parameter files, the file that joins its stages
   into periods, and the methods files its author writes, each with a solution method's entry and the equations of
   that method. An experiment, a suggestion file and a record of a run are no files of a model, also where they are
   kept beside one.
3. **No file of a model names a technique or a handler, writes a grid or declares a setting.** Bellman names solution
   methods only, and no numerical technique: no quadrature, root-finder, search, interpolation, grid or approximation
   of a shock. Every setting is an argument of a technique.
4. **An adapter chooses for itself, and should honor a suggestion.** A toolkit's adapter must be able to solve a
   stage for which nothing is suggested, choosing every technique and every setting. A run may carry suggestions;
   Bellman does not read them, and an adapter should read each and honor it. A suggestion may name a technique of this
   database and its arguments at a task; the adapter answers it in its record of the run: taken, adapted,
   declined with a reason, or not applicable.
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

## The rows

Four kinds of row, each with an `id`, a `name`, a `label`, a `status` and a `definition`:

- **Tasks,** each with its `exact_object` and, where one corresponds, Bellman's kind as `bellman_kind`.
- **Roles,** each `at` a kind of task.
- **Finished objects,** each with how it is `written_as`.
- **Techniques,** each with the `task` it approximates; its `arguments`, each with a `domain` and a `meaning`;
  its `limit`, the arguments that grow or shrink, or the condition, and what it converges `to`; the `finished_object`
  it builds, where one is handed over; the identifiers it `imports` from the ontology of probability distributions;
  and the section of [practice.md](practice.md) that is its evidence.

**Table: the techniques of this draft.** A row is one technique; its arguments are those a suggestion can name.

| technique | approximates | arguments | converges as |
|---|---|---|---|
| weighted sum (NT_0000012) | an expectation against a discretization | `representation`, a discretization such as `Equiprobable(D, 7)` | the discretization's own arguments grow |
| Gauss–Legendre quadrature in pieces (NT_0000013) | an expectation against a continuous distribution | `representation`, a continuous distribution, `D` where none is written; `n`, the nodes on each piece | `n` grows |
| multi-exponential grid (NT_0000014) | the points at which a function is computed | `count`, `least`, `top`, `nesting` | `count` and `top` grow, `least` shrinks |
| linear interpolation (NT_0000015) | the rule between the points | `below`, `above`: none, linear or constant | the points become dense |
| cubic Hermite interpolation (NT_0000016) | the rule between the points | `below`, `above`: none, linear or constant | the points become dense |
| iteration to a tolerance (NT_0000017) | the stationary rule | `tolerance`, `most` | `tolerance` shrinks, `most` grows |

The maximization has no technique: the solution method carries it out, and a model's methods file names the method.
The stationary population and a simulation's sample are kinds without a technique in this draft; a comparison computes
them as instruments of its own.

An argument a suggestion leaves out is the toolkit's, but for the representation of a method of continuous
integration, which is the stated distribution, `D`, where none is written. A suggestion of `iteration-to-a-tolerance`
names the tolerance and leaves the distance to each toolkit, since every package surveyed measures its own.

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
