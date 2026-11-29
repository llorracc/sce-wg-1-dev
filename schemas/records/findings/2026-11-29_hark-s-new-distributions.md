# HARK's new distributions, 2026-11-12 to 2026-11-28

An inventory, made on 2026-11-29 on the owner's request, of the probability distributions added to econ-ark/HARK's
main branch in the weeks before. Read from a copy of econ-ark/HARK cloned without file contents into a scratch folder,
no code of it run: the classes defined in `HARK/distributions/` at main's c9f39880 (2026-11-28 21:50) compared with
those at f86e2551 (2026-11-08), the parent of the first merge that changed the folder, each class and function traced
to the merge that added it with `git log -S`. Merge times are GitHub's, in EST.

## What changed

Eight merges into main changed `HARK/distributions/` between those commits, all from the owner's fork:
[#1863](https://github.com/econ-ark/HARK/pull/1863) (2026-11-12 11:40),
[#1861](https://github.com/econ-ark/HARK/pull/1861) (2026-11-22 12:21),
[#1881](https://github.com/econ-ark/HARK/pull/1881) (2026-11-23 22:42),
[#1860](https://github.com/econ-ark/HARK/pull/1860) (2026-11-24 15:42),
[#1882](https://github.com/econ-ark/HARK/pull/1882) (2026-11-28 21:31),
[#1883](https://github.com/econ-ark/HARK/pull/1883) (21:32), [#1879](https://github.com/econ-ark/HARK/pull/1879)
(21:32) and [#1907](https://github.com/econ-ark/HARK/pull/1907) (21:35).

**New distribution classes**, all in `HARK/distributions/continuous.py`:

| class | merged in | what it is |
|---|---|---|
| `LogNormalTruncated(mu, sigma, bot=-3, top=3)` | #1863 as `TruncatedLognormal`, renamed in #1881 | X = exp(μ + σZ), Z a standard normal conditioned on bot ≤ Z ≤ top; the bounds in standard deviations of that normal, `None` no bound on that side |
| `LogNormalTruncatedMeanOne(sigma, bot, top)`, with `from_sd_log` | #1863 as `MeanOneTruncatedLogNormal`, renamed in #1881 | the same with mean one after the truncation; `from_sd_log` takes the standard deviation of ln X after the truncation, the core's `sd_log` |
| `LogNormalTruncatedJumpless(mu, sigma, bot=-3, top=None)` | #1882 | truncated below, Z's density the standard normal's less its reflection in the bound, so the density is zero at the bound and rises linearly from it; the lognormal's own upper tail; twice the tail below the bound left out, 0.27% at −3 |
| `LogNormalTruncatedJumplessMeanOne(sigma, bot)`, with `from_sd_log` | #1882 | the same with mean one; the default law of HARK's continuous expectation |
| `PointMassAtInfimum(base, prb)` | #1879 | the base law's infimum with probability `prb`, its other draws scaled by (1 − prb · infimum)/(1 − prb) to keep the mean at one; for the theory's requirement that the worst permanent shock have positive probability when income in the zero-income event is positive |

**Renamed, not new (#1881):** `Lognormal` is `LogNormal` (formerly an alias of it) and `MeanOneLogNormal` is
`LogNormalMeanOne`. The old names, with `TruncatedLognormal`, `TruncatedLogNormal` and `MeanOneTruncatedLogNormal`,
still resolve with a deprecation warning and are not scheduled for removal. `LogNormal` gained `normal_coordinate()`.

**Internal, by underscore names:** `_LogNormalOfZ`, the base of the truncated lognormals, with `_TruncatedNormal`,
`_JumplessNormal` and `_lognorm_of_z_gen` behind it (#1882); `_ScaledLaw` and `_Mixture` in `utils.py`, read by the
continuous expectation (#1883).

**Functions beside them, not distributions:** `truncated_normal_variance` (#1863); `expected_continuous`, the
expectation by Gauss–Legendre quadrature against continuous laws, split where the integrand or the law is not smooth,
with `law_bounds`, `law_end`, `end_order`, `end_probability`, `step_values`, `graded_quadrature` and `scaled_law`
(#1883); `employed_atoms` and `restrict_to_atoms` (#1860). **A fix to existing laws:** #1861 keeps a discretized
distribution's true bounds in its record of the original law.

## What it establishes, and what it does not

- **The core's two truncated laws are HARK's:** `TruncatedLogNormal` and `JumplessTruncatedLogNormal` of
  `schemas/shock-laws.md` take the same parameters in the same senses. The HARK session confirmed on 2026-11-29 that
  `BufferStockConsumerType`'s permanent atoms at a standard deviation of 0.1 are bit for bit those of
  `LogNormalTruncatedMeanOne.from_sd_log(0.1)`, and the jumpless law's numbers were checked on main on 2026-11-28
  ([the finding](2026-11-25_the-jumpless-truncated-lognormal.md)).
- **Not compared:** `PointMassAtInfimum` with the core. The core's laws report a law's mass at its infimum, but no law of
  `shock-laws.md` was checked against this class.
- **Not settled:** #1879, #1882 and #1883 were merged without the reviewer's review, so names and parameters may still
  change, and no release holds them (HARK's latest is 0.17.2). Whether #1863, #1861, #1881 and #1860 were reviewed was
  not checked.
- **Only the distributions folder:** classes defined elsewhere in HARK were listed from the same diff and none is a
  distribution; the model classes and stationary-problem solvers it shows are outside this inventory.
