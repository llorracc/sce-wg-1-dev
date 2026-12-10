"""PointMassAtInfimum's mean, and the same distribution written as a mixture, against the number of quadrature nodes."""
import numpy as np
from HARK.distributions import DiscreteDistribution, LogNormalTruncatedMeanOne, PointMassAtInfimum, expected_continuous, scaled_law
from HARK.distributions import utils as U

base = LogNormalTruncatedMeanOne(sigma=0.1, bot=-3.0, top=3.0)
pm = PointMassAtInfimum(base, 0.05)
inf, s = float(pm.infimum[0]), float(pm.scale)
mix = U._Mixture([0.05, 0.95], [DiscreteDistribution(np.array([1.0]), np.array([[inf]])), scaled_law(base, s)])
for n in (4, 8, 16, 32):
    a = float(np.ravel(expected_continuous(func=lambda x: x, dstns=[pm], nodes=n))[0])
    b = float(np.ravel(expected_continuous(func=lambda x: x, dstns=[mix], nodes=n))[0])
    print(f"nodes {n:2d}: PointMassAtInfimum {a - 1:+.2e}   as a mixture {b - 1:+.2e}")
