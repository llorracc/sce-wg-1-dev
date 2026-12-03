# Plan: the multivariate normal and lognormal in the ontology of probability distributions

**Status: DONE**, 2026-12-03 at 12:19:52 EST: merged as
[#45 [pd-multivariate]](https://github.com/llorracc/sce-wg-1-dev/pull/45) (8048ab0), draft 8 of the ontology. Put to
the owner at about 11:07, taken at 11:14:43, built by 11:28, and merged on his word of 12:05:15
([the rulings](../rulings/2026-12-03_the-rename-first-and-four-repositories-in-step.md)).
- **The approach is his, of 2026-12-02 at 16:22:24 and 16:24:11:** extend the ontology properly to draws in ℝⁿ, rather
  than record the two families without a measure, or wait. He asked for a plan
  ([the rulings](../rulings/2026-12-02_the-probability-ontology-harmonized.md)). The memorial of that afternoon
  interrupted it.
- **Built on a branch of its own,** from main at draft 6, and then merged onto the chain forms' draft 7, so that it
  landed as draft 8, the number [the joint plan](2026-12-02_harmonize-probability-distributions.md) gave it.

## What was built, against the plan

- **As planned:** the standard normal on ℝⁿ as a measure with a `dimension`; the affine map on ℝⁿ; the two families,
  with the mean vector and the covariance matrix as canonical charts; the covariance as a property; the domain of
  symmetric positive-definite matrices; no written form; the tests in two dimensions; the matrix functions of the
  formula syntax.
- **The survey was already there.** The survey of package practice has listed the multivariate normal by its mean
  vector and covariance matrix since draft 5, which this plan overlooked. What the build added is the constructors by
  a Cholesky factor and by the precision matrix.
- **Beyond the plan,** put to the owner with the built draft and kept on his word:
  - two more charts of the multivariate normal, by the Cholesky factor and by the precision matrix, which several
    packages construct it with and ProbOnto records;
  - marginals as data: a family on ℝⁿ names the family on the line, and its chart, that write each entry's law, with
    an operator for the projection onto an entry;
  - `sum` of a matrix as the sum of its rows, a matrix being a vector of its rows. No formula of the source summed a
    matrix.
- **Left out, each for a later draft if it is wanted:**
  - a support for a law on ℝⁿ, the support property being an interval's;
  - a singular covariance matrix, and the boundary it would make;
  - integration in three dimensions and more, where the tensor rule is too large; conversions are tested there;
  - written forms, which wait on Bellman's names and on a joint law in the parameter files.

What the tests establish is in [the finding](../findings/2026-12-03_what-the-tests-of-drafts-7-and-8-establish.md).

## What the ontology lacks today

Found when the planning began on 2026-12-02:
- the formulas' syntax has no matrix product;
- a measure's support is an interval;
- the properties are scalar;
- the tests' quadrature is one-dimensional.

## The design as proposed

- **A survey first:** how packages construct the multivariate normal, added to the survey of package practice
  (`practice.md`). Under draft 5's rule it fixes the canonical chart. The mean vector and the covariance matrix are
  expected; the survey decides.
- **A measure:** the standard normal on ℝⁿ, the product of n standard normals, with its dimension stated.
- **The affine map, extended:** a vector location a and an invertible matrix scale B, z ↦ a + B·z. The scalar
  operator the ontology has today is the case n = 1.
- **The multivariate normal:** the standard normal on ℝⁿ under that map. The law depends on B only through
  Σ = B·Bᵀ, so its chart is in (μ, Σ) and B is any square root of Σ.
- **The multivariate lognormal:** the multivariate normal under the exponential taken component by component. Its
  chart is the mean vector and the covariance matrix of the logs.
- **Properties:** the mean as a vector, and a new property, the covariance.
  - The normal's are μ and Σ.
  - The lognormal's mean is exp(μᵢ + Σᵢᵢ/2), and its covariance exp(μᵢ + μⱼ + (Σᵢᵢ + Σⱼⱼ)/2)·(exp(Σᵢⱼ) − 1).
- **A domain:** the symmetric positive-definite matrices. A singular covariance is left out for now: such a law has
  no density on ℝⁿ.
- **Marginals:** each component's law is the univariate normal, or lognormal, the ontology already has. Tested.
- **Tests:** means and covariances by two-dimensional quadrature; each marginal against its univariate family; a
  diagonal covariance against the product of the univariate laws.
- **No written forms yet:**
  - Bellman's stage files accept a joint `LogNormal((…), Σ)` today, undocumented and with its covariance unchecked
    ([the finding](../findings/2026-12-02_how-packages-construct-the-families.md)), and Bellman's names for the joint
    families are undecided;
  - the parameter files have no joint law. Adding one to the shock-laws format would be a proposal of its own.

**The main cost** is the generator's formula language, which has to learn vectors' and matrices' products, transposes
and diagonals before any of this can be stated or checked.

## What it changes elsewhere

- **The core:** nothing. No parameter-file law is added, so no version and no hash moves.
- **The buffer-stock repository:** it retakes its copy of the ontology. No run of record is needed, since the copy
  enters no parameter file's hash and no solve.
- **Bellman:** nothing until its names are decided. The ontology records a spelling only once Bellman reads it.
- **Identifiers:** new ones for the measure, the two families, their charts and the covariance property. None is
  renumbered.

## The decisions asked of the owner

Taken together at 11:14:43, by his word to pursue the plan.
- **The design as proposed.**
- **The canonical chart from the survey,** shown to him first if it is not the mean and the covariance.
- **The built draft shown to him before it is pushed,** since it is larger than a draft of written forms.
