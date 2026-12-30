# Krusell and Smith's model: who solves it, and what the machinery here lacks for it

Read on the night of 28 to 29 December 2026 by the fork's session, an AI agent, from the public sources listed at the
end, on the owner's choice of 23:06:32 that night
([the rulings](../../rulings/2026-12-29_two-repairs-merged-and-what-judges-two-solutions.md)). It is the inventory that
[the plan of 29 November](../../plans/2026-11-29_accuracy-measures-and-krusell-smith.md) asks about in its third
decision. **No solution was run, and nothing was built.** One thing was tried: whether Bellman reads a stage for this
household. It does.

## In short

- **One name covers several models.** Codes that solve different ones can't be compared, and the best-known pair, HARK
  and SSJ, solve different ones.
- **Two versions are worth a comparison.** The economy of the 1998 paper and that of the 2010 comparison are one model
  with two sets of numbers, solved globally by many programs. SSJ's version is solved to first order by SSJ and by
  Dynare 7, with the same numbers.
- **The 2010 comparison already held the simulator fixed.** Den Haan, Judd and Juillard gave every team the same shocks,
  the same starting distribution and the same way of moving it, so that differences in the simulated output come only
  from differences in the policy functions. Their files are still online.
- **The household is ready, and what surrounds it is not.** Bellman reads the household's problem at a given rule for
  aggregate capital. Missing are shocks common to all households, a population that changes over time, and the loop that
  finds the rule.
- **The REMARK asks for another solution.** Its Gini coefficient of wealth is 0.24 where the paper has 0.25, and its
  README says that only an independent solution of the economy can tell where that gap comes from.

## One name, several models

| the version | a household's income | what is common to all | other numbers | solved by |
|---|---|---|---|---|
| **1998 benchmark** | employed or not, with chances that depend on the state of the economy; nothing when unemployed | productivity 0.99 or 1.01, each lasting 8 quarters on average | β 0.99, log utility, capital share 0.36, depreciation 0.025, labor 0.3271 | HARK's `KrusellSmithType`; the REMARK econ-ark/KrusellSmith; QuantEcon's notebooks (labor 1/0.9, so the same model in other units) |
| **2010 comparison** | the same chain, and a benefit of 15% of the wage, paid by a tax on the employed | the same | the same, labor 1/0.9 | the six programs of the 2010 comparison; DeepHAM |
| **SSJ's version** | log productivity an AR(1) (0.966 and 0.5, seven states), whatever the state of the economy | productivity an AR(1) (0.8 in Dynare's file) | capital share 0.11, β set so that r is 1% | SSJ's notebook; Dynare 7's example |
| **Maliar, Maliar and Winant 2021** | an AR(1) with persistence 0.9 | an AR(1) with persistence 0.95 | β 0.96 | their own code |

The 1998 chain, computed for this report from the paper's unemployment rates and durations, is the 2010 comparison's to
the digits printed there. So one stage holds both, with the benefit as a parameter, 0 or 0.15.

These carry the name and are models of their own:
- HARK's notebook with SSJ has SSJ's firm, but its household's income has HARK's permanent and transitory shocks.
- BASE's example has risk aversion 2 and shocks to depreciation.
- GDSGE's test has two households.
- hamlab's version ends after 128 periods.
- Bardóczy, Shanker and Velásquez-Giraldo (2026) solve a life-cycle version.

## Who could take part

Licenses and dates as GitHub gave them on 2026-12-29.

| program | how it solves | license, last change |
|---|---|---|
| HARK, `KrusellSmithType` | endogenous grid for the household; a log-linear rule for assets by state; 10,000 households drawn at random | Apache 2.0; current. The newest release, 0.17.2, solves every loop with the first guess of the rule. The repair, econ-ark/HARK#1929 [ks-stale-beliefs], was merged on 2026-12-13 and is in no release yet |
| the REMARK econ-ark/KrusellSmith | HARK, with that fault worked around and the paper's 5,000 households, and the paper's numbers beside its own | Apache 2.0; 2026-12-13 |
| the 2010 comparison: Algan, Allais and Den Haan; Den Haan and Rendahl; Kim, Kollmann and Kim; Maliar, Maliar and Valli; Reiter; Young | parameterized distributions; explicit aggregation; perturbation; the 1998 algorithm; backward induction; the 1998 algorithm with a histogram | zip files on Den Haan's page. Only the Maliars' and Valli's program was opened: it is MATLAB and asks to be cited |
| DeepHAM | neural networks, 10 or 50 households in its example settings | LGPL 2.1; October 2023 |
| Maliar and Maliar, the Euler method | neural networks | MIT; January 2024 |
| SSJ | first order in the aggregate shock | MIT; February 2025 |
| Dynare 7.2 | first order in the aggregate shock; one of its two files computes the steady state itself, and the other loads one | GPL 3; the example since spring 2026 |
| VFI Toolkit | Lee's repeated transition method | GPL 3; current. The algorithm was found there, and no example of this model |
| Winberry's method, adapted to newer Dynare by Pfeifer | parameterized distributions, first order | no license; August 2022 |
| dolark, dolo's extension | experimental notebooks | no license; April 2023 |

HARK's closed pull request econ-ark/HARK#1573 [model-comparison-sdg]* set out to compare three of these. Its
Krusell–Smith block was a sketch, and it produced no comparison.

## What the machinery here lacks, in the order it would be needed

1. **For the household's problem at a given rule, nothing in the language.** A stage with last period's capital,
   aggregate capital and the four labels as its state, and the rule's coefficients as parameters, was read and given its
   numbers ([below](#what-was-tried)). Here the chain is the model itself, so no method stands in for the shocks, and
   one source of difference between toolkits is gone.
2. **Stored functions of two continuous arguments.** Consumption depends on the household's resources and on aggregate
   capital, for each of the four labels. The stored functions of today have one continuous argument.
3. **One choice of the aggregate state.** The paper's rule gives next capital from capital. HARK's gives assets from
   aggregate resources. Resources are a known function of capital, but a rule that is log-linear in one is not
   log-linear in the other.
4. **A mark for the shocks that are common to all.** A stage draws its shocks for one household and doesn't say which of
   them everyone shares. For the household it makes no difference. For the population it is the whole point: drawn
   separately, they average out.
5. **A population over time.** The comparisons here know one population, the stationary one. This needs a file with the
   common shocks, a starting distribution, a number of periods to discard, and one program that moves the distribution,
   as in 2010.
6. **A standing for the rule.** In the 1998 paper it is an approximation, so this report would call it a method and not
   a part of the model. Then nobody has the exact answer, and each solution is judged by its own errors: Den Haan's
   test, which runs the rule alone for the whole sample and compares it with what the households do, and Euler-equation
   errors. R² is no test: Den Haan shows clearly inaccurate rules whose R² is 0.9999.
7. **A loop for every toolkit.** Aiyagari's needs one price from it; this one needs the rule's four coefficients.
8. **A place for first-order solutions.** SSJ and Dynare give responses to small shocks, and no rule for a household
   that sees capital move. They can be compared with each other, and with the global solutions only as the shock becomes
   small.

## Where a true answer could come from

- **At a given rule** the household's problem is a standard one. The core's method for a household with persistent
  income, a trial on the branch `cdc/experiments`, would extend to it, with a bound on its error.
- **For the equilibrium** there is no formula. Atashbar (version of 21 December 2026, not yet peer reviewed, made with
  the use of AI systems) proves bounds that hold in every strictly stationary sequential equilibrium of the 1998
  economy, and lists uniqueness among what is not proved.
- **There may be more than one.** Walsh and Young construct economies of both kinds, Aiyagari's and Krusell and Smith's,
  with several equilibria, at other numbers. By their abstract, their search of Aiyagari economies never found several
  with depreciation below about 0.19, risk aversion below about 1.49 or persistence below about 0.47, and all that had
  several had a disaster state for income. Aiyagari's own depreciation is 0.08.

## A first step that needs little

This is the session's suggestion, and nothing of it is decided:
1. One stage, with the 1998 and the 2010 numbers.
2. The rule held at printed coefficients, so there is no loop. Several toolkits solve the household, and one check
   judges them.
3. One program moves the 2010 starting distribution through the 2010 shocks, once for each toolkit's solution. The paths
   of capital are compared, and the distribution's percentiles.
4. Only then the loop.

Apart from that, SSJ against Dynare 7 on SSJ's version would be the smallest comparison with aggregate risk, since both
publish the same example.

## What only a person can decide

- Which version comes first.
- Whether the form of the rule belongs to the model or to the method.
- Whether first-order solutions belong in the same comparison.

## What was tried

[`household.bl`](household.bl) states the household's problem at a given rule for aggregate capital, a trial and no
proposal. [`read_stage.py`](read_stage.py) asks Bellman's package to read it and to take the numbers of the 2010
comparison without its benefit; the command stands at its top. Bellman's newest public version, a05e7bd, does both, as
its unpublished one of that day does (2026-12-29, 13:08).

**What it does not show:** that the stage states the paper's household rightly, since only the session that wrote it has
read it; nor that any toolkit can solve it.

## What was not checked

None of these programs was run, and one of the six of 2010 was opened. Walsh and Young, Pröhl, Cao, and Den Haan's
comparison were read as abstracts only. The list is what one night's search found, and several smaller repositories are
left out. On 2026-12-29, before this report was put here, the licenses and dates, HARK's release and its repair, the
REMARK's sentence, SSJ's numbers, Atashbar's statement and Walsh and Young's abstract were read again at their sources.

## Sources

- Krusell and Smith (1998): [doi:10.1086/250034](https://doi.org/10.1086/250034). The REMARK:
  [econ-ark/KrusellSmith](https://github.com/econ-ark/KrusellSmith).
- The 2010 comparison: [Den Haan's page](http://www.wouterdenhaan.com/datasuite.htm) and its
  [statement of the model](http://www.wouterdenhaan.com/suite/ModelB.pdf); Den Haan's
  [comparison](https://ideas.repec.org/a/eee/dyncon/v34y2010i1p4-27.html) and his
  [test](https://ideas.repec.org/a/eee/dyncon/v34y2010i1p79-99.html).
- [HARK](https://github.com/econ-ark/HARK); [QuantEcon's notebooks](https://github.com/QuantEcon/krusell_smith_code);
  [DeepHAM](https://github.com/frankhan91/DeepHAM);
  [the Maliars' deep learning](https://github.com/marcmaliar/deep-learning-euler-method-krusell-smith) and
  [Maliar, Maliar and Winant (2021)](https://web.stanford.edu/%7Emaliars/Files/JME2021.pdf).
- [SSJ's notebook](https://github.com/shade-econ/sequence-jacobian/blob/master/notebooks/krusell_smith.ipynb);
  [Dynare's working paper 88](https://www.dynare.org/wp-repo/dynarewp088.pdf) and
  [its examples](https://git.dynare.org/Dynare/dynare/-/tree/master/examples/heterogeneity).
- [VFI Toolkit](https://github.com/vfitoolkit/VFIToolkit-matlab);
  [BASE's example](https://github.com/BASEforHANK/BASEtoolbox_KrusellSmith.jl);
  [GDSGE](https://github.com/gdsge/gdsge); [hamlab](https://github.com/NOCIID/hamlab);
  [Winberry's codes, adapted](https://github.com/JohannesPfeifer/winberryAlgorithmCodes);
  [dolark](https://github.com/EconForge/dolark.py).
- [Bardóczy, Shanker and Velásquez-Giraldo (2026)](https://www.federalreserve.gov/econres/feds/files/2026046pap.pdf).
- [Walsh and Young](https://www.clevelandfed.org/publications/working-paper/2024/wp-2413-equilibrium-multiplicity);
  [Atashbar](https://github.com/tatashbar/same-capital-different-saving-krusell-smith).
