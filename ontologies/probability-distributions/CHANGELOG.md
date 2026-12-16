# Changelog

Each entry says whether a change alters a measure (a family's definition), a chart (its coordinates or conversions), or
only labels and text.

## 0.1.0-draft.13 (unreleased)

A stand-in, on the owner's decisions of 2026-12-15: the jumpless lognormal is a distribution that a run may use in
place of the stated one, with its fixed departure stated, and a solution that uses it is not a valid solution of a
model with the truncated lognormal. Its written name is `Jumpless(D)`, the operation's own. No measure, chart,
conversion, identifier or parameter-file form changes, and no parameter file's hash moves.

- **A stand-in** is a second kind of operation beside the approximation: its result may be used in place of the
  distribution it applies to, and its departure from it is fixed, shrunk by no argument. An operator states one in
  `stands_in`: the families it is `for` and the families it `gives`, what it `keeps`, its `departure` and its `limit`.
  An operation is an approximation or a stand-in, not both. The Turtle file writes it as `pd:standsIn`.
- **`Jumpless(D)` at a truncated lognormal** (PD_0000064): D with its truncated normal thinned, keeping D's bounds in
  standard deviations, its standard deviation of the logarithm and its mean, so a truncated lognormal with mean one
  becomes the jumpless one with the same fields. Its departure: of the normal, the truncation leaves out Φ(bot) +
  Φ(−top) and the thinning the probability that a Brownian motion from zero leaves (bot, top) by time one, 0.27 and
  0.54 percent at −3 and 3. As the bounds widen both converge to the lognormal without bounds. The reading at the
  truncated standard normal is unchanged.
- **The tests** read `Jumpless(D)` at a truncated lognormal with mean one, and check the departure the row states
  against the operator's own weight integrated against the normal.

## 0.1.0-draft.12 (unreleased)

Only text: no measure, chart, conversion, identifier or parameter-file form changes, and no parameter file's hash
moves.

- **Where an approximation is named** (PD_0000093's definition, and the README): the owner's later decisions replace
  the route of 2026-12-06, a declaration in the adapter's methods file at the draw. No file of a model names an
  approximation, since a model states the draw's distribution and how a toolkit approximates that distribution is
  the toolkit's choice: a toolkit's record names it at the task where the toolkit integrates against it, and an
  experiment's suggestion may name it there. It counts as a converging approximation of the draw when its limit is
  the draw's stated distribution, as before.
- **Who takes the interval's mean:** draft 11's note that the working group's four adapters take it now names what
  does: HARK, and the points the buffer-stock comparison builds for the toolkits it hands them to; dolo's default is
  its median.
- **"Task"** is the word for what the database of numerical techniques first called a
  computation, in the definition above.

## 0.1.0-draft.11 (unreleased)

The first approximation, the equiprobable discretization, with what it converges to recorded, on the owner's
decisions of 2026-12-06: an adapter chooses how its toolkit approximates a shock and declares the choice in its
methods file, in Bellman's language, at the draw; truncation is part of the problem; and each approximation records
what it converges to. No existing measure, chart, conversion, identifier or parameter-file form changes, and no
parameter file's hash moves.

- **`Equiprobable(D, n)`** (PD_0000093): n points, each the mean of D over one of n intervals of equal probability,
  each with probability 1/n, so that D's mean is kept at every n. A point mass keeps its weight: a mixture's point
  masses keep theirs and each continuous component gets n points of its own, and a finite distribution is unchanged.
  It is the name of the method in both packages read that have one, HARK and dolo. The point for an interval is its
  mean, as in HARK and the working group's four adapters, where dolo's default is its median.
- **An approximation records its limit:** an operation's new field `limit` gives the arguments whose growth makes it
  converge and what it converges to. `Equiprobable`'s is its operand, D, as n grows. A methods file names an
  approximation at a draw, and it counts as a converging approximation of the draw when its limit is the draw's
  stated distribution.
- **The jumpless truncated lognormal's limit as bot goes to −∞** is recorded as a boundary: the lognormal. With the
  two-sided family's limit as top goes to infinity, the one-sided family, it records that the jumpless distributions
  converge to the untruncated lognormal as their range widens. Since a truncated distribution's bounds belong to the
  problem, the jumpless distribution with those bounds approximates no truncated one.
- **Identity:** a text that applies an approximation to a whole distribution states the operation's identifier, the
  identity of the distribution it applies to and the operation's numbers. The ontology's reader of a text reads it so
  (`samples.approximation_identity`).
- **The core's copy of the forms** follows the ontology's version and its source's hash. The core reads the same nine
  forms, so it is otherwise unchanged.
- **Tests:** at sample points of the parameter files' truncated lognormal with mean one, the points are a closed
  form's, the truncated normal's quantiles and each interval's mean of exp(μ + σZ) by differences of Φ. On the other
  lognormal forms with mean one they rise, lie inside the support and keep the mean. A mixture keeps its point mass,
  and a finite distribution is unchanged. The second moment the points lose at least halves each time n triples.
  Identities, refusals and the recorded limit are tested, and the new boundary meets the lognormal. Checked against
  HARK's `discretize(n, method="equiprobable")` at its main of 2026-12-06 (f1fda94db0): at every sample point of the
  four lognormal forms with mean one, for 2 and 7 points, the points agree within 2.3×10⁻¹³ (96 comparisons). Twelve
  deliberate errors in the new rows and code were each caught.

## 0.1.0-draft.10 (unreleased)

Spellings in the ontology's own format for the three distributions Bellman-SYM writes that had none, under the names
the owner took on 2026-12-04 from the survey of practice; and HARK's two-sided jumpless truncated lognormal, on the
owner's word of 2026-12-06. No existing measure, chart, conversion, identifier or parameter-file form changes meaning,
and no parameter file's hash moves. One existing row is generalized: the jumpless operation takes an upper bound, and
with none it is what it was.

- **`Gumbel(μ, s)`** for the type I extreme value, the distribution of a maximum, which Bellman-SYM writes
  `TypeIExtremeValue(μ, s)`. 9 of the 12 packages that state it as the distribution of a maximum call it Gumbel.
- **`Categorical((f₁, …, fₙ))`** for the categorical distribution on labels, Bellman-SYM's name too. It is the name of 4 of the
  6 packages read. The format spells neither of Bellman-SYM's other forms of it, by the rows of a matrix or by the row a
  previous state selects.
- **`MarkovChain(Π, points)`** for the finite Markov kernel, which Bellman-SYM writes `DiscreteMarkov` or
  `MarkovChain`. There is no majority: `MarkovChain` is the name of 5 of the 11 packages read, `DiscreteMarkovChain`
  of 2. The owner was told 5 of 12 when he took the name; the survey lists 11.
  - **A kernel is written at a state** by a third argument, the current point, as Bellman-SYM writes it:
    `MarkovChain(Π, points, x)`. A kernel's spelling may therefore have a second form, with one more argument, the
    last, which names the kernel's state; the generator allows that for a kernel's chart alone.
  - **Its identity** ends with the one number more that it writes, the current point, which must be one of the
    points.
  - **`Stationary(MarkovChain(Π, points))`** is a text of the format. No chart's form calls it yet.
- **The two-sided jumpless truncated lognormal** (PD_0000088), HARK's `LogNormalTruncatedJumpless(mu, sigma, bot,
  top)` since its pull request #1915 [two-sided-jumpless]: the exponential of a normal truncated to [bot, top],
  bot < 0 < top, less its reflections in both bounds, each reflected again in the other bound (the method of images),
  which is the distribution at time one of a Brownian motion from zero that has touched neither bound. Its density is zero at
  each bound and moves linearly away from it. As top goes to infinity it becomes the jumpless truncated lognormal, a
  boundary the tests check. Its chart is HARK's, (μ, σ, bot, top) (PD_0000089).
  - **Its subfamily of mean one** (PD_0000090) has HARK's two charts: the standard deviation of the logarithm and the
    bounds (PD_0000091), written `MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, top)), 0, σ)))`, and
    the scale of the normal before the reflections with the bounds (PD_0000092). No parameter file writes it, and the
    core does not read it.
  - **The bounds' floor:** every chart of the family admits only bounds that leave the Brownian motion a probability
    of at least 10⁻⁶ of staying between them, as HARK does. The images cancel down to that probability, so a float
    keeps about 16 + log₁₀ of it of its digits.
  - **The jumpless operation** (PD_0000064) takes an upper bound besides the lower, `inf` for none, and keeps a draw
    with the probability that a Brownian bridge from zero to it stays between the bounds: with no upper bound
    1 − exp(2a(z − a)), as before. `Jumpless(D)` still takes its bounds from D, now truncated above zero or not at
    all. The one-sided family's construction names its upper bound, `inf`; its measure, charts and texts are
    unchanged.
  - **The formula syntax** gains `normal_mass(lo, hi)`, Φ(hi) − Φ(lo) with the digits of the upper tail kept, and,
    for a Brownian motion from zero kept within (lower, upper), `bridge(lower, upper, z)` and the centers of the
    images, `added_images(lower, upper)` and `subtracted_images(lower, upper)`.
  - **A text is read back** only to a point inside its chart's domains and joint conditions. So a text whose upper
    bound is `inf` is no point of the two-sided chart, and one whose upper bound is a number none of the one-sided
    chart.
  - **Tests:** the new form is its chart's own measure at the 21 sample points its bounds' floor keeps. The
    probability of staying between the bounds that the images give agrees with the series in sines, as HARK computes
    it, and with the bridge integrated against the normal. The one-sided limit, the zeros at both bounds, the floor's
    refusals, both branches of `normal_mass` and the reading of each text to one chart are tested. Checked against
    HARK at its main of 2026-12-06 (f1fda94db0) at every sample point: the moments, the mass, the density and the
    mean-one charts' μ and σ agree to within 5×10⁻¹³, and HARK refuses the same two pairs of sample bounds as the
    floor. Thirteen deliberate errors in the new rows and code were each caught; on the first run one, in
    `normal_mass`'s branch for a single pair of numbers, which no formula reaches, was not, and its test was added.
- **The file of sample points** has 23 forms at 201 points. A kernel's form at a state is written at each state of
  each sample point.
- **The core's copy of the forms** follows the ontology's version and its source's hash. The core reads the same nine
  forms, so it is otherwise unchanged.
- **Tests:** each new form is its chart's own measure at every sample point: the Gumbel at 9, the categorical at 4,
  and the kernel at 13 states of its sample points. Each text reads back to its point, the current point included,
  and is the form of no other; a current point that is none of the points is refused. The decided spellings and
  their arguments are pinned, the kernel's form at a state among them. Bellman's parser gives every new text the
  tree the file records. The generator also refuses a kernel's form at a state without the kernel's own form under
  the same head, and a state named in any argument but the last. Ten deliberate errors in the new rows and code were
  each caught; on the first run one was caught only by a crash and one not at all, and the check and a test above
  were added for them.

## 0.1.0-draft.9 (unreleased)

The ontology's own format: a base distribution by a name, and a variant as operations applied to a base distribution,
each a call with its arguments by position. Three new operators and new written forms: no existing measure, chart,
conversion, written form or identifier changes. It is the format a parameter file writes from the core's version
0.4.0. On the owner's words of 2026-12-03.

The draft was first built that afternoon with bounds given by name, `Truncated(D, bot=…, top=…)`, a default for a bound
left out, and a composition on each family in its root's coordinates. The owner withdrew the named bounds and the
default the same day, before anything was pushed. This entry describes the draft as revised.

- **A format, `ontology`:** the ontology's own spellings, with no named argument and no default. A parameter file writes
  it from the core's version 0.4.0, and it is text Bellman-SYM's grammar parses.
- **Nine base distributions by name,** each a written form of a chart of its root family: `Normal(μ, σ)`,
  `LogNormal(μ, σ)`, `Uniform(a, b)`, `PointMass(x)`, `FiniteDiscrete((v₁, …), (p₁, …))`,
  `QuantileTable((Q₁, …), (u₁, …))`, `Bernoulli(p)`, `MultivariateNormal(μ, Σ)` and `MultivariateLogNormal(μ, Σ)`. A
  name is the one most of the packages surveyed use, where they have a majority. They have none for the point mass,
  the finite discrete law, the quantile table and the multivariate normal, and those four names are the owner's
  choice among what the survey found (practice.md).
- **Eight operations by name,** each a written form of its operator: `Truncated(D, l, u)`, `Jumpless(D)`, `exp(D)`,
  `Standardized(D, m, s)`, `Scaled(D, c)`, `MeanOne(D)`, `Mixture((w₁, D₁), …, (wₙ, Dₙ))` and `Stationary(K)`.
  - **Three operators are new:** scaling to mean one (PD_0000085), x ↦ x/E[X]; bringing to a stated mean and standard
    deviation (PD_0000086), x ↦ m + s·(x − E[X])/sd(X); and scaling by a constant (PD_0000087), the affine map with
    location zero. `MeanOne` and `Jumpless` are HARK's words and `Standardized` the statistician's; no package read
    has any of the three operations.
  - **`exp(D)` is the exponential function applied to a distribution,** as six of the nine packages that write the
    operation write it. Applied to a number, `exp` stays a number's exponential.
  - **A mixture keeps Bellman-SYM's pairs,** a weight beside its component. All thirteen packages surveyed take the
    weights apart from the components; the pairs are a layout and not a name.
  - **Truncation's bounds are in the draw's units,** both written, `inf` or `-inf` for none. On `Normal(0, 1)` they
    are standard deviations, which is how the parameter files' bounds are stated.
- **A composition on nine charts:** the chart's point as these spellings nested, each number a formula in the chart's
  own coordinates or a number the form fixes. The five the parameter files write: `MeanOne(LogNormal(0, σ))`;
  `MeanOne(exp(Standardized(Truncated(Normal(0, 1), bot, top), 0, σ)))`; the same with
  `Jumpless(Truncated(Normal(0, 1), bot, inf))` in the truncated normal's place; and the two mixtures under `MeanOne`.
  The other four are the canonical charts of the truncated normal, the truncated lognormal and the two mixtures.
- **What makes a text state one thing:**
  - the numbers it writes are its chart's coordinates, in the chart's order, and no others;
  - where a number would cancel, the form fixes it: under `MeanOne` the location of the logarithm is written 0, and a
    mixture's means of the logarithm are relative;
  - a text is the form of one chart, so no chart repeats a base distribution's own spelling. The uniform with mean
    one, the point mass at one, the finite discrete law with mean one and the quantile table with mean one are
    written by their root family's spelling, and a reader that requires a mean of one checks it.
- **A text's identity** is its chart's identifier followed by the chart's coordinates, `null` where a bound is none:
  `["PD_0000032", 0.1, -3.0, 3.0]`. It is what the core's hash is taken over from 0.4.0.
- **The parameter files' mappings are deprecated since this draft,** the nine that the core read at 0.3.0 with no
  replacement among the mappings: a note on each names the form of the ontology's own format that a file writes in
  its place, which states every law the mapping stated. They were marked in the step in which the core, at its
  version 0.4.0, stopped reading them. The mappings keep their fields, their defaults and their token for no bound,
  so a file written before keeps its meaning. A deprecated form may name no replacement in its own format, and a
  replacement need no longer be a form its format still writes.
- **A file of sample points,** `probability-distributions.samples.json`, written by the new `samples.py`: each form
  of the ontology's own format at sample points of its chart, 18 forms at 154 points, with the text a file writes,
  the tree it parses to, its identity and the distribution's support. A reader of the format can test itself against
  it without running the ontology's code. `samples.py` also holds the sample points the tests use, and reads a
  written text back to its point. Its check of the file requires the texts, trees and identities exactly, and the
  supports, computed in floating point, to a relative 1e-12, since their last digits differ between machines: the
  first check, byte for byte, passed here and failed on GitHub's.
- **The source's schema:** a written form may be a `composition`, and a family no longer carries one.
- **The generator** refuses a composition that calls what the format does not spell, calls it with the wrong number
  of arguments or gives an argument by name; a base spelling on a subfamily's chart; and an operator with more than
  one spelling in the format.
- **Tests,** 32 in the ontology's suite, eight of them new:
  - each form is its chart's own measure at every sample point, as the form states it and as the text a file writes
    there, read back: 3, 15, 9, 5 and 5 sample points for the five forms the parameter files write;
  - each text is read back to the point it was written at, and is the form of no other chart;
  - the spellings and the order of their numbers are the ones decided, and none takes a default;
  - under `MeanOne` the location of the logarithm cancels, which is why the forms fix it;
  - a point mass, a scaled distribution and their mixture, as the income shock of the buffer-stock models needs
    them, have mean one with the point left where it is;
  - every mapping of a parameter file is deprecated, with a form to replace it: every point of the mapping's chart is
    a point that form writes, and the text reads back to it;
  - the refusals above;
  - the file of sample points is current, and each of its texts parses to its tree and states its identity.

  Eighteen deliberate errors in the new rows were each caught, sixteen by a test and two by the generator.
- **The test of Bellman's spellings** gains one test, six in all: Bellman's own parser, at the pinned commit, reads
  every text of the file of sample points and gives the tree recorded there. That is parsing alone: Bellman gives the
  operations no meaning at that commit. The test also accepts either way Bellman reports a name it does not know: at
  the pinned commit it calibrates the declaration, and later versions mark its definition unresolved.
- **The survey of practice** gains the exponential of a distribution, the point mass, a constant times a
  distribution, the Bernoulli and a chain's stationary distribution, and the names in its sections on finite discrete
  laws, mixtures, quantile tables and the multivariate normal: 19 packages read in their source or on their reference
  pages, with SciPy and SymPy run.
- **Not in this draft:** spellings for the Gumbel, the categorical law on more than two labels and the Markov kernel,
  so `Stationary(K)` is called by no composition; a form in the ontology's own format for the jumpless truncated
  lognormal that is not of mean one; and the three things Bellman uses that the ontology lacks, the law of some
  coordinates of a joint normal given the others, one law over an index set, and a singular covariance matrix.

## 0.1.0-draft.8 (unreleased)

The ontology extended to draws in ℝⁿ, with the multivariate normal and the multivariate lognormal. New rows only: no
existing measure, chart, conversion, written form or identifier changes, and two definitions gain a clause for ℝⁿ. On
the owner's words of 2026-12-02 and 2026-12-03.

- **A measure on ℝⁿ:** the standard normal on ℝⁿ (PD_0000074), the product of n standard normals. A measure may now
  state a `dimension`, n; its density is then a formula in a vector z.
- **Two operators,** both cases of the pushforward:
  - the affine map on ℝⁿ (PD_0000075), z ↦ a + B·z, with a vector location and an invertible matrix scale. The affine
    map on the line is unchanged, and is its case n = 1 with a positive scale;
  - the projection onto an entry (PD_0000076), which gives a marginal.
- **A property, the covariance** (PD_0000077), the matrix of the covariances of a draw's entries. A family on the line
  may not state one.
- **The multivariate normal** (PD_0000078), for a symmetric positive-definite covariance matrix. Its canonical chart
  is the mean vector and the covariance matrix (PD_0000079), which the packages surveyed construct it with; its other
  charts are the mean vector with the Cholesky factor of the covariance matrix (PD_0000080, an irrational conversion)
  and with the precision matrix (PD_0000081, an exact one). A singular covariance matrix is outside the family.
- **The multivariate lognormal** (PD_0000082), the exponential of a multivariate normal entry by entry, by the mean
  vector and the covariance matrix of the logarithm (PD_0000083). Its mean is exp(μᵢ + Σᵢᵢ/2), and its covariance
  exp(μᵢ + μⱼ + (Σᵢᵢ + Σⱼⱼ)/2)·(exp(Σᵢⱼ) − 1).
- **Marginals:** a family on ℝⁿ names the family on the line, and its chart, that write the law of each entry of a
  draw: the normal, and the lognormal.
- **No written form** for either family. Bellman-SYM's names for them are not decided, and the parameter files have no
  joint law.
- **The formula syntax** gains `matmul`, `transpose`, `inverse`, `cholesky`, `diag` and `outer`. A matrix is a vector
  of its rows, so `sum` of a matrix is now the sum of its rows; no formula of the source summed a matrix. A conversion
  that takes a Cholesky factor is irrational, and one that takes an inverse exact.
- **Two definitions gain a clause:** the exponential map acts on each entry of a draw in ℝⁿ, and the mean of a draw in
  ℝⁿ is the vector of its entries' means.
- **Links:** the family to Wikidata's item for the multivariate normal; the three charts to ProbOnto's
  MultivariateNormal1, MultivariateNormal3 and MultivariateNormal2, the Cholesky chart as a close match, since
  ProbOnto's factor need not have a positive diagonal. STATO has no class for the family, and neither Wikidata nor
  ProbOnto has the multivariate lognormal.
- **The survey of package practice** gains the constructors by a Cholesky factor and by the precision matrix, and notes
  that TensorFlow Probability deprecated its covariance form in 2019.
- **The tests** integrate a law on ℝⁿ by the tensor product of the rule on the line, in two dimensions: the mean and
  the covariance, each coordinate's meaning as an expectation, each entry's first four moments against the family on
  the line its marginals name, and independent entries under a diagonal covariance matrix. Conversions round-trip in
  two and three dimensions. Ten deliberate errors in the new rows were each caught, nine by a test and one by the
  generator.

## 0.1.0-draft.7 (unreleased)

The forms for a finite chain: two written forms and one operator. No measure, chart or conversion changes. On the
owner's words of 2026-12-02 and 2026-12-03.

- **A kernel's written form may name its state.** The finite Markov kernel's chart (PD_0000050) gains
  `DiscreteMarkov(Π, points, z_pre)` and `MarkovChain(Π, points, z_pre)`: with a third argument, a field of the stage
  that holds the previous point, a declaration is the kernel at that point. Bellman's public package reads both, and
  its reference page states them. The two forms without the argument are unchanged.
- **The stationary distribution of a kernel** (PD_0000084), an operator: the law the product with the kernel carries
  to itself, defined where it is unique. No format writes it: Bellman's table of families has no name for it, though
  two stage files of its public applications write `Invariant`. Wikidata's item of that name carries no statement that identifies
  it, so the operator links to none.
- **A test that Bellman reads the stage-file forms,** `test_bellman_reads.py`, against econ-ark/bellman at its commit
  d0aef6b of 2026-11-18. For each of the 23 forms the table records it checks that the name is in Bellman's table of
  families with the form's number of arguments, and that declarations written from the form at sample points of its
  chart, 117 in all, elaborate and calibrate. The table is checked because Bellman reads an unknown name without a
  word. It also holds that `Invariant` is not in Bellman's table, so that a spelling added there is noticed here.
- **The ontologies' tests run in the fork's CI,** which ran the core's alone: this ontology's, the ontology of
  buffer-stock models', and the test of Bellman's spellings as a job of its own.
- **Identifiers:** PD_0000074 to PD_0000083 were left for the multivariate families of the next draft.

## 0.1.0-draft.6 (unreleased)

Written forms only: the parameter files' heads for the laws of mean one renamed, and the heads they replace marked
deprecated. No measure, chart, conversion or identifier changes. On the owner's word of 2026-12-02, with the core's
version 0.3.0.

- **Six heads of the parameter files** now follow one rule for a name's order: the base law, then each modification
  in the order it is applied, then `MeanOne`. They are `LogNormalMeanOne`, `LogNormalTruncatedMeanOne`,
  `LogNormalTruncatedJumplessMeanOne`, `UniformMeanOne`, `LogNormalMixtureMeanOne` and
  `LogNormalTruncatedMixtureMeanOne`. `Degenerate`, `Discrete` and `Tabulated` keep their names.
- **The heads they replace** (`LogNormal`, `TruncatedLogNormal`, `JumplessTruncatedLogNormal`, `Uniform`,
  `LogNormalMixture` and `TruncatedLogNormalMixture`) stay on the same charts as deprecated written forms, each with
  the fields, defaults and token for no bound of the form that replaces it. A file written with one keeps its meaning.
  The schemas' validator refuses them from the core's version 0.3.0.
- **Bellman-SYM's written forms are untouched.** A stage file's `LogNormal`, `TruncatedLogNormal` and `Uniform` are its
  spellings of the general families, which is why the parameter files' heads now say `MeanOne`.
- **The test** checks that each deprecated form and its replacement differ in the head alone, and that a parameter
  file's head names one chart.

The forms for a finite chain and the multivariate families, planned earlier under this number, follow in the next
two drafts.

## 0.1.0-draft.5 (unreleased)

The rule for canonical charts restated, a family's basis for its canonical chart recorded, links to Wikidata and STATO,
a written form's deprecation, and a boundary that holds under a condition; no measure or chart changes, and no canonical
chart moves. On the owner's word of 2026-12-02.

- **The rule for canonical charts** no longer rests on the order of ProbOnto's parameterizations. A family's canonical
  chart is the chart in which most numerical packages that have it construct it, a generic operator applied to a base
  law counting; where no package has the family, the chart its sources share. Every family's canonical chart already
  met the rule. Canonical charts may still move, on the owner's word, while the project is in alpha.
- **`canonical_basis`,** required of every root family: the packages whose constructors take the canonical chart, or
  the sources that share it, with a pointer to the survey of package practice (`practice.md`).
- **Links on families and operators** (`cross_references`, allowed there as on charts), with the prefixes `wd` and
  `obo`: Wikidata and STATO for the normal and the lognormal; Wikidata for the truncated normal, the point mass, the
  uniform, the type I extreme value (as the law of a maximum) and the categorical law, with the Bernoulli law as a
  narrower match of the categorical; Wikidata's Markov chain as a close match of the finite Markov kernel; and the
  mixture and truncated distributions as related matches of the operators that make them. The generator refuses a
  target that is an exact match of two rows.
- **`deprecated` on a written form:** since which version a format no longer writes a form it still reads, and the head
  of the form that replaces it, which the generator checks the format still writes. No form is deprecated yet.
- **The truncated lognormal's boundary at σ = 0,** under a condition, `when`, which a boundary may now carry on the
  canonical coordinates it leaves free: where l ≤ exp(μ) ≤ u, the family tends to the point mass at exp(μ), as HARK's
  class returns at σ = 0. Outside, the limit is the point mass at the nearer bound, which is not recorded. Where a
  family's formulas divide by the coordinate a boundary sets, the test takes the limit just inside the domain.
- **ProbOnto's copy of record** is its OWL file at commit 9a5a702c of probonto/ontology, since its own addresses return
  a web page and not data.

## 0.1.0-draft.4 (unreleased)

Charts and an operator added, and one family's canonical chart changed; no measure changes. From a joint proposal on
the distributions econ-ark/HARK's main added between 2026-11-08 and 2026-11-28 (read at c9f39880); the jumpless law's
chart settled by the owner on 2026-11-29, and the draft merged on his word of 2026-12-02. The charts and the operator are named by what they state, and no toolkit's name enters the
ontology; HARK's class names are to be recorded against these identifiers in HARK's Rosetta Stone, in the buffer-stock
model's repository.

- **The jumpless truncated lognormal is unified on `bot`,** on the owner's word of 2026-11-29: its canonical chart is
  now (μ, σ, bot) (`PD_0000071`), bot being the number of standard deviations of the normal below its center at which
  the density reaches zero, as the parameter files and HARK state it. The chart (μ, σ, l) (`PD_0000066`), with the
  infimum in the draw's units, stays, with its conversions to (μ, σ, bot) and back. The family's measure, support and
  moments are written in bot, and the mean-one charts (`PD_0000068`, `PD_0000072`) convert to it.
  At σ = 0 the family meets the point mass at exp(μ), recorded as a boundary, as the lognormal's is, so that a law
  written with σ = 0 has a meaning, while the ontology's charts keep σ > 0.
- Four charts that state a truncation's bounds in standard deviations of the normal before truncation, rather than in
  the draw's units, and a mean-one law by the scale before truncation, rather than the standard deviation after it:
  - (μ, σ, bot, top) on the truncated lognormal (`PD_0000069`);
  - (σ, bot, top) on its subfamily of mean one (`PD_0000070`), σ the scale before truncation;
  - (μ, σ, bot) on the jumpless truncated lognormal (`PD_0000071`), now its canonical chart;
  - (σ, bot) on its subfamily of mean one (`PD_0000072`).
- A point mass at the infimum, the rest scaled (`PD_0000073`), a case of the finite mixture: for a law with infimum
  0 < m ≤ 1 and a probability p, the infimum with probability p and the law's draws times (1 − p·m)/(1 − p) otherwise,
  which keeps a mean of one. No family is built with it yet.

## 0.1.0-draft.3 (unreleased)

A measure added, and with it an operator and a coordinate domain; no existing measure or chart changes.

- The jumpless truncated lognormal (`PD_0000065`), the law of exp(μ + σZ) where Z, on z ≥ b, has the standard normal
  density less its reflection in b, (φ(z) − φ(2b − z))/(Φ(−b) − Φ(b)): truncated below at l = exp(μ + σb) with no jump in
  the density, and no bound above. Its canonical chart (`PD_0000066`) is (μ, σ, l), as the truncated lognormal's.
- Its subfamily of mean one (`PD_0000067`), written by the parameter files' `JumplessTruncatedLogNormal`
  (`PD_0000068`): the standard deviation of the logarithm, and the bound in standard deviations below the center, an
  omitted bound meaning three.
- The thinning by a bound's reflection (`PD_0000064`), a case of conditioning, which builds it. An operator's `weight`,
  the probability of keeping a draw, enters the source's schema with it.
- The coordinate domain `negative`, (−∞, 0), for the bound.

## 0.1.0-draft.2 (unreleased)

Only labels and text: no measure or chart changes. Bellman-SYM's documentation is public, at bellman.io, so its page of
shock distributions, from which the `bellman-sym` written forms are read, is declared as a source, beside ProbOnto, and
the README links it.

## 0.1.0-draft.1 (unreleased)

The first draft. The design: the six kinds, the three primitive operators, the identity rule, the three settlements, the
formula syntax and the two written forms. The first rows, all new:

- the standard normal, the base of the normal-based families;
- the operators pushforward, conditioning and product with a kernel, with the affine and exponential maps as cases of the
  pushforward;
- the properties support, mean, moments, moments of the logarithm and atoms, and the constraint of mean one;
- the normal, with its charts of mean and standard deviation (canonical) and mean and variance;
- the lognormal, with its subfamily of mean one;
- the point mass, with its charts of a normal with variance zero and a lognormal with zero spread, and its subfamily at
  one;
- the truncated normal, conditioned on an interval in the variate's units, with the operator of truncation to an
  interval, and its reduction to the normal when neither bound binds;
- the truncated lognormal, conditioned on an interval in the draw's units, and its reduction to the lognormal when
  neither bound binds; its subfamily of mean one, written by the parameter files' chart: the standard deviation of the
  logarithm after truncation, and the bounds in standard deviations of the normal before truncation, with an omitted
  bound meaning three and `null` meaning none;
- the uniform on the unit interval, as a named measure, and the uniform, with its subfamily of mean one written by the
  parameter files' half-width;
- the standard Gumbel, as a named measure, and the type I extreme-value law, Bellman-SYM's `TypeIExtremeValue(μ, s)`;
- the finite mixture, a case of the product with a kernel, which Bellman-SYM writes `Mixture`;
- the finite discrete law on real points, and its subfamily of mean one, written by the parameter files' `Discrete`;
- the categorical law on labels, with the Bernoulli law as its chart for two labels;
- the finite Markov kernel, a family whose argument is the current state, which Bellman-SYM writes `DiscreteMarkov` or
  `MarkovChain`;
- the lognormal mixture and the truncated lognormal mixture, mixtures of their components, each with its subfamily of
  mean one, written by the parameter files' `LogNormalMixture` and `TruncatedLogNormalMixture`: each component's mean
  of the logarithm, stated relative to the others, and its standard deviation, after truncation where there is any, with
  one common shift making the mean one;
- the piecewise-linear map, a case of the pushforward, and the quantile table, the pushforward of the unit uniform under
  a piecewise-linear quantile function, with its subfamily of mean one, written by the parameter files' `Tabulated`.

Every coordinate that is an expectation under the law says so, and the tests check it by quadrature. Every named
measure states its density and support, and the tests integrate each from them. Coordinates may be vectors and matrices.
