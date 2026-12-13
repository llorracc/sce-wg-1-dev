# Changelog

Each entry says what a draft adds or changes: a row's definition, its arguments or limit, or only labels and text.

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
