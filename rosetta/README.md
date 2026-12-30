# Rosetta Stones

What a Rosetta Stone is and what it holds. Each toolkit's default stone lives in Bellman's repository, and a model's
repository can hold its own augmentation of it. The first stones are the buffer-stock model's, for HARK, dolo and
QuantEcon's endogenous-grid operator. They are pages written by hand, older than the form described here, and are still
to be put into it.

A Rosetta Stone translates between one toolkit and the working group's [ontologies](../ontologies/README.md): for each
term, it says what the toolkit offers, under which name, and where that departs from the term's definition. It
describes, and it never prescribes: which method, technique and setting a run uses is not the stone's to say. A trellis
folder's prompt asks for them, or an experiment suggests them; what neither states, the adapter chooses; and what each
run leaves says what was used and where each value came from.

A stone is written for a competent reader: an AI session or a person who knows the mathematical structure of the problem
and can read the toolkit's documentation and code. With the model's files, a prompt or an experiment, and the stone,
such a reader can build an adapter without seeing an earlier one.

## The hub and the spokes

The hub is the ontologies: of the model classes, of the numerical techniques and of the probability distributions. Each
toolkit is a spoke, mapped to the hub alone. A stone therefore serves every model whose objects are terms of the
ontologies, not only the one it was first written for. No stone translates one toolkit into another: two toolkits meet
only in the files their adapters write, which have one form for every toolkit.

This is the design of Project Bellman's Rosetta stone. That registry records which operations and methods a toolkit's
routines carry out, and the conventions under which each correspondence holds (Bellman's documentation,
[*How Bellman-SYM works*](https://bellman.io/overview/01-concepts/#32-from-semantics-to-code), and its
[workflow](https://bellman.io/overview/06-workflow/)). A stone holds the toolkit's side only: the operator's side, the
stage's own, is Bellman's to fill.

## The form of a stone

A stone is two files in the folder `rosetta/`, which has the same form in Bellman's repository and in a model's:

- **`<toolkit>.yaml`,** the stone's one source: its entries, each for one term of an ontology; its account of each
  routine; and the toolkit's own names for what no ontology names.
- **`<toolkit>.md`,** the page for a reader, which a program writes from that source. Nobody edits it, and a test fails
  where it is out of date.

The source's fields are fixed by a schema kept with the default stones. The next section says what they have to state.

## What a stone holds

### The toolkit at its pin

Its name; where its documentation and its source are; its pin, the release or the commit at which the stone's
statements were read; and the version of each ontology whose terms the entries name. Additions can be read at different
releases or commits: the stone then has a pin for each, and every statement says at which it was read. The version of
the toolkit that runs is stated once, by the environment of the executor's container.

### The toolkit's name for each object

One entry for each term of a model's or a distribution's ontology that the toolkit has something for: a parameter, a
shock, a variable or a function. It gives the term's identifier, the toolkit's name for it, its timing and its
normalization. Where the toolkit's object departs from the term's definition, the entry says how. For a probability
distribution, it gives the toolkit's form and the conversion from the stated one. Where a convention of the toolkit's
own moves a reported number, such as which side's slope it reports at a point of a grid, the entry says which it takes.
Where a routine has nothing of its own for a term that a model needed, the entry says so, and says how an adapter can
get it another way.

### What the toolkit offers at each task

A task is a part of a solution or a simulation where the model's mathematics leaves something to choose: an expectation;
the points at which a function is computed; the function between those points and beyond them; the function an iteration
starts from, and when the iteration stops; and in a simulation, the draws, the number of agents and of periods, and
where the agents start. The ontology of numerical techniques names the kinds of tasks and the techniques. For each task
the stone says:

- what the toolkit can do there, and the call and the argument that select each option;
- what it does when nothing is said: its default, and the place in the toolkit's source that sets it;
- what its tolerance measures, and what it counts as one step;
- what it returns, and what it computes but does not return, with where that can be read;
- what it cannot do, and which finished objects it takes from outside instead, such as points with their probabilities.

What a toolkit offers and no ontology names stays in the stone under the toolkit's own name, described in words, and is
reported to this repository, where a term can be added.

### Each routine as a whole

The entries do not say how a routine works. For each routine that an adapter can attach, the stone also says:

- what it is given and what it returns, and which of the values it is given it does not read;
- its timing: the moment of the period to which each of its functions and variables belongs;
- the order of its steps;
- what it does when it fails, for example when it reaches its limit on iterations: whether it stops, warns, or returns
  something all the same;
- what it needs that no model states, such as a file on disk or a placeholder.

### The evidence

Each statement about the toolkit cites the place in its source or its documentation that shows it, at the pin. An entry
also names the experiments whose runs used it and passed their checks. That a run used a setting does not show what the
setting does: a limit on iterations that no run has reached is an example.

## What a stone does not hold

- **A choice:** the method, the technique or the setting that a run should use.
- **The model:** the stage file and the parameter file are cited, never restated.
- **An adapter:** what one adapter does is stated in that adapter's own files. One stone can serve several adapters.
- **What is the same for every toolkit:** the command that starts an adapter, the files it reads and writes, and any
  code a model's adapters share.
- **Run times and speeds:** they stand in the run registry, with the machine and the conditions beside them.

## How a stone grows

A stone begins with what the problem at hand needs, such as the buffer-stock models', and is filled out as more problems
are solved. In the limit it would describe everything the toolkit offers. A task it does not cover yet is one nobody has
described, not one the toolkit cannot do.

Whoever builds an adapter starts from a copy of the toolkit's default stone, and lists the terms and the facts that they
needed and did not find in it. Each is checked against the toolkit's source at the pin, and then added to the copy with
its citation. The copy, with what was added, is the model's own augmentation of the stone. Once an adapter built from it
works, the augmentation can be offered to Bellman as the new default. What was missing from the prompt or from the
adapter's contract goes to whoever keeps those, not into the stone.

## How a stone is accepted

A program checks its form: that every term is an ontology's; that its parts stand in one fixed order, so that two
additions seldom touch the same lines; and that the page is the one its source gives. What it says is judged by its
outcome:

- A reader given the stone, the model's files and a prompt or an experiment, and nothing of an earlier adapter, builds
  an adapter whose results pass the checks and stand from the reference within the level's own error, with nothing that
  was asked for missing.
- What its run leaves names a source for every value: the parameterized model, the prompt, an experiment's suggestion,
  the toolkit's default, or the adapter's own choice.

A stone passes this test before it becomes a toolkit's default, and it records each such test. The test is run again
when a pin changes or is added, and when the stone's account of a task changes, not on every commit.

## The vocabulary

A **parameter** is the model's. A **setting** is a number or an option that a method or a technique needs and the model
does not state, whatever the toolkit calls it. An **argument** is an input of a call or of a run. A **default** is what
the toolkit does when nothing is said. An **entry** is what a stone says of one term. The **reader** is whoever builds
or checks an adapter from the stone.

## The workflow

For a trellis folder:

    trellis folder + prompt + stone
      → an adapter, with the reasons for which its translation is right written beside it
      → each run: the trellis with everything the adapter attached to it, checked; the solution or the simulation, by the
        executor for the toolkit's routine; and the run's record

For an experiment:

    stage file + parameter file + request file + a level, or the level's suggestions
      → each toolkit's adapter → one solution or results file per toolkit, with its method and settings files
      → check.py --verify-results on each results file
      → the comparison of the files, at the request file's points

## Comparing two toolkits

These rules come from comparing successive versions of one emitter's results files number by number, and from the
reviews of this draft.
- **The effective members are compared first,** once the two files' parameter-file hashes are found equal. That means
  their expectations, their lowest values, the derived parameters and every condition's factor and verdict.
  - Two toolkits whose effective members fall on opposite sides of a condition report a difference of regime, not of
    values.
  - The gap between the two toolkits' expectations, such as E[ψ^(−ϱ)], is the first source of a gap in the rule, and
    is reported beside it.
- **The rule is compared at the request file's points,** which removes both grids. A distribution is compared only
  through statistics that both methods define alike.
- **A quantity that is not a property of the solution is not compared.** Q(1), the quantile at probability one, was one.
  On a grid it is the farthest point carrying any mass (there, weight 1.7·10⁻¹⁷⁰), and it moved from 61.56 to 4.40 on a
  change of 10⁻¹⁵ in a cumulative mass; the schema's quantiles stop at 0.999. An extreme, or anything that reads
  mass at or beyond a grid's top, needs the representation's coverage, which the results schema carries, or no
  comparison at all.
- **Each quantity has its own scale:**
  - relative, for levels: means, the rule at the points, MPCs;
  - absolute, or relative to the variable's mean, for ordinates near zero;
  - a bound, for residuals: each file's against its own bound, by size, never value for value. The stationarity residual
    is round-off; the Euler residual is the method's own error, from its grid and its nodes.
- **Tolerances come from measured convergence.**
  - Each toolkit's ladder of levels gives an error estimate e for each quantity.
  - Two toolkits agree when |A − B| ≤ k(e_A + e_B), with k about 2 or 3.
  - A simulating toolkit adds its sampling standard error, measured across independent panels.
  - Where the expectation is itself a Monte Carlo mean, its ladder varies the number of draws, the seed, the periods and
    the households as well as the grid. Otherwise the measured tolerance is too tight, and a difference of method looks
    like a difference of model.
- **The residuals say whether the same parameterized model was solved.** The Euler residual is taken against the stated
  member's laws, by a quadrature unlike either household's own: the harness's, one for every toolkit, which the results
  file names. The stationarity residual detects a distribution that is still moving. Both are diagnostics beside the
  measured tolerance, not the tolerance itself.
- **A difference of method is reported as one.** An example is the kink of a code that drops the pair at zero saving.
- **Within one toolkit, identity is attainable:** the same code, libraries and machine, with the same threads, give the
  same bits.
  - Across thread counts the last bits change. The linear algebra's dot product reorders its sums once a reduction
    passes about 50,000 elements, and weighted means moved by up to 9.3·10⁻¹⁶. So about 10⁻¹⁵ relative is the honest
    tolerance within one toolkit when the threads differ.
  - The numerical environment therefore belongs in the provenance: the threads of the linear algebra, and for JAX the
    floating-point precision.
- **A quantity present in one file only is reported, not failed,** since the results schema's optional fields may be
  absent.
- **Mass at an artificial constraint is a point mass.** A grid method needs a node there; a simulation counts the
  households with c = m.
