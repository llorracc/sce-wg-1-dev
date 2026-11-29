# The jumpless truncated lognormal, checked

What was established on 2026-11-25 about the law `JumplessTruncatedLogNormal`, committed that night as 9dec362 and
merged into the fork's main on 2026-11-27 as [#33](https://github.com/llorracc/sce-wg-1-dev/pull/33) (2ed9300). The
law and its formulas are stated in [`schemas/shock-laws.md`](https://github.com/llorracc/sce-wg-1-dev/blob/2ed930082368e1c07875126995fd2ee91ffd5740/schemas/shock-laws.md);
the tests are [`core/tests/test_laws.py`](https://github.com/llorracc/sce-wg-1-dev/blob/2ed930082368e1c07875126995fd2ee91ffd5740/core/tests/test_laws.py).

## The law

ln X = μ + sZ, where Z on z ≥ bot has the standard normal density less its reflection in the bound,
(φ(z) − φ(2·bot − z))/D with D = Φ(−bot) − Φ(bot): the law of a Brownian motion at time one that stays above bot.
Written `{JumplessTruncatedLogNormal: {sd_log, bot}}`, with mean one, `sd_log` the standard deviation of ln X and
`bot` below zero, by default −3. Its density is zero at the bound and rises linearly from it, so its floor kind is the
new `linear`, beside atom, density and thin.

## What was checked

- **Against HARK.** HARK's `LogNormalTruncatedJumplessMeanOne.from_sd_log` at the public tag
  `pin-buffer-stock-continuous-2026-11-25` of llorracc/HARK (aca90ba8), printed in an environment that already pinned
  that commit, at (sd_log, bot) = (0.1, −3), (0.2, −2) and (0.05, −1): σ, μ, the infimum and the moments of orders 2,
  −1, −2, 1/2, −4 and 3 agree with the core's closed forms to within 7 · 10⁻¹⁵ relative. The numbers are copied into
  the test, so the core's tests need no HARK.
- **Against its own density.** At those three pairs and at (0.3, −0.25), quadrature of the stated density gives total
  mass one, the standard deviation of ln X equal to `sd_log`, E[ln X], E[X ln X] and the moments of orders −3, −1,
  1/2, 1, 2 and 4, each within 3 · 10⁻¹⁵ of the closed forms.
- **The written form's rules:** the default bound, an explicit null refused (a lognormal with no bound is `LogNormal`),
  a bound at or above zero refused, `top` refused, `sd_log` positive.
- **The ontology's family**, built from its operators by the ontology's own tests, at 21 points of its canonical chart
  (μ, σ, l) and 9 of its mean-one chart (sd_log, bot).
- **Nodes, checked on 2026-11-27 in scratch work only:** the distribution function
  F(z) = [Φ(z) + Φ(2·bot − z) − 2Φ(bot)]/D and each bin's conditional mean of X in closed form agree with quadrature to
  1.1 · 10⁻¹⁵ at seven equiprobable bins; the core gives no nodes for any law, so this went to the buffer-stock session
  for its laws library.
- **On HARK's main, checked on 2026-11-28 at 23:07:** the class has been on econ-ark/HARK's main since its pull
  request 1882, at c9f39880. Installed by uv from git (reporting 0.17.2), the same calls give σ, μ and all six moments
  equal to the stored numbers exactly at all three parameter pairs; the two infima differ in the last digit, relative
  1.1 · 10⁻¹⁶. The test's docstring says so since the fork's #34 (28f4cc8).

## What it does not establish

- **No Bellman-SYM form.** Bellman-SYM has no family for this law, and its mixture takes no negative weight, so the
  difference of two densities cannot be written as one; `bellman()` returns nothing. A family was asked of Bellman's maintainer on
  2026-11-27, as an issue (number 64), the name left open.
- **The lower tail.** What the floor kind `linear` implies for the order of the stationary distribution's lower tail,
  and so for the regularity condition the buffer-stock checker reads, is not derived here; it went to the paper's side.
- **No member uses it yet.** The buffer-stock repository moves to it after the merge.
