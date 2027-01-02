# The core

What every canonical model's repository shares, as a package it pins: the runner, the execution records, the
canonical serialization and hash, the shock laws and the experiment checker, with the validators of an experiment
file, of an execution record and of a registry entry as its data. The apparatus it belongs to is
[`../apparatus.md`](../apparatus.md); the documents of what it implements are [`../schemas/experiments.md`](../schemas/experiments.md),
[`../schemas/execution-record.md`](../schemas/execution-record.md) and [`../schemas/shock-laws.md`](../schemas/shock-laws.md).

The package is under the Apache License 2.0 (`LICENSE`), as HARK is.

## Pinning it

A model repository adds the package at a tag of this repository, with uv's subdirectory syntax:

```sh
uv add "wg1-core @ git+https://github.com/econ-ark/sce-wg-1@v0.2.0#subdirectory=core"
```

and runs it as `uv run wg1core ...`. The package's version is in `wg1core/__init__.py` and `pyproject.toml`; the
records name it and, when the package was installed from git, the commit it was installed from, read from the
installation's own metadata, since the version alone does not identify a development commit. The package needs
Python 3.11 or later, so that it can be installed in every adapter's environment, whose adapters read the model
through it.

When the pin moves, every environment that installs the package is synchronized again before anything runs in it.
`uv run` does that itself. A program that starts an environment's Python by its path does not: it runs the version
that environment last installed. So after moving the pin, run `uv sync --frozen` in each such environment. A model
repository met this at its move to 0.3.0: one environment still held 0.2.0, and refused every law's new name until it
was synchronized.

## Versions

- **0.41.3**, 2027-01-02: `trellis-theory` and `trellis-experiment` know the stage of a household with perfect foresight also where its
  feasible set includes its end, `c <= x + h[>]`. They knew only `c < x + h[>]`, and refused a run of a stage that has the other. Nobody
  is at that end, so the problem is the same. No verdict, no answer's form, no record's and no run's key changes.
- **0.41.2**, 2027-01-02: what a population has on average under the shocks' own distributions, which `trellis-theory` and
  `trellis-experiment` print beside a population that a run found, is right for a permanent shock without bounds too, or with bounds
  more than three standard deviations out. Ten nodes stood for that shock however far it ranges. Over a whole lognormal they missed
  the mean of assets by up to 0.7 percent in the households of the core's tests, and since the second of the two computations had the
  same ten, the number said to be known to far less than that. Now the nodes are as many as the shock's width needs, and twice as
  many the second time. With bounds at three standard deviations the numbers stay what they were to six digits, and for a shock
  without spread they are the same. The same nodes find the points at which `trellis-accuracy` asks a household's runs, of which the
  highest can move in its fourth digit. No verdict, no answer's form, no record's and no run's key changes.
- **0.41.1**, 2027-01-02: `trellis-theory` says what is amiss with a run's own values of the shocks where the model's shocks
  cannot have them: how many lie outside the model's range, and with what probability, or which value has another probability
  than the model gives it. Before, it said of such a run what it says of one that states no values, that its settings hold no
  nodes that the check recognizes. Every verdict on a solution is as before. On a simulation one changes: where its own
  settings hold such values, its agents were held to the solution's, which they had not faced, so that a right sample failed.
  Now nothing that rests on the values is judged, and the answer says why. No answer's form, no record's and no run's key
  changes.
- **0.41.0**, 2027-01-01: the package's copy of the database of numerical techniques moves to its draft 9, which has one more kind
  of task, `target`: a number of a solution, by which two solutions can be compared with no simulation. Its kinds have names since
  draft 5 of the ontology of buffer-stock models. What the package finds is as before: `trellis-theory` gives the target of a
  stored solution's resources, under `distances.stored.target`, and `trellis-experiment` compares two solutions of a buffer-stock
  household by the target at arrival. Every list of techniques valid under 0.40 stays valid, and no answer, no record's form and
  no run's key changes.
- **0.40.0**, 2027-01-01: `trellis-theory` takes a solution of a buffer-stock model whose method reads the marginal value between
  its points, such as one that finds a root of the Euler equation at resources of its own choosing.
  - The marginal values `D_{a}V[>]` and `D_{k}V[<]` can be stored as curves, in the form `cubic-hermite`, with their slopes. Until
    now such a run was refused, here and by `trellis-experiment`. One whose consumption rule is a curve still is.
  - Five lines rest on the shape of the marginal value between its points: the least consumption, the least slope, the greatest
    slope where a zero-income event alone limits borrowing, concavity, and perfect foresight as the most. Where the run's
    problem names another method than `!egm` for the choice, a miss of one of these is told and not counted. The equations and
    all other lines count for every method. Where the method is `!egm`, or none is named, every line counts, as before.
  - Savings of at most a billionth of consumption are read as none. A routine with a tolerance of its own leaves such savings
    where the constraint binds, and they made the household seem free to choose there.
  - A solution's `theory.yml` has the new entries `method`, `not_counted` and `savings_read_as_none`, and its third provisional
    form. No record's form and no run's key changes.
- **0.39.0**, 2027-01-01: the package's copy of the database of numerical techniques moves from its draft 7 to its draft 8, which
  gives the multi-exponential grid with no nesting a name of its own, `exponential-grid`, and the stationary population a first
  technique, `grid-independence`. So a level's list of techniques may name either, the one with `count`, `least` and `top`, the
  other with `most`. Every list valid under 0.38 stays valid. Nothing that runs a trellis folder reads the database, and no
  answer, no record's form and no run's key changes.
- **0.38.0**, 2027-01-01: `trellis-theory` asks a simulation on the simulation's own settings. Whoever solves and whoever simulates can
  have placed the values of the shocks differently, and each has its own points.
  - The households face the values that the simulation's settings hold, in either of the two forms that are read of a solution's, and
    the solution's only where they hold none. Until now they were always the solution's. So a right sample of households that drew
    from others failed at the transition, and a right population with others was not judged.
  - A population that a toolkit computed is also held to the one on the points of assets that its settings state, as a `min`, a `max`
    and an `n` with nothing beside them, for n points evenly spaced. Until now one on other points than the check had itself thought
    of was not judged.
  - The answer says who states the values, whether the solution was found with the same, and the mean and the standard deviation of
    each shock on them beside its distribution's, since no line shows values that stand for another one. The core's own solution that
    stands beside a simulation is found on the solution's values, and followed by households who face the simulation's.

  A simulation that held still holds, unless its settings state values that it did not use. The answers on a sample and on a population
  have new forms. The check of a solution, every record's form and every run's key are unchanged
  ([the check's document](../schemas/theory-check.md), "A stored cross-section" and "A population on points of resources").
- **0.37.1**, 2027-01-01: a shock that is a lognormal without spread, σ = 0, is read as the point e^μ, which is what the ontology of
  distributions has in its place. So the checks against the theory take a household without a permanent shock whose stage keeps the
  lognormal for it. Until now such a shock between bounds stopped the check with a division by zero, and one without bounds was
  taken for a shock that can be anything between zero and infinity. Bounds that leave the point out are refused. No answer on a
  shock with a spread, no record's form and no run's key changes.
- **0.37.0**, 2026-12-31: `wg1core status` also reads the experiments that a repository keeps in folders of their own,
  `experiments/<experiment>/experiment.yml`. For each run that such a file lists it gives the toolkit that solved it and the one that
  simulated it, the repository's commit, what the run's record says of the check against the theory, and whether the run still stands.
  Until now the command read a run registry alone, and refused a repository without one. REMARK's status table, which asks the same
  reader, shows it too. For a repository with a registry alone the printed report is as it was, and no answer, no record's form and no
  run's key changes.
- **0.36.0**, 2026-12-31: the package's copy of the database of numerical techniques moves from its draft 6 to its draft 7. The
  check of a level's list of techniques takes what the database gained: an iteration to a tolerance may also be given `start`, which
  says in words which solution it starts from, such as the model's last period. Every list valid under 0.35 stays valid, but for one
  that calls a stage's task `one-period-rule` or `next-period-population`: these are now kinds of task of the database, which has no
  technique for either. Nothing that runs a trellis folder reads the database, and no answer, no record's form and no run's key
  changes.
- **0.35.3**, 2026-12-31: the source of the database of numerical techniques has a new reference to Bellman's documentation, and the
  package's copy of the database carries that source's new fingerprint. No technique, task or argument changes, and no answer, no
  record's form and no run's key does.
- **0.35.2**, 2026-12-30: where the core finds a population on points, what these points cost is now taken off its mean assets. Such a
  mean is the `number` by which `trellis-experiment`, still a trial, judges the solutions of a household that has no target, and
  `trellis-theory` prints two of them beside a computed population with persistent income. On the 2,001 points they were too high, by at
  most 0.024 percent in the 52 populations tried, and by nearly the same for every run of a comparison. The report now also says within
  what the number is known. That is a third of what the points were taken to cost until now. So two toolkits whose runs have come that
  near to their limits are allowed to differ by a third of what they were. No other answer, no record's form and no run's key changes
  ([the check's document](../schemas/theory-check.md), "A population on a chain").
- **0.35.1**, 2026-12-30: `trellis-experiment --bring-back`, still a trial, holds a number that stands by itself in a result, such as the
  slope with which a rule goes on beyond its last point, to the tolerance of the run's own test of convergence, as it holds the numbers
  of a list. Until now such a number had to come back exactly. Its last digit can depend on the processor, so a sound run could fail on
  another computer. Where the numbers differ, the command now also says where they differ most, with `--again` too. A count that
  differs is still a fault, and so is a value that is no finite number. No other answer, no record's form and no run's key changes.
- **0.35.0**, 2026-12-30: `trellis-theory` also reads a stage of Aiyagari's household that states his own limit on borrowing, with the
  feasible set `𝒞(x : Xm) := {c : ℝ₊₊ | x - c >= -ϕ}` and a line for ϕ. Until now it knew only one that gives the least assets
  themselves, and it still reads that. By the line, ϕ at an interest rate above zero depends on the least labor endowment. The log of the
  endowment is normal, so its least is zero, and nobody can owe anything. At any other rate everybody can owe the limit b that is set from
  outside. The check works ϕ out itself, and refuses a stage with another least endowment and a problem with another ϕ
  ([the check's document](../schemas/theory-check.md), "A household with persistent income"). A solution gets the same numbers under
  either stage. And a stored rule by which a household consumes nothing though it could is now said to miss the Euler equation by all of
  it. Until now that equation was not asked there, and another line failed on a division of zero by zero. No record's form and no run's
  key changes.
- **0.34.1**, 2026-12-30: the assets that a buffer-stock household expects to keep, k̄, by which `trellis-experiment` holds the solutions of
  its model to each other, are found more exactly. A rule of straight lines has a corner at each of its points, and the expectation under
  the shocks' own distributions ran across all of them but the one where the constraint stops binding. The fewer points a rule had, the more
  that cost, so it was not the same for the runs that were compared. In the core's tests k̄ was off by 5e-6 for a rule with 20 points, where
  it is 0.061, and by 3e-7 for one with 120. Now both are right to rounding, and where income can be zero to a millionth. The same holds for
  the core's own solution. In a report the last digits of k̄ change, and of what it is known within. That error was also what a ladder's
  steps were held to: runs that differed by less were taken to be at their limit, and now they too must go there steadily. Ladders of 20 to
  1,600 points still do, also where each run is solved only to a millionth. One that raises the last point and adds none may not. No form
  and no run's key changes.
- **0.34.0**, 2026-12-30: a population of a buffer-stock household on points of resources is held to the histogram method itself, carried out
  again, and no longer to what half of its points would cost. That allowance let its households be spread quite differently and still pass,
  and on some numbers of points it was so small that right populations failed. Now the check finds the population that the method gives for
  the stored rule, in each of the two ways of going about it that it knows, and holds the run to the nearer, within the number that the
  asker names. One that is neither is not judged, since its numbers do not say whether it holds a mistake or was found in another way that
  is right too. What the points cost is printed beside the run and judges nothing: the mean of the assets, now also in percent, and new
  beside it the share of the households left with the least. Another AI agent read the first form critically, found these faults, and
  showed that the method can be carried out again. Nobody else has read the form that answers it
  ([the check's document](../schemas/theory-check.md), "A population on points of resources").
  Of every population that a toolkit computed: its shares must sum to one, where until now they were scaled until they did. A trace of
  rounding below zero counts as nobody. And that its run stores no savings no longer leaves it not judged. Of a population on a chain, the
  line on where its points end now asks how far that moves the households, and not their mean, in which gains and losses can cancel. For
  some patient households the core's own solver finds nothing that it knows to be near the true solution. It no longer ends in an error
  there, and `trellis-theory` and `trellis-experiment` leave its numbers out. A population that held can now be not judged, and one that
  failed can hold. No record's form and no run's key changes.
- **0.33.0**, 2026-12-30: `trellis-theory` also reads a buffer-stock stage that states both limits on borrowing, the artificial and the
  natural one, with the feasible set `𝒞(x : Xm) := {c : ℝ₊₊ | x - c >= a_Art, x - c >= -h_min[>]}`. So one stage file can serve every
  household of the model: the higher limit is in force, and an `a_Art` of `-inf` says that there is no artificial one. Until now the check
  knew a stage only with one of the two limits, and it still reads those. The natural limit follows from the least income and the lowest
  permanent shock that can come. The check takes these from the shocks' distributions, and now refuses a stage whose own numbers for them
  set another limit. No verdict on a stage without such a contradiction changes, no record's form and no run's key.
- **0.32.0**, 2026-12-30: `trellis-theory` also judges a population of a buffer-stock household that a toolkit computed, as the share of
  the households that has the resources of each point. Until now the command left such a run not judged, since it held a simulation only
  to bounds on chance, and here nobody was drawn. It asks whether each point's numbers satisfy the stage's equations, whether the shocks
  are the solution's, whether the population stands still, whether it is the one that the stored rule leaves as it is, by how its
  households are spread and by what they keep, and whether its points reach as far as its households do. What the points cost is no
  mistake. So the check measures that on the run's own points, and lets a run be off by as much. The module `trellis_histogram` is new,
  with its arguments in [the check's document](../schemas/theory-check.md), "A population on points of resources", which nobody but
  their author, an AI agent, has read yet.
  Where a run simulates, `trellis-experiment`, still a trial, prints beside what its households hold on average the same of three
  populations that one program finds without the run's points or draws: those who follow the run's stored rule, those who follow the
  core's own solution, and those who follow the true one and face the shocks' own distributions. So the report tells apart what the
  simulation costs, what the solution does, and what it costs that the shocks have so few values. Until now, of a buffer-stock
  household, only the last of the three stood there, found less closely, and what the few values cost looked like the toolkit's error.
  `trellis-theory` prints the same means of a sample. The report also says in which runs a household counts by its permanent income, and
  says once what it says of several runs. A household of no weight is no longer refused for consuming nothing. No other verdict, no
  record's form and no run's key changes.
- **0.31.1**, 2026-12-29: of a run and the one that it was made from, `trellis-experiment` compares the settings only where both used the
  same routine, and says of each whether it is the solution's or the simulation's. Where the routines differ it names both. Until now it
  set the settings of two toolkits beside each other by their names, though each toolkit has names of its own. And of a setting that
  differed in the solution and also in the simulation it told only the second. No verdict rested on either.
- **0.31.0**, 2026-12-29: the report of `trellis-experiment`, still a trial, shows how many periods each run's routine solved until it
  stopped, where the executor's report says that. An executor says it in `report.yml`, under `run`: `periods_solved`, and
  `periods_beyond` where it then solved more and stored the last of them. No verdict rests on the number. No other answer, no
  record's form and no run's key changes.
- **0.30.0**, 2026-12-29: an experiment keeps what brings its runs back. Beside the runs that it has made, `trellis-experiment`, still a
  trial, writes a copy of each executor as it ran, and a Dockerfile with a stage for each. With these alone a stored run comes back
  from its `problem.json`: no prompt, no adapter, no file of the model and no package of Bellman's is needed. With `--bring-back` the
  command does that for every stored run, and compares what comes back with what is stored. The runs are held to these copies, with
  every file of them, whatever becomes of the repository's executors. A further run by an executor that has changed since is refused.
  An experiment that lacks its copies or its Dockerfile fails, and one call with `--bellman` writes them for runs that were made
  before. An executor whose Dockerfile can't be one stage of several is refused. Such a fault of any executor or adapter is now found
  before the first run is made. The module `trellis_kept` is new. No record's form, no run's key and no other answer changes.
- **0.29.0**, 2026-12-29: `trellis-theory` also takes a stored solution of a household with perfect foresight, which can borrow what it
  can repay. Its true solution is known exactly. So the check says how far the stored rule is from that, in consumption, and it
  finds a slightly wrong value of each parameter by the stage's equations ([the check's document](../schemas/theory-check.md), "A
  household with perfect foresight"). The arguments are an AI agent's, and nobody else has read them yet. The module
  `trellis_perfect_foresight` is new. `trellis-experiment` sets each run of such a model beside the true solution, and asks nothing of
  its ladders. Both commands also read stored functions in the form of 29 December 2026, in which a marginal value is stored as the
  consumption whose marginal utility it is, for every household that they know. The record of a run has no distance for this
  household, since the record's is a share of consumption and this one is not. No form of a record changes, and no other
  answer.
- **0.28.0**, 2026-12-29: `trellis-experiment`, still a trial, takes an experiment that has a folder of its own, with its adapters and
  its stored runs in it. The model stands once, in a folder beside, and so does each executor, so a second experiment on a model
  states nothing of it again. The experiment's file is now a table of runs. Each has a name and five columns: the parameterization, the
  methods file and the adapter by which it is solved, and, where it simulates too, the methods file and the adapter by which it does
  that. What every run has in common is stated once. The command makes the missing solutions and then the simulations, all in one go.
  It holds each simulation to the theory, says by the hashes of what each run was made of whether what the runs are said to have in
  common is the same, says in which settings a run differs from the one that it was made from, and writes its report, `report.md`,
  beside the runs. A file in the earlier form is refused, with what has changed.
  A trellis file may now give its methods files names, those of a solution and those of a simulation, which takes a version of Bellman
  that is not public yet. So `trellis-solve` takes `--methods-sol`, `trellis-simulate` takes `--methods-sim`, and a folder can keep a
  test of its stationary period for one of these names, `stationary-period.<name>.yml`. `trellis-theory` takes a run of an experiment
  too. No other answer, no record's form and no run's key changes.
- **0.27.2**, 2026-12-29: `trellis-experiment` makes no number of a stored solution whose form it does not read. Until now it took the
  points of such a file for the values of its functions, which they need not be, and said nothing of it, wherever nothing judged the
  runs or only the lines of the stage did. Now it says so of the run, and leaves out that run's toolkit alone. It says the same of a
  function that is not linear between its points, which used to end the command in an error. No other answer, no record's form and no
  run's key changes.
- **0.27.1**, 2026-12-29: `trellis-theory` knows the chain of a household with persistent income by its numbers too. Until now the
  settings had to name Tauchen's or Rouwenhorst's method by that one word, and Tauchen's `bound` as well. Under another name, such
  as `Tauchen (1986)`, a right chain left its solution not judged, and the command ended in an error where it should have printed
  that. A chain that one of the two methods gives now holds, whatever it is called. One that neither gives fails if the settings
  name its method, and is not judged if they don't. [The check's document](../schemas/theory-check.md), "A household with
  persistent income", now says under which names a run has to store its functions and its chain, and a refusal says which name it
  found. No other answer, no record's form and no run's key changes.
- **0.27.0**, 2026-12-29: `trellis-theory` also takes a stored population of a household with persistent income, where the toolkit
  computed it and drew nobody. It asks whether the stage's equations hold for the households at each pair of a state and a point
  of assets, whether they live on the chain that the solution was found on, whether the population stays as it is, whether it is
  the one that the stored rule leaves as it is, and whether its points reach as far as its households do. That last line is judged
  by what it does to the mean of the assets: with points that end too low, the mean falls by hundreds of times what one period
  loses, near the values of Aiyagari's baseline. Beside the run's mean the command prints those on many points, which show what the
  run's own points cost. Until now `trellis-simulate` ended such a run with a refusal where the trellis folder has a
  `theory-check.yml`. The module `trellis_population` is new, with its arguments in [the check's
  document](../schemas/theory-check.md), "A population on a chain", which nobody but their author, an AI agent, has read yet. No
  other answer, no record's form and no run's key changes.
- **0.26.0**, 2026-12-29: `trellis-experiment`, still a trial, judges the toolkits by one number that the model gives a meaning,
  as its owner decided that day, and only prints by how much their rules differ at most. The number is the assets that a household
  expects to keep where the model has such a target, and else what its population holds on average at the given prices. One
  program finds it for every toolkit's rule, on the same points. A toolkit's answer is the limit to which its runs go, which takes
  three of them or more, and two answers are the same where the limits differ by no more than they are known within. So an
  experiment's file has no entry `compare` any more. What Bellman's package says of a stage's lines is kept in the trellis folder,
  in `stage-lines.json`, by which whoever has the stored runs and no Bellman can judge them too. The command now also finds a run
  that solved another problem than those beside it, and one that was given the same settings as another. The modules `population`
  and `trellis_answers` are new, and nobody but their author, an AI agent, has read their method yet. No other command's answer,
  no record's form and no run's key changes.
- **0.25.1**, 2026-12-29: 0.25.0 with the repair of 0.21.2, below. Nothing else changes.
- **0.25.0**, 2026-12-29: `trellis-experiment`, still a trial, finds a reference of its own where a trellis folder asks for no
  check against the theory. Given Bellman's package, it solves the household's problem from the lines of the stage itself, which
  the package turns into functions, and sets that solution beside the toolkits' as one more of them. So a mistake that all
  adapters make shows. In a trial two probabilities were exchanged in a file that every adapter shares: each toolkit converged,
  all of them agreed, and the stage's own solution disagreed with each. The module `stage_lines` is new, and holds no line of any
  model. It reads one period that follows itself, of one stage, with one choice, one asset, and at most one state beside it, which
  a finite chain moves. Of any other it says why it is not read, which is no fault of a run. How nearly its solution is right is
  measured, on twice as many points that reach twice as far, and has no proved bound. Nobody but its author, an AI agent, has read
  its method yet. In the table a run that was held against no theory now reads `whole`, not `holds`. Where a folder has a check
  against the theory nothing changes, nor does any other command's answer, a record's form or a run's key.
- **0.24.0**, 2026-12-29: a trial, `trellis-experiment`, for a comparison of toolkits on a trellis folder. One file lists the
  adapters that are compared, each toolkit's from the coarsest to the finest, and never a setting. One command makes the runs that
  are missing, holds each toolkit's finest to the theory, and says whether each toolkit's error falls and whether the toolkits
  agree. It knows no model, and its owner has not adopted the file's form. [The starter](../starter/README.md), also a trial, is
  a folder to copy where a comparison on a new model begins. `trellis-theory` finds its own solution of a household with
  persistent income once for each problem, and no more for every run of it. No other command's answer, no record's form and no
  run's key changes.
- **0.23.0**, 2026-12-29: `trellis-theory` also takes a stored solution of a household with persistent income, that of Aiyagari
  (1994) at a given interest rate and wage. Its stage says that the log labor endowment is an AR(1), and a run puts a chain
  in its place, a setting of its own. So the check gives three answers apart
  ([the check's document](../schemas/theory-check.md), "A household with persistent income"):
  - whether the solution has what every correct one has in each state, and meets the stage's equations with the run's chain in
    the place of the AR(1);
  - whether the chain is the one that its method gives, Tauchen's or Rouwenhorst's, since a wrong probability misses no
    equation;
  - how far the solution is from that of the same problem on its own chain, which is what the grid costs, and from that of the
    AR(1) itself, which is what the chain costs besides.

  The modules `persistent_income` and `trellis_persistent` are new. The first solves the household's problem with a bound on
  the distance of its answer from the true one, on a chain or with the AR(1) itself. Nobody but their author, an AI agent, has
  read the arguments for either yet. The answer for a buffer-stock model does not change, and no record's form and no run's
  key does. `trellis-accuracy` does not take this household yet.
- **0.22.0**, 2026-12-28: a trial, `trellis-accuracy`, which sets stored solutions of one model side by side by their
  Euler-equation errors at the same points, with their distance from the true solution beside them. It is the first part of the
  plan of 2026-11-29 for measures of a solution's own accuracy, which its owner has not adopted, and
  [its page](../schemas/accuracy.md) says what was chosen, why, and what the numbers do not tell. The measure itself,
  `accuracy.euler_errors`, knows no model: it is given marginal utility, and what can follow a choice. The command writes
  nothing. No other command's answer, no record's form and no run's key changes.
- **0.21.2**, 2026-12-29: with `--runtime docker` a run keeps its images whatever another run builds. Each image of a toolkit now
  has a second name, of its own ID, as the images of the commands for trellis folders have had since 0.15.1. Before, a second
  run of the same toolkit on one machine could take the only name an image had, docker dropped it, and the first run's
  remaining jobs failed. The images are also built without a provenance attestation, which carries the build's times. So an
  unchanged image keeps its ID, and a run that is started again skips the jobs that are done, as it already does without
  containers. A job made before has the old ID in its fingerprint and is made once more. The commands for trellis folders
  asked for the same by an option that docker's older builder refuses, the one it uses where its buildx plugin is missing.
  Both now ask by a variable that every builder accepts, and the images keep their IDs. No record's form changes.
- **0.21.1**, 2026-12-28: `trellis-theory` also reads a run's nodes where its settings hold a list for each shock, its `values`
  with their `probabilities`, and not the pairs of the two. The pairs are then the product of the lists, since the stage
  draws the shocks independently. Until now such a run was not asked whether its marginal value on arrival is the
  expectation that the stage states. So no such solution could hold, and a wrong probability in one went unseen. In a
  simulation from such a solution the shocks that the agents drew can now be told. A stage whose shocks are not independent
  is refused in words, where one that draws a shock given the other had ended in Python's own message. No answer on a run
  with pairs, no record's form and no run's key changes.
- **0.21.0**, 2026-12-27: the package's copy of the database of numerical techniques moves from its draft 3 to its draft 6,
  whose folder, `ontologies/numerical-techniques`, is now in this tree, so the tests that compare the two no longer skip. The
  check of a level's list of techniques takes what the database gained: at Gauss–Legendre quadrature in pieces, the stand-in
  `Jumpless(D)` for the stated distribution, written without numbers; above an interpolation's last point, a limiting line,
  whose `intercept` and `slope` are any finite numbers. Every list valid under 0.20 stays valid. Nothing that runs a trellis
  folder reads the database, and no record's form and no run's key changes.
- **0.20.4**, 2026-12-27: `trellis-theory` asks of a simulation that nobody spends more than the borrowing constraint allows.
  Where the stored rule has households spend a little too much, the agents who followed it had passed every line, though the
  check of the solution fails such a rule. The line stands among the equations, in the answer and in a run's record. No
  record's form, no verdict on a solution and no run's key changes.
- **0.20.3**, 2026-12-23: two repairs of what reads a run's folder. `verify` stopped at the first job of the second contract
  whose solve had failed, and the jobs after it got no verdict. It now gives each job one, and leaves the record of a failed
  solve as it is. `register` took the records from the folder in which the run was made. It now takes them from the folder it
  is given, which matters where a run was copied or moved. No record's form and no run's key changes.
- **0.20.2**, 2026-12-23: a record made on a Mac gives the machine's memory and the name of its processor. The core read both
  from files that only Linux has, and such a record said that the machine had no memory. A record made on Linux is unchanged,
  and so is every run's key.
- **0.20.1**, 2026-12-23: the entry `theory` of a run's record names the program that answered, with its version, under
  `checked_by`, in place of `core_version`. So whatever reads the entry need not know which program the core is. Draft 5 of
  the record's schema is changed in this, since no record was kept in its first form.
- **0.20.0**, 2026-12-23: a trellis folder can ask that each of its runs be held to the theory, as `trellis-theory` does.
  - The folder's file `theory-check.yml` holds one number, `equations_within`, the most that a run's numbers may miss an
    equation of the stage by. Without the file nothing is asked. `trellis-solve` and `trellis-simulate` ask it once Bellman's
    package has read the run back and counts it, and exit nonzero only where the check refuses the run.
  - The record of a run has the entry `theory`, with the verdict and what it rests on, and its schema is at draft 5. Draft 4
    is kept, and a record in it is read as before. Neither a run's key nor its identifier covers the question.
  - `trellis-status` says of each stored run what came of the check, or that none was asked. No status changes by it.
  - `trellis-theory` gives a solution, as it did a simulation, one of three verdicts: `holds`, `fails` or `not judged`. A
    solution whose points end below its target, so that the line on the target cannot be judged, no longer passes where the
    asker says within what an equation should hold. Where the asker does not, the folder's own file is taken.
  - A container's name begins with the number of the process that starts it. Two runs of one name that started in the same
    second, from two trellis folders, had one name between them, and the run that could not start removed the other's.
  - [The check's document](../schemas/theory-check.md) says what the literature has and has not on how far a rule can be from
    the true one.
- **0.19.1**, 2026-12-23: three small corrections of `trellis-theory` on a simulation. For a consumer so impatient that
  nobody saves it ended in Python's own message, and now it answers. Where everyone keeps the same debt, assets that change
  by rounding alone no longer fail. And whether an agent's pair of shocks can be told now depends on the assets it entered
  with alone, as the document says; it had also depended on the largest consumption in the sample. The document now warns
  that a solution can pass every line that is judged and be far from the true one, where only the distance shows it. No
  other command, no schema and no run's key changes.
- **0.19.0**, 2026-12-23: `trellis-theory` on a simulation, corrected after a second independent reading.
  - Each line now gives a bound on chance that holds for any number of agents who draw independently, where it gave the chance
    of a large sample. Far out that chance was less than the true one, so that some right samples failed more often than it
    said, and always one in which nobody was left with the least assets. A number of agents is held to its binomial
    distribution, and a sum to Chernoff's bound. A sample must be a little farther off to fail than before.
  - How often each pair of shocks was drawn is asked of a sample of any size. Below about a thousand agents it was not, and
    such a sample could never hold.
  - A new line asks whether the shocks drawn are correlated with k or with each other. Shocks that lean on k had passed. It
    takes the place of the line on average resources, which follows from it and from the pairs.
  - How the assets are spread is asked of each cell and of all that is up to each edge, and the share of agents near an edge
    is part of the error.
  - Where the nodes are not known, nothing at all is judged by chance. Whether the cross-section stands still had been.
  - The document ([the check's](../schemas/theory-check.md)) says what the lines do not see. Its argument on how far a rule can
    be from the true one stands after a second reading, with one sentence corrected and the conditions it needs stated.
  - The answer on a simulation has a new form. The check of a solution, every other command and every run's key are unchanged.
- **0.18.0**, 2026-12-23: `trellis-theory` on a simulation, corrected after an independent reading that found nine faults.
  - The stage's equations are now judged with nothing asked for, within 1e-6 of consumption. Without `--equations-within` a
    simulation with another transition had passed, since its agents are on none of the nodes' pairs and the lines that need
    the pairs were left out.
  - A sample holds only where every line that applies was judged and holds, and only then is the exit status zero. The answer
    gives the verdict: `holds`, `fails` or `not judged`.
  - The pairs of shocks are tested as pairs, the mean of the ψ drawn has a line of its own, and how the assets are spread is
    held to the computed distribution cell by cell, where only its means were.
  - Agents with weights of their own are no longer judged by any chance.
  - The check's document states what each line can and cannot find ([the document](../schemas/theory-check.md), "A stored
    cross-section"). The answer has a new form. The check of a solution, every other command and every run's key are unchanged.
- **0.17.3**, 2026-12-23: words only. `trellis-status` says of a run whose record holds no executor's step that the executor
  was not started or the run was interrupted in it, where it said only the first. This page says how to make runs that are
  to be kept, when several are started together. No schema and no run's key changes.
- **0.17.2**, 2026-12-23: `trellis-theory` on a simulation, after a second reading of it. A stored rule that ends above
  everyone's resources is now enough for the stationary distribution. A simulation of more than one stage, one with a weight
  below zero, and one with an agent who consumes nothing are refused in words. The tests hold the chances to what they say,
  and the check's document says where a small one is less than it seems. No schema and no run's key changes.
- **0.17.1**, 2026-12-23: two corrections of `trellis-theory` on a simulation, found on one made before its solution's nodes
  stood among the run's settings. Its means were judged by a stationary distribution under the shocks' own distributions,
  while its agents had drawn from nodes; now nothing is judged by that where the nodes are not known. And a list of weights
  that are all the same is taken for equal weights. No schema and no run's key changes.
- **0.17.0**, 2026-12-23: `trellis-theory` also takes a stored simulation. It asks whether each agent's numbers satisfy the
  stage's equations, with the stored rule and at the nodes of the solution's run; whether the shocks were drawn as often as
  the measure says; whether the cross-section stands still; and whether its means are those of the stationary distribution of
  the stored rule, which the command computes itself. What is asked of a random sample is given with its chance, and fails
  below one in a million ([the check's document](../schemas/theory-check.md), "A stored cross-section"). The means of the
  true rule's population stand beside them. For a solution, a marginal value's distance from the true one is now also given
  between its points, where a straight line can be far too high. The module `trellis_sample` is new. A run in a repository
  without a remote `origin`, or without a commit, is refused in words, where it ended in Python's own message. No schema and
  no run's key changes.
- **0.16.0**, 2026-12-23: `trellis-theory` can be asked for a verdict on the stage's equations. `--equations-within` gives the
  most that one may be missed by, and the exit status is then 1 where one is missed by more or cannot be asked. Until now a
  run whose marginal values were wrong, and whose consumption was right, had the exit status 0 with the miss printed. An
  equation that cannot be asked is now named, with the reason, and each says at how many points it was asked. The mean and
  the standard deviation of each shock on the run's own nodes are printed beside its distribution's, since the equations are
  asked on those nodes and cannot tell that they stand for another. The form of `theory.yml` is still provisional. No other
  command, no schema and no run's key changes.
- **0.15.2**, 2026-12-23: `trellis-theory` after a critical reading of its document's argument on how far a rule can be from
  the true one. The argument stands. The document now names the measure and the assumptions, says why there is one true rule,
  puts what an endogenous grid method's own step needs before what follows from it, and says what in the bound is an
  estimate. The command says that the distances are measured against a solution of its own, and how well it knows the
  target. It asks of its own rule what the argument asks of a rule, and bounds the step's move between the rule's corner
  and the step's and above all points, where it took a few points for all. No distance found before is another now.
- **0.15.1**, 2026-12-23: an image is built from the files git records of its folder, in the tree its build record names,
  and from no file git ignores. Before, two checkouts of one commit, one of them with an old build in it, gave one tag
  two images by turns, and the image of a run in progress was gone when the other was built. Each image also has a name
  of its own ID, which no other build moves; the record gives it by that name, and an adapter's image is built on the
  package's by that name. No schema changes. An image's ID is of its files' modes too, which are now the ones git
  records, so an unchanged executor's image has another ID than before, and its next run another key.
- **0.15.0**, 2026-12-23: a trellis folder's own test of its stationary period, `stationary-period.yml`, where Bellman's
  working proposal now says a folder may keep it, is the one `trellis-solve` and `trellis-status` ask where `--convergence`
  names no other. So a run made without the option now has the test and its answer in its record. No schema changes, and a
  run's key is the same.
- **0.14.1**, 2026-12-23: a run reads the working tree's state again, up to four times in all, where a file goes while git
  reads it. Runs started together in one working tree met this: one stopped where another emptied its folder at that
  moment. No schema changes, and a run's key is the same.
- **0.14.0**, on the owner's word of 2026-12-23: a stored solution of a buffer-stock model held to the theory, by the
  command `wg1core trellis-theory`, with nothing of a toolkit's and no other solution beside it. It asks whether the
  solution has what every correct one has, whether the stage's equations hold among the stored functions, and how far
  the solution is from the true one. That is measured against a solution the command computes from the problem alone, with
  a bound on that one's own distance ([the check's document](../schemas/theory-check.md)). The answer is printed and written into `theory.yml` beside the run, a file no record names and
  a run may hold. Its form is provisional and has no schema. The modules `trellis_theory` and `buffer_stock` are new. No
  other command, no schema and no run's key changes.
- **0.13.1**, 2026-12-23: two faults of 0.13.0, found by the first simulations run in its form. A simulation was asked
  about on a view of the folder in which its stored solution stood as a link, and Bellman's package refuses a path
  that leaves the folder, so no simulation counted; the view now holds copies. And of two runs started together, which
  built one image at the same time, docker failed one; a build now waits for another of the same image on the machine,
  so both also take one image, with one ID. No schema changes, and a run's key is the same.
- **0.13.0**, on the owner's word of 2026-12-23: a run of a trellis folder has the three steps of Bellman's working
  proposal of 22 December 2026, where it had two. An adapter now translates the model for a toolkit's routine and
  attaches to the trellis everything the routine is given, and runs no toolkit; Bellman's package checks that it
  changed nothing else; and an executor, a second program, written for the routine and for no one model, has the
  toolkit compute what the file says. So `trellis-solve` and `trellis-simulate` take no arguments file: every setting
  stands in what the adapter attached, and a run with another value is a run of a copy of the adapter. They take
  `--executor`, where another than the one the adapter names is to run; `--parameterization`, where the trellis file
  holds more than one; `--solution`, the stored solution a simulation starts from; and `--bellman` for the checkout of
  Bellman, which was `--package-step`. The record's schema is at draft 4. It gains the toolkit, the identifier of what
  the adapter made, the executor and its files, what the check answered, and the test of a stationary period with its
  answer, and it loses the arguments. That test, given by `--convergence`, is a question asked of the stored solution
  and no setting. A run's key is now of the identifier, the executor's folder, its image and a simulation's stored
  solution, so it is another key than the same run's in an earlier form. After the executor the commands ask Bellman's
  package to read the run back, and exit nonzero where it does not count it. A record is written without YAML's
  anchors, which the strict subset refuses. `trellis-status` shows the executor and the identifier, knows the status
  `settingized`, takes the same `--convergence`, and still reads a run in the form of 19 December, which no command
  makes any longer. The record's earlier drafts were never published, and no copy of them is kept.
- **0.12.0**, on the owner's word of 2026-12-22: a run that simulates a trellis from a stored solution, by the command
  `wg1core trellis-simulate`, the third contract's second. It is `trellis-solve` with a simulation adapter in place of
  a solution adapter: the same package's step, the same containers and options, and the same form of record, in
  `simulations/<simulation>/` unless `--out` names another folder. The run's arguments name the stored solution under
  `solution`, and the adapter is started with one argument more, `--solution`, that solution's folder, in the form of
  Bellman's working proposal. The run's key has one more entry, the hash of the stored solution's `solution.json`. A
  simulation starts only from a stored solution of the problem it simulates: where the folder holds no solution of
  that name nothing is run, and where the solution's record gives another problem's hash than the package's step
  wrote, or none, the adapter's step is not run and the command exits nonzero. Both commands now refuse an adapter
  whose `adapter.yml` does not state their `kind`. A command that is refused now leaves the run's folder as it was:
  new arguments given for a folder that held a run replaced that run's own even where the command was then refused for
  want of `--replace`, and `--replace` emptied the folder before the arguments were read. And `--replace` empties a
  run's own folder only, where it emptied any folder `--out` named. No schema changes, and a solution's run has the
  same key.
- **0.11.0**, on the owner's word of 2026-12-22: the form of the record of a run of a trellis folder, its schema's
  draft 3. The hashes of a run's files stand in one block at the record's top, beside the problem's hash and the
  parameterization, as `digests` under `extensions.trellis`, in the layout Bellman's working proposal reads: the
  trellis file, the stage files, the prompt, the adapter's files, the arguments, the stated problem and each file the
  adapter's step wrote. The steps repeat none of them; draft 2 held them step by step. The files the run is given are
  now hashed before anything is built, and no longer after a step has run. The form has room for a simulation: its
  adapter's step is `simulate` in place of `solve`, and its record names the file of the stored solution it started
  from. No command of the core makes one yet. `trellis-status` holds a run's files to that block, whoever wrote the
  record, where it held only a record in the core's own form to its files; and a simulation whose stored solution is
  no longer the file its record names is a problem. A report that is no mapping, as of an adapter stopped while it
  wrote, is recorded as null, where the command stopped on an error. Draft 2 was never published and no copy of it is
  kept, so a record in it is reported as unchecked. A run's key is the same.
- **0.10.0**, 2026-12-21: the statuses of trellis folders, by the command `wg1core trellis-status`
  (`trellis_status.py`). It prints a row for each trellis under each of its parameterizations: its status (`solvable`,
  `solved`, `simulable` or `simulated`), the stored run the status rests on, whether the earliest period is converged,
  and why the trellis is no further. A second table has a row for each stored run, with whether the trellis is solved,
  or simulated, by that run taken alone. All of these are the answers of Bellman's own function,
  `bellman.trellis.trellis_status`, asked in the image of the package's step with no network and the folders read-only;
  nobody sets a status, and the core applies no part of the rule. What the core adds is what each run's record says, and
  whether the folder still holds the files the record names, which that function does not check: a results file or a run's
  arguments changed after the run is a problem, on which the command exits nonzero. Two corrections to `trellis-solve`:
  a run whose package's step was stopped while it wrote the stated problem, as by the wall-time cap, now ends as failed,
  with its record, where the command itself stopped on an error; and its last line says that the run `ran`, no longer
  that it `solved`, which is a status and is read from the folder. No schema changes, and a run's key is the same.
- **0.9.1**, 2026-12-19: the record of a run of a trellis folder names Bellman's code by its content, never by the
  remote of the checkout of Bellman the command was given, so that a record can be kept where Bellman's development
  repository must not be named. The package's step's `package_step` holds the tree of `packages/bellman` that was
  built, the tree and the hash of the step's folder, the package's version in the image, the image's ID and the
  checkout's commit and state; and a public repository only where `--package-remote` names one, marked unchecked,
  since whether those trees are in its history is not looked up. The build of that step's image is recorded without
  a repository, as the record schema's `BuildByContent`. The record's schema is at its draft 2; draft 1, which named
  the checkout's remote, was never published. Nothing else changes, and the run's key is the same.
- **0.9.0**, on the owner's word of 2026-12-19: the third contract, a run of a trellis folder, by the command
  `wg1core trellis-solve` (`trellis.py`). A trellis folder holds a model's trellis file, its stage files, its prompts and
  a copy of each adapter, in the form of Bellman's working proposal of the same day. One run has two steps, each in a
  container of its own that the command builds: the package's step, Bellman's package built from a checkout of
  Bellman given to the command, which writes the stated problem, `problem.json`, with the problem's hash; and the
  adapter's step, the adapter's copy built from its own Dockerfile and started by the command its `adapter.yml`
  states, which reads the stated problem and the run's arguments and writes the results and its report. Neither the
  core nor Bellman need be installed in the adapter's container. Both containers run under the container contract
  the runner already uses: no network, the calling user, the thread variables, the CPU, memory and wall-time caps, the
  trellis folder read-only and only the run's folder writable. The command writes `record.yml` in the run's folder,
  under a new schema, `schemas/trellis-record.schema.json`: the problem's hash and the parameterization once at the
  top, the run's key, the build record of each image and the execution record of each step, each in the form of the
  core's execution record, with the trellis's own entries under `extensions.trellis`. The run's key is the canonical
  hash of the problem's hash, the adapter folder's hash, the adapter's image ID and the arguments' canonical hash. The
  run's folder is `solutions/<solution>/` in the trellis folder unless `--out` names another. Nothing of the first
  two contracts changes.
- **0.8.0**, on the owner's word of 2026-12-19: 0.6.0, published on its own branch on 2026-12-13, merged with
  0.4.2, so that one core holds both. From 0.5.0 and 0.6.0 come the suggestions in the names of the database of
  numerical techniques, assigned to entries and answered in one set of outcomes, and the package's copy of the
  database's table at its draft 3; from 0.4.2, the header of the core's copy of the forms of the ontology of
  probability distributions, which names the ontology's draft 13. Nothing else changes: every experiment, adapter and
  parameter file valid under 0.6.0 or under 0.4.2 stays valid, and no parameter file's hash moves. The database's
  folder is not in this tree, so the test that compares the package's copy with it skips and says so, as on 0.6.0's
  branch. The two lines that meet here each had a 0.4.1 of its own, below.
- **0.6.0**, on the owner's decisions of 2026-12-13: the database of numerical techniques at its draft 3. Its
  technique of integration against a discretization is renamed `weighted-sum`, the weighted sum, from
  `integration-against-an-approximation`, and its argument `approximation` is renamed `representation`; its
  identifier, NT_0000012, and the argument's values, such as `Equiprobable(D, 7)`, are unchanged. Gauss–Legendre
  quadrature in pieces gains the argument `representation`, a continuous distribution written with D, which is the
  stated distribution, `D`, where a suggestion writes none. A suggestion that writes an old name is refused, with the
  name that replaced it (`techniques.RENAMED`, `techniques.RENAMED_ARGUMENTS`). Every other experiment and adapter
  valid under 0.5.0 stays valid. The package's copy of the database names draft 3.
- **0.5.0**, on the owner's approval of 2026-12-12 of these additions to the experiment's schema, each optional, so that
  every experiment and every adapter valid under 0.4 stays valid:
  - **Suggestions in the database's names.** A level's suggestions may hold a list under `techniques`, each
    `{at, technique, arguments}` in the names of the working group's database of numerical techniques
    (its folder `ontologies/numerical-techniques`). The experiment's checker checks each against the database: the
    technique is the database's, each argument one of its own and its value in the argument's domain, and a kind of
    task named at `at` the kind the technique approximates. The model's suggestions schema is given the rest of
    the object, as before. A new module, `techniques`, holds the check and the
    package's copy of the database, `schemas/numerical-techniques.json`, pinned with it.
  - **Suggestions assigned to entries.** `suggestions_to` names the entries given the suggestions, `{entries: [...]}`,
    or those from which they are withheld, `{except: [...]}`; an entry not given them is given an empty object. Left
    out, every entry on contract 2 is given them, as before.
  - **One set of outcomes.** An adapter answers each suggestion `taken`, `adapted`, `declined` with its reason, or
    `not_applicable`: in its settings file's `suggestions` for those in the model's terms, each an outcome or a mapping
    with its `outcome` and `reason`, and as a list under `answers` for those in the database's names, each
    `{at, technique, outcome}`, with `used` for one adapted and `reason` for one declined. The runner keeps its verdict
    on the answers in the job's file, `job.json`, under the solve step, and an unsound answer fails no job.

  A job's suggestions, and so its fingerprint, change only where an experiment uses `suggestions_to`. Studies stay on
  contract 1.
- **0.4.2**, on the owner's decisions of 2026-12-15: the header of the core's copy of the forms of the ontology of
  probability distributions names the ontology's draft 13 and the hash of its source. The forms are unchanged by
  drafts 12 and 13, so nothing the core reads or computes changes and no parameter file's hash moves. In the core's
  texts, the hash a parameter file's distributions give is the hash that identifies a parameterized model, and a
  member's `reference` is its true solution where its kind is exact and a reference solution where it is numerical.
- **0.4.1** names two states, one on each line that 0.8.0 joins. On this repository's main, on the owner's word of
  2026-12-12, the header of the core's copy of the forms of the ontology of probability distributions names the
  ontology's draft 11 and the hash of its source, where it named draft 9. On the line published as the branches
  `core-0.5.0` and `core-0.6.0`, the same header names draft 12. The forms themselves are unchanged by drafts 10, 11
  and 12, so in neither does anything the core reads or computes change, and no parameter file's hash moves; the
  version moves so that 0.4.0 keeps naming one file.
- **0.4.0**, on the owner's decisions of 2026-12-03: a parameter file writes a law as text, in the own format of the
  ontology of probability distributions, which is text a Bellman-SYM stage file can write: operations applied to a
  base distribution, each a call with its arguments by position, as in
  `MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))`
  ([shock-laws.md](../schemas/shock-laws.md)). A new module, `distributions`, holds the core's own reader of the
  text, which imports nothing of Bellman's; what a text states, the ontology's identifier of a parameterization and
  its numbers; and, behind it, the classes of `laws` under the names they had, so an adapter that tells the laws
  apart by class changes nothing.
  - **A model repository rewrites its parameter files.** A mapping of 0.3.0 is refused, with the text to write in
    its place ([the mappings before](../schemas/shock-laws.md#the-mappings-before-the-cores-version-040)). A
    truncation bound left out, three standard deviations until now, has no default: both bounds are written, `inf`
    or `-inf` for none.
  - **Every parameter file's hash moves once.** The hash that identifies a parameterized model is `distributions.member_hash`,
    taken over the file with each law replaced by what it states, so that from here on a spelling, a space or the
    way a number is written moves no hash. A program that took a parameter file's hash with `canonical.model_hash`
    takes it with `member_hash`.
  - **A request file carries a block, `distributions`:** each law's text, tree and identity, by its place in the
    parameter file (`distributions.request_block`). A request file's hash is `distributions.request_hash`, over the
    file without the block, and the experiment's checker refuses a block that is not what the parameter file's text
    reads to.
  - **Changed in `laws`:** `filled` and `DEFAULT_BOUND` are gone, `law_from_mapping` refuses every mapping, and the
    uniform's class takes its endpoints, `a` and `b`, where it took `half_width`.

  Not yet tagged: the working group's repository takes this version once the development repository,
  llorracc/sce-wg-1-dev, has stabilized, and until then a model repository pins the commit of that repository that
  holds it.
- **0.3.0**, 2026-12-02: the laws of mean one named in one order, the base law, then each modification, then
  `MeanOne`: `LogNormalMeanOne`, `LogNormalTruncatedMeanOne`, `LogNormalTruncatedJumplessMeanOne`, `UniformMeanOne`,
  `LogNormalMixtureMeanOne` and `LogNormalTruncatedMixtureMeanOne`. The names of 0.2.0 are refused with the name to
  write ([the names before](../schemas/shock-laws.md#names-before-the-cores-version-030)), so a model repository
  renames the laws in its parameter files, and every renamed file has a new hash. Also since 0.2.0: a study of cases,
  with the commands `plan`, `solve` and `find`, a case's digest by content and the case form of the adapter's command,
  with draft 10 of the registry schema; the agreement check `within_own_convergence`; the Python each step ran under,
  named in its record; and `register` keeping each case's file beside its record. A study names a program for each
  toolkit, and one that names none for some toolkit is refused; its settings may be `true` or `false`. Not tagged.
- **0.2.0**, 2026-11-27: an adapter started by the command its registry entry states, in any language; the
  contract's second form, in which the adapter writes the toolkit's solution, given the level's suggestions, and the
  model's bench measures it outside the toolkit's container, with draft 9 of the registry schema; levels named by the
  experiment; the law `JumplessTruncatedLogNormal` and the floor kind `linear`. A model repository whose adapters write
  the results file themselves runs unchanged, its registered records still valid.
- **0.1.0**, 2026-11-20, the tag at the working group's d66f54b: the runner, the experiments' checker, the comparator
  with the reference as its own kind and an experiment's own metrics, the status reader, and draft 8 of the registry
  schema.

## What a model repository gives it

A registry file, `harness/toolkits.yaml` by default, read by every command. It names the toolkits and, under `model`,
what the core needs of the repository; every path is relative to the file, except inside the verifier's command,
which runs from the repository's root and names its paths from there.

```yaml
model:
  results_schema: ../schemas/bst/results.schema.json          # the family's results schema, which `reports` and checks resolve in
  anchors: ../ontologies/buffer-stock-models/bst-anchors.txt   # optional: the source page's anchors an experiment may cite
  experiments: ../schemas/bst/experiments                      # optional: where `list` looks for */experiment.yaml
  verifier: [uv, run, --project, harness, --frozen, python, schemas/checker/check.py, "{member}", --verify-results, "{results}"]
                                                               # optional: the command that verifies one results file, run from the
                                                               # repository's root with its paths written from there, `{member}` and
                                                               # `{results}` replaced by absolute paths; its exit status is the
                                                               # verdict; without it the results schema's validation is
  registry_dir: runs.registry                                  # optional: where `register` writes; this is the default
  identity: [parameter_file_sha256, request_file_sha256]       # optional: results-file keys a job's file and its reference must agree on
  solution_schema: ../schemas/bst/solution.schema.json         # optional: what an adapter on contract 2 writes, checked after its solve
  suggestions_schema: ../schemas/bst/suggestions.schema.json   # optional: what an experiment may suggest, checked with the experiment
  bench:                                                       # needed by an adapter on contract 2: the model's bench, which measures its solutions
    script: bench/bench.py                                     #   run as: <script> <parameter file> --request <file> --solution <job folder>
    code: [../schemas/checker/*.py]                            #     --bench <bench.yaml> --out <job folder>, writing results.json
    environment: .                                             #   its uv project, on the host; `command` may state other words, {script} among them
toolkits:
  hark:
    adapter: adapters/hark/adapter.py          # the adapter contract: <adapter> <parameter file> --out <dir> --level <n> --request <file>
    # command: [python, "{adapter}"]           # optional: the words that start the adapter, {adapter} once among them; the default
                                               # is shown, and stating any command puts it in the jobs' fingerprints
    code: [adapters/common.py, adapters/hark/adapter.py, ../schemas/checker/*.py]   # what a run's output depends on besides the environment
    environment: adapters/hark/env             # the adapter's own: pyproject.toml, uv.lock, .python-version, Dockerfile
    stone: ../rosetta/hark.md
    levels: {low: 1, medium: 2, high: 3}       # the adapter's --level for each named level
    threads: 2                                 # the cap on each job's BLAS and OpenMP threads
    kind: numerical                            # optional: exact for an entry that evaluates a closed form; numerical when left out
  dolo:                                        # an adapter on contract 2: <adapter> <parameter file> --out <dir> --suggest <file> --request <file>
    adapter: adapters/dolo/adapter.py
    contract: 2                                # it writes solution.json, methods.yaml and settings.yaml; the bench writes results.json
    code: [adapters/dolo/adapter.py]           # no levels: the experiment names them, with what it suggests at each
    environment: adapters/dolo/env
    threads: 2
```

An adapter's **command** is used as it is given, on the host and in the container. A command whose first word is
`python` runs in the adapter's uv project, as `python <adapter>` always has; any other runs as it is written, so that
an adapter may be in any language. An entry that states no command keeps the fingerprint it had before commands could
be stated.

An adapter's **contract** has two forms. On the first, the default, the adapter is given the level's argument from its
`levels` and writes the results file itself. On the second it is given the level's suggestions, which the experiment
states in the model's own terms, as a file, `suggestions.yaml`, and writes the toolkit's solution, `solution.json`,
with its method and settings files, the settings saying which suggestions the toolkit took, adapted or declined, or,
for an exact entry, which has no settings, that none applies (`not_applicable`), in the one set of outcomes of the
core's 0.5.0 (`techniques`). The
model's bench then measures the solution on the host, in the harness's environment and outside the container, given
its settings at the level from the experiment as `bench.yaml`, and writes the results file. Each step has its own
fingerprint and record, so a change to the bench measures every job again without solving one again, and a change to
the suggestions solves again.

`anchors` names BST's anchors file, or a file for each key of an experiment's `sources`: `anchors: {bst:
../ontologies/buffer-stock-models/bst-anchors.txt, <key>: <file>}`. An experiment's anchors for a source are checked
against that source's file; a source with no file, or whose file is not there, is not checked.

An entry's kind says how it obtains its solution ([`../schemas/experiments.md`](../schemas/experiments.md), "Kinds and
roles"). The run's manifest and every record the runner writes carry it, and the comparator sets only numerical
entries beside one another and along their levels. An entry stated to be exact has its kind in its jobs' fingerprints, so stating
it reruns that entry; a numerical entry's fingerprint is what it was before entries had kinds.

The repository's root is the git top level of the registry file's folder; the records are written against it. Every
record names the repository by its remote, `origin` normalized to its https form, so a clone whose origin is a local
path is refused before anything runs, until its origin is set. Under GitHub Actions a record's `where.ci` names the
run: the provider, the run's identifier and the address of the attempt that ran, read from the service's own
variables, since the runner's host name is a throwaway.

## The commands

```sh
wg1core list
wg1core run <experiment.yaml> --toolkits hark,dolo [--levels low,medium] [--members <id>,...] [--jobs 8] \
    [--out <run folder>] [--runtime uv|docker] [--cpus 2] [--memory 8g] [--wall-seconds 3600]
wg1core verify <run folder>
wg1core compare <run folder>
wg1core register <run folder>
wg1core status
wg1core plan <study.yaml> [--toolkits hark,quantecon-egm] [--members <id>,...]
wg1core solve <study.yaml> [--toolkits hark,quantecon-egm] [--members <id>,...] [--jobs 8] [--out <run folder>] \
    [--replace] [--runtime uv|docker] [--cpus 2] [--memory 8g] [--wall-seconds 3600]
wg1core find <digest's first 8 or more hex digits | toolkit/member/level> [--in <folder>] ...
wg1core trellis-solve <trellis folder> <solution> --adapter <name> --bellman <checkout of Bellman> \
    [--executor <name>] [--parameterization <name>] [--methods-sol <name>] [--convergence <file>] [--out <run folder>] \
    [--replace] [--cpus 2] [--memory 4g] [--threads 2] [--wall-seconds 3600]
wg1core trellis-simulate <trellis folder> <simulation> --solution <stored solution> --adapter <name> \
    --bellman <checkout of Bellman> [--methods-sim <name>] [...]
wg1core trellis-status <trellis folder> ... --bellman <checkout of Bellman> [--convergence <file>] [--json]
wg1core trellis-theory <trellis folder>/{solutions,simulations}/<run> ... [--equations-within 1e-6]
wg1core trellis-theory experiments/<experiment>/runs/<run>/{solution,simulation} ... [--equations-within 1e-6]
wg1core trellis-accuracy <trellis folder>/solutions/<solution> ... [--points 1000] [--lognormal MEAN DEVIATION TOP] [--json]
wg1core trellis-experiment experiments/<experiment> [--bellman <checkout of Bellman>] [--again <folder>] [--json] \
    [--cpus 2] [--memory 4g] [--threads 2] [--wall-seconds 3600]
wg1core trellis-experiment experiments/<experiment> --bring-back [--json]
```

As of 28 December 2026, `trellis-solve`, `trellis-simulate` and `trellis-status`, and `trellis-experiment` with `--bellman`,
need a version of Bellman that is not public yet: a checkout of its public repository lacks the folder `adapters/`, and the
commands refuse it, naming the files they need.

- **`run`** checks the experiment with the model's results schema and anchors and refuses one with problems, then runs
  one job for each toolkit, member and level, in parallel. With `--runtime uv`, the default, each job runs in the
  adapter's uv project on this machine; with `--runtime docker`, each toolkit's image is built first from the Dockerfile
  in its environment directory, its build record written, and each job runs under the container contract: the
  repository mounted read-only at `/src`, the job's folder at `/out`, no network, the thread cap, a scratch `/tmp` for
  what the toolkit caches, and the processor, memory and wall-time caps given. Once a toolkit's environment is built,
  the runner asks it which Python it runs, as its jobs will start it, and each record names that interpreter beside
  the version the environment's `.python-version` states; it prints a note when the environment states none, or one
  that did not run, and refuses nothing. The interpreter enters no fingerprint. A job writes into
  `<run folder>/<toolkit>/<member>/<level>/`, the folder named for the level and never for its position: the adapter's files, its log, `job.json` with the fingerprint of
  everything the output depends on, and `record.json`, its execution record. A job whose fingerprint is unchanged and
  whose results file exists is skipped. A job of an adapter on contract 2 is solved and then measured: the folder
  holds the suggestions and the bench's settings it was given, the solution, the bench's log and `measure.json`, the
  measure step's record, besides, and each step is skipped when its own fingerprint is unchanged. `manifest.json`
  names every hash.
- **`verify`** runs the model's verifier on every results file, or validates it against the results schema when the
  model names none, checks that each carries the experiment's `reports`, writes `verification.json`, and fills each
  record's verdict: the job's, or its measure step's under contract 2.
- **`compare`** evaluates the experiment's checks on the run's results files, each with a verdict of pass, fail, not
  applicable or error, among them the checks that hold the entries of one kind to a member's reference; and it reports
  every job's distances from its member's reference on the experiment's quantities, with where the largest sits and
  the reference's own error beside each, and no verdict. An entry's kind is the run's own, read from its manifest. A
  metric is one of the core's three or one the experiment defines; a metric defined as a function of the model's
  repository is imported and run by this command. A comparison that cannot be computed for a member that
  pins a reference, the reference not loading, not agreeing with the job's file on the model's identity keys, or a
  quantity not comparable, is an error. It writes `comparison.json` and `comparison.md` in the run folder, a report in
  each job's folder, and each record's comparison block; its exit status is the checks' and the errors', never a
  distance's. The levels are ordered as the experiment lists them.
- **`register`** copies a run's records into the registry folder, `<registry_dir>/<stamp>_<experiment>/`, one file per
  job, two for a job on contract 2 (its solve and its measure, `..._measure.json`), and one per build, validating each
  against `wg1core/schemas/runs.registry.schema.json`. For a case job it also copies the case file into the folder's
  `cases/`, as `cases/<toolkit>_<member>_<level>.json`, after checking its hash against the record's input and its
  digest against the record's case digest, so that the settings in force outlive the run folder.
- **`status`** runs nothing. It prints what the repository holds, as the next section describes: for each experiment and
  toolkit, the run of record the repository names and what that run's records say; and for each run listed by an experiment in
  a folder of its own, what made it, at which commit, and whether it still stands. Its exit status is nonzero when the file of
  runs of record, an experiment's file or a run's record has a problem.
- **`plan`** reads a study: a file beside an experiment, checked by `wg1core/schemas/study.schema.json`, that names
  the toolkits that run the experiment, each toolkit's settings at each of the experiment's levels, the settings every
  toolkit's case holds at a level (`shared`), and the level in force, the level whose settings a toolkit uses for
  every member: the study's `level`, or the toolkit's own. A study compiles to cases, one for each toolkit and member
  at the toolkit's level in force. A case's digest is the canonical hash of what the case states: the toolkit's name,
  the registry file's argument for the level, the member's and the request's hashes as the experiment pins them, the
  settings and the shared settings; names and paths do not enter it. A study is read in the strict subset with one
  addition: a setting may be `true` or `false`, which hashes as a boolean, never as a number, while a bare `yes`,
  `no`, `on` or `off` is refused (quoted, it is a string). `plan` refuses a study with problems and prints
  each case with its digest and a table of what varies among the cases, writing nothing.
- **`solve`** runs a study's cases as `run` runs jobs, in `<run folder>/<toolkit>/<member>/<level>/`, by default under
  `runs/study-<study>` beside the registry file. A case's job runs the program the study names for the toolkit in
  `program`, relative to the registry file's folder as an adapter is (a toolkit's adapter that takes cases is named
  there by its path; a study must name one, so that a toolkit without a case program is refused by `plan`, not found
  at `solve`), with the case form of the adapter's command,
  `<parameter file> --out <job folder> --case <job folder>/case.json --request <request file>`, after the runner has
  written `case.json`, the case with its digest, into the job's folder. The program and the files the study names in
  `code` enter the job's fingerprint beside the case's digest, and a job whose fingerprint is unchanged is skipped.
  A job whose folder holds another case, as after the study was edited, is refused before anything runs: `--replace`
  solves the planned case in its place, and `--out` solves it in another folder. A job that runs again starts from an
  empty folder, so that nothing of its earlier run is left beside a failed one.
  The manifest names the study and each job's case digest and run digest, the canonical hash of its fingerprint, and
  keeps the earlier manifest's jobs that the solve did not run, each marked `kept_from`, so that solving some of a
  study's toolkits or members leaves the others listed; `verify` and `compare` take a study run's jobs from it, and
  each job's record carries both digests (the registry schema's draft 10).
- **`find`** prints the jobs of study runs that a case or run digest's first 8 or more hexadecimal digits, or a
  `toolkit/member/level` name, picks out, read from the manifests under each `--in` folder (by default `runs` beside
  the registry file): both digests, the names, the job's status and its folder. It runs nothing, and its exit status
  is 1 when nothing matches.
- **`trellis-solve`** makes one run of a trellis folder, the third contract: an adapter, the check of what it attached,
  and an executor, each in a container of its own, with the run's record beside its results
  ([the records' document](../schemas/execution-record.md), "The record of a run of a trellis folder"). It reads no
  registry file. It asks Bellman's package the test of a stationary period that the folder keeps in
  `stationary-period.yml`, or the one `--convergence` names. Where the folder keeps `theory-check.yml`, it then holds the
  run's numbers to the theory, as `trellis-theory` does, and the record says what came of it. Its exit status is nonzero
  where a step failed, where the package refuses that test, where it does not count the run, and where the check against
  the theory refuses the run.
- **`trellis-simulate`** makes one run that simulates the trellis from the stored solution `--solution` names, in the
  same three steps and with the same options and form of record.

  Runs started together in one working tree each see the others' new files, and their records then say that the tree had
  uncommitted changes. So a run that is to be kept is made in a worktree of its own, or once the run before it is committed.
- **`trellis-status`** prints the statuses of trellis folders, each path a trellis folder or a folder of them, as
  Bellman's package reads them from what the folders hold, and what the records of their stored runs say, what came of the
  check against the theory among it ([the records' document](../schemas/execution-record.md), "The statuses of a trellis
  folder"). It runs no adapter and reads no registry file. Its exit status is nonzero on a problem: a trellis file the package does not read, results
  without a record, a record that does not validate, or a file that is not the one its record names.
- **`trellis-theory`** holds stored solutions of a buffer-stock model, or of a household with persistent income or with perfect
  foresight, to the theory, from the two files of a run, `problem.json` and `solution.json` ([the check's
  document](../schemas/theory-check.md)). For each condition it prints the number found, the bound it is held to and the
  ontology's entry the bound comes from; then by how much the stored functions miss the stage's equations, and how far
  they are from the true solution. It writes the same into `theory.yml` beside the run. It needs no container and no
  checkout of Bellman, and refuses a model it does not know the theory of. Its exit status is 1 where a statement about
  every correct solution fails. A solution inside every bound need not be the right one, which is what the equations and
  the distances are for. Where `--equations-within`, or without it the trellis folder's own `theory-check.yml`, gives
  the most that an equation may be missed by, the exit status is zero only where every line that applies was judged and
  holds.
  Of a stored simulation it asks whether each agent's numbers satisfy the stage's equations, and whether the sample is one
  that chance allows a population that follows the stored rule. Where a toolkit computed the population and drew nobody, it asks
  whether that is the one which the stored rule leaves as it is. Of a simulation the exit status is zero only where every line that
  applies was judged and holds.
- **`trellis-accuracy`**, a trial, prints the Euler-equation errors of stored solutions of a buffer-stock model, a row for
  each, at points that are the same for all of them: under the stage's distributions, and on the run's own nodes where they are
  known. Beside them it prints each solution's distance from the true one at the same points
  ([its document](../schemas/accuracy.md)). It writes nothing and judges nothing.
- **`trellis-experiment`**, a trial, takes the folder of an experiment. Its file, `experiment.yml`, is a table of runs, each with a name,
  the parameterization, and the methods file and the adapter by which it is solved and, where it simulates too, by which it does that.
  The adapters and the stored runs are in the same folder. The model and the executors are in folders of their own, which the file
  names. With `--bellman` the command makes each run that is not stored, every solution first and then the simulations, and asks
  Bellman's package whether every run is of the model as it stands now. Then it prints:
  - whether each run converged and holds against the theory;
  - whether what the runs are said to have in common is the same, by the hashes of what each was made of;
  - in what a run differs from the one that it was made from, its routines and their settings among it;
  - whether each toolkit's runs, which the file lists as a ladder, go steadily to a limit, and whether the limits are the same.

  Where the true solution is known exactly, as for a household with perfect foresight, it prints instead how far each run's
  consumption is from that at most, and no ladder is asked. Otherwise what is compared is one number of each solution: the assets that
  a household expects to keep, or what its population holds on average.
  The core's own solution stands beside the toolkits' where it can find one: of a buffer-stock household, of Aiyagari's, or of one that
  it knows only by the lines of its stage. These it asks of Bellman's package with `--bellman`, and keeps in the experiment's folder.
  Three things are printed and judge nothing: by how much two rules differ at most; what the households of a simulation hold on average,
  with the numbers beside it that say what the simulation, the solution and the few values of the shocks each do to it; and how many
  periods a run's routine solved, where its executor's report, `report.yml`, says that, under `run`: `periods_solved`, and
  `periods_beyond` where it then solved more. The same text is written to `report.md`. With `--again` it makes every run anew in another
  folder and compares the numbers. Its exit status is nonzero where anything fails, and zero where it only can't say. The file's form is
  at the top of `wg1core/trellis_experiment.py`, and the rule by which two answers are the same at the top of
  `wg1core/trellis_answers.py`.

  Beside the runs the command writes a copy of each executor that made one, and a `Dockerfile` with a stage for each. From these and a
  run's `problem.json` Docker alone brings the run back, as the top of that file says. With `--bring-back` the command does so for
  every stored run. It then reads neither the table nor an adapter, and asks nothing of Bellman's package. Where a result's bytes
  differ, it says by how much the numbers do and where they differ most. That is a fault where it is more than the tolerance of the
  run's own test of convergence, and so is a difference in anything but numbers (`wg1core/trellis_kept.py`).

## The runs of record and the status table

A registry folder holds every run that was registered. Which of them is the measurement is the repository's to say,
in one file, `runs-of-record.yaml` in the registry folder:

```yaml
runs_of_record:
  - experiment: restrained-limit/1               # the experiment's name
    toolkit: hark                                # as the registry file spells it
    mode: continuous                             # only where the toolkit's records carry a mode of solution
    run: 2026-11-05T02-25_restrained-limit-1     # a folder of the registry
```

The file names the run and states nothing else, since everything else is in the run's records. A run of record is
made from a clean tree, since a finding is not made from a dirty run ([the records' document](../schemas/execution-record.md));
the reader notes one that was not.

`wg1core/status.py` reads the registry file, the experiments, the registry's records and that file, and reports one
row for every toolkit of the registry file on every experiment the repository holds. A row with a run of record
gives the repository's commit, the toolkit's version, whether the run was in a container, the members and levels it
covers, the draft of the registry schema its records name and whether they validate under it, the verification's
verdicts, the Python its steps ran under where the records name it, and the largest distance from the reference at
each level with the reference's error beside it. It notes a run from a tree with uncommitted changes, a job that did
not end cleanly, an environment that states no Python version or states one that did not run, an experiment whose
hash is no longer the run's, and a newer run of the same toolkit on the same experiment. A row without one says so. A record is checked
against the draft of the schema it names: the core's own, or an earlier draft that a published core wrote, which the
core keeps in [`wg1core/schemas/earlier/`](wg1core/schemas/earlier/). A record written under a draft the core does
not hold is reported as unchecked, never as invalid. No row carries a score, a rank or a duration.

An experiment in a folder of its own, `experiments/<experiment>/` under the repository's root, needs no such file: its
`experiment.yml` lists its runs (`trellis-experiment`, above), and each is stored once. For these the report has a second table, with a
row for every run that a file lists: the toolkit that solved it and the one that simulated it, the repository's commit, what its
record says came of the check against the theory, and whether it still stands. A run stands where its files are those that its
record names, its adapters and executors are as they were, it is what its experiment's file says, and it converged, by its record.
That is what `trellis-experiment` can find without computing anything. The theory, and what the runs show side by side, are for that
command to say. Named too are a run that is listed and not stored, one that is stored and not listed, and what an experiment lacks to
bring its runs back. A repository keeps its runs in a registry, in such folders, or in both; one with neither is refused.

The same report is a canonical model's row in the status table of REMARK's catalog. `remark status` pulls each
cataloged repository at its tag and asks a reader, chosen by the kind of unit the repository declares, what it
holds. A canonical model's repository declares its kind in the front matter of its `REMARK.md`:

```yaml
kind: canonical-model
```

and this package offers the reader for that kind, `wg1core.status:read`, as an entry point in the group
`remark.status`, so that REMARK finds it wherever both packages are installed. The core imports nothing of REMARK's.

## The modules

| module | what it does |
|---|---|
| `runner` | the commands above |
| `records` | the records: the repository's state from git, the environment's hash over what git records, the machine, the stamps and durations, the validation |
| `canonical` | the strict YAML subset, the canonical serialization and its hash |
| `distributions` | a law as a parameter file writes it, text in the ontology's format: the reader, what a text states, the hash that identifies a parameterized model, and a request file's block |
| `laws` | the shock laws a parameter file states, with their moments in closed form and their counterparts in the stage files' language ([shock distributions](https://bellman.io/Bellman-Sym/reference/laws/)) |
| `experiment` | experiment files and what their validator cannot say |
| `metrics` | the distance between two files' numbers: the core's three metrics, and those an experiment defines |
| `comparator` | the experiment's checks evaluated on a run, and every job's distance from its member's reference |
| `status` | what a repository holds: its runs of record with what their records say, and the runs of its experiments in folders of their own, with whether each still stands; REMARK's reader for the kind `canonical-model` |
| `trellis` | one run of a trellis folder, which solves it or simulates it from a stored solution: an adapter, the check of what it attached, and an executor, each in a container, and the run's record |
| `trellis_status` | the statuses of trellis folders, as Bellman's package answers them, beside what the stored runs' records say; `trellis_questions` is the script that asks, here and after a run, in Bellman's image |
| `trellis_theory` | a stored solution of a buffer-stock model held to what the theory says of every correct one, to the stage's equations, and to the true solution |
| `trellis_persistent` | the same for a household with persistent income, state by state, with the run's chain held to its method and its cost told apart from the grid's |
| `trellis_perfect_foresight` | the same for a household with perfect foresight, whose true solution is known exactly |
| `trellis_sample`, `trellis_histogram`, `trellis_population` | a stored simulation held to the theory: a sample of agents who follow a stored solution of a buffer-stock model, a population of them that was computed on points of resources, and a computed population of households with persistent income |
| `buffer_stock` | a stationary buffer-stock problem: the quantities the theory builds from its parameters and distributions, one step back of its period, and a computed solution with a proved bound on its distance from the true one |
| `persistent_income` | a household whose income follows a chain, or an AR(1) itself: Tauchen's and Rouwenhorst's chains, one step back of its period, and a computed solution with a bound on its distance from the true one |
| `accuracy`, `trellis_accuracy` | a trial: the Euler-equation error of a consumption function at the same points for every toolkit, for any model; and stored solutions of a buffer-stock model side by side by it |
| `trellis_experiment` | a trial: the table of runs of an experiment, solutions and simulations, made where they are missing, held to the theory and set side by side, for any model |
| `trellis_kept` | a trial: what an experiment keeps so that its runs come back from their `problem.json` alone, a copy of each executor and a Dockerfile, and what `--bring-back` does with it |
| `trellis_answers` | a trial: the number of each stored solution that judges it, the limit to which a toolkit's runs go, and whether two toolkits give the same answer, with the core's own solution among them; and how far each is from a true solution that is known exactly |
| `population` | a trial: the population of households that all follow one rule, their state moved by a finite chain, found by one program for every toolkit's rule, and its mean assets less what its points cost |
| `stage_lines` | a trial: a household's problem solved from the lines of its own stage, a reference that no toolkit made, which `trellis_answers` sets beside theirs |
| `schemas/` | `experiment.schema.json`, `execution-record.schema.json`, `runs.registry.schema.json`, `study.schema.json`, `trellis-record.schema.json` |

The tests, `tests/test_core.py` and `tests/test_status.py`, build a tiny model repository of their own and run
everything on it:

```sh
uv run --project core --with pytest pytest -q core/tests
```
