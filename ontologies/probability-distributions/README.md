# Probability distributions

An ontology of the probability distributions that the working group's schemas and toolkits write. Every law a parameter
file or a Bellman-SYM stage file states is a point of a chart of a family defined here. So two written laws can be
compared, a toolkit's laws can be checked against one standard, and the provenance of a spelling can be checked.

The ontology gives definitions, charts and conversion formulas. It provides no routines for sampling or evaluating a
distribution.

**Status: draft, version 0.1.0-draft.13.** The design below is settled, and [the catalog](#the-catalog) holds every
family the schemas' parameter files and Bellman-SYM's stage files write, and the multivariate normal and lognormal,
for which neither of those formats has a recorded spelling yet. Since draft 9 the ontology also has a format of its
own: base distributions and operations by name, and a variant of a distribution written as operations
applied to a base distribution ([the ontology's spellings](#the-ontologys-spellings-and-compositions)). From the
core's version 0.4.0 a parameter file writes that format.

## The kinds

Everything in the ontology is one of six kinds.

- A **measure** is the object: a probability measure on a stated set. A few measures are named because families are built
  from them, such as the standard normal N(0, 1); each states its density and support, from which the tests integrate.
  A measure on ℝⁿ states its `dimension`, n, and its density in a vector z.
- A **family** is a named map from a parameter space into measures. A kernel, such as a Markov transition, is a family one
  of whose arguments is a state.
- A **chart** is a coordinate system on a family's parameters: the normal's mean and standard deviation, or its mean and
  variance. A chart changes no measure. Each family has one **canonical chart**, in which two laws are compared; every
  other chart carries formulas converting to the canonical chart and back.
- An **operator** maps measures to measures.
- A **property** maps a measure to a value: its support, mean, moments, the moments of its logarithm, its atoms; for
  a law on ℝⁿ, its mean vector and its covariance matrix.
- A **constraint** is a property set equal to, or bounded by, a value. A constraint on a family defines a **subfamily**,
  whose charts are the reduced parameterizations the constraint induces.

A written law, in either kind of file, is a point of one chart of one family.

## The operators

Three operators are primitive:

- the **pushforward** f∗μ under a measurable map f, the law of f(X) when X has law μ;
- **conditioning** μ|A on a set A of positive measure, the law of X given X ∈ A; truncation is conditioning on an interval;
- the **product with a kernel** μ ⊗ κ: draw X from μ, then Y from κ(X, ·).

The rest are cases of these. The affine map aff(a, b), z ↦ a + b·z, and the exponential map are pushforwards. A finite
mixture is the product of a law on labels with the kernel sending each label to its component, followed by the projection
onto the component's value. The product of independent laws is the product with a constant kernel. A Markov chain iterates
the product with its transition kernel. Censoring is the pushforward under a clamp. A named case enters the ontology when a
family is built from it; this release has the affine and the exponential maps, the piecewise-linear map, and the
thinning by the bounds' reflections, a case of conditioning: keep a draw at z with the probability that a Brownian
bridge from zero to z stays between the bounds, 1 − exp(2a(z − a)) for a lower bound a alone, which is conditioning
the product of the distribution with a uniform on [0, 1] and projecting onto z.

On ℝⁿ the affine map takes a vector location and an invertible matrix scale, aff(a, B), z ↦ a + B·z; the exponential
map acts on each entry; and the projection onto an entry gives a marginal. The standard normal on ℝⁿ is the product of
n standard normals. Under aff(a, B) its law depends on B only through B·Bᵀ, so a multivariate normal is stated by its
covariance matrix, and the construction takes that matrix's Cholesky factor as one square root among many.

Scaling to mean one is a pushforward whose map depends on the measure: x ↦ x/E[X], for a measure on (0, ∞) with a
finite mean. It gives the member with mean one of the measure's scale family, and the families with mean one are its
images. Every draw is divided by the mean, and a bound in the draw's units with it, so a lognormal's location cancels
under it only where the bounds are none or are given in standard deviations of the normal.

One operator acts on a kernel, not on a measure. The stationary distribution of a kernel from a set to itself is the
law that the product with the kernel carries to itself. It is defined where that law is unique.

Conditioning commutes with an injective pushforward, since f⁻¹(f(A)) = A. So a lognormal truncated to [l, u] is the
exponential of a normal truncated to [ln l, ln u], and bounds stated in standard deviations of the normal convert exactly
to bounds in the draw's own units.

## Identity

Two written laws are the same law when they agree after four steps. First, fill the written form's defaults. Second,
reduce the operator expression to its normal form, where a vacuous conditioning disappears: a family's `reductions`
record where a point of its canonical chart is a member of another family, as `TruncatedNormal(μ, σ, -inf, inf)` is the
normal `N(μ, σ)`; and a mixture's components are taken as a set, ordered and with equal components merged, since the
same components in another order, or one component split in two, write the same law. Third, convert to the family's
canonical chart. Last, compare the canonical coordinates. They must be equal when every conversion is exact.
Where a conversion is irrational, such as a square root or a conditional moment, they must agree to a relative tolerance
of 10⁻¹².

The schemas' parameter-file hash is not this comparison, and no conversion formula enters it, so a revised formula
here changes no hash. Through the core's version 0.3.0 the hash is taken over the filled written form, the mapping
with its head. From 0.4.0 it is taken over what a text states: the identifier of the chart whose form the text is,
followed by that chart's coordinates, the numbers the text writes. So a spelling can change without a hash moving,
and an identifier that has entered a hash keeps its meaning: a chart's coordinates, their order and their units do
not change, and a change of any of them is a new chart with a new identifier.

## Settlements

Three questions are settled one way throughout:

- **A pinned mean is a constraint.** It defines a subfamily, and the reduced parameterization it induces is that
  subfamily's chart. The lognormal with mean one is written by σ alone, and its chart sends σ to (−σ²/2, σ) in the
  lognormal's canonical chart.
- **The relative means of a mixture restrict a chart's domain.** In the schemas' mixtures in logarithms, a shift of every
  component's mean is absorbed by the common shift, so the condition Σ wⱼ·meanⱼ = 0 makes each law's written form unique.
  It is no property of the law. (It arrives with the mixtures.)
- **The point mass is a family of its own.** The normal with zero variance, `N(μ, 0)`, the lognormal with zero spread,
  `LogNormal(μ, 0)`, and the parameter files' `{Degenerate: {}}` are charts of it, not members of the normal and lognormal
  families, whose canonical charts require a positive spread. Each family's `boundaries` record where its domain meets
  the point mass. A boundary may hold only in part of the domain, under a condition on the other canonical coordinates
  (`when`). The truncated lognormal with bounds in the draw's units tends, as σ → 0, to the point mass at exp(μ) only
  where l ≤ exp(μ) ≤ u; outside, it tends to the point mass at the nearer bound, which no boundary records, since a
  boundary names the other family's chart by the coordinates that remain free.

## Canonical charts

A family's canonical chart is the chart in which most numerical packages that have the family construct it: the
arguments their constructors take. A package that builds the family by applying a generic operator to a base law, such
as SciPy's `truncate` or Distributions.jl's `truncated` applied to a lognormal, counts as constructing it. For the normal
the arguments are the mean and the standard deviation; for the lognormal, the mean and the standard deviation of its
logarithm. Where no package has the family, the canonical chart is the one the family's sources share.

Each root family states the basis of its choice in `canonical_basis`: the packages whose constructors take the chart, or
the sources that share it, with a pointer to the row of [the survey of package practice](practice.md) it rests on. A
bare count would go stale without notice. Distributions.jl's constructors and ProbOnto's first parameterization are
recorded as checks where they agree.

The project is in its alpha phase, and a canonical chart may still move, on the owner's word, with the move recorded in
[the changelog](CHANGELOG.md). The charts of the parameter files and of Bellman-SYM get no special status: they are
charts like the others, each with its conversions. Bellman-SYM's `N(μ, v)`, for instance, takes the variance, and is the
normal's mean-and-variance chart.

## Written forms and defaults

Three formats are declared: `parameter-file`, the mappings that a parameter file of the working group's schemas wrote
through the core's version 0.3.0; `bellman-sym`,
Bellman-SYM stage files, whose distributions are its documentation's [shock distributions](https://bellman.io/Bellman-Sym/reference/laws/);
and `ontology`, the ontology's own spellings, described [below](#the-ontologys-spellings-and-compositions), which a parameter file writes from the core's 0.4.0. A chart's `written_as` gives each format's spellings of a point of the chart, more than one where
a format has synonyms. Each spelling is given twice: as a reader sees it (`spelling`), and as a writer builds it, by its
`head` (a stage file's family call, a parameter file's key) and its `arguments` (positional, or by field), each a formula
in the chart's coordinates. A form of a kernel's chart may also name the kernel's state, and then writes the kernel at
that state: in `MarkovChain(Π, points, z_pre)` the third argument is a field of the stage holding the previous point,
the point in the state's position. A keyed form may give `defaults` for fields left out, and `none`: the token for an
absent bound with the value it stands for in each field, as the parameter files' `null` is −∞ in `bot` and ∞ in `top`; and a mixture's form may write its fields once per component (`per_component`), each field's formula then a vector
over the components.

A format may stop writing a form. Such a form stays, marked `deprecated`, with the version of the ontology since which
it is deprecated and, where another form of the same format replaced it, that form's head in `replaced_by`; the
generator checks that the format has that head. A form with no replacement in its own format is replaced by a form of
another format, which its note names. A file written with a deprecated form keeps its meaning, and a reader can find
the form that replaces it.

The first deprecated forms are the parameter files' own. Since version 0.1.0-draft.6 a parameter file's head for a law
of mean one says so, in one order: the base law, then each modification in the order it is applied, then `MeanOne`.
So `LogNormalMeanOne`, `LogNormalTruncatedMeanOne`, `LogNormalTruncatedJumplessMeanOne`, `UniformMeanOne`,
`LogNormalMixtureMeanOne` and `LogNormalTruncatedMixtureMeanOne` replace `LogNormal`, `TruncatedLogNormal`,
`JumplessTruncatedLogNormal`, `Uniform`, `LogNormalMixture` and `TruncatedLogNormalMixture`, which in a stage file
name the general families. Each old head stays on its chart as a deprecated form with the same fields. The schemas'
validator refuses the old heads from the core's version 0.3.0, so the two spellings of one law are never both
written, and a parameter file's hash keeps identifying its model.

From the core's version 0.4.0 a parameter file writes a law in the ontology's own format, the text a stage file
writes, and the core refuses a mapping with the text to write in its place. So every mapping is deprecated since
draft 9, the nine of 0.3.0 with no replacement among the mappings. Each has a form written in its place, which a test
checks point by point. For five it is the form of the mapping's own chart. For the other four, `UniformMeanOne`,
`Degenerate`, `Discrete` and `Tabulated`, it is the spelling of the root family, `Uniform(a, b)`, `PointMass(1)`,
`FiniteDiscrete(…)` and `QuantileTable(…)`, and a reader that requires a mean of one checks it: a text has one
identity, and `Uniform(0.8, 1.2)` is the same text whether or not a mean is required of it.

A default belongs to a written form, not to the law. The mappings' rule that an omitted truncation bound means three
standard deviations is one, and it stays recorded on the deprecated mappings, so that a file written with a bound
left out keeps its meaning; a mapping writes `null` for no bound on a side, as Distributions.jl writes `nothing` and PyMC and NumPyro
write `None`. The ontology's own format has no default: every bound is written, `inf` or `-inf` for none, as a stage
file writes it.

## The ontology's spellings and compositions

Since draft 9 the ontology spells distributions as most packages do: a base distribution by a name, and a variant as
operations applied to a base distribution. The names follow [the survey of practice](practice.md): where most of the
packages surveyed agree on a name, it is that name, and where none has the thing, the name is formed as names are
elsewhere. Every argument is given by position; the format has no named argument and no default. It is text that
Bellman-SYM's grammar parses, which a test checks against Bellman's own parser.

| base distribution | spelled | on the chart |
|---|---|---|
| normal | `Normal(μ, σ)` | mean and standard deviation |
| lognormal | `LogNormal(μ, σ)` | mean and standard deviation of the logarithm |
| uniform | `Uniform(a, b)` | the endpoints |
| point mass | `PointMass(x)` | the point |
| finite discrete law | `FiniteDiscrete((v₁, …, vₙ), (p₁, …, pₙ))` | the points, then their probabilities |
| quantile table | `QuantileTable((Q₁, …, Qₙ), (u₁, …, uₙ))` | the quantiles, then the probabilities there |
| categorical law on two labels | `Bernoulli(p)` | the probability of the second label |
| multivariate normal | `MultivariateNormal(μ, Σ)` | mean vector and covariance matrix |
| multivariate lognormal | `MultivariateLogNormal(μ, Σ)` | mean vector and covariance matrix of the logarithm |
| type I extreme value, the distribution of a maximum | `Gumbel(μ, s)` | location and scale |
| categorical distribution on labels | `Categorical((f₁, …, fₙ))` | the probability of each label, in the labels' order |
| finite Markov kernel | `MarkovChain(Π, points)` | the transition matrix and the points |

| operation | spelled | what it does |
|---|---|---|
| truncation to an interval | `Truncated(D, l, u)` | conditions D on [l, u], the bounds in the draw's units, `inf` or `-inf` for none. On `Normal(0, 1)` those units are standard deviations |
| thinning by the bounds' reflections | `Jumpless(D)` | for D the standard normal truncated below zero, and above zero or not at all, takes away the reflections of its density in the bounds, each reflected again in the other bound, so that the density is zero at each bound and moves linearly away from it. For D a truncated lognormal, it is a stand-in for D: D with its truncated normal thinned, keeping D's bounds, standard deviation of the logarithm and mean |
| exponential map | `exp(D)` | the distribution of the exponential of a draw of D. Applied to a number, `exp` is the number's exponential |
| bringing to a stated mean and standard deviation | `Standardized(D, m, s)` | moves and scales D so that its mean is m and its standard deviation s |
| scaling by a constant | `Scaled(D, c)` | the distribution of c times a draw of D |
| scaling to mean one | `MeanOne(D)` | divides every draw of D, a distribution on (0, ∞), by its mean |
| finite mixture | `Mixture((w₁, D₁), …, (wₙ, Dₙ))` | with probability wⱼ, a draw of Dⱼ: each weight beside its component |
| stationary distribution of a kernel | `Stationary(K)` | the distribution a kernel K carries to itself, such as `Stationary(MarkovChain(Π, points))` |
| equiprobable discretization | `Equiprobable(D, n)` | n points, each the mean of D over one of n intervals of equal probability, each with probability 1/n; a point mass keeps its weight, each continuous component of a mixture gets n points of its own, and a finite distribution is unchanged. It converges to D as n grows |

`Jumpless` and `MeanOne` are HARK's words, and `Standardized` the statistician's; no package has any of the three
operations. The last three base distributions, added in draft 10, are Bellman-SYM's `TypeIExtremeValue`, `Categorical`
and `DiscreteMarkov` or `MarkovChain`, under the names the packages surveyed give them. Draft 10 also adds HARK's
two-sided jumpless truncated lognormal, whose mean-one form is written
`MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, top)), 0, σ)))`: with a finite `top` it is the
two-sided distribution, and with `inf` the one-sided one.

**An approximation** is an operation that approximates the distribution it applies to, and it records what it
converges to as its settings grow. The first, in draft 11, is `Equiprobable(D, n)`, the name of the method in both
packages read that have one, HARK and dolo; its point for an interval is the interval's mean, as in HARK. It
converges to D as n grows. No file of a model names an approximation, since a model states the draw's distribution
and how a toolkit approximates that distribution is the toolkit's choice: a toolkit's record names the approximation
at the task where the toolkit integrates against it, and an experiment's suggestion may name it there. It
counts as a converging approximation of the draw when its limit is the draw's stated distribution. The
database of numerical techniques names the technique that integrates against an
approximation, and imports the approximation from here. A truncated distribution's bounds belong to the problem,
so the jumpless distribution with the same bounds, which converges to the untruncated lognormal as its range widens,
approximates no truncated one.

**A stand-in** is an operation whose result a run may use in place of the distribution it applies to, with a departure
from it that no argument shrinks. It records the families it applies to and the families its result is in, what it
keeps of the distribution, its departure, and what both converge to as the departure vanishes. The first, in draft 13,
is `Jumpless(D)` at a truncated lognormal D, on the owner's decisions of 2026-12-15: the jumpless truncated lognormal
with D's bounds in standard deviations, D's standard deviation of the logarithm and D's mean, which is D with its
truncated normal thinned. At D with mean one, `MeanOne(exp(Standardized(Truncated(Normal(0, 1), bot, top), 0, σ)))`,
it is `MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, top)), 0, σ)))`, the parameter files' jumpless
truncated lognormal with mean one with the same fields. Its departure is fixed by the bounds: of the normal, the
truncation at −3 and 3 standard deviations leaves out 0.27 percent and the thinning 0.54 percent. As the bounds widen,
D and its stand-in both converge to the lognormal without bounds, and the stand-in to D only in that limit. A solution
that integrates against the stand-in solves the model with the jumpless distribution, not the model with D: the
database of numerical techniques records that a technique integrates against it, and a
toolkit's Rosetta Stone lists such a run among its departures.

**A kernel** is not a distribution: it gives one for each current state. `MarkovChain(Π, points)` writes the kernel,
and `MarkovChain(Π, points, x)`, with a third argument, writes it at a state: x is the current point, one of the
points, and the text is the row of Π for its position, a distribution. Bellman-SYM's third argument is the same, a
field of the stage that holds the previous point. The text of a kernel at a state writes one number more than its
chart's coordinates, so its identity ends with that number, the current point. `PointMass` is HARK's word too, taken where the seven packages that name the point mass have no majority.
A mixture's pairs are Bellman-SYM's: all thirteen packages surveyed take the weights apart from the components, and
the pairs are kept as a layout, not a name. A base distribution's spelling is a written form, in the format
`ontology`, of a chart of its root family, and an operation's of its operator.

A chart that is neither spells its points by a `composition`: these spellings nested, each number a formula in the
chart's own coordinates, or a number the form fixes. The truncated lognormal with mean one, by its standard deviation
of the logarithm after truncation and its bounds in standard deviations, is

    MeanOne(exp(Standardized(Truncated(Normal(0, 1), bot, top), 0, sd_log)))

The standard normal is truncated at `bot` and `top`; brought to mean zero and the stated standard deviation, so that
the number a file writes is the standard deviation of the logarithm after truncation; exponentiated; and scaled to
mean one. In a mixture's composition one pair that names `j` stands for a pair for every component.

Three rules make a text state one thing:

- **The numbers a file writes are the chart's coordinates, in the chart's order, and no others.** A number that a
  form fixes, such as the 0 and the 1 of `Normal(0, 1)`, is written as itself.
- **Where a number would cancel, the form fixes it.** `MeanOne` divides by the mean, so under it the location of the
  logarithm makes no difference; the forms write it as 0, and a mixture's means of the logarithm are relative, their
  weighted sum zero.
- **A text is the form of one chart.** No chart repeats a base distribution's own spelling. So the uniform with mean
  one has no form of its own: it is written `Uniform(a, b)`, a point of the uniform's chart, and whether its mean is
  one is for the reader that requires it.

What a text states is its **identity**: the identifier of its chart, then the chart's coordinates. For the text above
at 0.1, −3 and 3 it is `["PD_0000032", 0.1, -3.0, 3.0]`, with `null` where a bound is none. A text that applies an
approximation to a whole distribution states the operation's identifier, then the identity of the distribution it
applies to, then the operation's numbers: `Equiprobable` of that text with 7 points is
`["PD_0000093", ["PD_0000032", 0.1, -3.0, 3.0], 7]`. The distribution's text must be the form of one chart, and a
kernel's only at a state. So an approximation is named exactly without its points, whose last digits vary with the
machine that computes them.

The generator refuses a composition that calls what the format does not spell, calls it with the wrong number of
arguments, or gives an argument by name. The tests check that each form is its chart's own measure at every sample
point, as the form states it and again as the text a file writes, read back; that each such text is read back to
the point it was written at and is the form of no other chart; and that Bellman's parser gives each the tree the
file of sample points records.

The format `ontology` is a spelling of the ontology's, not of any program. Bellman-SYM's spellings are those recorded
in `bellman-sym`, which the test of Bellman's spellings checks against Bellman's package; at the commit that test
pins, Bellman parses the ontology's format and gives its operations no meaning.

## The files

| file | what it is |
|---|---|
| `source.yaml` | the one source: every row, by kind |
| `practice.md` | the survey of how packages construct the families, which each family's `canonical_basis` points to |
| `source.schema.json` | the JSON Schema the source must satisfy |
| `formulas.py` | the formula syntax, and an evaluator for the generator's checks and the tests |
| `generate.py` | writes the two files below from the source, or checks that they are current |
| `probability-distributions.ttl` | the ontology in OWL 2, Turtle syntax (generated) |
| `probability-distributions.json` | a flat table, one row per measure, operator, property, constraint, family and chart (generated) |
| `samples.py` | the sample points of the charts; writes the file below, or checks that it is current; reads a written text back to its point |
| `probability-distributions.samples.json` | every form of the ontology's own format at sample points of its chart: the text, the tree it parses to, its identity and the distribution's support (generated) |
| `test_ontology.py` | the tests |
| `test_bellman_reads.py` | a test that Bellman's public package, at a pinned commit, reads every stage-file form the table records, and parses every text of the file of sample points to the tree recorded there |
| `CHANGELOG.md` | what each version changed |
| `LICENSE` | Creative Commons Attribution 4.0 International |

Never edit a generated file; edit the source and run the generator. The tests fail when a generated file is out of date.

Everything runs with `uv`, from this folder:

```bash
uv run --with pyyaml --with jsonschema python generate.py            # write the Turtle file and the table
uv run --with pyyaml --with jsonschema python generate.py --check    # exit 1 if either is out of date
uv run --with pyyaml --with jsonschema --with numpy --with rdflib --with pytest pytest -q
```

The test of Bellman's spellings is skipped unless Bellman's package is installed. Its first lines give the command
that installs the package at the pinned commit of econ-ark/bellman and runs it. A written form says what a format
reads, so the test checks each stage-file form against Bellman itself: that its name is in Bellman's table of
families, since Bellman reads an unknown name without a word, and that declarations written from the form elaborate
and calibrate. Both test files run in the fork's CI on every pull request that touches an ontology.

## How a row reads

In the table, every row has an `id`, a `kind`, a `name` (unique within its kind; a chart's is unique within its family,
and its `qualified_name` is `family/chart`), a `label` and, except for charts, a `definition`. References between rows are
by identifier.

- A **family** gives its `stated_set`; its `measure` in the operator notation above; `built_from`, its measure as operators
  applied in order to a named measure, with the arguments as formulas in the canonical coordinates; `where`, auxiliary
  quantities those formulas may use; its `canonical_chart`, with its `canonical_basis`; its `charts`; its `properties`, as formulas in the canonical
  coordinates; its `boundaries`, where its domain meets another family, some under a condition; its `reductions`,
  where a point of its domain is a member of another family; and, for a family on ℝⁿ, its `marginals`, the family on
  the line and the chart that write the law of each entry of a draw, each coordinate a formula whose entry j is the
  coordinate for entry j. A subfamily gives instead the family it is a
  `subfamily_of` and its `constraints`. A family of either kind, like an operator, may give `cross_references` to
  Wikidata and STATO.
- A **chart** gives its `family`, whether it is `canonical`, its `coordinates`, each with a name, a symbol, a meaning and a
  domain, and its `domain_conditions` on the coordinates jointly. A coordinate that is an expectation under the law says
  so in `as_expectation`, so that its meaning can be checked: the standard deviation of the logarithm after truncation
  is `sqrt(E(log(X)**2) - E(log(X))**2)`, which no chart before truncation satisfies. A mixture's chart may state a
  vector coordinate's meaning component by component, in `as_component_expectation`. A chart other than the canonical one also gives
  `to_canonical` and `from_canonical`, one formula per coordinate, with auxiliary quantities in `to_canonical_where` and
  `from_canonical_where`; `conversion`, `exact` when every formula is rational and `irrational` otherwise; and `covers`,
  when it reaches only part of the canonical domain. Then come `written_as`, per format, and `cross_references`.
- An **operator** gives its `arguments`, each with a name and a meaning; for a named case of another, the operator it is
  a `case_of`, with its `map`, `set` or `weight` as a formula where one can be written; for an approximation, its
  `limit`, the arguments whose growth makes it converge (`grows`) and what it converges to (`to`: `operand`, the
  distribution it applies to); for a stand-in, `stands_in`, the families it is `for`, the families it `gives`, what it
  `keeps`, its `departure` and its `limit`, and no `limit` of its own; then `written_as`, per format, and
  `cross_references`.

The source is the same, organized by kind, with charts inside their families and references by name.

## The formula syntax

A formula is an arithmetic expression in Python's syntax over a chart's coordinates. It may use numbers, the coordinate
names, `+ - * / **`, comparisons (`< <= > >= == !=`), `and` and `or`, the functions `sqrt`, `exp`, `log` (with log 0 = −∞), `Phi` (the
standard normal distribution function), `phi` (its density), `xphi` (x·φ(x), zero at an infinite x) and `normal_mass(lo, hi)`
(Φ(hi) − Φ(lo), with the digits of the upper tail kept), and the constants
`inf` and `pi`. Infinite values follow IEEE arithmetic, so a bound of `inf` passes through exp and log. For a Brownian
motion from zero kept within (lower, upper), lower < 0 < upper ≤ ∞, `bridge(lower, upper, z)` is the probability that a
Brownian bridge from zero at time zero to z at time one stays within the interval, and `added_images(lower, upper)` and
`subtracted_images(lower, upper)` are the centers of the normal densities that the method of images adds and subtracts:
2kw and 2·lower − 2kw, with w = upper − lower, for the integers k with |k| ≤ ⌈40/(2w)⌉, past which an image is below
what a float holds; with no upper bound, 0 and 2·lower. In a moment's
formula `k` is the order; in an operator's map or set `z` is the variable; in a coordinate's `as_expectation`, `E(·)` is
the expectation under the law and `X` the draw. The constant `euler_gamma` is Euler's γ = 0.5772156649015329.

A coordinate may be a vector or a matrix. Arithmetic and comparisons on vectors are elementwise, and a condition holds
when it holds at every entry; `x[j]` is entry j, counted from one; `[a, b]` is a vector; and `sum`, `min`, `max`,
`count`, `first`, `last`, `index` (1, 2, …, n), `increasing` (strictly), `lex_increasing`, `any`, `all`, `diff`
(successive differences), `heads` and `tails` (all entries but the last, or the first), `row(M, i)` and `interp` (the
piecewise-linear function through given points) act on vectors and matrices. A matrix is a vector of its rows, so
`count`, `first`, `last` and `sum` act on its rows. For matrices there are also `matmul` (the matrix product, of two
matrices or of a matrix and a vector), `transpose`, `inverse`, `cholesky` (of a symmetric positive-definite matrix, the
lower-triangular factor L with a positive diagonal and L·Lᵀ equal to it), `diag` (a square matrix's diagonal, as a
vector) and `outer` (the outer product of two vectors). A conversion that takes a Cholesky factor is `irrational`; one
that takes an inverse is `exact`. A draw in ℝⁿ is a vector, so in the density of a measure on ℝⁿ, in a map on ℝⁿ and
in an expectation under a law on ℝⁿ, `z` and `X` are vectors. In
a mixture's construction `j` is the component; in a kernel's properties the state's name is the current position. Nothing else parses, so any consumer can read a formula without running code
from the source.

## Identifiers and the namespace

Every row has an opaque identifier, `PD_` and seven digits, assigned in order as rows are added and kept for life. Labels
and names may be corrected; identifiers never change. An identifier that leaves the ontology is listed under `retired` and
is never used again.

The namespace is provisional, `https://example.org/provisional/ontologies/probability-distributions/`, until a permanent
namespace is registered at w3id.org. It is set in one place, the source's `namespace`.

## Versions and releases

Versions are semantic. Each release's entry in the changelog says whether a change alters a measure (a family's
definition), a chart (its coordinates or conversions), or only labels and text. A consumer pins a release. A toolkit
records, for each of its families, the identifiers of the family and chart here and the release it was checked against,
and tests that record against a copy of `probability-distributions.json`. The schemas' parameter files name their schema
version, which names the release the schema follows.

## ProbOnto

[ProbOnto](https://github.com/probonto/ontology) is the one existing ontology whose content has the shape needed here:
families with several named parameterizations, and conversion formulas between them. But it has been dormant since 2017,
and it gives nothing for a law as a measure or for operators. So this ontology does not import it. It copies what it needs, audits it, and links each
chart to ProbOnto's parameterization: `skos:exactMatch` for the same chart of the same family, `skos:closeMatch`
otherwise. It does not use `owl:sameAs`, which would merge every statement made about the two identifiers.

ProbOnto's own addresses resolve to a web page rather than to data, so the copy of record is its OWL file at a fixed
commit, [`release/probonto-v2.5.owl` at 9a5a702c](https://github.com/probonto/ontology/blob/9a5a702c65ffdec03ea41d400f63245014a844ce/release/probonto-v2.5.owl),
of 2017-05-16.

This ontology contains material from ProbOnto 2.5, © 2016 Maciej J Swat, Pierre Grenon and Sarala M Wimalaratne, licensed
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): the identifiers of its parameterizations, as
cross-references, and the parameterizations and conversion formulas a chart's `provenance` names, rewritten in this
ontology's notation. ProbOnto is described in Swat, Grenon and Wimalaratne (2016), "ProbOnto: ontology and knowledge base
of probability distributions", *Bioinformatics* 32(17):2719–2721, doi:10.1093/bioinformatics/btw170.

## Wikidata and STATO

A family or an operator may also link to [Wikidata](https://www.wikidata.org/) and to
[STATO](https://www.ebi.ac.uk/ols4/ontologies/stato), the statistical methods ontology of the OBO Foundry. Both name a
family and say nothing of its parameters, so their links sit on the family, while ProbOnto's, which name a
parameterization, sit on the chart. The level matters because `skos:exactMatch` is transitive: a family's identifier on
two of its charts would make the charts exact matches of each other. The generator refuses a target that is an exact
match of two rows. A link identifies a concept and imports nothing: Wikidata is open to anyone's edits, and STATO defines
the normal by pointing to MathWorld. The operators' links are `skos:relatedMatch`, since the items they point to name the
laws an operator makes, not the operator.

## The catalog

| family | status |
|---|---|
| normal, with charts mean and standard deviation (canonical) and mean and variance | in this release |
| lognormal, with its subfamily of mean one | in this release |
| point mass, with its subfamily at one | in this release |
| truncated normal, with Bellman-SYM's `TruncatedNormal(μ, σ, l, u)` as its canonical chart | in this release |
| truncated lognormal, with Bellman-SYM's `TruncatedLogNormal(μ, σ, l, u)` as its canonical chart, and its subfamily of mean one, written by the parameter files' chart (the standard deviation of the logarithm after truncation, bounds in standard deviations, an omitted bound meaning three and `null` none); since version 0.1.0-draft.4 also the charts with the bounds in standard deviations, (μ, σ, bot, top), and for mean one (σ, bot, top), σ the scale before truncation | in this release |
| uniform, with Bellman-SYM's `Uniform(a, b)` as its canonical chart, and its subfamily of mean one, written by the parameter files' `{UniformMeanOne: {half_width: w}}` | in this release |
| type I extreme value (Gumbel), with Bellman-SYM's `TypeIExtremeValue(μ, s)` as its canonical chart | in this release |
| finite discrete law on real points, written by Bellman-SYM as a `Mixture` of numbers, and its subfamily of mean one, written by the parameter files' `Discrete` | in this release |
| categorical law on labels, Bellman-SYM's `Categorical`, with `Bernoulli(p)` as its chart for two labels | in this release |
| finite Markov kernel, Bellman-SYM's `DiscreteMarkov` and `MarkovChain`, two spellings of one chart; since version 0.1.0-draft.7 each also with a third argument, the field holding the previous point, which writes the kernel at that state | in this release |
| stationary distribution of a kernel, an operator: the law the product with the kernel carries to itself, where it is unique; spelled `Stationary(K)` since draft 9, and written by no format | in version 0.1.0-draft.7 |
| finite mixture, an operator, Bellman-SYM's `Mixture` | in this release |
| lognormal mixture, Bellman-SYM's `Mixture` of `LogNormal` components, and its subfamily of mean one, written by the parameter files' `LogNormalMixtureMeanOne` | in this release |
| truncated lognormal mixture, Bellman-SYM's `Mixture` of `TruncatedLogNormal` components, and its subfamily of mean one, written by the parameter files' `LogNormalTruncatedMixtureMeanOne` | in this release |
| quantile table, the pushforward of the unit uniform under a piecewise-linear quantile function, and its subfamily of mean one, written by the parameter files' `Tabulated` | in this release |
| jumpless truncated lognormal, the exponential of a normal truncated below and thinned by its reflection in the bound, so that its density is zero at the bound and rises linearly from it, with no bound above; its canonical chart is (μ, σ, bot), bot being the number of standard deviations below the center at which the density reaches zero, as the parameter files and HARK state it (since version 0.1.0-draft.4; before, the infimum l in the draw's units); and its subfamily of mean one, written by the parameter files' `JumplessTruncatedLogNormal` (the standard deviation of the logarithm, and the bound in standard deviations below the center, an omitted bound meaning three), and since version 0.1.0-draft.4 by (σ, bot), σ the scale before the reflection | in version 0.1.0-draft.3 |
| two-sided jumpless truncated lognormal, the exponential of a normal truncated on both sides and thinned by its reflections in both bounds, each reflected again in the other (the method of images), so that its density is zero at each bound and moves linearly away from it: the distribution at time one of a Brownian motion from zero that has touched neither bound; its canonical chart is (μ, σ, bot, top), as HARK states it, and its subfamily of mean one has HARK's two charts, (sd_log, bot, top), written `MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, top)), 0, σ)))`, and (σ, bot, top); every chart admits only bounds that leave the Brownian motion a probability of at least 10⁻⁶ of staying between them, as HARK does; as top goes to infinity it becomes the jumpless truncated lognormal; no parameter file writes it | in version 0.1.0-draft.10 |
| equiprobable discretization, an operator and an approximation: n points, each the mean of a distribution over one of n intervals of equal probability, with a point mass kept with its weight; it records its limit, the distribution it applies to, as n grows; spelled `Equiprobable(D, n)`; and, since the same version, the jumpless truncated lognormal's limit as bot goes to −∞, the lognormal, as a boundary | in version 0.1.0-draft.11 |
| the jumpless stand-in for a truncated lognormal, the thinning's reading at a truncated lognormal: D with its truncated normal thinned, keeping D's bounds, standard deviation of the logarithm and mean; a stand-in, not an approximation, with its departure fixed by the bounds | in version 0.1.0-draft.13 |
| a point mass at the infimum, the rest scaled, an operator: for a law with infimum 0 < m ≤ 1, the infimum with probability p and the law's draws times (1 − p·m)/(1 − p) otherwise, which keeps a mean of one; no family is built with it yet | in version 0.1.0-draft.4 |
| multivariate normal on ℝⁿ, the standard normal on ℝⁿ under an affine map, with charts mean vector and covariance matrix (canonical), mean vector and Cholesky factor, and mean vector and precision matrix; its marginals are normal; a singular covariance matrix is outside it; no written form yet | in version 0.1.0-draft.8 |
| multivariate lognormal on (0, ∞)ⁿ, the exponential of a multivariate normal entry by entry, by the mean vector and covariance matrix of the logarithm; its marginals are lognormal; no written form yet | in version 0.1.0-draft.8 |

Families outside this list, such as the gamma, Weibull and beta, enter when a schema or a toolkit needs them.

## License

[CC BY 4.0](LICENSE). Cite this ontology by its title, version and namespace.
