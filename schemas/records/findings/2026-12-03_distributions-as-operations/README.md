# Distributions written as operations: what was measured on 2026-12-03

Checks made while the owner settled how a distribution is written
([the rulings](../../rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md),
[the plan](../../plans/2026-12-03_distributions-as-operations.md)). Each script here was run again at 19:49 EST from
this folder, and its output is the `.txt` file of the same name.

**What they ran against.**
- The ontology of probability distributions at draft 9 as it stood on the fork's shared branch,
  `cdc/harmonize-probability-distributions`, at its local commit 1bace97. That commit was not pushed at this
  memorial, and the draft is to be revised; the scripts import `compose` from its test module.
- Bellman's public package, econ-ark/bellman at d0aef6bb2abd8c2b049a55926fbf2b2b1e25d3cb, installed from
  `packages/bellman`.

```bash
# from ontologies/probability-distributions on the shared branch
uv run --no-project --python 3.12 --with pyyaml --with jsonschema --with numpy --with pytest \
    python <this folder>/renormalization_check.py
uv run --no-project --python 3.12 --with pyyaml --with jsonschema --with numpy --with pytest \
    python <this folder>/standardized_shape_check.py
uv run --no-project --python 3.12 --with pyyaml --with jsonschema --with numpy --with pytest \
    --with "bellman @ git+https://github.com/econ-ark/bellman@d0aef6bb2abd8c2b049a55926fbf2b2b1e25d3cb#subdirectory=packages/bellman" \
    python <this folder>/existing_grammar_spellings.py
uv run --no-project --python 3.12 --with interegular \
    --with "bellman @ git+https://github.com/econ-ark/bellman@d0aef6bb2abd8c2b049a55926fbf2b2b1e25d3cb#subdirectory=packages/bellman" \
    python -I <this folder>/call_rule_experiment.py <a clone of econ-ark/bellman at that commit>
```

## A number that describes the result, read as an operation

`renormalization_check.py`. Take a composition on standard members, such as the standard lognormal truncated at
`bot` and `top` standard deviations, and move it within its orbit under z ↦ exp(a + b·ln z) until it has the stated
standard deviation of the logarithm and mean. The result was compared, by quadrature, with the ontology's own measure
at every sample point of the parameterization that states those numbers.

| parameterization | sample points that agree |
|---|---|
| lognormal with mean one, by the standard deviation of the logarithm | 3 |
| truncated lognormal with mean one, by that standard deviation after truncation and bounds in standard deviations | 15 |
| jumpless truncated lognormal with mean one | 9 |
| uniform with mean one, by its half-width | 3 |
| truncated lognormal mixture with mean one | 5 |
| lognormal mixture with mean one | 5 |

- No root was found for any of them: the conversions are the ontology's closed forms.
- A component given a mean c is the member with mean one, times c.
- With bounds in the draw's units the bounds move: written [0.5, 2], the result's support is about [0.83, 1.19].

## The same distributions, as operations written as calls

`standardized_shape_check.py`. exp(m + s·Standardized(Z)), Z the standard normal truncated, or truncated and thinned
by its reflection, then scaled to mean one where stated, agrees with the ontology's measure at 15, 9 and 5 sample
points of the truncated, the jumpless and the mixture's parameterizations. The paper's permanent shock, written
`MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))`, has mean 1.0 and a standard deviation of the
logarithm of 0.1.

The same shock by its inputs, from the ontology's conversion: the normal's scale before truncation
0.10136041976422071, and bounds in the draw's units 0.7341216370993559 and 1.3486201688530763. SciPy 1.18.1, run that
day, gives the same from `exp(c + s*truncate(Normal(), -3, 3))`: mean 1.0000000000000002, standard deviation of the
logarithm 0.10000000000000002, support [0.7341216370993559, 1.3486201688530763].

## What Bellman's grammar reads today

`existing_grammar_spellings.py`, with Bellman's own parser.

- **Refused by the parser:** named arguments and a call with no argument,
  `MeanOne(Truncated(LogNormal(), bot=-3, top=3), sd_log=0.1)`.
- **Parsed:** every spelling made of calls with arguments by position. The package elaborates and calibrates them as
  names it does not know, with no stated meaning: operations as calls with `exp` or `Exp`, the jumpless form, a
  mixture's component, arithmetic on a distribution, and `exp(N(0, 1))` alone.
- **Parsed, then refused at elaboration:** a lognormal with a third argument, since the package's `LogNormal` takes
  two; and pairs standing in for names, since a bare `bot` is a name the stage does not declare.

## Named arguments and an empty call in the rule for a call

`call_rule_experiment.py`, on a copy of the public grammar, parse only.

- The rule `identifier "(" expression ("," expression)* ")"` was replaced by a rule that also admits no argument and
  an argument written `name = expression`.
- Built with the package's own options and its strict check, the grammar as published and the changed one both give
  no parser-table conflict and no lexer collision.
- The forms with named arguments parse under the changed rule and are refused under the published one.
- All 229 `.bl` files of the public repository give the same tree under both.
- A named argument before a positional one, and a name written twice, parse, and would need a refusal after parsing.
- The line `x = f(a, b=2*c + 1)` is refused either way: an equation at file level is no item of a file.
- Bellman's session repeated the experiment on Bellman's development grammar at 18:01:40: the strict build passes,
  and of 390 `.bl` files 387 give the same tree and 3 are refused by both.

Counted in the public package by search, not by reading each place: 14 modules use the table of families; 24 build or
match a call; 4 places rebuild a call from another call's parts; 44 checks count a call's arguments and 88 places
read one by position. Its JSON encoding writes every field of a term, so a field added to a call enters every call's
encoding; 44 of the 59 JSON snapshots in its tests hold a call.

## How toolkits write the exponential of a distribution

Read in each toolkit's documentation or source, or run, on 2026-12-03. Nine have a way to write it, and all nine
call it exp.

| toolkit | how | checked by |
|---|---|---|
| SciPy 1.18.1 | `stats.exp(X)` | run |
| SymPy 1.14.0 | `exp(X)`, the same `exp` as on a number | run |
| R distributional | `dist_transformed(d, exp, log)` | its reference page |
| Bijectors.jl | the function `exp` as the bijector | its documentation |
| Wolfram | `TransformedDistribution[Exp[u], …]` | its reference page |
| OpenTURNS | the method `exp()` | its user manual |
| TensorFlow Probability | `tfb.Exp()` | its reference page |
| PyTorch 2.15.0 | `ExpTransform()` | `torch/distributions/log_normal.py` |
| NumPyro 0.22.0 | `ExpTransform()` | `numpyro/distributions/continuous.py` |

PyMC's page did not load and is not counted.

## Other practice read that day

- **SciPy 1.18.1:** `Normal()` is the standard normal and takes its parameters by name alone; `truncate(X, lb=-inf,
  ub=inf)` leaves a bound that is not written as none.
- **HARK at c9f39880:** `LogNormal(mu, sigma, mean=None, std=None)` takes the draw's mean and standard deviation as
  a second parameterization; `LogNormalTruncatedMeanOne(sigma, bot=-3, top=3)` has `from_sd_log(sd_log, bot, top)`;
  `LogNormalTruncatedJumpless(mu, sigma, bot=-3, top=None)`; `PointMassAtInfimum(base, prb)` takes a distribution.

## What this establishes

- The spelling `MeanOne(exp(Standardized(Truncated(Normal(0, 1), bot, top), m, s)))` states the distributions that
  the parameter files' names state today, with the paper's numbers written exactly.
- That spelling is text Bellman's existing grammar parses.
- Adding named arguments and an empty call to the rule for a call makes no conflict in the parser and changes no
  existing file's parse tree.

## What it does not establish

- That Bellman gives any of these spellings a meaning. It knows none of the operations, and nothing was built there.
- Anything beyond parsing for the changed rule: the abstract grammar, the term classes, the encoding and every place
  that reads a call's arguments were left as they are.
- The counts' completeness: they are searches for patterns.
- Agreement beyond the ontology's sample points, or in more than five expectations of each distribution.

## Pending

Both done on the night of 2026-12-03
([the later finding](../2026-12-03_names-and-the-checks-of-draft-9-and-the-core/README.md)):
- **Draft 9 revised** to the spelling taken, without named arguments or a default, and these checks made tests of
  it: the fork's 1d041e6.
- **The names surveyed** and taken by the owner: `Standardized` kept, the point mass `PointMass`, and seven more.
