# Shock laws

Draft. The laws of the shocks in a parameter file of the working group's schemas; the families that use them are in
each canonical model's repository, the first being the buffer-stock model's.

A **shock law** is the probability distribution of one shock in a parameter file. Every law here describes a positive
random variable ψ with mean one. The family decides which shocks exist and what they do; the parameter file chooses the
law of each.

The law belongs to the model. How a toolkit takes expectations under it (its quadrature) and how it draws from it are
the toolkit's choice.

Since the core's version 0.4.0 a law is written as text, in the format of the
[ontology of probability distributions](../ontologies/probability-distributions/), version 0.1.0-draft.9: a base
distribution by its name, and a variant as operations applied to a base distribution, each a call with its arguments
by position. It is text a Bellman-SYM stage file can write, so a parameter file states a law in the grammar the stage
file states it in:

```yaml
permanent_shock: MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.0548)))
```

Read from the inside: the standard normal, truncated at three standard deviations each side; brought to mean zero
and standard deviation 0.0548, so that 0.0548 is the standard deviation of ln ψ after the truncation; exponentiated;
and scaled to mean one. The ontology defines each operation as a measure, and decides when two written laws are the
same law. The core's reader, `wg1core.distributions`, reads the text; the checker, the core's program that checks
what a reader cannot see in a text, compares the ontology's formulas with its own closed forms.

## Rules for every law

- **One written form per law.** Each law below has one form. The numbers a file writes in it are the coordinates of one
  parameterization of the ontology, in that parameterization's order, and nothing else varies: a number the form
  fixes, such as the 0 and the 1 of `Normal(0, 1)`, is refused when written otherwise. Where a number would make no
  difference, the form fixes it: under `MeanOne` the location of the logarithm cancels, so it is written 0.
- **The hash is over what the text states.** A parameter file's hash identifies its parameterized model. It is taken
  over the file with each law replaced by its identity: the ontology's identifier of the parameterization, then the
  numbers, such as `["PD_0000032", 0.0548, -3.0, 3.0]`. So a space, or `3.0` for `3`, moves no hash, and two files that
  state the same parameterized model hash alike. The core takes the hash (`wg1core.distributions.member_hash`).
- **Nothing is left out, and nothing is given by name.** There is no default. Both bounds of a truncation are
  written, `inf` or `-inf` for none.
- **No silent normalization.** `MeanOne(…)` is written where a law's mean is one by construction. Where a form does
  not build it in, the checker verifies it and rejects a file that fails. It never rescales.
- **Who checks what.** The validator, [`shock-laws.schema.json`](shock-laws.schema.json), checks that the value is a
  string that begins as a call. The reader checks that the text is one of the forms below, with its fixed numbers.
  The checker checks the rest: orderings, sums, means, and the rules for tables.

How a file wrote a law through the core's version 0.3.0, a mapping with one key, is in
[The mappings before the core's version 0.4.0](#the-mappings-before-the-cores-version-040). The core refuses a
mapping, and its refusal gives the text to write.

## The laws

### The point mass at one

ψ = 1. This is the only way to switch a shock off, which is why every other law requires a positive spread. The
form is the point mass's own, at one. Ontology: `PD_0000021`, the point mass by its point.

```yaml
PointMass(1)
```

### The lognormal with mean one

ln ψ ~ N(−σ²/2, σ²), with σ > 0 the standard deviation of ln ψ. The support is unbounded. Ontology: `PD_0000019`.

```yaml
MeanOne(LogNormal(0, 0.1))
```

### The truncated lognormal with mean one

ln ψ = μ + sZ, where Z is a standard normal conditioned on `bot` ≤ Z ≤ `top`. The bounds are in standard deviations of
the normal before truncation, so −3 and 3 mean three of them either side; `-inf` or `inf` is no bound on that side,
but not on both: a lognormal with no bound on either side is the law above. The checker requires `bot` < `top`.
Ontology: `PD_0000032`, with the numbers in the order σ, `bot`, `top`.

```yaml
MeanOne(exp(Standardized(Truncated(Normal(0, 1), bot, top), 0, σ)))
```

σ is the standard deviation of ln ψ itself, after the truncation: `Standardized(…, 0, σ)` brings the truncated normal
to that standard deviation. An estimated standard deviation is therefore entered as it is, and the truncated law
keeps it. The scale s of the normal before truncation is larger:

    s = σ / √v,   v = Var(Z | bot ≤ Z ≤ top)
      = 1 + [bot φ(bot) − top φ(top)] / [Φ(top) − Φ(bot)] − ([φ(bot) − φ(top)] / [Φ(top) − Φ(bot)])²

Here φ and Φ are the standard normal density and CDF, and a term with an infinite bound is zero. For symmetric bounds,
1/√v is 1.136847 at ±2 and 1.013604 at ±3.

μ is set so that E[ψ] = 1 after truncation, which is what `MeanOne` does:

    μ = −ln E[exp(sZ) | bot ≤ Z ≤ top]

The moments have closed forms:

    E[ψ^k] = exp(kμ + k²s²/2) · [Φ(top − ks) − Φ(bot − ks)] / [Φ(top) − Φ(bot)]

```yaml
MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.0548)))
MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, inf), 0, 0.0548)))    # truncated below only, at three
```

### The jumpless truncated lognormal with mean one

A lognormal truncated below whose density has no jump at the bound, and which has no bound above. ln ψ = μ + sZ, where Z,
on z ≥ `bot`, has the standard normal density less its reflection in the bound:

    f(z) = [φ(z) − φ(2·bot − z)] / D,   D = Φ(−bot) − Φ(bot),   z ≥ bot

At the bound the reflection equals the density, so the density of ψ is zero at its lowest value, exp(μ + s·bot), and
rises linearly from it. A distance d above the bound the reflection is exp(2·bot·d) of the density, so above the bound
the law is soon the lognormal's own, with the lognormal's upper tail. What the reflection takes out is the normal's tail
below the bound, folded over it: the law leaves out 2Φ(bot) of the normal's probability, 0.27% at a bound of −3. Z is the
value at time one of a Brownian motion from zero conditioned on staying above `bot`.

`bot` is in standard deviations of the normal, below its center: `bot` < 0, finite. The form writes `inf` for the
upper bound, since the law has none. Ontology: `PD_0000068`, with the numbers in the order σ, `bot`.

```yaml
MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, inf)), 0, σ)))
```

σ is the standard deviation of ln ψ itself, as in the truncated lognormal, and the scale s is larger:

    s = σ / √v,   v = Var(Z) = 1 − [2·bot·φ(bot) + 4·bot²·Φ(bot)] / D − E[Z]²,   E[Z] = −2·bot·Φ(bot) / D

At a bound of −3, 1/√v is 1.011253. μ is set so that E[ψ] = 1, and the moments have closed forms, with t = ks:

    E[ψ^k] = exp(kμ + t²/2) · [Φ(t − bot) − exp(2·bot·t) · Φ(t + bot)] / D

```yaml
MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -3, inf)), 0, 0.1)))
```

### The uniform with mean one

ψ ~ U[a, b] in levels, with 0 < a < b. The form is the uniform's own, by its endpoints, and the checker requires
a + b = 2, the mean of one. Ontology: `PD_0000035`, the uniform by its endpoints.

```yaml
Uniform(0.8, 1.2)
```

### The finite discrete law

ψ takes the stated values with the stated probabilities. The points are the model, not a quadrature of some other
law. The form is the finite discrete law's own: the values, then their probabilities. Ontology: `PD_0000043`.

- At least two values, positive and strictly increasing; one value would be the point mass.
- One probability per value, each positive, summing to one.
- The checker requires Σ probabilities · values = 1.

```yaml
FiniteDiscrete((0.8, 1.2), (0.5, 0.5))
```

### The lognormal mixture with mean one

ln ψ = c + X, where X is drawn from component j with probability wⱼ, a normal with mean mⱼ and standard deviation sⱼ.
One common shift c makes E[ψ] = 1, which is what `MeanOne` does. Each component is a pair, its weight and its law.
Ontology: `PD_0000054`, with the numbers as the weights, the means and the standard deviations, a list each.

- At least two components; one component would be the lognormal with mean one.
- Weights positive, summing to one.
- The stated means are relative: the checker requires Σ wⱼ · mⱼ = 0, since adding the same amount to every mean would
  describe the same law.
- Components in increasing order of mⱼ, ties broken by increasing sⱼ.

```yaml
MeanOne(Mixture((0.1, LogNormal(-0.9, 0.3)), (0.9, LogNormal(0.1, 0.05))))
```

### The truncated lognormal mixture with mean one

As the lognormal mixture, but component j is a normal truncated at `bot`ⱼ and `top`ⱼ, in standard deviations of that
normal before truncation, brought to mean mⱼ and standard deviation sⱼ after truncation. Its scale is set from sⱼ
exactly as for the truncated lognormal. Every component is written the same way; one with no bound writes `-inf` and
`inf`. Ontology: `PD_0000058`, with the numbers as the weights, the means, the standard deviations, the lower bounds
and the upper bounds, a list each.

- The rules of the lognormal mixture, with ties in mⱼ and sⱼ broken by increasing `bot`ⱼ, then `top`ⱼ.
- `bot`ⱼ < `top`ⱼ in every component.
- Some component has a bound: with none, the law is a lognormal mixture, and is written as one.

```yaml
MeanOne(Mixture((0.1, exp(Standardized(Truncated(Normal(0, 1), -3, 3), -0.9, 0.3))),
                (0.9, exp(Standardized(Truncated(Normal(0, 1), -inf, 2), 0.1, 0.05)))))
```

### The quantile table

A law of the user's own, given as its quantile function Q, the inverse of the CDF. The form lists the quantiles, then
the probabilities u from 0 to 1 at which they stand, and Q is linear in u between consecutive points. The table *is*
the law, not an approximation of one, so every toolkit reconstructs exactly the same distribution. Ontology:
`PD_0000061`, with the numbers as the probabilities, then the quantiles, a list each.

A table describes continuous, discrete and mixed laws in the same way:

- a stretch where u and Q both rise has a flat density: across that stretch the law is a histogram;
- a stretch where u rises and Q stays flat is a point mass, whose size is the rise in u;
- a u value listed twice in a row, with Q higher the second time, is a jump in Q: a gap in the support.

Rules:

- The first u is 0 and the last is 1, and neither is repeated. u never falls, and any interior value appears at most
  twice, in consecutive points.
- Q never falls, and the first Q, the lowest value of ψ, is positive. The support is bounded, from the first Q to the
  last.
- At least one stretch where both u and Q rise. A table of steps alone is a finite discrete law, and a single rising
  stretch is a uniform; both must be written as such.
- No interior point lies exactly on the line through its neighbors. Such a point adds nothing, and would give the same
  law a second written form. The checker tests this on the parsed numbers, in exact rational arithmetic.
- The mean, Σ (u₊ − u)(Q + Q₊)/2 over consecutive points, must equal one to within 10⁻¹².

Every expectation is E[f(ψ)] = ∫₀¹ f(Q(u)) du. On a rising stretch it is an integral of f over an interval of ψ, so the
moments and logarithmic moments that the regularity conditions need have closed forms. A draw is Q(U), with U uniform on
[0, 1].

A user with a continuous law of their own tabulates it at as many points as they like. The table they submit is the
model.

```yaml
QuantileTable((0.5, 0.5, 1, 1.6), (0, 0.1, 0.5, 1))   # a point mass of 0.1 at 0.5, then two rising stretches
```

## Bellman-SYM counterparts

The stage files are written in Bellman-SYM, whose laws are its documentation's
[shock distributions](https://bellman.io/Bellman-Sym/reference/laws/). Bellman's grammar parses the forms above, and at
the commit the fork's tests pin it gives their operations no meaning yet. Until it does, the checker's converter
writes each law as the Bellman-SYM call that states it today, by the ontology's conversions; the cross-test confirms
that each call carries the ontology's coordinates of the law. A member whose law differs from the one a stage file
writes needs a stage file of its own.

| law | in Bellman-SYM |
|---|---|
| the point mass at one | `LogNormal(0, 0)`, a point mass at one |
| the lognormal with mean one | `LogNormal(−σ²/2, σ)` |
| the truncated lognormal with mean one | `TruncatedLogNormal(μ, s, l, u)`, with s = σ/√v, μ = −ln E[exp(sZ) \| bot ≤ Z ≤ top], l = exp(μ + s·bot) and u = exp(μ + s·top), and 0 and `inf` for no bound; Bellman-SYM lists the family among its [shock distributions](https://bellman.io/Bellman-Sym/reference/laws/#2-the-families) |
| the jumpless truncated lognormal with mean one | none: Bellman-SYM has no family for it, and its `Mixture` takes no negative weight |
| the uniform with mean one | `Uniform(a, b)` |
| the finite discrete law | `Mixture((p₁, v₁), …)`, point masses with weights; Bellman-SYM checks no mean |
| the lognormal mixture with mean one | `Mixture((w₁, LogNormal(c + m₁, s₁)), …)`, the common shift folded into each location |
| the truncated lognormal mixture with mean one | `Mixture((w₁, TruncatedLogNormal(μ₁, s₁, l₁, u₁)), …)`, each component as for the truncated lognormal with mean one, with the common shift folded in, and a component with no bound written as Bellman-SYM's `LogNormal` |
| the quantile table | none |

Bellman-SYM's `Mixture` has no common shift and its grammar writes no Φ, so the mixtures reach a stage file only as the
numbers the converter computes. A family for a mixture in logarithms with a common shift may come to Bellman-SYM later.

Bellman-SYM's `LogNormal`, `TruncatedLogNormal` and `Uniform` are its general families, with a location or endpoints
of their own. A parameter file's law of mean one says so, by `MeanOne` or by the checker's test of the mean.

## The mappings before the core's version 0.4.0

Through the core's version 0.3.0 a law was a mapping with one key, the law's name, whose value held its parameters by
name. From 0.4.0 it is the text above, on the owner's decisions of 2026-12-03. The laws are the same; only how a
file writes them changed.

| the mapping, through 0.3.0 | the text, from 0.4.0 |
|---|---|
| `{Degenerate: {}}` | `PointMass(1)` |
| `{LogNormalMeanOne: {sd_log: σ}}` | `MeanOne(LogNormal(0, σ))` |
| `{LogNormalTruncatedMeanOne: {sd_log: σ, bot: bot, top: top}}` | `MeanOne(exp(Standardized(Truncated(Normal(0, 1), bot, top), 0, σ)))` |
| `{LogNormalTruncatedJumplessMeanOne: {sd_log: σ, bot: bot}}` | `MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, inf)), 0, σ)))` |
| `{UniformMeanOne: {half_width: w}}` | `Uniform(1 − w, 1 + w)`, the two endpoints written as numbers |
| `{Discrete: {values: […], probs: […]}}` | `FiniteDiscrete((values…), (probs…))` |
| `{LogNormalMixtureMeanOne: {components: […]}}` | `MeanOne(Mixture((w₁, LogNormal(m₁, s₁)), …))` |
| `{LogNormalTruncatedMixtureMeanOne: {components: […]}}` | `MeanOne(Mixture((w₁, exp(Standardized(Truncated(Normal(0, 1), b₁, t₁), m₁, s₁))), …))` |
| `{Tabulated: {points: [[u₁, Q₁], …]}}` | `QuantileTable((Q₁, …), (u₁, …))` |

- **No version reads both.** The validator and the core from 0.4.0 refuse a mapping, and the core's message gives
  the text to write. The core at 0.3.0 reads only the mappings.
- **A mapping had a default, and the text has none.** A truncation bound left out of a mapping was three standard
  deviations of the normal before truncation, −3 below and 3 above, and `null` was no bound. The text writes every
  bound, `inf` or `-inf` for none. The core's message writes a bound that a mapping left out as the −3 or 3 it stood
  for, so the text it gives states the law the mapping stated.
- **A rewritten file is a new file.** Its hash changes though its model does not: the hash was taken over the
  mapping with its name, and is now taken over what the text states. A results file made before does not answer for
  the rewritten file; it stays valid for the parameter file it names.
- **The mappings keep their meaning.** The ontology of probability distributions holds each as a deprecated written
  form, with its default, so a file written before 0.4.0 can still be read for what it states.

## Names before the core's version 0.3.0

Until the core's version 0.3.0, six laws had other names. The renaming was one step, on the owner's decision of
2026-12-02. The fields, the defaults and the laws are the same; only the name changed.

| before | from the core's version 0.3.0 |
|---|---|
| `LogNormal` | `LogNormalMeanOne` |
| `TruncatedLogNormal` | `LogNormalTruncatedMeanOne` |
| `JumplessTruncatedLogNormal` | `LogNormalTruncatedJumplessMeanOne` |
| `Uniform` | `UniformMeanOne` |
| `LogNormalMixture` | `LogNormalMixtureMeanOne` |
| `TruncatedLogNormalMixture` | `LogNormalTruncatedMixtureMeanOne` |

- **No version read both.** At 0.3.0 a parameter file's hash covered each law's name, so two accepted spellings would
  have given one model two hashes. The validator and the core at 0.3.0 refused an earlier name. The core at 0.2.0
  read only the earlier names.
- **A renamed file is a new file.** Its hash changes though its model does not, so a results file made before does
  not answer for it; that results file stays valid for the parameter file it names.
- **The earlier names keep their meaning.** The ontology of probability distributions holds each as a deprecated
  written form on the chart of the name that replaces it, so a file written before 0.3.0 can still be read for what
  it states.

## Reserved for a later version

Two more ways to supply a law are anticipated. Their shapes are defined in the validator so that they are visible, but
no list of accepted laws refers to them, so a parameter file that uses either one fails validation.

### Formula

The law as a mathematical expression for its quantile function, density or CDF.

```yaml
{Formula: {defines: quantile, language: content-mathml, expression: "<math>...</math>", support: [0.5, 2.0]}}
```

Candidate choices:

- **Content MathML**, which is how SBML states all of its math, and the basis of SBML's Distributions package.
- **A small text grammar** with a reference parser in each supported language.

In both cases the checker would verify mean one, and the regularity conditions, by numerical integration. This route
allows unbounded support and analytic laws not in the list above. Its cost is that every toolkit needs a parser and an
evaluator.

### Code

The law as compiled functions behind a fixed interface, for example C functions `quantile(u)`, `cdf(x)`, `pdf(x)` and
`support()`.

```yaml
{Code: {interface: shock-law-c, form: c-source, path: laws/my_law.c,
        sha256: "0000000000000000000000000000000000000000000000000000000000000000"}}   # the file's SHA-256
```

Candidate choices:

- **Form:** C source, or WebAssembly, which runs the same on every platform.
- **Identity:** the file's SHA-256.
- **Precedent:** the Functional Mock-up Interface, the Modelica Association's standard for exchanging model functions
  between tools as compiled code with a standard C interface.

Open questions before adopting it:

- running other people's code;
- reproducing results across platforms;
- toolkits that cannot easily call C;
- the hash, which would identify the file rather than the law, so that two programs for the same law would differ.
