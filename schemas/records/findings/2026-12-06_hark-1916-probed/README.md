# HARK's #1916, probed: when a distribution is read as discrete

HARK's #1916 [bernoulli-law-dispatch]* changed how HARK's distribution tools decide that a distribution is discrete:
from being a `DiscreteDistribution` to having points and probabilities. Its effect on the working group was asked by
HARK-dev's session for a review the owner asked for there, and on 2026-12-06 at 12:39:44 EST he asked here for a test of
whether the case this session described happens. HARK was run at the pull request's head (6f888aa9) and at its base
(5bd2b5ac), each from a scratch copy, so HARK's own checkout was not touched
([`mixed_probe.py`](mixed_probe.py); [head](output_hark-pr1916.txt), [base](output_hark-base.txt)).

| distribution tested | at #1916's head | at its base |
|---|---|---|
| HARK's `PointMassAtInfimum`, probability 0.05 at the bottom | read as continuous; probability at the bottom exactly 0.05; mean 1 + 1.3 · 10⁻⁵ at HARK's default settings, 2 · 10⁻¹³ with more quadrature points | the same |
| the paper's transitory shock, a point mass and a continuous part written as a mixture | mean 1 − 2 · 10⁻⁹; probability at the point mass 0.05 | the same |
| `Bernoulli(0.3)` scaled by 2 | mean 0.6, exact | 0.615, the fault #1916 fixes |
| an object with points and probabilities for its point mass and also a mixture's parts | read as discrete: mean 0.037 in place of 1, scaled or not | its expectation also wrong, its scaling right |

**What it establishes:** with HARK's own classes the case does not happen; `PointMassAtInfimum` has neither points and
probabilities nor a mixture's parts, and HARK finds its point mass another way. An object that carries both is read
wrongly at both commits, and #1916 spreads that to one more function. No HARK class carries both today, so the failing
case is a constructed one, not a present fault. Recommended to HARK-dev's session, with the scripts: test for a mixture
before testing for discreteness, with a test of such an object.

**Two further reads, on HARK's main at 92dd6ba6,** for HARK-dev's session's question that afternoon on three problems
HARK's maintainer raised ([`pm_nodes.py`](pm_nodes.py), [output](output_nodes.txt); [`held_probe.py`](held_probe.py),
[output](output_held_probe.txt)): `PointMassAtInfimum`'s mean error falls from 1.3 · 10⁻⁵ at 4 quadrature nodes to
2 · 10⁻¹³ at 32, while the same distribution written as a mixture is within 2 · 10⁻⁹ at 4 nodes and at round-off from 8;
and what HARK's functions near the natural limit report for it and for a Bernoulli.

**What it does not establish:** anything about HARK's solvers' results; no model was solved.
