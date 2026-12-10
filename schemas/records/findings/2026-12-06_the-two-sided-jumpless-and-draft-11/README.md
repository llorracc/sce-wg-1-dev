# The two-sided jumpless truncated lognormal and draft 11, checked

Two additions to the ontology of probability distributions, built on 2026-12-06 on the owner's words that day
([the rulings](../../rulings/2026-12-06_approximations-draft-11-and-the-first-merge-in-the-fork.md)):
- **the two-sided jumpless truncated lognormal,** added to draft 10 (#49 [pd-more-spellings]), committed as d13a2d2 and
  pushed at about 17:53 EST;
- **draft 11** (#50 [pd-equiprobable]), the equiprobable discretization `Equiprobable(D, n)` with what each
  approximation converges to recorded, built that evening and committed as 6f39a7e on 2026-12-08 at about 21:58 EST,
  after the ontology's 37 tests were run again.

HARK is read at its upstream main f1fda94d (2026-12-06), from a scratch clone, so HARK's own checkout was not touched.

## The two-sided jumpless truncated lognormal

The distribution HARK's #1915 [two-sided-jumpless]* defines: a Brownian motion from zero kept between both bounds,
computed as a sum of mirror images, on HARK's (μ, σ, bot, top), with a mean-one subfamily on HARK's two charts.
`Jumpless` takes an optional upper bound and is unchanged without one, so the one-sided distribution's text and
identity are as before. Like HARK, the ontology refuses bounds that leave less than 10⁻⁶ probability of staying between
them, since the sum loses its digits below that.

| check | result |
|---|---|
| the ontology's tests | 34 pass |
| Bellman's parser, at its public commit d0aef6b | 7 pass: Bellman parses every sample text, since the text uses only names it parses |
| the core, on Python 3.11, 3.12 and 3.13 | 134 pass |
| the ontology of buffer-stock models | 43 pass |
| against HARK, at every sample point ([`two_sided_against_hark.py`](two_sided_against_hark.py), [output](output_two_sided_against_hark.txt)) | the root family's moments of order −1, 0.5, 1, 2 and 3 (315 comparisons) within 2.0 · 10⁻¹⁴ relative; its mass (63) within 5.6 · 10⁻¹⁵; its density (63) within 7.9 · 10⁻¹⁴; the one-sided family's moments (135) within 1.5 · 10⁻¹⁵; HARK refuses the same two pairs of sample bounds the ontology does |
| deliberate errors ([`deliberate_errors_in_the_two_sided_jumpless.py`](deliberate_errors_in_the_two_sided_jumpless.py), [output](output_deliberate_errors_in_the_two_sided_jumpless.txt)) | 13 of 13 caught; one was missed at first and now has a test |

No existing distribution, identifier or parameter-file hash moved; the core's copy of the forms changed only in the
version and source hash it records.

## Draft 11

- **`Equiprobable(D, n)`** (PD_0000093): n points, each the mean of D over one of n intervals of equal probability, each
  with probability 1/n, so the mean is kept at every n. A mixture keeps its point masses with their weights; a finite
  distribution comes back unchanged. No point is placed at an end of a continuous part.
- **What an approximation converges to,** recorded on the operation in a new field: `Equiprobable(D, n)` converges to D
  as n grows. The jumpless distributions' limit as their range widens is recorded where the ontology records such
  limits, as boundaries of their families: as top grows without bound the two-sided family is the one-sided one, and as
  bot falls without bound the one-sided family is the lognormal.
- **Identity:** an approximation's text has its own identity, the operation's identifier, then the identity of the
  distribution it approximates, then n. The distribution approximated, with its lowest and highest values, can therefore
  be read through the approximation.

| check | result |
|---|---|
| the ontology's tests | 37 pass, among them a closed form for the parameter files' truncated lognormal |
| Bellman's parser, at its public commit d0aef6b | 7 pass |
| the core, on Python 3.11, 3.12 and 3.13 | 134 pass |
| the ontology of buffer-stock models | 43 pass |
| against HARK's own equiprobable discretization, at every sample point of the four lognormal forms with mean one ([`equiprobable_against_hark.py`](equiprobable_against_hark.py), [output](output_equiprobable_against_hark.txt)) | 96 comparisons, within 2.3 · 10⁻¹³ relative |
| deliberate errors ([`deliberate_errors_in_draft_11.py`](deliberate_errors_in_draft_11.py), [output](output_deliberate_errors_in_draft_11.txt)) | 12 of 12 caught |
| GitHub's checks on #50, 2026-12-08 | all pass: the three jobs of the ontologies, the one against Bellman's public package among them, and the core's tests on Python 3.11 and 3.13 |

No existing identifier or parameter-file hash changed; the core's copy of the forms changed only in the version and
source hash it records.

## How to run them

From a folder holding a clone of HARK at `src/hark` and these scripts at `probe/`:

```bash
uv run --no-project --python 3.12 --with ./src/hark --with pyyaml --with jsonschema --with numpy \
    python -I probe/two_sided_against_hark.py <the ontology's folder>
uv run --no-project --python 3.12 --with ./src/hark --with pyyaml --with jsonschema --with numpy --with pytest \
    python -I probe/equiprobable_against_hark.py <the ontology's folder>
uv run --no-project --python 3.12 --with pyyaml --with jsonschema --with numpy --with rdflib --with pytest \
    python probe/deliberate_errors_in_draft_11.py <the ontology's folder> <a scratch folder>
```

The deliberate errors are run the same way for the two-sided jumpless, each error put into a copy of the ontology's
folder. An error is caught when the generator refuses it, writing the file of sample points fails, or a test fails.

## What these establish, and what they do not

- **They establish** that the ontology's two-sided jumpless distribution is HARK's to round-off at every sample point,
  that its equiprobable discretization is HARK's to round-off on the four lognormal forms with mean one, and that the
  tests catch every error tried.
- **They do not establish** what Bellman means by either text: Bellman parses them and gives them no meaning yet. Nor do
  they solve any model, and no model repository uses either addition.
- **Where an approximation is named,** in a methods file or a settings file, is not settled by draft 11. Draft 11's
  README says a methods file names it; that sentence waits with #50.
