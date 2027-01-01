"""The database's techniques written as code, to show that each definition fixes its result.

Each function computes what its row's definition says, and nothing more: the tests check them against properties the
definitions imply, and a toolkit's construction can be checked against them. They are no toolkit's code and are not
meant to be fast.
"""

from __future__ import annotations

import itertools

import numpy as np

EXTENSIONS = ("none", "linear", "constant")
ABOVE = (*EXTENSIONS, "limiting-line")  # above the last point, an interpolation may also approach a limiting line


def multi_exponential_grid(count: int, least: float, top: float, nesting: int, bound: float = 0.0,
                           kinked: bool = False) -> np.ndarray:
    """NT_0000014: points bound + x, x running over count points from least to top, equally spaced after
    x -> ln(1 + x) is applied nesting times; with nesting 0, equally spaced in ln x; with -1, equally spaced. With
    kinked, the bound itself is a point as well."""
    if count < 1 or not 0 < least < top or nesting < -1:
        raise ValueError("count from one, 0 < least < top, nesting from -1")
    if nesting == -1:
        x = np.linspace(least, top, count)
    elif nesting == 0:
        x = np.exp(np.linspace(np.log(least), np.log(top), count))
    else:
        lo, hi = least, top
        for _ in range(nesting):
            lo, hi = np.log1p(lo), np.log1p(hi)
        x = np.linspace(lo, hi, count)
        for _ in range(nesting):
            x = np.expm1(x)
    points = bound + x
    return np.concatenate([[bound], points]) if kinked else points


def exponential_grid(count: int, least: float, top: float, bound: float = 0.0, kinked: bool = False) -> np.ndarray:
    """NT_0000022: points bound + x, x running over count points from least to top, each a constant multiple of the one
    before it. With kinked, the bound itself is a point as well."""
    if count < 1 or not 0 < least < top:
        raise ValueError("count from one, 0 < least < top")
    points = bound + least * (top / least) ** (np.arange(count) / max(count - 1, 1))
    return np.concatenate([[bound], points]) if kinked else points


def grid_independence(reported, count: int, most: int):
    """NT_0000023: double the number of points, from count, until the numbers that reported(points) gives, in the digits in
    which the run reports them, are the same on two successive grids, or the next grid would have more than most points.
    Returns the finer grid's numbers, how many points it has and whether the numbers are independent of the grid."""
    numbers = reported(count)
    while 2 * count <= most:
        count *= 2
        finer = reported(count)
        if finer == numbers:
            return finer, count, True
        numbers = finer
    return numbers, count, False


def gauss_legendre(n: int, a: float, b: float) -> tuple[np.ndarray, np.ndarray]:
    """The n-point Gauss-Legendre rule carried linearly onto [a, b]: nodes and weights."""
    nodes, weights = np.polynomial.legendre.leggauss(n)
    half = (b - a) / 2
    return a + half * (nodes + 1), half * weights


def gauss_legendre_in_pieces(f, density, cuts, n: int) -> float:
    """NT_0000013: the integral of f against a distribution with the given density, over the closed pieces between
    consecutive cuts, each by the n-point Gauss-Legendre rule."""
    total = 0.0
    for a, b in itertools.pairwise(cuts):
        x, w = gauss_legendre(n, a, b)
        total += float(np.sum(w * f(x) * density(x)))
    return total


def weighted_sum(f, shocks) -> float:
    """NT_0000012, the weighted sum: the exact expectation of f against the product of discretizations, each given as
    its points and their probabilities, as an approximation of the ontology of probability distributions gives them."""
    total = 0.0
    for combo in itertools.product(*(zip(points, probs) for points, probs in shocks)):
        weight = float(np.prod([p for _, p in combo]))
        total += weight * f(*(x for x, _ in combo))
    return total


def limiting_line(x, x_n, y_n, s_n, intercept: float, slope: float) -> np.ndarray:
    """Above the last point x_n, with value y_n and slope s_n: b + m*x - g*exp(k*(x - x_n)), with b the intercept, m
    the slope, g = b + m*x_n - y_n, and k = (m - s_n)/g where that is negative, k = 0 otherwise. It passes through the
    last point, keeps its slope there where k is negative, and tends to the line b + m*x."""
    x = np.asarray(x, float)
    g = intercept + slope * x_n - y_n
    k = (slope - s_n) / g if g * (slope - s_n) < 0 else 0.0
    return intercept + slope * x - g * np.exp(k * (x - x_n))


def _extend(x, x0, y0, slope, how):
    if how == "none":
        return np.full_like(x, np.nan, dtype=float)
    if how == "constant":
        return np.full_like(x, y0, dtype=float)
    return y0 + slope * (x - x0)


def linear_interpolation(points, values, x, below: str = "none", above: str = "none", intercept: float | None = None,
                         slope: float | None = None) -> np.ndarray:
    """NT_0000015: between neighboring points the line through their values; below the first point and above the last,
    no value, the end segment continued, or the end value; and above the last, also the limiting line with the
    intercept and slope given, leaving the last point with the last segment's slope."""
    if below not in EXTENSIONS or above not in ABOVE:
        raise ValueError(f"below is among {EXTENSIONS} and above among {ABOVE}")
    if (above == "limiting-line") != (intercept is not None and slope is not None):
        raise ValueError("the limiting line takes an intercept and a slope, and only it does")
    p, v, x = np.asarray(points, float), np.asarray(values, float), np.asarray(x, float)
    out = np.interp(x, p, v)
    lo, hi = x < p[0], x > p[-1]
    out[lo] = _extend(x[lo], p[0], v[0], (v[1] - v[0]) / (p[1] - p[0]), below)
    last = (v[-1] - v[-2]) / (p[-1] - p[-2])
    out[hi] = (limiting_line(x[hi], p[-1], v[-1], last, intercept, slope) if above == "limiting-line"
               else _extend(x[hi], p[-1], v[-1], last, above))
    return out


def cubic_hermite_interpolation(points, values, slopes, x, below: str = "none", above: str = "none",
                                intercept: float | None = None, slope: float | None = None) -> np.ndarray:
    """NT_0000016: between neighboring points the cubic taking the values and the given slopes at both; below the first
    point and above the last, no value, the line with the end's given slope, or the end value; and above the last, also
    the limiting line with the intercept and slope given, leaving the last point with its given slope."""
    if below not in EXTENSIONS or above not in ABOVE:
        raise ValueError(f"below is among {EXTENSIONS} and above among {ABOVE}")
    if (above == "limiting-line") != (intercept is not None and slope is not None):
        raise ValueError("the limiting line takes an intercept and a slope, and only it does")
    p, v, s, x = (np.asarray(a, float) for a in (points, values, slopes, x))
    out = np.empty_like(x)
    inside = (x >= p[0]) & (x <= p[-1])
    i = np.clip(np.searchsorted(p, x[inside], side="right") - 1, 0, len(p) - 2)
    h = p[i + 1] - p[i]
    t = (x[inside] - p[i]) / h
    h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
    out[inside] = h00 * v[i] + h10 * h * s[i] + h01 * v[i + 1] + h11 * h * s[i + 1]
    lo, hi = x < p[0], x > p[-1]
    out[lo] = _extend(x[lo], p[0], v[0], s[0], below)
    out[hi] = (limiting_line(x[hi], p[-1], v[-1], s[-1], intercept, slope) if above == "limiting-line"
               else _extend(x[hi], p[-1], v[-1], s[-1], above))
    return out


def iteration_to_a_tolerance(step, start, distance, tolerance: float, most: int):
    """NT_0000017: apply step from start until distance(previous, next) < tolerance, or most iterations are done.
    Returns the last rule, the number of iterations and whether it converged."""
    rule = start
    for done in range(1, most + 1):
        following = step(rule)
        if distance(rule, following) < tolerance:
            return following, done, True
        rule = following
    return rule, most, False
