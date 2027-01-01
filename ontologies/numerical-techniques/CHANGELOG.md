# Changelog

Each entry says what a draft adds or changes: a row's definition, its arguments or limit, or only labels and text.

## 0.1.0-draft.9 (unreleased)

On the owner's request of 1 January 2027. One row is added, and no other changes.

- **A target** (NT_0000024), a task: a number of a solution, at which a state or a measure of it is expected to stay as
  it is, or the assets that go with that value. Two solutions can be compared by it with no simulation. Its kinds are
  terms of the ontology of buffer-stock models since that one's draft 5: BST's three targets, the assets at each, and the
  target at arrival. It begins `proposed`, and no technique is named for it.

## 0.1.0-draft.8 (unreleased)

On the owner's decisions of 1 January 2027. Two rows are added, and two others change in text. No identifier, name,
argument or limit changes.

- **The exponential grid** (NT_0000022), a technique with a name of its own: the multi-exponential grid with no nesting,
  also called logarithmically spaced. It begins `proposed`, as every row does.
- **The multi-exponential grid** (NT_0000014) says that with nesting 0 it is the exponential grid, where it said that its
  points are equally spaced in ln x. Its `count` says that the bound itself, where it is a point, is one more.
- **Grid independence** (NT_0000023), a technique of the stationary population, the first for that task: points enough
  that twice as many change no number that the run reports. It begins `proposed`.
- **The stationary population** (NT_0000006) says so, where it said that no technique is named for it.
- **practice.md** gains the two grids of sequence-jacobian. One is the multi-exponential grid with two nestings. The other
  is equally spaced in logarithms, but not in those of the distance above the bound, so it is not the exponential grid. A
  new section has the points on which HARK, dolo and sequence-jacobian hold a population.

## 0.1.0-draft.7 (unreleased)

On the owner's decisions of 31 December 2026. Four rows are added, every task gains two fields, and one technique gains
an argument. No identifier or name changes.

- **What a task takes and gives.** Every task says what it takes, which fixes its exact object, and what it gives. Seven
  words serve for all of them, each meaning the same in every task; the README defines them.
- **Two tasks.** One period's rule (NT_0000018) and the next period's population (NT_0000019) are the one-period map and
  the forward map, each applied once. The stationary rule and the stationary population are what the two maps leave
  unchanged, and until this draft only their definitions named the maps. The README's text on what a task is says that a
  task may be made of others.
- **The stationary rule's exact object** (NT_0000004) is a solution, where it was a rule: the one-period map takes next
  period's solution to this period's. A rule alone can be left unchanged without being the best choice of any period,
  as the rule by which nothing is ever consumed is.
- **The starting point.** A role (NT_0000020) at the stationary rule and the stationary population, so a role may stand
  at several tasks. Its concrete form is a setting: iteration to a tolerance (NT_0000017) takes it as a third argument,
  `start`, and its definition, which said "from a starting rule", says "from a starting solution". The starting
  solution (NT_0000021) is a finished object, a whole solved period and never a rule alone.
- **practice.md** says where the iterations of HARK and dolo start.

## 0.1.0-draft.6 (unreleased)

On the owner's decisions of 23, 27 and 31 December 2026. Only text changes: no identifier, name, argument or limit
does.

- **A vocabulary.** The reasons an adapter gives and the record of a run may cite the database's names, and nothing that
  runs a trellis folder needs it. The word "suggestion", for a request that a run carried and an adapter should honor, is
  gone: an adapter makes every choice and holds it in its own code.
- **No file of settings or techniques.** A model has neither; both belong to the adapter.
- **The checks of the three shared names** say that the constructions agree, without the numbers of one run.
- **The reference to Bellman's tasks,** brought up to date on 31 December, is to the public export of 2026-12-26, where the
  call that lists a stage's tasks is `stage.tasks()`. It was to the export of 2026-11-18, which wrote `stage.places()`.
  The kinds of task that rows here name there have the same names in both. No row changes, so the draft keeps its
  number.

## 0.1.0-draft.5 (unreleased)

On the owner's decisions of 2026-12-15, with the ontology of probability distributions' draft 13, which it imports.
No identifier changes and no row is added; one row imports, three rows gain an argument's value or two arguments, and
three rows' definitions change in text.

- **A stand-in at an expectation.** Gauss–Legendre quadrature in pieces (NT_0000013) imports the stand-in
  `Jumpless(D)` (PD_0000064) and takes it as a value of its argument `representation`, which is still `D` where a
  suggestion writes none. Its limit has two cases: against D, the expectation under the stated distribution; against
  the stand-in, the expectation under the stand-in, which is not the stated one. A solution that integrates against it
  solves the parameterized model whose distribution the stand-in is. The generator admits an import that is a
  stand-in as well as one that is an approximation.
- **Above the last point.** Linear interpolation (NT_0000015) and cubic Hermite interpolation (NT_0000016) take a
  fourth value of `above`, `limiting-line`, with two new arguments, `intercept` and `slope`, in a new domain, `real`:
  f(x) = b + m·x − g·exp(k·(x − xₙ)), g = b + m·xₙ − yₙ, and k = (m − sₙ)/g where that is negative, k = 0 otherwise.
  It is the rule of HARK's cubic classes at the buffer-stock comparison's pin of HARK, c9f3988, and of the
  comparison's reference entry; HARK's linear class applies the exponential whatever the sign of k. `definitions.py`
  computes it, and a test holds it to passing through the last point, keeping its slope where it decays, and tending
  to the line.
- **The three rows deferred on 2026-12-14.** The maximization (NT_0000005) says that a methods file names the method in
  Bellman's name where Bellman names it, and that a method Bellman does not name is admitted. The stationary
  population (NT_0000006) and a simulation's sample (NT_0000007) are each a task of the simulation layer, which a
  simulation method carries out, and no longer a comparison's instrument.

## 0.1.0-draft.4 (unreleased)

Three techniques become shared names, each with the check that makes it one, which the buffer-stock comparison
recorded on 14 December 2026 in its three stones: the weighted sum (NT_0000012) against `Equiprobable(D, n)`, the
multi-exponential grid (NT_0000014), and linear interpolation (NT_0000015) between the points. No definition,
argument or limit changes, and no row is added. The other rows stay proposed, and the README says what each lacks.
The tests now check that a shared row carries its check and is a technique, and that removing a shared row's check
is caught.
The README says why a ladder may hold an argument that the technique's limit moves, as the buffer-stock comparison
holds the grid's `least`: only where the error it leaves lies below what the comparison resolves.
The README takes a simulation as a layer of its own after the solution, which names its simulation method and whose
techniques' settings the program that simulates chooses, on the owner's decisions of 14 December 2026; a record
names the method that was run, a solution method or a simulation method. The rows of the stationary population and
a simulation's sample (NT_0000006, NT_0000007) are unchanged in this draft and follow in the next.

## 0.1.0-draft.3 (unreleased)

On the owner's decisions of 13 December 2026: a technique at an expectation is a method of integration, and each
applies to one nature of the distribution integrated against, its representation, which every technique of an
expectation names in one argument, `representation`. One row is renamed, two rows say what they apply to, and the
argument that holds the representation is named alike in both; no identifier changes, and no row is added or split.

- **The weighted sum.** NT_0000012 is renamed from `integration-against-an-approximation` to `weighted-sum`, its label
  "weighted sum". Its definition says that it is the method of integration that applies where the distribution
  integrated against is a discretization, a distribution on finitely many points, each with its probability. Its
  argument `approximation` is renamed `representation`, its meaning unchanged: the discretization, such as
  `Equiprobable(D, 7)`. Its limit is unchanged but for the argument's name. In definitions.py its function is
  `weighted_sum`.
- **Gauss–Legendre quadrature in pieces** (NT_0000013) applies where the distribution integrated against is
  continuous: the stated distribution or a continuous one that approximates it. It gains the argument
  `representation`, the continuous distribution integrated against, written with D for the stated one: `D` itself,
  which it is where a suggestion writes none, or a continuous approximation of the ontology of probability
  distributions, of which this draft imports none. Its limit now names the distribution integrated against, which is
  the stated one where it is integrated against itself.
- **Domains:** `pd-approximation` is renamed `pd-discretization`, a discretization written with D, which a technique
  takes only with the approximations it imports; `pd-continuous` is new, a continuous distribution written with D.
- **Words:** a representation is the distribution a run uses in place of a stated one, for one use of it, and is
  continuous, discrete or mixed; a discretization is a discrete representation and a distribution, its weights
  nonnegative and summing to one; a method of integration applies to one nature of representation. A numerical rule
  whose points and weights form a distribution is a discretization, integrated by the weighted sum; any other rule is
  a method of continuous integration. The two roles of a distribution at a draw are each a representation, stated
  for its use, and may differ.

## 0.1.0-draft.2 (unreleased)

Only labels, names and text, on the owner's decisions of 13 December 2026. No row's identifier, name, definition,
arguments or limit changes.

- **"Task"** replaces "computation" as the database's central term, in the prose, in the keys and in the class: the
  source writes `tasks:` and each technique's `task:`, the table's rows are of kind `task` and each technique names its
  `task`, and the Turtle's class is `nt:Task`. A task's kinds keep their names. Where the README describes Bellman's
  own listing, `stage.places()`, it keeps Bellman's word.
- **An adapter should read and honor a suggestion,** which Bellman does not read; it still answers each taken,
  adapted, declined with its reason, or not applicable (the fourth rule).
- **A task's written address** is exemplified as the buffer-stock comparison writes it, `E_ψ_ξ`, with Bellman's form
  for its occurrences in one block, `dcsn_to_arvl.E_ψ_ξ`.
- The database imports the ontology of probability distributions at its draft 12, whose one change of text is the
  same word in the definition of the equiprobable discretization.

## 0.1.0-draft.1 (unreleased)

The first draft, on the owner's decisions of 12 December 2026: a database of numerical techniques in the fork, in the
form of the working group's other two ontologies, with "computation" as its central term and every row proposed.

- **Seven kinds of computation,** each defined by its exact object: the expectation, the points at which a function is
  computed, the rule between the points, the stationary rule, the maximization, the stationary population and a
  simulation's sample. Three name the Bellman kind they correspond to (`operator E`, `operator evaluate`,
  `operator argmax`), as published at the export of 2026-11-18; the last three are held by no stage file.
- **Two roles** of a distribution at a draw, the distribution integrated against and the distribution drawn from, and
  **two finished objects,** an approximating distribution's points and probabilities, written as the ontology of
  probability distributions writes a finite distribution, and the points at which a function is computed.
- **Six techniques,** those the buffer-stock comparison sets at its levels: integration against an approximating
  distribution, which imports the equiprobable discretization (PD_0000093) of the ontology of probability
  distributions at its draft 11; Gauss–Legendre quadrature in pieces; the multi-exponential grid; linear and cubic
  Hermite interpolation, whose behavior beyond the points is an argument, since the packages surveyed differ there;
  and iteration to a tolerance, whose distance is each toolkit's own.
- **The rule of a shared name:** a row is shared only with a recorded check, which the schema requires.
- **A survey of practice,** `practice.md`, read in the comparison's packages as it installs them.
- **definitions.py** writes each technique's definition as code; the tests check it against what the definitions imply,
  and catch sixteen deliberate errors in copies of the source.
