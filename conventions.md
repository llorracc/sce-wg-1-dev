# Conventions

Every name the working group's schemas coin follows an existing convention or says why it departs. This registry
holds one row per spelling, naming the chart of the [ontology of probability distributions](ontologies/probability-distributions/)
it writes, the packages and objects it follows, with the page cited, and the reason for any departure. A new name
enters the format a parameter file writes, or a validator, only with its row.

This first part covers the shock laws, the first class surveyed. The names of numerical techniques and of their
arguments are the [database of numerical techniques](ontologies/numerical-techniques/)'s, taken by the same rule from
its [survey of practice](ontologies/numerical-techniques/practice.md), and the names of solution methods are
Bellman's. Parameter-file keys and results come with their classes.

## Shock laws

Since the core's version 0.4.0 a parameter file writes a law as text, in the own format of the
[ontology of probability distributions](ontologies/probability-distributions/): a base distribution by its name, and
a variant as operations applied to it, each a call with its arguments by position. The owner took the names on
2026-12-03 from [the survey of practice](ontologies/probability-distributions/practice.md), which holds the counts
below: the name most of the packages surveyed use, where they have a majority. The rows are the spellings a
parameter file writes. [The mappings a file wrote before](schemas/shock-laws.md#the-mappings-before-the-cores-version-040),
with their names and fields, are no longer read; their rows were here through the core's version 0.3.0, and
[the names those replaced](schemas/shock-laws.md#names-before-the-cores-version-030) before that.

| spelling | what it is | ontology | follows | departs, and why |
|---|---|---|---|---|
| `Normal(μ, σ)` | base distribution | `PD_0000014`, the normal by its mean and standard deviation | The constructors of the packages surveyed, which take the standard deviation second (practice.md, the normal) | None. A stage file's `N(μ, v)` takes the variance, and is another parameterization. |
| `LogNormal(μ, σ)` | base distribution | `PD_0000017`, the lognormal by the mean and standard deviation of its logarithm | The constructors of the packages surveyed (practice.md, the lognormal); the stage files' `LogNormal(μ, σ)` | None. |
| `Uniform(a, b)` | base distribution | `PD_0000035`, the uniform by its endpoints | The endpoints, in 19 of the 20 constructors checked (practice.md, the uniform); the stage files' `Uniform(a, b)` | None. A shock's uniform has mean one, which the checker requires as a + b = 2; no form pins it. |
| `PointMass(x)` | base distribution | `PD_0000021`, the point mass by its point | HARK's word, in `PointMassAtInfimum`; the ontology's label | Seven of the 19 packages read name the point mass, with no majority: "Dirac" is in three names. The owner's choice among them. A shock's point mass is at one, `PointMass(1)`, the only way to switch a shock off. |
| `FiniteDiscrete((v₁, …), (p₁, …))` | base distribution | `PD_0000043`, the finite discrete law by its points and their probabilities | TensorFlow Probability's `FiniteDiscrete(outcomes, probs)`; the points before the probabilities, as in five of the eight constructors | The eight constructors have eight names, so no name has a majority. |
| `QuantileTable((Q₁, …), (u₁, …))` | base distribution | `PD_0000061`, the quantile table by its points | The values before the probabilities, as R distributional's `dist_quantile` and MATLAB's `PiecewiseLinear` take them | The four constructors found have four names. The name says what the law is given by. |
| `Truncated(D, l, u)` | operation | `PD_0000026`, truncation to an interval | The word most packages that truncate by an operation use, the bounds in the draw's units, as in 17 of the 20 constructors and operators checked (practice.md, truncation) | None in units. A parameter file's truncation is of `Normal(0, 1)`, whose units are standard deviations, as scipy's `truncnorm(a, b)` and HARK state bounds. |
| `inf`, `-inf` | no bound on a side | the bounds of `PD_0000026` | A stage file's `inf` | No bound is left out, and none has a default: in every package surveyed an omitted bound is none, and here a file writes it. |
| `Jumpless(D)` | operation | `PD_0000064`, thinning by a bound's reflection | HARK's word, in `LogNormalTruncatedJumpless` | No package has the operation. |
| `exp(D)` | operation | `PD_0000006`, the exponential map | The language's own exponential applied to the distribution, as six of the nine packages that write the operation write it (practice.md, the exponential of a distribution) | Three name a transform. Applied to a number, `exp` stays a number's exponential. |
| `Standardized(D, m, s)` | operation | `PD_0000086`, bringing to a stated mean and standard deviation | The statistician's word for a draw less its mean over its standard deviation | No package read has the operation. It lets a file state the standard deviation of ln ψ after truncation as the number it writes. |
| `MeanOne(D)` | operation | `PD_0000085`, scaling to mean one | HARK's word, in `LogNormalMeanOne` | No package has the operation. |
| `Mixture((w₁, D₁), …)` | operation | `PD_0000041`, the finite mixture | `Mixture`, the name in seven of the thirteen packages; the stage files' pairs, a weight beside its component | All thirteen take the weights apart from the components. The pairs are a layout, not a name, and are kept as the stage files write them. |
