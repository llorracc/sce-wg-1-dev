"""
Two read-only checks on HARK at main (92dd6ba6), for jd_HARK-dev's question of 2026-12-06:
1. What IndShock's held() (inside _near_limit_nodes) says for PointMassAtInfimum today, at each end, so that the
   effect of making it a mixture (held() refuses anything with components) can be judged.
2. What ConsBufferStockModel's own copies (_law_mass_at_infimum, _law_expect, _law_bounds) give for a Bernoulli, an
   object with atoms and pmv that is not a DiscreteDistribution, against the shared tools.
"""
import numpy as np

import HARK
from HARK.distributions import Bernoulli, DiscreteDistribution, LogNormalTruncatedMeanOne, PointMassAtInfimum
from HARK.distributions.utils import end_order, end_probability, law_bounds, law_end
from HARK.ConsumptionSaving.ConsBufferStockModel import _law_bounds, _law_expect, _law_mass_at_infimum

print("HARK from", HARK.__file__)


def held(law, upper):
    # copied from _near_limit_nodes at 92dd6ba6 (ConsIndShockModel.py, about line 1358)
    if isinstance(law, DiscreteDistribution) or hasattr(law, "components"):
        return False
    x = law_bounds(law)[1 if upper else 0]
    return bool(np.isfinite(x)) and end_order(law, x, upper) is not None


for label, base in (
    ("base truncated at -3 and 3 sd", LogNormalTruncatedMeanOne(sigma=0.1, bot=-3.0, top=3.0)),
    ("base truncated below only", LogNormalTruncatedMeanOne(sigma=0.1, bot=-3.0, top=np.inf)),
):
    pm = PointMassAtInfimum(base, 0.05)
    lo, hi = law_bounds(pm)
    print(f"\nPointMassAtInfimum(prb 0.05), {label}: bounds {lo:.6f} {hi:.6f}")
    print(f"  end_order at the lower end: {end_order(pm, lo, False)}; at the upper end: "
          f"{end_order(pm, hi, True) if np.isfinite(hi) else 'infinite end'}")
    print(f"  held() lower: {held(pm, False)}; upper: {held(pm, True)}")
    print(f"  law_end lower: {law_end(pm, False)}; end_probability lower: {end_probability(pm, False):.6f}")

b = Bernoulli(0.3)
print("\nBernoulli(0.3): mass at 0 is 0.7, mean 0.3")
print(f"  BufferStock _law_bounds: {_law_bounds(b)}")
print(f"  BufferStock _law_mass_at_infimum: {_law_mass_at_infimum(b)}")
try:
    print(f"  BufferStock _law_expect(x): {_law_expect(b, lambda x: x)}")
except Exception as e:  # noqa: BLE001
    print(f"  BufferStock _law_expect(x): {type(e).__name__}: {e}")
print(f"  shared end_probability(lower) at main: {end_probability(b, False)}")
