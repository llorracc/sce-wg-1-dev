# How packages construct the families: a survey of practice

The [rule for canonical charts](README.md#canonical-charts) takes a family's canonical chart from the arguments most
numerical packages construct it with, a generic operator applied to a base law counting. This page is the evidence a
family's `canonical_basis` points to. Each row was checked on 2026-12-02 against the package's own documentation or
source, at the address given. MathWorks refuses plain downloads, so MATLAB's pages were read through a fetching tool
that quoted their syntax lines, and where a MATLAB page is silent, GNU Octave's MATLAB-compatible statistics package is
cited, as Octave's reading; every other page or source file was read as text. Where a page states a version, it is
given. The multivariate normal's other constructors were read on 2026-12-03, in each package's source at the tag of its
version and in Stan's functions reference. The sections on the exponential of a distribution, on the point mass, on a
constant times a distribution, on the Bernoulli and on a chain's stationary distribution, and each paragraph headed
"Names", were read on 2026-12-03, for the
names the ontology's own spellings take: in each package's source at the tag of its version or on its reference page,
with SciPy 1.18.1 and SymPy 1.14.0 run. "Not found" there means not found in the file or page named.

The surveyed packages: SciPy 1.18.0, NumPy 2.5, PyTorch 2.15, TensorFlow Probability (TFP) 0.25.0, PyMC 6.4.0,
NumPyro 0.22.0, Distributions.jl 0.25.136, R (stats, and the CRAN packages named), Stan 2.40, MATLAB R2026b, the
Wolfram Language, and econ-ark/HARK's `main` at c9f3988047; with SymPy 1.14.0, OpenTURNS 1.28, chaospy, dolo, the C++
standard library and Boost.Math where they bear on a question.

## The normal

| package | constructor | the second parameter | source |
|---|---|---|---|
| SciPy | `norm(loc, scale)`; `Normal(mu, sigma)` | the standard deviation | [norm](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.norm.html), [Normal](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.Normal.html) |
| NumPy | `Generator.normal(loc, scale)` | the standard deviation | [normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.normal.html) |
| PyTorch | `Normal(loc, scale)` | the standard deviation | [distributions](https://docs.pytorch.org/docs/2.15/distributions.html) |
| TFP | `Normal(loc, scale)` | the standard deviation | [Normal](https://www.tensorflow.org/probability/api_docs/python/tfp/distributions/Normal) |
| PyMC | `Normal(mu, sigma)`, or `tau`, the precision | the standard deviation | [Normal](https://www.pymc.io/projects/docs/en/stable/api/distributions/generated/pymc.Normal.html) |
| NumPyro | `Normal(loc, scale)` | the standard deviation | [distributions](https://num.pyro.ai/en/stable/distributions.html) |
| Distributions.jl | `Normal(μ, σ)`; `NormalCanon(η, λ)` with η = μ/σ² and λ the precision | the standard deviation | [univariate](https://juliastats.org/Distributions.jl/stable/univariate/) |
| R | `dnorm(x, mean, sd)`; distributional's `dist_normal(mu, sigma)` | the standard deviation | [Normal](https://stat.ethz.ch/R-manual/R-patched/library/stats/html/Normal.html) |
| Stan | `normal(mu, sigma)` | the standard deviation | [functions reference](https://mc-stan.org/docs/functions-reference/unbounded_continuous_distributions.html) |
| MATLAB | `makedist('Normal','mu',mu,'sigma',sigma)` | the standard deviation | [makedist](https://www.mathworks.com/help/stats/makedist.html) |
| Wolfram | `NormalDistribution[μ, σ]` | the standard deviation | [NormalDistribution](https://reference.wolfram.com/language/ref/NormalDistribution.html) |
| HARK | `Normal(mu, sigma)` | the standard deviation | [continuous.py](https://github.com/econ-ark/HARK/blob/c9f3988047/HARK/distributions/continuous.py) |

Also by the mean and the standard deviation: SymPy's `Normal(name, mean, std)`, OpenTURNS's `Normal(mu, sigma)`, C++'s
`std::normal_distribution(mean, stddev)`, Boost's `normal_distribution(mean, sd)`, and dolo's `UNormal(σ, μ)`, which
puts the standard deviation first. The variance is no package's default; the precision is a named alternative only.

## The lognormal

Every package surveyed takes the mean and the standard deviation of ln X: NumPy's `lognormal(mean, sigma)`, PyTorch's
and TFP's and NumPyro's `LogNormal(loc, scale)`, PyMC's `LogNormal(mu, sigma)`, Distributions.jl's `LogNormal(μ, σ)`,
R's `dlnorm(x, meanlog, sdlog)`, Stan's `lognormal(mu, sigma)`, MATLAB's `makedist('Lognormal','mu',mu,'sigma',sigma)`,
Wolfram's `LogNormalDistribution[μ, σ]`, and HARK's `LogNormal(mu, sigma)`. SciPy's `lognorm(s, loc, scale)` takes σ
as its shape `s` and the mean of ln X as `scale = exp(μ)`, `loc` being a shift; its newer route is
`exp(Normal(mu, sigma))`. Sources: [lognorm](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.lognorm.html),
[NumPy](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.lognormal.html),
[PyMC](https://www.pymc.io/projects/docs/en/stable/api/distributions/generated/pymc.LogNormal.html),
[R](https://stat.ethz.ch/R-manual/R-patched/library/stats/html/Lognormal.html),
[Wolfram](https://reference.wolfram.com/language/ref/LogNormalDistribution.html), and the pages of the normal above.

## Truncation

Bounds in the draw's units, by a constructor of its own:

| package | constructor | source |
|---|---|---|
| TFP | `TruncatedNormal(loc, scale, low, high)` | [TruncatedNormal](https://www.tensorflow.org/probability/api_docs/python/tfp/distributions/TruncatedNormal) |
| PyMC | `TruncatedNormal(mu, sigma, lower, upper)` | [TruncatedNormal](https://www.pymc.io/projects/docs/en/stable/api/distributions/generated/pymc.TruncatedNormal.html) |
| NumPyro | `TruncatedNormal(loc, scale, low, high)` | [truncated.py](https://github.com/pyro-ppl/numpyro/blob/master/numpyro/distributions/truncated.py) |
| R | truncnorm's `dtruncnorm(x, a, b, mean, sd)`; extraDistr's `dtnorm(x, mean, sd, a, b)`; EnvStats's `dnormTrunc(x, mean, sd, min, max)` | [truncnorm](https://search.r-project.org/CRAN/refmans/truncnorm/html/dtruncnorm.html) |
| R, the lognormal | EnvStats's `dlnormTrunc(x, meanlog, sdlog, min, max)` | [LognormalTrunc](https://search.r-project.org/CRAN/refmans/EnvStats/html/LognormalTrunc.html) |
| OpenTURNS | `TruncatedNormal(mu, sigma, a, b)` | [TruncatedNormal](https://openturns.github.io/openturns/latest/user_manual/_generated/openturns.TruncatedNormal.html) |
| chaospy | `TruncNormal(lower, upper, mu, sigma)` | [trunc_normal.py](https://github.com/jonathf/chaospy/blob/master/chaospy/distributions/collection/trunc_normal.py) |

Bounds in the draw's units, by truncating any base law, a lognormal included:

| package | operator | source |
|---|---|---|
| SciPy | `truncate(X, lb, ub)`, so `truncate(exp(Normal(mu, sigma)), lb, ub)` | [truncate](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.truncate.html) |
| PyMC | `Truncated(dist, lower, upper)` | [Truncated](https://www.pymc.io/projects/docs/en/stable/api/distributions/truncated.html) |
| Distributions.jl | `truncated(d0, lower, upper)` | [truncate](https://juliastats.org/Distributions.jl/stable/truncate/) |
| R | distributional's `dist_truncated(dist, lower, upper)` | [dist_truncated](https://pkg.mitchelloharawild.com/distributional/reference/dist_truncated.html) |
| Stan | `y ~ lognormal(mu, sigma) T[L, U];` | [statements](https://mc-stan.org/docs/reference-manual/statements.html) |
| Wolfram | `TruncatedDistribution[{xmin, xmax}, dist]` | [TruncatedDistribution](https://reference.wolfram.com/language/ref/TruncatedDistribution.html) |
| dolo | `Truncation(dist, lb, ub)` | [distribution.py](https://github.com/EconForge/dolo.py/blob/master/src/dolo/numeric/distribution.py) |

NumPyro's `TruncatedDistribution(base_dist, low, high)`, in the draw's units, admits only normal-like bases, so it has
no truncated lognormal. MATLAB's
`truncate(pd, lower, upper)` applies to its normal and lognormal objects, but its page does not state the bounds' units.
GNU Octave's statistics package, which reimplements MATLAB's distribution objects behind the same interface, takes them
in the draw's units: its normal and lognormal objects set the density to zero outside [lower, upper] and divide by the
distribution function's difference there
([NormalDistribution.m](https://github.com/gnu-octave/statistics/blob/d27286c7d5/inst/Distribution_Classes/%2Bprob/NormalDistribution.m),
[LognormalDistribution.m](https://github.com/gnu-octave/statistics/blob/d27286c7d5/inst/Distribution_Classes/%2Bprob/LognormalDistribution.m)).
That is Octave's reading of the interface, not MATLAB's documentation.

Bounds in standard deviations: SciPy's older `truncnorm(a, b, loc, scale)`, "truncated at a and b standard deviations
from loc" ([truncnorm](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.truncnorm.html)), and HARK's
`LogNormalTruncated(mu, sigma, bot, top)`, in standard deviations of ln X
([continuous.py](https://github.com/econ-ark/HARK/blob/c9f3988047/HARK/distributions/continuous.py)).

So the bounds are in the draw's units in 17 of the 20 constructors and operators checked, in standard deviations in
2, and unstated in 1. NumPy, PyTorch and TFP have no truncated lognormal by any route.

## The jumpless truncated lognormal

HARK's `LogNormalTruncatedJumpless(mu, sigma, bot, top)`, with its mean-one form
`LogNormalTruncatedJumplessMeanOne(sigma, bot, top)` and that form's `from_sd_log(sd_log, bot, top)`, is the only
constructor of the family found
([continuous.py](https://github.com/econ-ark/HARK/blob/f1fda94db0/HARK/distributions/continuous.py)). Its bounds are in
standard deviations of the normal from its center: `bot` below it, and `top` above it or none. With no upper bound the
density is the normal's less its reflection in `bot`. With one, since HARK's pull request #1915 [two-sided-jumpless],
merged on 2026-12-05, it is the normal's less its reflections in both bounds, each reflected again in the other bound
(the method of images): the distribution at time one of a Brownian motion from zero that has touched neither bound. HARK refuses
bounds that leave that motion a probability below 10⁻⁶ of staying between them, below which a float keeps fewer than
about ten digits of the sum of images. Folding, as in NumPyro's `FoldedDistribution` and SciPy's `foldnorm`, and
censoring, as in Distributions.jl's `censored` and PyMC's `Censored`, are different constructions.

## The equiprobable discretization

HARK's `discretize(N, method="equiprobable")` divides a distribution into N intervals of equal probability and gives
each its mean, the conditional mean
([continuous.py](https://github.com/econ-ark/HARK/blob/f1fda94db0/HARK/distributions/continuous.py)), with options for
points in the tails (`tail_N`) and points of zero probability at the ends (`endpoints`). dolo's
`discretize(to="iid", N=5, method="equiprobable", mass_point="median")` has the same name and the same intervals but
gives each a quantile: by default its median, or else its left end, its middle or its right end (dolo 0.4.9.15,
`dolo/numeric/distribution.py`). QuantEcon has no equiprobable discretization: it approximates a normal or lognormal
by Gauss–Hermite quadrature (`qnwnorm`, `qnwlogn`) and an autoregressive process by Tauchen's and Rouwenhorst's
chains (`tauchen`, `rouwenhorst`), and its `qnwequi` gives equidistributed sequences, another construction
(quantecon 0.13.1). So the method is called equiprobable in both packages that have it, and the point for an interval
is its mean in one, HARK, and a quantile in the other, dolo. The working group's four adapters give each interval its
mean, as HARK does.

## The uniform

By its endpoints: SciPy's newer `Uniform(a, b)`, NumPy's `uniform(low, high)`, PyTorch's, TFP's and NumPyro's
`Uniform(low, high)`, PyMC's `Uniform(lower, upper)`, Distributions.jl's `Uniform(a, b)`, R's `dunif(x, min, max)`,
Stan's `uniform(alpha, beta)`, MATLAB's `makedist('Uniform','Lower',a,'Upper',b)`, Wolfram's
`UniformDistribution[{min, max}]` and HARK's `Uniform(bot, top)`; so in 19 of the 20 constructors checked. SciPy's
older `uniform(loc, scale)` takes the lower endpoint and the width
([uniform](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.uniform.html),
[Uniform](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.Uniform.html)).

## The Gumbel

As the law of a maximum, by its location and then its scale: NumPy's `gumbel(loc, scale)`, PyTorch's, TFP's and
NumPyro's `Gumbel(loc, scale)`, PyMC's `Gumbel(mu, beta)`, Distributions.jl's `Gumbel(μ, θ)`, extraDistr's
`dgumbel(x, mu, sigma)`, Stan's `gumbel(mu, beta)`, SciPy's `gumbel_r(loc, scale)`, Wolfram's
`ExtremeValueDistribution[α, β]`, C++'s `extreme_value_distribution(a, b)` and Boost's. As the law of a minimum:
Wolfram's `GumbelDistribution[α, β]`, MATLAB's `'ExtremeValue'` and SciPy's `gumbel_l`. SymPy and OpenTURNS take the
scale first. R's stats and HARK have none
([Distributions.jl](https://juliastats.org/Distributions.jl/stable/univariate/),
[Wolfram](https://reference.wolfram.com/language/ref/GumbelDistribution.html),
[MATLAB](https://www.mathworks.com/help/stats/extreme-value-distribution.html)).

**Names.** Of the 12 constructors that state it as the distribution of a maximum, 9 call it Gumbel: NumPy, PyTorch, TFP,
NumPyro, PyMC, Distributions.jl, extraDistr, Stan and SciPy (`gumbel_r`). The other 3 call it an extreme value:
Wolfram's `ExtremeValueDistribution`, C++'s `extreme_value_distribution` and Boost's.

## Finite discrete laws

On real points, by the points and their probabilities: TFP's `FiniteDiscrete(outcomes, probs)`, Distributions.jl's
`DiscreteNonParametric(xs, ps)`, SymPy's `FiniteRV`, dolo's `FiniteDistribution(points, weights)`, and the samplers
NumPy's `choice(a, p)`, R's `sample(x, prob)` and MATLAB's `randsample(population, k, true, w)`. SciPy's
`rv_discrete(values=(xk, pk))` is documented for integer points. By the probabilities first: HARK's
`DiscreteDistribution(pmv, atoms)`, R distributional's `dist_categorical(prob, outcomes)`, and Wolfram's
`EmpiricalDistribution[{w…} -> {x…}]`
([FiniteDiscrete](https://www.tensorflow.org/probability/api_docs/python/tfp/distributions/FiniteDiscrete),
[discrete.py](https://github.com/econ-ark/HARK/blob/c9f3988047/HARK/distributions/discrete.py)).

On labels, by the labels' probabilities: PyTorch's and NumPyro's `Categorical(probs)`, PyMC's `Categorical(p)`, Stan's
`categorical(theta)`, extraDistr's `dcat(x, prob)` and C++'s `discrete_distribution`.

**Names.** On labels, `Categorical` is the name in 4 of the 6: PyTorch, NumPyro, PyMC and Stan. extraDistr says
`dcat` and C++ `discrete_distribution`.

**Names.** The eight constructors on real points have eight names: `FiniteDiscrete`, `DiscreteNonParametric`,
`FiniteRV`, `FiniteDistribution`, `rv_discrete`, `DiscreteDistribution`, `dist_categorical` and
`EmpiricalDistribution`. "Discrete" is in four of them and "finite" in three; only TFP's has both. The points come
before the probabilities in five and after them in three.

## Markov chains

By the transition matrix and the states' values: QuantEcon's `MarkovChain(P, state_values)` in Python and in Julia,
MATLAB's `dtmc(P, 'StateNames', …)` and dolo's `MarkovChain(transitions, values)`. By the states first: SymPy's
`DiscreteMarkovChain` and R's markovchain. By the matrix alone: pymc-extras's `DiscreteMarkovChain(P)`, HARK's
`MarkovProcess(transition_matrix)` and Stan's `hmm_marginal`. TFP and Wolfram lead with the initial law
([QuantEcon.py](https://github.com/QuantEcon/QuantEcon.py/blob/main/quantecon/markov/core.py),
[dtmc](https://www.mathworks.com/help/econ/dtmc.html),
[DiscreteMarkovProcess](https://reference.wolfram.com/language/ref/DiscreteMarkovProcess.html)).

**Names.** No name has a majority of the 11 packages above. `MarkovChain` is the name in 5: QuantEcon's in Python and
in Julia, dolo's, TFP's, and R's markovchain. `DiscreteMarkovChain` is the name in 2, SymPy's and pymc-extras's. The
other 4 are MATLAB's `dtmc`, HARK's `MarkovProcess`, Stan's `hmm_marginal` and Wolfram's `DiscreteMarkovProcess`. The
owner took `MarkovChain` on 2026-12-04.

## Mixtures

By the weights and the components: TFP's `Mixture(cat, components)`, PyTorch's `MixtureSameFamily`, PyMC's
`Mixture(w, comp_dists)`, NumPyro's `Mixture`, Wolfram's `MixtureDistribution[{w…}, {dist…}]`, Stan's `log_mix`,
dolo's `Mixture` and HARK's internal `_Mixture(weights, components)`; with the components first: SciPy's
`Mixture(components, weights=…)`, Distributions.jl's `MixtureModel(components, prior)`, R distributional's
`dist_mixture(…, weights=…)`, MATLAB's `gmdistribution(mu, sigma, p)` and OpenTURNS's `Mixture(collDist, weights)`.
No package names a mixture of lognormals or of truncated lognormals
([Mixture](https://www.pymc.io/projects/docs/en/stable/api/distributions/generated/pymc.Mixture.html),
[MixtureModel](https://juliastats.org/Distributions.jl/stable/mixture/)).

**Names.** `Mixture` is the name in seven of the thirteen: TFP, PyMC, NumPyro, dolo, SciPy and OpenTURNS, and HARK's
internal `_Mixture`. The other six say `MixtureSameFamily`, `MixtureModel`, `dist_mixture`, `MixtureDistribution`, `gmdistribution` and
`log_mix`. All thirteen take the weights apart from the components, eight of them the weights first; none pairs a
weight with its component, as a Bellman-SYM stage file does.

## Quantile tables

By the values and the probabilities there: R distributional's `dist_quantile(x, quantile)` and MATLAB's
`makedist('PiecewiseLinear', 'x', x, 'Fx', Fx)`; C++'s `piecewise_constant_distribution` takes interval boundaries and
weights, and SciPy's `rv_histogram((contents, edges), density=False)` the increments first
([dist_quantile](https://pkg.mitchelloharawild.com/distributional/reference/dist_quantile.html),
[PiecewiseLinear](https://www.mathworks.com/help/stats/prob.piecewiselineardistribution.html)).

**Names.** The four constructors have four names, `dist_quantile`, `PiecewiseLinear`, `piecewise_constant_distribution`
and `rv_histogram`; "piecewise" is in two of them, and no word in more. The two that take a table of values and
probabilities take the values first.

## The multivariate normal and lognormal
By the mean vector and the covariance matrix: SciPy's `multivariate_normal(mean, cov)`, NumPy's
`multivariate_normal(mean, cov)`, PyTorch's and NumPyro's `MultivariateNormal(loc, covariance_matrix=…)`, PyMC's
`MvNormal(mu, cov)`, Distributions.jl's `MvNormal(μ, Σ)`, R mvtnorm's `dmvnorm(x, mean, sigma)`, Stan's
`multi_normal(mu, Sigma)`, MATLAB's `mvnrnd(mu, Sigma)`, Wolfram's `MultinormalDistribution[μ, Σ]` and HARK's
`MultivariateNormal(mu, Sigma)`; dolo's `Normal(Σ, Μ)` puts the covariance first. TFP's
`MultivariateNormalFullCovariance(loc, covariance_matrix)` takes them too, and has been deprecated since 2019 in favor
of its Cholesky form.

Several packages also take a Cholesky factor of the covariance matrix, or the precision matrix:

| package | by a Cholesky factor | by the precision matrix | source |
|---|---|---|---|
| PyTorch | `MultivariateNormal(loc, scale_tril=L)`, L lower triangular with a positive diagonal | `MultivariateNormal(loc, precision_matrix=P)` | [multivariate_normal.py](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/distributions/multivariate_normal.py) |
| NumPyro | `MultivariateNormal(loc, scale_tril=L)` | `MultivariateNormal(loc, precision_matrix=P)` | [continuous.py](https://github.com/pyro-ppl/numpyro/blob/0.22.0/numpyro/distributions/continuous.py) |
| TFP | `MultivariateNormalTriL(loc, scale_tril)`, which the deprecation of its covariance form points to | | [mvn_tril.py](https://github.com/tensorflow/probability/blob/v0.25.0/tensorflow_probability/python/distributions/mvn_tril.py), [mvn_full_covariance.py](https://github.com/tensorflow/probability/blob/v0.25.0/tensorflow_probability/python/distributions/mvn_full_covariance.py) |
| PyMC | `MvNormal(mu, chol=L)`, L lower triangular unless `lower=False` | `MvNormal(mu, tau=P)` | [multivariate.py](https://github.com/pymc-devs/pymc/blob/v6.4.0/pymc/distributions/multivariate.py) |
| Stan | `multi_normal_cholesky(mu, L)`, the diagonal of L strictly positive | `multi_normal_prec(mu, Omega)` | [functions reference](https://mc-stan.org/docs/functions-reference/distributions_over_unbounded_vectors.html) |
| Distributions.jl | | `MvNormalCanon(h, J)`, with the precision J and the potential vector h = J·μ in place of the mean | [mvnormalcanon.jl](https://github.com/JuliaStats/Distributions.jl/blob/v0.25.136/src/multivariate/mvnormalcanon.jl) |

PyTorch and PyMC take exactly one of the three matrices. So the mean vector and the covariance matrix are the
canonical chart, and the Cholesky factor and the precision matrix are charts of their own.

A named multivariate lognormal, by the mean vector and the covariance matrix
of log X: Distributions.jl's `MvLogNormal`, Wolfram's `LogMultinormalDistribution[μ, Σ]`, HARK's
`MultivariateLogNormal(mu, Sigma)` and chaospy's `MvLogNormal(mu, sigma)`; PyTorch, TFP and NumPyro build it as the
exponential of a multivariate normal
([multivariate.py](https://github.com/econ-ark/HARK/blob/c9f3988047/HARK/distributions/multivariate.py),
[LogMultinormalDistribution](https://reference.wolfram.com/language/ref/LogMultinormalDistribution.html)).

**Names.** For the multivariate normal, the two words written out are the name in six of the thirteen:
`MultivariateNormal` in PyTorch, NumPyro and HARK, `multivariate_normal` in SciPy and NumPy, and TFP's
`MultivariateNormalFullCovariance`. `MvNormal` is PyMC's and Distributions.jl's; R's `dmvnorm` and MATLAB's `mvnrnd`
shorten it further; Stan says `multi_normal`, Wolfram `MultinormalDistribution` and dolo `Normal`. The four names of
the multivariate lognormal are `MvLogNormal` twice, `LogMultinormalDistribution` and `MultivariateLogNormal`.

## The point mass

The distribution of a draw that takes one value:

| package | constructor | source |
|---|---|---|
| Distributions.jl | `Dirac(x)` | [dirac.jl](https://github.com/JuliaStats/Distributions.jl/blob/v0.25.136/src/univariate/discrete/dirac.jl) |
| OpenTURNS | `Dirac(x)` | [Dirac](https://openturns.github.io/openturns/latest/user_manual/_generated/openturns.Dirac.html) |
| PyMC | `DiracDelta(c)` | [distribution.py](https://github.com/pymc-devs/pymc/blob/v6.4.0/pymc/distributions/distribution.py) |
| NumPyro | `Delta(v)` | [distribution.py](https://github.com/pyro-ppl/numpyro/blob/0.22.0/numpyro/distributions/distribution.py) |
| TFP | `Deterministic(loc)` | [deterministic.py](https://github.com/tensorflow/probability/blob/v0.25.0/tensorflow_probability/python/distributions/deterministic.py) |
| R | distributional's `dist_degenerate(x)` | [dist_degenerate.R](https://github.com/mitchelloharawild/distributional/blob/master/R/dist_degenerate.R) |
| dolo | `ConstantProcess(μ)` | [processes.py](https://github.com/EconForge/dolo.py/blob/master/src/dolo/numeric/processes.py) |

So seven of the nineteen packages read name it, and no name has a majority of the seven: "Dirac" is in three, "delta"
in two, and "deterministic", "degenerate" and "constant" in one each. HARK has no point mass by itself; its
`PointMassAtInfimum(base, prb)` puts one at the lowest value of another distribution and scales the rest
([continuous.py](https://github.com/econ-ark/HARK/blob/c9f3988047/HARK/distributions/continuous.py)). Not found: in
SciPy's and SymPy's names, as run; in PyTorch's list of distributions
([__init__.py](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/distributions/__init__.py)); in Stan's
[functions index](https://mc-stan.org/docs/functions-reference/functions_index.html); on MATLAB's
[makedist](https://www.mathworks.com/help/stats/makedist.html) page; in Wolfram's guides to its
[discrete](https://reference.wolfram.com/language/guide/DiscreteUnivariateDistributions.html) and
[derived](https://reference.wolfram.com/language/guide/DerivedDistributions.html) distributions; in NumPy's
`Generator`, C++'s `<random>`, Boost.Math's list, chaospy's collection and extraDistr's exports.

## The exponential of a distribution

Read on 2026-12-03 in each package's documentation or source, or run. Nine have a way to write it, and all nine call
it exp:

| package | how | checked by |
|---|---|---|
| SciPy 1.18.1 | `stats.exp(X)` | run |
| SymPy 1.14.0 | `exp(X)`, the same `exp` as on a number | run |
| R distributional | `dist_transformed(d, exp, log)` | its reference page |
| Bijectors.jl | the function `exp` as the bijector | its documentation |
| Wolfram | `TransformedDistribution[Exp[u], …]` | its reference page |
| OpenTURNS | the method `exp()` | its reference page |
| TFP | `tfb.Exp()` | its reference page |
| PyTorch 2.15.0 | `ExpTransform()` | [transforms.py](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/distributions/transforms.py) |
| NumPyro 0.22.0 | `ExpTransform()` | [transforms.py](https://github.com/pyro-ppl/numpyro/blob/0.22.0/numpyro/distributions/transforms.py) |

So six write their language's own exponential function, applied to the distribution or passed with it, and three name
a transform. None is recorded as writing a capitalized `Exp(D)` of a distribution. PyMC's page did not load that day
and is not counted.

## A constant times a distribution, and a shift

| package | how c·X or a + b·X is written | source |
|---|---|---|
| SciPy | arithmetic on the random variable: `2.0 * X + 3.0`, a `ShiftedScaledDistribution` | run |
| SymPy | arithmetic on the random variable: `3 + 2*N` | run |
| Distributions.jl | arithmetic: `μ + σ * ρ`, an `AffineDistribution(μ, σ, ρ)`, also named `LocationScale`, whose own text recommends the arithmetic over the constructor | [locationscale.jl](https://github.com/JuliaStats/Distributions.jl/blob/v0.25.136/src/univariate/locationscale.jl) |
| R | distributional's arithmetic on a distribution, `Ops.dist_default`, giving a `dist_transformed` | [default.R](https://github.com/mitchelloharawild/distributional/blob/master/R/default.R) |
| chaospy | arithmetic: `chaospy.Uniform(0, 1)*4`, a `Multiply(Uniform(), 4)` | [multiply.py](https://github.com/jonathf/chaospy/blob/master/chaospy/distributions/operators/multiply.py) |
| Wolfram | an expression in a variable that stands for the draw: `TransformedDistribution[expr, x \[Distributed] dist]` | [TransformedDistribution](https://reference.wolfram.com/language/ref/TransformedDistribution.html) |
| PyTorch | a transform: `AffineTransform(loc, scale)` | [transforms.py](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/distributions/transforms.py) |
| NumPyro | a transform: `AffineTransform(loc, scale)` | [transforms.py](https://github.com/pyro-ppl/numpyro/blob/0.22.0/numpyro/distributions/transforms.py) |
| TFP | transforms: `Shift(shift)` and `Scale(scale)` | [bijectors](https://github.com/tensorflow/probability/blob/v0.25.0/tensorflow_probability/python/bijectors/__init__.py) |
| Stan | on a declared variable: `real<offset=O, multiplier=M>` | [types](https://mc-stan.org/docs/reference-manual/types.html) |
| HARK | a function: `scaled_law(law, scale)` | [utils.py](https://github.com/econ-ark/HARK/blob/c9f3988047/HARK/distributions/utils.py) |

So eleven have a way. Six write arithmetic: five on the distribution itself, and Wolfram in an expression. Three name a
transform, one an option of a declaration, one a function. Where the multiplier has a name it is "scale" in six of
the eleven (SciPy, Distributions.jl, PyTorch, NumPyro, TFP and HARK), and "multiplier" in Stan. Not found: in NumPy,
on MATLAB's `makedist` page, in C++, Boost.Math or dolo, in PyMC's list of distributions, or among the methods of
OpenTURNS's [Distribution](https://openturns.github.io/openturns/latest/user_manual/_generated/openturns.Distribution.html),
which lists `exp()`, `log()` and `abs()`.

**A distribution brought to a stated mean and standard deviation.** No package read has the operation: no name in the
sources above holds "standardiz". HARK states a result's numbers through a constructor instead, as
`LogNormalTruncatedMeanOne.from_sd_log(sd_log, bot, top)` and `LogNormal(mu, sigma, mean=None, std=None)` do.

## The Bernoulli

`Bernoulli` is the name in sixteen of the nineteen packages read: PyTorch, NumPyro, TFP, PyMC, Distributions.jl, HARK,
SymPy and OpenTURNS write `Bernoulli`; R distributional `dist_bernoulli` and extraDistr `dbern`; Stan and SciPy
`bernoulli`; Wolfram `BernoulliDistribution`; C++ `bernoulli_distribution`; Boost.Math a Bernoulli distribution; and
dolo `Bernouilli`, in its own spelling. NumPy's `Generator`, MATLAB's `makedist` page and chaospy's collection have a
binomial and no Bernoulli.

## The stationary distribution of a chain

Six packages compute it. Four call it the stationary distribution: QuantEcon's `MarkovChain.stationary_distributions`
([core.py](https://github.com/QuantEcon/QuantEcon.py/blob/main/quantecon/markov/core.py)), SymPy's
`DiscreteMarkovChain.stationary_distribution()`, as run, Wolfram's
[`StationaryDistribution[proc]`](https://reference.wolfram.com/language/ref/StationaryDistribution.html) and
OpenTURNS's `computeStationaryDistribution`
([DiscreteMarkovChain](https://openturns.github.io/openturns/latest/user_manual/_generated/openturns.DiscreteMarkovChain.html)).
MATLAB's [`asymptotics(mc)`](https://www.mathworks.com/help/econ/dtmc.asymptotics.html) "returns the stationary
distribution", and R's markovchain exports `steadyStates`. Not found: in HARK's `MarkovProcess`, in dolo's
`MarkovChain` or in TFP's `MarkovChain`.
