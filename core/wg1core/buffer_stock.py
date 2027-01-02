"""A stationary buffer-stock problem: what the theory computes from its parameters and distributions alone, and a computed
solution with a bound on its distance from the true one.

The problem is the ontology of buffer-stock models', normalized by permanent income. A household with the resources m
consumes c and ends the period with the assets a = m − c, at least a_min; it enters the next one with m′ = (R/𝒢)a/ψ + ξ.
Its utility has the constant relative risk aversion ϱ, it discounts at β̊ = βℒ, and the two shocks are independent of
each other and over time, each with mean one.

- `Distribution` reads a shock's distribution as Bellman's package writes it out, and gives nodes for expectations.
- `Problem` holds the parameters and the quantities the theory builds from them, under the ontology's names.
- `step` is one step back of the period: from next period's consumption rule, the consumption the Euler equation asks for.
- `solve` finds the rule one step leaves as it is; `moves` says how much one step lowers and raises a rule at most, and
  `farthest` how far the true rule can then be from it.

The arguments are in schemas/theory-check.md, which also says what in the bound is an estimate. The module reads no
toolkit's file, and no stored solution enters here.
"""

from __future__ import annotations

import copy
import math

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq
from scipy.sparse import coo_matrix, csc_matrix, csr_matrix
from scipy.sparse.linalg import splu
from scipy.special import ndtr

FAR = 9.0  # where a normal without a bound is cut, in standard deviations: the probability beyond is below 1e-18
WIDE = 6.0  # the standard deviations over which ten nodes find a population's mean to a millionth; over 12 they miss it by a thousandth


class Unread(Exception):
    """What the check does not read, or does not know the theory of."""


class Distribution:
    """A shock's distribution: points with their probabilities, and lognormal parts between bounds, each with its weight.
    A part of weight zero is left out, and a lognormal without spread is a point. Its arguments are numbers, so the shock is
    drawn independently of the other one."""

    def __init__(self, tree):
        self.points, self.parts = [], []
        self._read(tree, 1.0)
        self.lowest = min([x for _, x in self.points] + [p["low"] for p in self.parts])
        self.highest = max([x for _, x in self.points] + [p["high"] for p in self.parts])
        self.bounded = all(p["low"] > 0 for p in self.parts) and self.highest < math.inf
        mean = self.expectation(lambda x: x)
        if abs(mean - 1) > 1e-9:
            raise Unread(f"a shock with the mean {mean:.10g}: the model's shocks have mean one")

    def _read(self, tree, weight: float) -> None:
        if weight == 0:
            return
        if not isinstance(tree, dict):
            self.points.append((weight, number(tree)))
            return
        family, given = tree.get("family"), tree.get("arguments")
        if family == "Mixture":
            for share, component in given:
                self._read(component, weight * number(share))
        elif family == "PointMass":
            self.points.append((weight, number(given[0])))
        elif family == "LogNormal":
            self._part(weight, *given, 0.0, math.inf)
        elif family == "TruncatedLogNormal":
            self._part(weight, *given)
        elif family == "Truncated" and isinstance(given[0], dict) and given[0].get("family") == "LogNormal":
            self._part(weight, *given[0]["arguments"], *given[1:])
        else:
            raise Unread(f"a distribution of the family {family!r}: this check reads lognormal ones, truncated or not, "
                         "point masses and mixtures of these")

    def _part(self, weight, mu, sigma, low, high) -> None:
        mu, sigma, low, high = (number(v) for v in (mu, sigma, low, high))
        if sigma == 0:                                              # the boundary of the family: PD_0000016 and PD_0000029
            point = math.exp(mu)
            if not low * (1 - 1e-12) <= point <= high * (1 + 1e-12):
                raise Unread(f"a lognormal without spread is the point {point:.10g}, and its bounds {low:.10g} and {high:.10g} leave that out")
            self.points.append((weight, point))
            return
        z = [max((math.log(low) - mu) / sigma, -FAR) if low > 0 else -FAR,
             min((math.log(high) - mu) / sigma, FAR) if high < math.inf else FAR]
        at, weights = between(*z, 200)
        self.parts.append({"weight": weight, "mu": mu, "sigma": sigma, "low": low, "high": high, "z": z,
                           "mass": float(weights @ np.exp(-at * at / 2))})

    def nodes(self, n: int, pieces: int = 1) -> tuple[np.ndarray, np.ndarray]:
        """Values and weights whose sums are the expectations of smooth functions: one for each point, and n for each of the
        pieces a part is cut into. A function with a corner costs less where the pieces are more."""
        x, w = [np.array([v]) for _, v in self.points], [np.array([q]) for q, _ in self.points]
        for p in self.parts:
            ends = np.linspace(*p["z"], pieces + 1)
            z, u = (np.concatenate(part) for part in zip(*(between(low, high, n) for low, high in zip(ends[:-1], ends[1:]))))
            x.append(np.exp(p["mu"] + p["sigma"] * z))
            w.append(p["weight"] * u * np.exp(-z * z / 2) / p["mass"])
        return np.concatenate(x), np.concatenate(w)

    def smooth(self, finer: int = 1) -> tuple[np.ndarray, np.ndarray]:
        """Nodes for the expectation of a function without corners: ten on each of the pieces into which the widest part has to be cut for none
        to be wider than `WIDE`, or on `finer` times as many."""
        widest = max((p["z"][1] - p["z"][0] for p in self.parts), default=0.0)
        return self.nodes(10, finer * max(1, math.ceil(widest / WIDE - 1e-9)))

    def below(self, x: np.ndarray) -> np.ndarray:
        """The probability of a value of at most x."""
        out = sum((q * (np.asarray(x) >= value) for q, value in self.points), np.zeros(np.shape(x)))
        for p in self.parts:
            with np.errstate(divide="ignore"):
                z = np.clip((np.log(np.maximum(x, 0)) - p["mu"]) / p["sigma"], *p["z"])
            low, high = ndtr(p["z"][0]), ndtr(p["z"][1])
            out = out + p["weight"] * (ndtr(z) - low) / (high - low)
        return out

    def expectation(self, f) -> float:
        x, w = self.nodes(120)
        return float(w @ f(x))

    def amiss(self, x: np.ndarray, w: np.ndarray, whose: str, shock: str) -> tuple[float, str] | None:
        """Why nodes cannot stand for this distribution of a shock, or None where they can: each has to be in its support, and each of its
        points to have its own probability among them. In words, after how much of the probability is where it should not be."""
        at = [np.isclose(x, value, rtol=1e-12, atol=1e-12) for _, value in self.points]
        beyond = ~np.any([*at, *((p["low"] <= x) & (x <= p["high"]) for p in self.parts)], axis=0)
        if beyond.any():
            many, share = len(np.unique(x[beyond])), float(w[beyond].sum())
            together, lie = (" together", "lie") if many > 1 else ("", "lies")
            return share, (f"{many} of {whose} {len(np.unique(x))} values of {shock}, with probability {share:.4g}{together}, {lie} outside the "
                           f"model's range ({self.in_words()})")
        for here, (q, value) in zip(at, self.points):
            if abs(w[here].sum() - q) > 1e-9:
                return abs(float(w[here].sum()) - q), (f"{shock} = {value:.7g} has the probability {w[here].sum():.7g} among {whose} values, and "
                                                       f"{q:.7g} in the model")
        return None

    def in_words(self) -> str:
        """The values that it can have."""
        points, alone = [f"{value:.7g}" for _, value in self.points], "" if self.parts or len(self.points) > 1 else " alone"
        return " or ".join([*points, *(f"{p['low']:.7g} to {p['high']:.7g}" if p["high"] < math.inf else f"above {p['low']:.7g}"
                                       for p in self.parts)]) + alone


def number(argument) -> float:
    """An argument of a shock's distribution. One that names the other shock, or the household's state, is stated as its text."""
    try:
        return float(argument)
    except (TypeError, ValueError):
        raise Unread(f"a shock whose distribution has the argument {argument!r}, which is no number: this check knows shocks "
                     "that are drawn independently of each other and of the household's state") from None


def natural_limit(lowest_xi: float, lowest_psi: float, R_by_G: float) -> float:
    """The natural limit on borrowing: the lowest assets from which a household can repay what it owes whatever shocks follow, so even
    where every period to come brings the lowest ξ and the lowest ψ. It is zero where the lowest ξ is, and there is none where ψ never
    falls below R/𝒢."""
    if lowest_xi == 0:
        return 0.0
    return -lowest_xi * lowest_psi / (R_by_G - lowest_psi) if R_by_G > lowest_psi else -math.inf


def between(low: float, high: float, n: int) -> tuple[np.ndarray, np.ndarray]:
    """The Gauss–Legendre nodes and weights on an interval."""
    x, w = leggauss(n)
    return (low + high) / 2 + (high - low) / 2 * x, (high - low) / 2 * w


class Problem:
    """The parameters, the distributions, and what the theory builds from them. `natural` is the natural limit on borrowing, and
    `binds` says that the constraint in force is the artificial one, since `limit` is higher. Where `pairs` holds nodes of the
    two shocks, `step` takes expectations over them, and the problem is that of a household that faces these nodes."""

    def __init__(self, beta, survival, rho, R, G, psi: Distribution, xi: Distribution, limit=None):
        self.rho, self.R, self.G, self.psi, self.xi, self.pairs = rho, R, G, psi, xi, None
        self.discount, self.immortal = beta * survival, survival == 1
        self.natural = natural_limit(xi.lowest, psi.lowest, R / G)
        if limit is not None and limit > 0:
            raise Unread(f"a borrowing limit above zero, {limit:g}")
        self.binds = limit is not None and limit > self.natural
        self.p_worst = 0.0 if self.binds else sum(q for q, x in xi.points if x == 0)
        if not self.binds and self.p_worst == 0:
            raise Unread("a natural borrowing limit that no zero-income event sets: this check knows the artificial "
                         "constraint above the natural one, and the natural one where income is zero with positive "
                         "probability")
        self.a_min = float(limit) if self.binds else 0.0
        E = psi.expectation
        self.E_psi_inv = E(lambda x: 1 / x)
        self.thorn = (self.discount * R) ** (1 / rho)
        self.thorn_R = self.thorn / R
        self.thorn_G_mod = self.thorn / G * self.E_psi_inv
        self.wrp = self.p_worst ** (1 / rho) * self.thorn_R
        self.fhw = G / R
        self.h = 1 / (1 - G / R) if G < R else math.inf
        self.vaf = self.discount * G ** (1 - rho) * E(lambda x: x ** (1 - rho))
        self.g_beta_R = self.discount * R * G ** -rho * E(lambda x: x ** -rho)
        self.mpc_min = max(0.0, 1 - self.thorn_R)
        self.mpc_max = 1 - self.wrp

    def on(self, psi: np.ndarray, xi: np.ndarray, weights: np.ndarray) -> Problem:
        """The same problem for a household that faces these pairs of shocks."""
        out = copy.copy(self)
        out.pairs = psi, xi, weights
        return out

    def mean_inverse(self) -> float:
        """E[ψ⁻¹], over the pairs of shocks the household faces where it has some."""
        return self.E_psi_inv if self.pairs is None else float(self.pairs[2] @ (1 / self.pairs[0]))

    def expected_change(self, m, c):
        """The expected change of resources from one period to the next, under the distributions."""
        return self.R / self.G * self.E_psi_inv * (m - c) + 1 - m

    def worth(self, marginal_value):
        """The consumption whose marginal utility is β̊ times a marginal value of assets."""
        return (self.discount * marginal_value) ** (-1 / self.rho)


# One step back of the period ---------------------------------------------------------------------------------------------

def outcomes(problem: Problem, a: np.ndarray, corners, n: int):
    """What can follow the assets a: one block after another of the next period's resources, a row for each of the assets,
    with the outcomes' weights and their ψ.

    They are the problem's pairs of shocks where it has some. Otherwise their sums stand for expectations under the
    distributions: n nodes over each part of ψ, and n/2 over each piece of a part of ξ. The pieces meet where next period's
    resources pass one of the `corners` of the rule that is read there, a number or several, so that no piece holds one."""
    p = problem
    if p.pairs is not None:
        psi, xi, w = p.pairs
        yield a[:, None] * (p.R / p.G) / psi + xi, w, psi
        return
    psi, w_psi = p.psi.nodes(n)
    before = a[:, None] * (p.R / p.G) / psi                       # next period's resources before income, for each a and ψ
    for q, x in p.xi.points:
        yield before + x, q * w_psi, psi
    z0, w0 = leggauss(n // 2)
    for part in p.xi.parts:
        low, high = part["z"]
        least, most = (before.min(), before.max()) + np.exp(part["mu"] + part["sigma"] * np.array([low, high]))
        lo = low
        for corner in (*(c for c in np.unique(corners) if least < c < most), math.inf):
            room = corner - before
            hi = np.where(room > 0, (np.log(np.where(room > 0, room, 1.0)) - part["mu"]) / part["sigma"], low)
            hi = np.clip(hi, low, high)[..., None]
            z = (lo + hi) / 2 + (hi - lo) / 2 * z0
            w = part["weight"] / part["mass"] * w_psi[:, None] * (hi - lo) / 2 * w0 * np.exp(-z * z / 2)
            yield before[..., None] + np.exp(part["mu"] + part["sigma"] * z), w, psi[:, None]
            lo = hi


def step(problem: Problem, rule, a: np.ndarray, n: int, derivatives: bool = False):
    """For a household that ends the period with the assets a and follows `rule` in the next: the consumption the Euler
    equation asks for, its slope in a, and, on request, its logarithm's derivatives in the logarithms of the rule's points.
    `outcomes` says what the expectation is over, and what the n nodes are."""
    p = problem
    total, slope = np.zeros(len(a)), np.zeros(len(a))
    count = len(rule.x) + 1 if derivatives else 0                 # the rule's segments, those below and above its points too
    left, right = np.zeros(len(a) * count), np.zeros(len(a) * count)
    for m, w, psi in outcomes(p, a, rule.corner, n):
        c, mpc, where, share = rule.read(m)
        term = w * (p.G * psi * c) ** -p.rho
        axes = tuple(range(1, m.ndim))
        total += term.sum(axes)
        slope += (term * mpc / c / psi).sum(axes) * (p.R / p.G)
        if derivatives:
            at = (np.arange(len(a)).reshape((-1,) + (1,) * (m.ndim - 1)) * count + where).ravel()
            moved = term * (1 - mpc) / c
            left += np.bincount(at, (moved * (1 - share)).ravel(), len(left))
            right += np.bincount(at, (moved * share).ravel(), len(right))
    c = (p.discount * p.R * total) ** (-1 / p.rho)
    change = c * slope / total
    if not derivatives:
        return c, change, None
    y = np.concatenate([[0.0], rule.y, [0.0]])
    left, right = (part.reshape(len(a), count) for part in (left, right))
    return c, change, (left[:, 1:] * y[1:-1] + right[:, :-1] * y[1:-1]) / total[:, None]


def cubics(x: np.ndarray, y: np.ndarray, slopes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Between each two points the cubic that has their values and their slopes: its second and its third coefficient, where the
    first two are the value and the slope at the point it starts from."""
    h = np.diff(x)
    chord = np.diff(y) / h
    return (3 * chord - 2 * slopes[..., :-1] - slopes[..., 1:]) / h, (slopes[..., :-1] + slopes[..., 1:] - 2 * chord) / h**2


def pieces(a_min: float, x: np.ndarray, y: np.ndarray, change: np.ndarray, last: float):
    """The pieces of a rule through the points (x, y), or of one in each row: below the first point a line from (a_min, 0), then
    between two points the cubic that keeps the slope at each, and above the last point a line with the slope `last`. `change`
    is dy/da at the points, where a = x − y. For each piece: where it starts, the value, the slope and the two further
    coefficients there; and apart from these, its width."""
    slopes = change / (1 + change)                                # from dy/da to dy/dx
    one, (second, third) = np.ones(x.shape[:-1] + (1,)), cubics(x, y, slopes)
    return ((np.concatenate([a_min * one, x], -1), np.concatenate([0 * one, y], -1),
             np.concatenate([y[..., :1] / (x[..., :1] - a_min), slopes[..., :-1], last * one], -1),
             np.concatenate([0 * one, second, 0 * one], -1), np.concatenate([0 * one, third, 0 * one], -1)),
            np.concatenate([x[..., :1] - a_min, np.diff(x), math.inf * one], -1))


def proper(cubic, width) -> bool:
    """Whether the slope is from zero to one on every piece. On a cubic it is least and greatest at the ends or where it turns."""
    _, _, s, second, third = cubic
    width = np.where(np.isfinite(width), width, 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        turns = np.clip(np.nan_to_num(-second / (3 * third)), 0, width)
    slopes = np.stack([s + t * (2 * second + 3 * third * t) for t in (0 * width, turns, width)])
    return bool(slopes.min() >= 0 and slopes.max() <= 1 + 1e-12)


class Rule:
    """A consumption rule through the points (a + c, c), with its slope at each: a cubic between two points that keeps
    both slopes. Below the first point it is the line from the lowest resources, which is the constraint where that binds;
    above the last its slope is the limiting MPC."""

    def __init__(self, problem: Problem, a: np.ndarray, c: np.ndarray, change: np.ndarray):
        self.a, self.x, self.y = a, a + c, c
        self.cubic, self.width = pieces(problem.a_min, self.x, c, change, problem.mpc_min)
        self.corner = self.x[0] if problem.binds else -math.inf

    def read(self, m: np.ndarray):
        """The rule's value and slope at m, the segment m is on, and how far along it, from zero to one."""
        where = np.searchsorted(self.x, m, side="right")
        x, y, s, second, third = (part[where] for part in self.cubic)
        t = m - x
        return y + t * (s + t * (second + t * third)), s + t * (2 * second + 3 * t * third), where, t / self.width[where]

    def __call__(self, m):
        return self.read(np.asarray(m, dtype=float))[0]

    def is_proper(self) -> bool:
        """Whether the rule never falls and never spends more than there is, which the bound asks of a rule."""
        return proper(self.cubic, self.width)


def moves(problem: Problem, rule: Rule, at: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, float]:
    """How much one step moves a rule, as shares of it: at the resources at + c, where c is what the step gives at the
    assets `at`; and above the last of these, the most.

    Where the constraint binds and the first of the assets is the least, the first move is the most between the rule's
    corner and the step's: there one of the two spends all it may and the other no less than at its corner. Above the last
    of the assets every resource that can follow must be beyond the rule's last point, where it is a line with the limiting
    slope. The step gives a rule with that slope too in the limit, and what lies between the two only rises toward
    `limit`, so it is no larger there than at one of the two ends."""
    share = c / rule(at + c) - 1
    if problem.binds and at[0] == problem.a_min:
        share[0] = c[0] / rule.y[0] - 1
    line = rule.y[-1] - problem.mpc_min * rule.x[-1]
    limit = problem.fhw * (line + problem.mpc_min) - line
    last = rule(at[-1] + c[-1])
    return share, float(max(abs(c[-1] - last), abs(limit)) / last)


def farthest(problem: Problem, down: float, up: float) -> float:
    """How far the true rule can be from a rule, as a share of the rule and at any m, where one step moves the rule down
    and up by at most these shares of itself. Infinite where that gives no bound."""
    t = problem.thorn_R
    return max(down / (1 - t * (1 - down)), up / (1 - t * (1 + up))) if t * (1 + up) < 1 else math.inf


@np.errstate(invalid="ignore")                                    # a rule on the way may go below zero, and then has no bound
def solve(problem: Problem, goal: float, most: int = 3000) -> tuple[Rule, float]:
    """A computed solution, and how far the true one can be from it at any m: at most `goal`, unless no more can be done.

    The rule is found at given end-of-period assets, ten steps back from a rough start and then by Newton's method on the
    Euler equation. One step from it, taken at those assets, between them and far beyond them, gives the bound; the
    expectation is then taken with more nodes, and with more still at every fifth point, whose difference enters the
    bound. So the bound holds whatever the method made of the rule, if the rule never falls and never spends more than
    there is, which is asked of every piece of it. While it is above the goal, points are added where the
    step moved the rule by too much, beyond the last one too: where human wealth is infinite, consumption comes near its
    limiting line only at very large resources."""
    p, n = problem, 24
    a = p.a_min + np.concatenate([[0.0] if p.binds else [], np.geomspace(1e-6 if p.binds else 1e-10, 1e8, 120)])
    rule = Rule(p, a, 0.5 * np.maximum(a - p.a_min, 1e-3 if p.binds else 0), np.ones(len(a)))
    allowed, early, best, tries = goal * (1 - p.thorn_R) / 3, 10, (math.inf, rule), 0
    while True:
        for round_ in range(early + 25):
            newton = round_ >= early
            c, change, derivatives = step(p, rule, a, n, newton)
            gap = np.log(c / rule.y)
            if newton:
                try:
                    c = rule.y * np.exp(np.clip(splu(csc_matrix(np.eye(len(a)) - derivatives)).solve(gap), -0.7, 0.7))
                except RuntimeError:                              # the matrix has no inverse, so the step back stands as it is
                    pass
            rule = Rule(p, a, c, change)
            if newton and np.abs(gap).max() < allowed / 30:
                break
        above, ratios = a - p.a_min, 1.4 ** np.arange(1, 25)
        middle = np.where(above[:-1] > 0, np.sqrt(above[:-1] * above[1:]), above[1:] / 2)
        first, last = above[above > 0][0], above[-1]
        near = np.concatenate([middle, first / ratios, last * ratios])
        at = np.concatenate([a, p.a_min + np.concatenate([near, first / 10.0 ** np.arange(4, 9), last * 10.0 ** np.arange(4, 9)])])
        c, change, _ = step(p, rule, at, 3 * n // 2)
        moved, beyond = moves(p, rule, at, c)
        nodes = 0.0 if p.pairs is not None else np.abs(step(p, rule, at[::5], 9 * n // 4)[0] / c[::5] - 1).max()
        within = farthest(p, max(-moved.min(), beyond) + nodes, max(moved.max(), beyond) + nodes) if rule.is_proper() else math.inf
        best, tries = ((within, rule), 0) if within < best[0] else (best, tries + 1)
        moved = np.abs(moved)
        more_nodes = p.pairs is None and max(moved[: len(a)].max(), nodes) > allowed      # the nodes are what is wanting
        new = len(a) + np.flatnonzero((moved[len(a): len(a) + len(near)] > allowed) & (near < 1e60))
        if within <= goal or len(a) >= most or n > 100 or tries == 3 or not (more_nodes or len(new)):
            return best[1], best[0]
        n = 3 * n // 2 if more_nodes else n
        pick = np.concatenate([np.arange(len(a)), new])
        pick = pick[np.argsort(at[pick])]
        a, rule, early = at[pick], Rule(p, at[pick], c[pick], change[pick]), 0


class Settled:
    """The stationary distribution of a population whose members all follow a rule: what each kind of agent has `of` k, m, c
    and a, with the `share` of the agents who are of that kind; the `means` of these; and the share `least` of agents left
    with the least assets."""

    def __init__(self, of: dict[str, np.ndarray], share: np.ndarray, least: float, points: np.ndarray):
        self.of, self.share, self.least, self.points = of, share / share.sum(), least, points
        self.means = {name: float(self.share @ values) for name, values in of.items()}
        order = np.argsort(of["a"])
        self.left, self.up_to = of["a"][order], np.concatenate([[0.0], np.cumsum(self.share[order])])

    def reached(self, at) -> np.ndarray:
        """The share of agents left with at most these assets."""
        return self.up_to[np.searchsorted(self.left, at, side="right")]

    def edges(self, cells: int) -> tuple[np.ndarray, np.ndarray]:
        """Assets that part the agents who are left with more than the least into this many cells, and the share of agents near
        each. On nodes some values of the assets hold a share of the agents each, and where these are is computed to about the
        distance between two points. So the agents within three of those may stand on either side of an edge. Each edge is
        placed where they are few and the cells come near to equal shares. There is none where nobody is left with more."""
        gap = np.diff(self.points)
        at = (self.points[1:-1])[(self.reached(self.points[1:-1]) > self.least) & (self.reached(self.points[1:-1]) < 1)]
        if not len(at):
            return at, at
        around = 3 * np.interp(at, self.points[1:], gap)
        near = self.reached(at + around) - self.reached(at - around)
        levels = self.least + (1 - self.least) * np.arange(1, cells) / cells
        chosen = np.unique([np.argmin(near + np.abs(self.reached(at) - level) / 10) for level in levels])
        return at[chosen], near[chosen]


def onto(points: np.ndarray, goes: np.ndarray, likely: np.ndarray) -> csr_matrix:
    """Where the members of a population go in a step, onto these points: whoever is in a row of `goes`, to the values in that row, with
    the probabilities `likely`. What falls between two points goes to both, in the shares that keep its mean, and what is beyond them all to the
    nearest. A column of the matrix says where those of a row are then."""
    n, start = len(points), np.repeat(np.arange(len(goes)), len(likely))
    to = np.clip(goes, points[0], points[-1]).ravel()
    i = np.clip(np.searchsorted(points, to, side="right") - 1, 0, n - 2)
    up, share = (to - points[i]) / (points[i + 1] - points[i]), np.tile(likely, len(goes))
    return coo_matrix((np.concatenate([share * (1 - up), share * up]), (np.concatenate([i, i + 1]), np.concatenate([start, start]))),
                      shape=(n, len(goes))).tocsr()


def at_rest(*steps: csr_matrix) -> np.ndarray | None:
    """The shares of a population that a period leaves as they are, which takes these steps one after the other. All begin on the first of
    the points, and periods pass until one moves next to nobody. None where they never come to an end."""
    now = np.zeros(steps[0].shape[1])
    now[0] = 1.0
    for _ in range(20000):
        then = now
        for step in steps:
            then = step @ then
        if np.abs(then - now).sum() < 1e-13:
            return now
        now = then
    return None


def stationary(problem: Problem, rule, corner: float, neutral: bool, points: int = 2000, finer: int = 2) -> Settled | None:
    """The stationary distribution of a population whose members all follow a rule, where agents are left with the least
    assets who have resources of at most `corner`. Where `neutral` is true it is the distribution under the
    permanent-income-neutral measure, which gives a pair of shocks its probability times ψ.

    Assets stand on points (`onto`). A first pass on few points says how far up the population comes, and the points of the
    second are where it is. Without pairs of shocks they are drawn from the distributions: with the nodes of ψ that are enough for a
    smooth function or `finer` times as many, and with those of ξ in six pieces or `finer` times as many, since what is left of resources
    has a corner in ξ. A household whose resources are where the rule cannot be read goes to the last point. None where the periods never
    come to an end, or where the last points hold anyone."""
    p = problem
    if p.pairs is not None:
        psi, xi, w = p.pairs
    else:
        (x, u), (y, v) = p.psi.smooth(finer), p.xi.nodes(4, 6 * finer)
        psi, xi, w = np.repeat(x, len(y)), np.tile(y, len(x)), np.outer(u, v).ravel()
    w = w * psi if neutral else w
    w = w / w.sum()

    def settle(a):
        m = a[:, None] * (p.R / p.G) / psi + xi
        c = np.asarray(rule(m))
        left = np.clip(np.where(np.isfinite(c), m - c, a[-1]), p.a_min, a[-1])
        now = at_rest(onto(a, left, w))
        if now is None or now[-20:].sum() > 1e-12:
            return None
        return m, np.where(np.isfinite(c), c, 0.0), left, now     # nobody is where c is none

    far = np.geomspace(1e-8, 1e4, 500)
    first = settle(p.a_min + np.concatenate([[0.0], far]))
    if first is None:
        return None
    top = 1.1 * far[min(np.flatnonzero(first[3] > 1e-14)[-1], len(far) - 1)]
    a = p.a_min + np.unique(np.concatenate([[0.0], np.geomspace(1e-8, top, points // 4), np.linspace(0, top, points - points // 4), far[far > top]]))
    found = settle(a)
    if found is None:
        return None
    m, c, left, now = found
    if p.pairs is not None:
        least = (m <= corner + 1e-12 * max(1, abs(corner))) @ w
    else:                                                         # the share has a jump in ξ, so not over nodes
        least = p.xi.below(corner - a[:, None] * (p.R / p.G) / x) @ (u * x / (u @ x) if neutral else u)
    share = now[:, None] * w
    some = share > 0
    of = {"k": np.broadcast_to(a[:, None], m.shape), "m": m, "c[~]": c, "a": left}
    return Settled({name: values[some] for name, values in of.items()}, share[some], float(now @ least), a)


def target(problem: Problem, rule: Rule) -> float | None:
    """The resources that a household following the rule expects to keep, where there is one such m."""
    change = problem.expected_change(rule.x, rule.y)
    i = np.flatnonzero((change[:-1] > 0) != (change[1:] > 0))
    return float(brentq(lambda m: problem.expected_change(m, rule(m)), rule.x[i[0]], rule.x[i[0] + 1])) if len(i) == 1 else None


def target_assets(problem: Problem, rule, corner: float, points: np.ndarray, n: int) -> float | None:
    """k̄, the assets that a household which begins a period with them expects to end it with, E[a | k̄] = k̄, by a rule whose constraint
    binds up to the resources `corner`, and whose slope can jump at its `points`. The expectation is that of `outcomes`, over n nodes or
    over the problem's pairs of shocks. None where no assets are such, or more than one are."""
    def gained(k, corners):
        total = np.zeros(len(k))
        for m, w, _ in outcomes(problem, k, corners, n):
            total += np.sum(w * (m - rule(m)), axis=tuple(range(1, m.ndim)))
        return total - k

    def exactly(k):
        return gained(np.array([k]), np.append(points, corner))[0]

    at = problem.a_min + np.concatenate([[0.0], np.geomspace(1e-6, 1e4, 200)])
    more = gained(at, corner) > 0                                 # without the points, of which a rule can have thousands
    if not more.any():
        return problem.a_min                                      # which is all that a household with the least assets then keeps
    i = np.flatnonzero(more[:-1] != more[1:])
    if len(i) != 1:
        return None
    low, high = i[0], i[0] + 1
    while low > 0 and exactly(at[low]) <= 0:                      # with the points it can be further down, or further up
        low -= 1
    while high < len(at) - 1 and exactly(at[high]) > 0:
        high += 1
    return float(brentq(exactly, at[low], at[high], xtol=1e-14))
