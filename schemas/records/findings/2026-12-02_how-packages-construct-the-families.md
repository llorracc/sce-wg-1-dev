# How packages construct the families, what STATO and Wikidata hold, and what Bellman accepts

Checked on 2026-12-02, for draft 5 of the ontology of probability distributions. Public facts only.

## The survey of package practice

The survey is
[`practice.md`](https://github.com/llorracc/sce-wg-1-dev/blob/b8f25bc/ontologies/probability-distributions/practice.md)
in the ontology's folder, at b8f25bc. It covers twelve core packages (SciPy, NumPy, PyTorch, TensorFlow Probability,
PyMC, NumPyro, Distributions.jl, R, Stan, MATLAB, the Wolfram Language and HARK) and, where they bear, SymPy, OpenTURNS,
chaospy, dolo, C++ and Boost. Each row was read in the package's own documentation or source, as text. MATLAB's pages
refuse plain downloads, so they were read through a tool that quoted their syntax lines. Where a MATLAB page is silent,
GNU Octave's MATLAB-compatible statistics package, at d27286c7d5, is cited as Octave's reading.

What it establishes, for the rule that a canonical chart is the arguments most packages construct the family with:
- **The normal:** the standard deviation is the scale in all 18 packages. dolo alone puts it first.
- **The lognormal:** the mean and the standard deviation of ln X in all 18. SciPy's older class carries the mean as
  `scale = exp(μ)`.
- **Truncation:**
  - bounds in the draw's units in 17 of the 20 constructors and operators checked;
  - in standard deviations in 2, SciPy's older `truncnorm` and HARK's `LogNormalTruncated`;
  - unstated in MATLAB's documentation, and in the draw's units in Octave's code.
  - A truncated lognormal: dedicated in HARK and EnvStats; by a generic operator in SciPy, PyMC, Distributions.jl, R
    distributional, Stan, Wolfram and dolo; in none of NumPy, PyTorch, TFP or NumPyro.
- **The uniform:** endpoints in 19 of 20 constructors; SciPy's older `uniform` takes the lower endpoint and the width.
- **The Gumbel:**
  - the law of a maximum in 11 of the 12 packages that name it so; Wolfram's `GumbelDistribution` is the minimum, and
    so are MATLAB's `ExtremeValue` and Octave's density;
  - location then scale in 14 of 16.
- **Finite discrete laws:** values then probabilities in 8 of 11. HARK, R distributional and Wolfram's
  `EmpiricalDistribution` give the probabilities first.
- **Markov chains:** the matrix then the states in 4 of the 6 constructors that take state values.
- **The multivariate normal:** the mean vector and the covariance matrix in 15 of 16; dolo puts the covariance first. A
  named multivariate lognormal in Distributions.jl, Wolfram, HARK and chaospy, by the mean and covariance of log X.

Corrections the recheck made to the first survey:
- dolo's order;
- SciPy's `rv_discrete` documented for integer points;
- MATLAB's units unstated;
- NumPyro's truncation limited to normal-like bases;
- EnvStats's truncated lognormal in the draw's units;
- the names R and Boost give the lognormal's parameters;
- Distributions.jl's `NormalCanon` taking η = μ/σ², not the mean.

What it does not establish:
- the packages not opened: ProbOnto, PharmML, UncertML, SBML, OpenMath, Dynare and sequence-jacobian;
- OpenTURNS's generic truncation;
- the meaning of chaospy's `MvNormal` covariance argument.

Every family's canonical chart met the rule, so draft 5 moved none.

## STATO and Wikidata

- **STATO,** the statistical methods ontology of the OBO Foundry, read through EBI's OLS4 at its release of 2026-04-20
  (1,053 terms).
  - It has 42 distribution classes, of which the normal (STATO_0000227), the lognormal (STATO_0000438), the Bernoulli
    (STATO_0000262) and the mixture (STATO_0000334) are among this ontology's families and operators.
  - It has no uniform, truncation, point mass, Gumbel, categorical law or Markov chain.
  - Its definitions are prose: the normal's points to MathWorld, and the lognormal's is Wikipedia's text with its markup
    left in.
  - Its parameters are generic location, scale and shape classes, so it has no parameterizations.
- **Wikidata,** read through its public interface. The normal's item (Q133871) carries:
  - about fifty identifiers in other catalogs;
  - links to 76 Wikipedias;
  - its formulas as text.
  It is a knowledge graph open to anyone's edits, not an ontology with enforced axioms.
- **Draft 5 links to both and adopts neither.** Their links sit on families and operators, ProbOnto's on charts.

## What Bellman accepts

A probe that uses only the public package's interface was run against econ-ark/bellman at d0aef6b (2026-11-18). It
reproduced the result of Bellman's session.
- All 16 Bellman-SYM spellings the ontology records are in Bellman's table and elaborate and calibrate.
- A name the table lacks, such as `Normal(0, 2)` or the misspelled `LogNormel(0, 1)`, also elaborates and calibrates
  without a word. Bellman's session reports that it is refused only later, when the forward measures are built.
- `MarkovChain(P, points, state)`, with the state whose row is taken, is accepted and documented.
- A joint `(Ψ, θ) ~ LogNormal((…), Σ)` is accepted but not documented, and its covariance is not checked.

What it does not establish: anything about Bellman's development version, which was not run here.
