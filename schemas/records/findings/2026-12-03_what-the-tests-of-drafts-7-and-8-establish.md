# What the tests of drafts 7 and 8 establish

Drafts 7 and 8 of the ontology of probability distributions, merged on 2026-12-03 as #44 [pd-draft-7] (e3bc859) and
#45 [pd-multivariate] (8048ab0). The commands are in the first lines of `test_ontology.py` and
`test_bellman_reads.py`, in `ontologies/probability-distributions/` on the fork's main. Both run in the fork's CI.

## The test that Bellman reads the stage-file forms

Run against Bellman's public package, econ-ark/bellman, installed from its commit
d0aef6bb2abd8c2b049a55926fbf2b2b1e25d3cb of 2026-11-18, under Python 3.12. The package installs alone.

**What it establishes, at that commit:**
- Each of the 23 stage-file forms the table records has its name in Bellman's table of families, and the table
  admits the form's number of arguments.
- 117 declarations, written from the forms at up to eight sample points of each chart, elaborate and calibrate in the
  package's own two-node example stage.
- Both chain spellings are read with a third argument, a state of the example stage standing for the previous point.
- A name Bellman does not know, the misspelling `LogNormel`, also elaborates and calibrates. That is why the test
  checks the table.
- `Invariant` is not in Bellman's table, which is why the ontology records no stage-file form for the stationary
  distribution.
- Three deliberate errors were each caught: a name Bellman lacks, a fourth argument on a chain, and a uniform's
  endpoints swapped, which Bellman refuses at calibration.

**What it does not establish:**
- That Bellman gives a form the law the ontology states for it. The test asks whether Bellman reads a declaration,
  not what measure it builds from it.
- Anything about a later commit of Bellman, or its development version.
- That a stage file with the third argument takes the row the ontology's formula names. That the argument is the
  previous point's value, and not its position, is read from Bellman's reference page and its public stage files.

The last two assertions fail by design when Bellman gains a refusal of unknown names or a spelling for the stationary
distribution. They are there so that a move of the pin is noticed. Since the owner's word of 2026-12-03 at
15:56:50 the pin is not moved before the ontology's design is settled
([the memory](../memory/feedback_bellman-kept-in-step.md)), so both keep passing at d0aef6b. Since his word of 16:17:50 Bellman is kept in step, and the pin moves once
Bellman's change is public.

## The tests of the laws on ℝⁿ

24 tests pass at draft 8, 17 at draft 6 and 18 at draft 7.

**What they establish:**
- The density stated for the standard normal on ℝⁿ integrates to one in two dimensions, by the tensor product of the
  rule on the line over ±12 in each entry.
- At four sample points of each family in two dimensions, carried through the maps the operators' rows state:
  - the mean and the covariance are the ones the family states;
  - each coordinate stated as an expectation equals that expectation, for all three charts of the multivariate
    normal, the Cholesky factor and the precision matrix among them;
  - each entry's first four moments are those of the family on the line that the marginals name, at the point they
    give, and that family's coordinates mean what they say under the entry's law;
  - under a diagonal covariance matrix a mixed moment is the product of the entries' moments.
- The conversions between the three charts round-trip in two and three dimensions.
- The map an operator on ℝⁿ states gives, at many points at once, what it gives at each.
- Ten deliberate errors in the new rows were each caught, nine by a test and one by the generator: the density's
  constant; the lognormal's covariance and mean; a marginal's standard deviation; the precision chart's and the
  Cholesky chart's conversions and the latter's label; the affine map; the construction's scale; and the meaning of
  the lognormal's covariance matrix.

**What they do not establish:**
- Anything by integration in three dimensions or more.
- That an entry's law is the family on the line beyond its first four moments.
- Independence under a diagonal covariance matrix beyond mixed moments of orders one and two.
- Anything about a singular covariance matrix, which is outside both families.

The agreement is to a relative tolerance of 1e-12, as for the laws on the line.

## The other suites

Unchanged by both drafts: the ontology of buffer-stock models' 43 tests and the core's 125.
