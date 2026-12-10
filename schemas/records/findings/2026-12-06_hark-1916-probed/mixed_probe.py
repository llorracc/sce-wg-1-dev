"""Does HARK read a distribution with a point mass and a continuous part as discrete, and drop the continuous part?

Run against HARK at #1916's head and at its base; argv[1] labels the run. Each line: a check, HARK's answer, the exact
value where there is one.
"""
import sys

import numpy as np
from scipy.integrate import quad

from HARK.distributions import (Bernoulli, DiscreteDistribution, LogNormalTruncatedMeanOne, PointMassAtInfimum,
                                end_probability, expected_continuous, law_end, scaled_law, step_values)
from HARK.distributions import utils as U

print(f"=== HARK at {sys.argv[1]}")


def report(label, f, exact=None):
    try:
        got = f()
        tail = "" if exact is None else f"   exact {exact:.10g}   error {float(got) - exact:+.2e}"
        shown = f"{float(got):.10g}" if np.ndim(got) == 0 and not isinstance(got, (tuple, bool)) else got
        print(f"{label}: {shown}{tail}")
    except Exception as e:  # noqa: BLE001 - report what HARK raises
        print(f"{label}: {type(e).__name__}: {str(e)[:110]}")


def scalar(value):
    value = np.ravel(np.asarray(value, dtype=float))
    assert value.size == 1, f"an expectation of shape {value.shape}"
    return float(value[0])


def mean(law):
    return scalar(expected_continuous(func=lambda x: x, dstns=[law]))


def second(law):
    return scalar(expected_continuous(func=lambda x: x * x, dstns=[law]))


def pdf(law, x):
    return float(np.ravel(law.pdf(np.array([x])))[0])


base = LogNormalTruncatedMeanOne(sigma=0.1, bot=-3.0, top=3.0)
b_lo, b_hi = float(base.infimum[0]), float(base.supremum[0])
Eb1 = quad(lambda x: x * pdf(base, x), b_lo, b_hi, limit=200)[0]
Eb2 = quad(lambda x: x * x * pdf(base, x), b_lo, b_hi, limit=200)[0]

# 1. HARK's PointMassAtInfimum: the infimum with probability prb, else the base scaled
prb = 0.05
pm = PointMassAtInfimum(base, prb)
inf, s = float(pm.infimum[0]), float(pm.scale)
for name in ("_is_discrete", "_is_mixture"):
    if hasattr(U, name):
        report(f"PointMassAtInfimum: {name}", lambda name=name: getattr(U, name)(pm))
print(f"PointMassAtInfimum: attributes atoms/pmv: {hasattr(pm, 'atoms')}/{hasattr(pm, 'pmv')}; "
      f"components/weights: {hasattr(pm, 'components')}/{hasattr(pm, 'weights')}")
report("PointMassAtInfimum: mean", lambda: mean(pm), prb * inf + (1 - prb) * s * Eb1)
report("PointMassAtInfimum: second moment", lambda: second(pm), prb * inf ** 2 + (1 - prb) * s ** 2 * Eb2)
report("PointMassAtInfimum: probability at its lower end", lambda: end_probability(pm, False), prb)
report("PointMassAtInfimum: law_end, lower", lambda: law_end(pm, False))
report("PointMassAtInfimum: step_values hold the infimum", lambda: bool(np.isclose(step_values(pm), inf).any()))
pm2 = scaled_law(pm, 2.0)
report("PointMassAtInfimum scaled by 2: mean", lambda: mean(pm2), 2 * (prb * inf + (1 - prb) * s * Eb1))
report("PointMassAtInfimum scaled by 2: probability at its lower end", lambda: end_probability(pm2, False), prb)

# 2. The paper's transitory shock: a point mass at the benefit, and the employed draw scaled to keep the mean at one
if hasattr(U, "_Mixture"):
    p, xu = 0.05, 0.3
    k = (1 - p * xu) / (1 - p)
    xi = U._Mixture([p, 1 - p], [DiscreteDistribution(np.array([1.0]), np.array([[xu]])), scaled_law(base, k)])
    report("transitory mixture: mean", lambda: mean(xi), p * xu + (1 - p) * k * Eb1)
    report("transitory mixture: probability at its lower end", lambda: end_probability(xi, False), p)
    xi2 = scaled_law(xi, 2.0)
    report("transitory mixture scaled by 2: mean", lambda: mean(xi2), 2 * (p * xu + (1 - p) * k * Eb1))
else:
    print("transitory mixture: no _Mixture at this commit")

# 3. The Bernoulli that #1916 fixes
report("Bernoulli(0.3) scaled by 2: mean", lambda: mean(scaled_law(Bernoulli(0.3), 2.0)), 0.6)
report("Bernoulli(0.3): step_values", lambda: step_values(Bernoulli(0.3)))


# 4. An object carrying both: atoms and pmv for its point mass alone, and weights and components for the whole
class Both:
    def __init__(self):
        self.atoms, self.pmv = np.array([[inf]]), np.array([prb])
        self.weights = np.array([prb, 1 - prb])
        self.components = [DiscreteDistribution(np.array([1.0]), np.array([[inf]])), scaled_law(base, s)]
        self.infimum, self.supremum = pm.infimum, pm.supremum


both = Both()
for name in ("_is_discrete", "_is_mixture"):
    if hasattr(U, name):
        report(f"both: {name}", lambda name=name: getattr(U, name)(both))
report("both: mean", lambda: mean(both), prb * inf + (1 - prb) * s * Eb1)
report("both scaled by 2: mean", lambda: mean(scaled_law(both, 2.0)), 2 * (prb * inf + (1 - prb) * s * Eb1))
