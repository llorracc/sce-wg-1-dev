"""What SciPy and SymPy write for a point mass, an affine change of a random variable, a finite discrete
distribution, a mixture and the Bernoulli. Run, not read: the names are looked up in the installed packages."""
import math
import scipy, sympy
from scipy import stats
print("SciPy", scipy.__version__, "| SymPy", sympy.__version__)

names = dir(stats)
for word in ("dirac", "degenerate", "deterministic", "delta", "pointmass", "point_mass", "constant"):
    print(f"scipy.stats names containing {word!r}:", [n for n in names if word in n.lower()])
print("scipy.stats capitalized names (the newer interface):", [n for n in names if n[:1].isupper() and not n.startswith("_")])
print("scipy.stats lower-case functions of a random variable:",
      [n for n in ("exp", "log", "abs", "truncate", "order_statistic", "make_distribution") if n in names])
X = stats.Normal(mu=0.0, sigma=1.0)
Y = 2.0 * X + 3.0
print("2.0*Normal(mu=0, sigma=1) + 3.0 ->", type(Y).__name__, "| mean", Y.mean(), "| sd", Y.standard_deviation())
Z = stats.exp(stats.truncate(X, -3, 3))
W = 1.5 * Z
print("1.5*exp(truncate(Normal, -3, 3)) ->", type(W).__name__, "| mean", W.mean(), "| mean of the unscaled", Z.mean())
print("bernoulli in scipy.stats:", "bernoulli" in names, "| Bernoulli (newer interface):", "Bernoulli" in names,
      "| Binomial:", "Binomial" in names)
print("rv_discrete in scipy.stats:", "rv_discrete" in names, "| Mixture:", "Mixture" in names,
      "| rv_histogram:", "rv_histogram" in names)
M = stats.Mixture([stats.Normal(mu=0.0, sigma=1.0), stats.Normal(mu=3.0, sigma=1.0)], weights=[0.25, 0.75])
print("Mixture(components, weights=...) mean:", M.mean())

import sympy.stats as ss
snames = dir(ss)
for word in ("dirac", "degenerate", "deterministic", "delta", "pointmass", "constant"):
    print(f"sympy.stats names containing {word!r}:", [n for n in snames if word in n.lower()])
print("sympy.stats: FiniteRV", "FiniteRV" in snames, "| Bernoulli", "Bernoulli" in snames,
      "| DiscreteMarkovChain", "DiscreteMarkovChain" in snames)
N = ss.Normal("N", 0, 1)
A = 3 + 2 * N
print("3 + 2*Normal('N', 0, 1): E =", ss.E(A), "| variance =", ss.variance(A))
F = ss.FiniteRV("F", {1: sympy.Rational(1, 4), 2: sympy.Rational(3, 4)})
print("FiniteRV('F', {1: 1/4, 2: 3/4}): E =", ss.E(F))
B = ss.Bernoulli("B", sympy.Rational(1, 3))
print("Bernoulli('B', 1/3): E =", ss.E(B))
T = sympy.Matrix([[sympy.Rational(1, 2), sympy.Rational(1, 2)], [sympy.Rational(1, 4), sympy.Rational(3, 4)]])
C = ss.DiscreteMarkovChain("C", [0, 1], T)
print("DiscreteMarkovChain attributes with 'stationary' or 'limiting':",
      [n for n in dir(C) if "station" in n.lower() or "limiting" in n.lower() or "fixed" in n.lower()])
print("stationary_distribution():", C.stationary_distribution())
