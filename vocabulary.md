# Vocabulary

The words the working group's apparatus uses, each in the one sense it has here. The names the schemas coin are
registered in [the conventions](conventions.md).

## The definition

- **Model,** or **true model:** the math of a problem, as its [stage files](https://bellman.io/wiki/stage/) state it,
  with no parameter's value. **Family:** the working group's word for a model as its schemas hold it, versioned and
  with its parameters named, such as `bst-artificial/1`, buffer-stock theory with an artificial borrowing constraint,
  version 1.
- **Parameterization:** a value for every parameter of a model. **Member:** the working group's word for one: one
  complete parameterization of a family.
- **Parameterized model:** a model with a parameterization: a family with one of its members.
- **Stated member:** the member a parameter file names, with its laws as stated. What can be computed about it is in
  general a limit, approached numerically; for laws whose moments have closed forms, the checker computes it exactly.
- **Effective member:** the member a toolkit actually solves, with its own approximation of the laws in its own
  representation. The schemas know it through the expectations the family names, the conditions decided on it and the
  derived parameters it used, all reported in the results file.
- **Derived parameter:** a quantity the parameters determine that enters the model's statement, such as the natural
  borrowing limit; a toolkit uses its effective member's own and reports it.
- **Model-changing and method-only settings:** descriptions of a toolkit's settings, not requirements on them. The
  first alter its effective member, such as a shock's nodes or a truncation; the second alter only how the solution is
  approximated, such as a grid or a tolerance. The two converge in different things and are read separately.
- **Valid solution method:** a procedure that approximates a member's problem as stated and nothing else, every choice
  of its own refinable without bound. A toolkit at fixed settings is an approximation, not a method in this sense; its
  ladder, with its model-changing settings refined as well, is.
- **Exact definition:** a definition under which every valid solution method, given unbounded computation, converges
  to the same solution as every other. A disagreement between two toolkits in the limit is a gap in the definition or
  a departure in one toolkit, and the toolkit's stone, read against the definition, says which.
- **Canonical definition:** the exact definition the working group fixes for a model.
- **Model schema:** the document that states a family's mathematics.
- **Parameter file:** a member written down, in YAML, to the parameter schema. Its hash, taken over a canonical
  serialization, identifies the parameterized model, since the file names its family.
- **Results file:** what a toolkit returns, in JSON, to the results schema.
- **Shock law:** the probability distribution of one shock in a parameter file, a point of a chart of the ontology of
  probability distributions.
- **Validator:** a JSON Schema file that checks a parameter or results file's form.
- **Checker:** a program that checks what a validator cannot express, such as a law's mean or a regularity condition.
- **Addressable part** and **method target:** a part of a family's model that a method can be attached to, such as the
  expectation over one shock. It is named by its **place** in the family's stage file, as Bellman names it
  ([methodization](https://bellman.io/wiki/methodization/)): a block by
  its identifier, the evaluation that closes a block, an operator by its name.
- **Method files:** the algorithm chosen for each part of the model, with no numerical values, in two files with each
  part in exactly one. The **methods addition** is a file in Bellman's language
  ([addition](https://bellman.io/wiki/addition/)), added to the family's stage file,
  whose entries name a method word or a handler at a place. The YAML **method file**, which every run writes, holds
  what an addition cannot, such as a part the stage has no place for, and names the addition with its hash.
  **Settings file:** plain values for the [settings](https://bellman.io/wiki/settings/) those methods read. **Method registry:** the definitions of the
  methods, each with its contract and the settings it reads; for a method word, Bellman's table of
  [method types](https://bellman.io/Bellman-Sym/reference/methods/).
- **Handler:** the routine named at a place of the model to compute what stands there ([Bellman's
  handler](https://bellman.io/wiki/handler/)). On a trellis it is the toolkit's own routine, under the toolkit's name
  for it, and its **settings** are the arguments it is given, under the toolkit's names, whole arrays and the model in
  the toolkit's own language included; Bellman gives neither a meaning. In a method file it carries out what the
  method word leaves open, or stands alone where Bellman has no word for the method.
- **Ladder:** the same methods run under many settings, so that results show how each quantity converges. **Level:** a
  rung of the ladder, named by the experiment. To an adapter on the contract's first form it is the one input the
  harness passes that is not a parameter, and the toolkit's ladder says what it means. To one on the second the harness
  passes the level's **suggestions** instead: settings in the model's own terms that the toolkit may take, adapt or
  decline, saying which in its settings file, judged only by the outcome; an exact entry, which has no settings,
  answers each **not applicable**. A level with no suggestions is the toolkit's own defaults.
- **Experiment:** what every toolkit is to do with some members, and what the results must show, stated in an
  experiment file. **Reports:** the results-file quantities every run of an experiment must carry beyond what the
  schema requires. **Checks:** the experiment's comparisons across members, toolkits or levels of one quantity, each
  under a metric and an expectation.
- **Metric:** the distance between two files' numbers for one quantity: a distance at each number with an aggregate
  over them, the largest, the mean, the root mean square or a quantile, or a function of the model's repository. A
  check names its metric, and none is the default.
- **Request file:** the comparison points at which a results file reports, kept apart from the parameter file so that
  the parameterized model's hash does not change. **Comparison points:** the values of the state at which the rule, its
  derivative, the Euler residuals and the distribution function are reported; the **request rule** generates them from a
  **quick solution** of the member and moves a point off a **genuine atom**, an atom of the stated member's distribution
  whose location the parameters fix.
- **Validity condition:** a condition on the parameters that a member must meet to be accepted at all. **Domain
  rule:** a condition that decides whether a member defines one reported quantity; a quantity it does not define is
  reported as undefined. **Implication:** an exact consequence of a member's parameters that tests a solution,
  computed for the stated member by the checker.
- **Observation map:** a stated transformation from the standard rule to what a household does, kept outside the
  household's problem. **Level law:** a law of a quantity in levels, as against a mean-one shock law. **Regime:** an
  aggregate Markov state of the household's chain. **The floor of a law:** how a law behaves at the lowest value of its
  support, which decides the lower tail of the stationary distribution.
- **Semantic ontology:** a model's meaning stated apart from any code: what exists, what stands for what, and what is
  written down, with when the reading holds. A family's schemas are the syntax of its model class's ontology. **Model
  class:** a class of parameterized models defined by membership axioms, which test the parameters' values; each
  member of a family, with the family, belongs to one or more classes.

## The apparatus

- **Toolkit:** a solution library that a stone and an adapter serve.
- **Rosetta Stone,** or **stone:** the translation, one per toolkit, between the toolkit and the ontologies. Each
  **entry** says what the toolkit offers for one term: its name for an object of a model, or what it can do at a
  **task,** a part of a solution or a simulation where the model's mathematics leaves something to choose. The stone
  also gives an account of each of the toolkit's routines as a whole. It describes, and never prescribes which method,
  technique or setting a run uses. The entries are kept in one file, the stone's source, from which a program writes the
  page for a reader. A toolkit's **default stone** is the one in Bellman's repository; an **augmentation** is a model's
  own copy with entries added. The ontologies are the **hub** and each toolkit a **spoke** mapped to the hub alone; no
  stone translates one toolkit into another.
- **Adapter:** the program that translates a model for one toolkit. It attaches to the model's
  [trellis](https://bellman.io/wiki/trellis/) everything the toolkit is given: the toolkit's routines, as handlers at
  the operators, at the stages or at the trellis itself, and their settings, the model in the toolkit's own language
  among them. It says which of a routine's results is which function of the model, and the reasons for which its
  translation is right stand beside it in writing. A person writes it, or an AI from a prompt, and it does not run the
  toolkit. In an experiment there is no trellis: one program per toolkit both sets the toolkit up and runs it, and the
  contract, the toolkit registry and the stored records call that program the adapter. It is started by its
  **command**, takes a parameter file, a request file, a folder and a level or the level's suggestions, and writes a
  results file, on the **contract**'s first form, or the toolkit's solution, on its second, with its method and
  settings files: the stone's mapping as code and the harness's plug-in for the toolkit. Its **encode** leg turns the
  member into the toolkit's arguments and its **decode** leg turns the toolkit's output into the results file or the
  solution file. It supplies none of the toolkit's numerical choices. A **reading** is where it reads the toolkit's
  internals rather than the object the toolkit returns; the solution file declares each and the stone says why.
- **Executor:** the program that solves or simulates the model as an adapter set it up on the trellis, and stores the
  result in Bellman's form. It has a toolkit do the computing or does it itself: one's own solution code can be an
  executor, and its own name and commit then stand where a toolkit's name and version would. It may serve every model
  that its routine can solve, or one model alone. It makes no choice of its own: every setting it uses has to stand on
  the trellis, at the place it belongs to, and it refuses to run where one is missing. It needs neither the adapter nor
  the adapter's prompt.
- **Solution file:** what an adapter on the contract's second form writes: the toolkit's rules as the toolkit holds
  them, in a form the bench can read exactly, the representation of the laws it solved on, what the toolkit computes
  for itself, and the toolkit's own evaluations at stated points, by which the bench checks its reading. Its schema is
  the model's. **Solve step and measure step:** the two parts of a job on the second form, the adapter's in the
  toolkit's environment and the bench's in the harness's, each with its own record. The adapter defines and pins the toolkit's **environment**, a lock file and
  a Dockerfile beside it, built into an **image**.
- **Mode of solution:** one of several ways a toolkit solves the same member, such as a solver on the shocks'
  atoms and one on their continuous law; each mode is a spoke of its own.
- **Representation:** a toolkit's own approximation of the laws, as nodes or atoms, and of the stationary
  distribution, as a grid, a lottery, a sample or a density; what the effective member is solved on.
- **Scenario:** a family's borrowing-constraint case, each with its own stage file. **Types:** a member's
  discount-factor types, each with a population share; **pooled** blocks are the types pooled by share. **Population
  measure and income measure:** the stationary cross-section weighted by households, and weighted by permanent income.
- **Exported rule:** the rule at dense points of the toolkit's choosing, with the kink and the range. **Coverage:** the
  results-file block that says how far a representation of the distribution reaches and what became of the mass
  beyond it.
- **Container contract:** how one job runs in a toolkit's image: the repository read-only, the job's folder writable,
  no network, the thread cap, a scratch space, and the caps given; the adapter's command inside it.
- **Toolkit registry:** the file naming each toolkit's adapter, its command where that is not `python <adapter>`, its
  contract, stone, environment, levels and thread cap, and under `model` the model's bench.
- **Runner:** the harness's program that expands an experiment into **jobs**, one per toolkit, member and level, runs
  them, measures each solution of an adapter on the contract's second form with the model's bench, verifies every
  results file, writes the **run folder** with its **manifest**, and registers the records.
  **Comparator:** the program that evaluates an experiment's checks and runs its report scripts.
- **Execution record:** what every build and every job writes: the repository's state, the environment's hash, the
  image, the machine, the conditions, the duration, how it ended and the outputs' hashes, with the model repository's
  own fields under its namespace. **Run registry:** a model repository's folder of registered records, one per job,
  two for a job on the contract's second form (its solve and its measure), and one per build of each registered run, with the file that names, for each experiment, toolkit and mode, its run of
  record.
- **True solution:** of a parameterized model, the solution that every valid solution method converges to, given
  unbounded computation: a limit. It is available only where the model has a closed form. **Computed solution:** what
  a toolkit, or the organizer's own code, computes, which approximates the true solution. A computed solution, like a
  computed simulation, is **on record** where the record of its run is kept.
- **The reference:** in an experiment, the standard every solution at default settings is compared to; its own error
  is reported beside every distance. Where the model has a closed form, the reference is the true solution, evaluated
  from the closed form, with no error but round-off. Where it has none, the reference is a reference solution.
  **Reference solution:** the organizer's computed solution of a member to very high precision by continuous methods,
  with its own error stated. It is not the true solution. **The continuous methods:** the expectation integrated
  against the shocks' continuous laws and split at the kink's preimage, the cubic Hermite interpolation that makes
  legal, the natural limit from the laws' infima, and the continuous landing of the transition's mass on the
  distribution grid.
- **Kind of a solution:** how it is obtained: **exact,** evaluated from a closed form, with no settings and no error
  but round-off, or **numerical,** approximated by a method with settings at a level. **Role of a solution:** what it
  is for in an experiment: the **reference,** which a member pins with its stated errors, or an **entry,** a
  registered toolkit's solution measured against it. A reference of the exact kind is the true solution, and one of
  the numerical kind is a reference solution. An entry may be of either kind: an exact entry is the closed form
  written in a toolkit's language, and is no second method.
- **True simulation:** of a solution, true or computed, what its rule gives when a population follows it forward
  exactly: the stationary population where one exists, and otherwise the sequence of populations from a stated initial
  one. **Computed simulation:** what a toolkit, or the bench, computes, which approximates the true simulation of the
  solution it takes. **Reference simulation:** a computed simulation of a stated solution, of very high precision,
  with its own error stated: the standard that a computed simulation of the same solution is compared to.
- **The bench:** the organizer's own numerical code, which is no toolkit: the model's bench, which measures every
  solution of an adapter on the contract's second form by one code, outside the toolkit's container (the effective
  member, the stationary population, the statistics, the residuals and the results file), with its settings named
  in the experiment; the diagnostics' quadrature; the comparator; the reference solver.
- **Probe:** a measurement made for planning and recorded as a finding; not a run of record. **Run of record:** a run
  whose files are kept and cited as the measurement, made through the harness. **Finding:** the record of a
  measurement with its artifacts, what it establishes and what it does not.
- **Stub adapter:** the harness tests' stand-in toolkit, which copies committed files and solves nothing.
- **Organizer and participant:** the organizer runs the comparison and holds the reference; a participant is a toolkit's
  author who provides a stone's first entries, an adapter or results files.
- **REMARK:** a repository that meets econ-ark's standard for a reproducible project: a tagged release, a Dockerfile,
  a reproduce script, an environment file, and at the higher tiers a citation file and an archived release. A
  canonical model's repository is one. **Kind of unit:** what sort of unit a cataloged repository is, declared in its
  `REMARK.md`; a canonical model's is `canonical-model`. **Status table:** the catalog's table of what each
  repository holds at its tag, read and never run, each row by the reader for the repository's kind.
- **Records:** a project's own memory, its rulings, journal, findings and deferred follow-ups, kept with the model's
  repository and written for publication.
