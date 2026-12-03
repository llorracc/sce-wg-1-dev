# Changelog

Each entry says whether a change alters a measure (a family's definition), a chart (its coordinates or conversions), or
only labels and text.

## 0.1.0-draft.9 (unreleased)

The ontology's own spellings, as most packages write distributions: a base distribution by its common name, a variant as
an operation applied to it. One new operator and new fields: no existing measure, chart, conversion, parameter-file or
Bellman-SYM written form, or identifier changes. On the owner's words of 2026-12-03.

- **A format, `ontology`:** the ontology's own spellings. A base family's is on its canonical chart: `Normal(μ, σ)`,
  `LogNormal(μ, σ)` and `Uniform(a, b)`, the names every package surveyed gives them. An operator's is on the operator.
- **Spellings of three operators:** truncation to an interval as `Truncated(D, l, u)`, the bounds in the draw's units,
  and as `Truncated(D, bot=…, top=…)`, the bounds in standard deviations of a normal or a lognormal, bot three standard
  deviations below the center when left out and top none, on the owner's word of 17:24:20; the thinning by a
  bound's reflection as `Jumpless(D)`; the finite mixture as `Mixture(w, C)`.
- **A new operator, scaling to mean one** (PD_0000085), `MeanOne(D)`: the pushforward under x ↦ x/E[X] for a measure on
  (0, ∞) with a finite mean. The families with mean one are its images. `Jumpless` and `MeanOne` are HARK's words; no
  package has either operation.
- **Compositions:** each family built from these states its member at a point of its root's canonical chart as the
  spellings nested: the truncated normal and lognormal, the jumpless truncated lognormal, the two mixtures, and the
  six families with mean one that the parameter files name, such as
  `MeanOne(Jumpless(Truncated(LogNormal(mu, sigma), bot=bot)))`. Under `MeanOne` the bounds are in standard deviations,
  since a bound in the draw's units would be divided by the mean and the result would depend on μ.
- **A parameter file's head is its family's composition read from the inside out,** so `LogNormalTruncatedJumplessMeanOne`
  is `MeanOne(Jumpless(Truncated(LogNormal(…))))`. The heads and their fields are unchanged, and no hash changes.
- **The generator** checks that a composition calls only the format's spellings, with the arguments their forms give,
  and that an operator's written forms name only its arguments.
- **Four tests:** each composition is its family's own measure at every sample point; under `MeanOne` the scale of the
  argument cancels; each parameter-file head is its composition read from the inside out; a composition that calls an
  unknown spelling, an unknown argument or too few is refused. Nine deliberate errors in the new rows were each caught.
- **The test of Bellman's spellings** accepts either way Bellman reports a name it does not know: at the pinned commit
  it calibrates the declaration, and later versions mark its definition unresolved.
- **Not in this draft:** names for the other families, which wait on the survey of what most packages call them.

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
