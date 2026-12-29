"""A household with persistent income: what the theory computes from its parameters and its income alone, and a computed solution
with a bound on its distance from the true one.

A household has the resources m, and its log labor endowment is z. It consumes c and ends the period with the assets a = m − c, at
least a_min; it enters the next one with m′ = Ra + wℓ(z′), where z′ is drawn given z. Its utility has the constant relative risk
aversion μ, it discounts at β, and nothing grows.

- `Household` holds the parameters, an income for each of finitely many states, and the probabilities of going from one state to
  another: a chain. `tauchen` and `rouwenhorst` make the two chains that are commonly used for an AR(1).
- `Autoregressive` is the household whose z is the AR(1) itself. Its states are the nodes of a quadrature, with the normal density
  for their weights, so there are many of them, and nobody chose them for a solution.
- `step` is one step back of the period, in every state at once: from next period's rules, the consumption the Euler equation asks for.
- `solve` finds the rules one step leaves as they are, and bounds how far the true ones can be from them, by the argument that
  buffer_stock.py uses for its household.

The arguments are in schemas/theory-check.md, "A household with persistent income", which also says what in the bound is an
estimate. The module reads no toolkit's file, and no stored solution enters here.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.special import ndtr

from .buffer_stock import Unread, farthest, pieces, proper

WIDTH = 8.0                                                       # how far the AR(1)'s own states reach, in standard deviations of z
PER_DRAW = 8                                                      # how many of their spacings a standard deviation of ε has at first
STATES = 2000                                                     # and how many of them there may be
ENDS = np.array([95 / 288, 317 / 240, 23 / 30, 793 / 720, 157 / 160])  # Gregory's weights at the end of a sum over even spacings


# Income ------------------------------------------------------------------------------------------------------------------

def tauchen(rho: float, sigma: float, states: int, bound: float) -> tuple[np.ndarray, np.ndarray]:
    """Tauchen's chain for z′ = ρz + ε, where σ is the standard deviation of z: values of z evenly spaced up to `bound` standard
    deviations either way, and the probability from each that z′ falls nearer to one than to any other."""
    z = np.linspace(-bound * sigma, bound * sigma, states)
    cuts = np.concatenate([[-np.inf], (z[1:] + z[:-1]) / 2, [np.inf]])
    at = (cuts - rho * z[:, None]) / (sigma * math.sqrt(1 - rho**2))
    moves = np.maximum(np.diff(ndtr(at)), -np.diff(ndtr(-at)))    # the same number, and in a tail one of the two is the exact one
    return z, moves / moves.sum(1, keepdims=True)


def rouwenhorst(rho: float, sigma: float, states: int, bound: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Rouwenhorst's chain for the same AR(1), whose mean and variance given z are exactly the AR(1)'s. It has no use for a bound."""
    stay, moves = (1 + rho) / 2, np.ones((1, 1))
    for n in range(2, states + 1):
        larger = np.zeros((n, n))
        for rows, columns, share in ((slice(-1), slice(-1), stay), (slice(-1), slice(1, None), 1 - stay),
                                     (slice(1, None), slice(-1), 1 - stay), (slice(1, None), slice(1, None), stay)):
            larger[rows, columns] += share * moves
        larger[1:-1] /= 2
        moves = larger
    return np.linspace(-1, 1, states) * sigma * math.sqrt(states - 1), moves


CHAINS = {"tauchen": tauchen, "rouwenhorst": rouwenhorst}         # by the name that a run's settings give the method


def stationary(moves: np.ndarray) -> np.ndarray:
    """The share of a chain's stationary population that is in each state."""
    n = len(moves)
    return np.linalg.lstsq(np.concatenate([moves.T - np.eye(n), np.ones((1, n))]), np.append(np.zeros(n), 1.0), rcond=None)[0]


def falls(moves: np.ndarray) -> float:
    """The most by which a higher state makes it less likely to come above some state than the next lower one does: zero, to
    rounding, for a chain whose higher states make higher states likelier."""
    return float(np.max(-np.diff(np.cumsum(moves[:, ::-1], axis=1), axis=0), initial=0.0))


class Parameters:
    """The household's parameters apart from its income, and what follows from these alone."""

    def __init__(self, discount: float, mu: float, R: float, a_min: float):
        if not (discount > 0 and mu > 0 and R > 0):
            raise Unread("a discount factor, a relative risk aversion or a return that is not above zero")
        self.discount, self.mu, self.R, self.a_min = discount, mu, R, a_min
        self.thorn = (discount * R) ** (1 / mu)                   # the absolute patience factor
        self.thorn_R = self.thorn / R                             # the return patience factor
        self.fhw = 1 / R                                          # the finite human wealth factor, where nothing grows
        self.mpc_min = max(0.0, 1 - self.thorn_R)

    def worth(self, marginal_value):
        """The consumption whose marginal utility is β times a marginal value of assets."""
        return (self.discount * marginal_value) ** (-1 / self.mu)


class Household(Parameters):
    """The parameters, an `income` for each state, and in each row of `moves` the probabilities of the states that can follow."""

    quadrature = False

    def __init__(self, discount: float, mu: float, R: float, a_min: float, income, moves):
        super().__init__(discount, mu, R, a_min)
        self.income, self.moves = np.asarray(income, dtype=float), np.asarray(moves, dtype=float)
        if not self.income.min() > (1 - R) * a_min:
            raise Unread(f"a borrowing limit of {a_min:g}, which a household whose income stays at its lowest, "
                         f"{self.income.min():.6g}, could not keep to")

    def human_wealth(self) -> np.ndarray:
        """By state, what the income still to come is worth today, this period's apart: finite where R exceeds one."""
        return np.linalg.solve(self.R * np.eye(len(self.income)) - self.moves, self.moves @ self.income)


class Autoregressive(Household):
    """The household whose z is the AR(1) z′ = ρz + ε itself, with the standard deviation σ, and whose income is wℓ(z), where
    ℓ(z) = exp(z − σ²/2). Its states are evenly spaced values of z, with at least `PER_DRAW` spacings to a standard deviation of ε
    where the asker does not say how many there are. Each has the normal density for its weight, and those next to either end have
    what an even spacing misses there besides (`ENDS`), since from the last states the density is not small where it is cut off.
    Income can come as near to zero as one likes, so nobody can owe anything for certain: the least assets are zero."""

    quadrature = True

    def __init__(self, discount: float, mu: float, R: float, wage: float, rho: float, sigma: float, spacings: int | None = None):
        self.draw, self.rho, self.given = sigma * math.sqrt(1 - rho**2), rho, (discount, mu, R, wage, rho, sigma)
        self.spacings = spacings or 2 * math.ceil(WIDTH * sigma / self.draw * PER_DRAW)
        self.z = WIDTH * sigma * np.linspace(-1, 1, self.spacings + 1)
        super().__init__(discount, mu, R, 0.0, wage * np.exp(self.z - sigma**2 / 2), self.moves_from(self.z))

    def moves_from(self, z) -> np.ndarray:
        """The weights of the states that can follow each of these values of z, which need not be states themselves."""
        weights = np.exp(-((self.z - self.rho * np.asarray(z, dtype=float)[:, None]) / self.draw) ** 2 / 2)
        weights[:, :len(ENDS)] *= ENDS
        weights[:, -len(ENDS):] *= ENDS[::-1]
        return weights / weights.sum(1, keepdims=True)

    def finer(self) -> Autoregressive:
        """The same household with half the spacing."""
        return Autoregressive(*self.given, 2 * self.spacings)


# One step back of the period ---------------------------------------------------------------------------------------------

class Rules:
    """A consumption rule for each state, a row each, through the same assets a: the pieces of buffer_stock.py through the points
    (a + c, c). The constraint binds up to each row's first point, its corner."""

    def __init__(self, h: Household, a: np.ndarray, c: np.ndarray, change: np.ndarray):
        self.a, self.x, self.y = a, a + c, c
        self.cubic, self.width = pieces(h.a_min, self.x, c, change, h.mpc_min)

    def of(self, state: int, m: np.ndarray) -> np.ndarray:
        """What the rule of one state consumes at any resources."""
        x, y, s, second, third = (part[state, np.searchsorted(self.x[state], m, side="right")] for part in self.cubic)
        t = m - x
        return y + t * (s + t * (second + t * third))

    def read(self, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Each state's rule at its own row of resources, and its slope there."""
        where = np.stack([np.searchsorted(x, row, side="right") for x, row in zip(self.x, m)])
        x, y, s, second, third = (np.take_along_axis(part, where, 1) for part in self.cubic)
        t = m - x
        return y + t * (s + t * (second + t * third)), s + t * (2 * second + 3 * t * third)


def step(h: Household, rules: Rules, a: np.ndarray, moves: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """For a household in each state that ends the period with the assets a and follows the rules in the next: the consumption the
    Euler equation asks for, and its slope in a, a row for each state. With `moves`, for the states whose probabilities those are.

    Where the states are a quadrature's, `mended` says what their sum misses."""
    m = h.R * a + h.income[:, None]
    c, mpc = rules.read(m)
    value = c ** -h.mu
    change = -h.mu * value / c * mpc * h.R
    if h.quadrature:
        mended(h, m, m - rules.x[:, :1], value, change)
    moves = h.moves if moves is None else moves
    total, slope = moves @ value, moves @ change
    c = h.worth(h.R * total)
    return c, -c / h.mu * slope / total


def mended(h: Household, m: np.ndarray, spare: np.ndarray, value: np.ndarray, change: np.ndarray) -> None:
    """Marginal utility at the states of a quadrature, and its slope in assets, changed so that their sums allow for the income at
    which the constraint starts or ceases to bind in the next period: where `spare`, the resources above the rule's corner, is zero.

    What a household free of the constraint gains, u′(c) − u′(m − a_min), is zero on one side of that income and grows from it on the
    other, and an even spacing misses such a corner by a share of its square. The gain is taken for a quadratic through that income
    and the first two states that are free, whose integral and sum are known."""
    free = spare > 0
    i, k = np.nonzero(free[1:] != free[:-1])
    on = i + free[i + 1, k]                                       # the first state that is free, and the last that is not
    off = 2 * i + 1 - on
    then = np.clip(2 * on - off, 0, len(spare) - 1)               # the second that is free, where there is one
    two = free[then, k] & (then != on)
    past = -spare[off, k] / (spare[on, k] - spare[off, k])        # where the zero is, of the way from the one to the other
    turn = np.where(two, spare[then, k] - 2 * spare[on, k] + spare[off, k], 0.0)
    past = past - past * (past - 1) / 2 * turn / (spare[on, k] - spare[off, k] + (past - 0.5) * turn)
    s = np.clip(1 - past, 1e-8, 1.0)

    def gain(j):
        return value[j, k] - (m[j, k] - h.a_min) ** -h.mu

    first = np.where(two, 7 / 12 - s / 2 - s**2 / 6, (1 - s) / 2) - 1 / (12 * s)
    second = np.where(two, (s**3 / 6 - s / 12) / (1 + s), 0.0)
    less, less_then = first * gain(on), second * gain(then)
    jump = change[on, k] + h.mu * (m[on, k] - h.a_min) ** (-h.mu - 1) * h.R
    np.subtract.at(value, (on, k), less)
    np.subtract.at(value, (then, k), less_then)
    np.subtract.at(change, (on, k), jump * (0.5 - s))


# A computed solution, and how far the true one can be from it --------------------------------------------------------------

def moved(h: Household, rules: Rules, at: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, float]:
    """How much one step moves the rules, as shares of them: at the assets `at`, where c is what the step gives, a row for each
    state; and above the last of these, the most. It is `moves` of buffer_stock.py, for several states."""
    share = c / rules.read(at + c)[0] - 1
    share[:, 0] = c[:, 0] / rules.y[:, 0] - 1                     # the first of the assets is the least
    line = rules.y[:, -1] - h.mpc_min * rules.x[:, -1]
    limit = h.moves @ (line + h.mpc_min * h.income) / h.R - line
    last = rules.read(at[-1:] + c[:, -1:])[0][:, 0]
    return share, float((np.maximum(np.abs(c[:, -1] - last), np.abs(limit)) / last).max())


def settled(h: Household, a: np.ndarray, within: float, rules: Rules | None = None) -> Rules | None:
    """The rules through the assets a that one step moves by no more than `within` there, or None where they are not found. Step after
    step brings any rules nearer to them by about the return patience factor each time, which can take thousands of steps, so
    first a start for each is put together from the last few, so that what these moved cancels as far as it can (Anderson's
    acceleration). That takes far fewer steps, but nothing says that it settles."""
    if rules is None:
        c = h.mpc_min * (a - h.a_min) + 0.9 * (h.income[:, None] - (1 - h.R) * h.a_min)
        rules = Rules(h, a, c, np.full(c.shape, h.mpc_min / (1 - h.mpc_min)))
    return iterated(h, a, within, rules, 200, 6) or iterated(h, a, within, rules, min(20_000, math.ceil(40 / (1 - h.thorn_R))), 0)


def iterated(h: Household, a: np.ndarray, within: float, rules: Rules, most: int, memory: int) -> Rules | None:
    """At most so many steps, with starts put together from the last ones where there is a `memory` of them. Where such a start is moved
    by more than the one before it, the next is what the step from that one gave."""
    plain, last, starts, steps = rules, math.inf, [], []
    for _ in range(most):
        start = np.log(rules.y)
        with np.errstate(invalid="ignore", over="ignore", divide="ignore"):       # a start that is no rule gives no number
            c, change = step(h, rules, a)
            gap = np.log(c) - start
        size = np.abs(gap).max()
        if size < within:
            return Rules(h, a, c, change)
        if size <= last or rules is plain and size < math.inf:
            rules = plain = Rules(h, a, c, change)
            last, starts, steps = size, [*starts[-memory:], start.ravel()], [*steps[-memory:], gap.ravel()]
            if memory and len(steps) > 2 and size < 0.2:
                by, went = np.diff(np.stack(steps, 1)), np.diff(np.stack(starts, 1))
                other = np.exp(np.clip(-((went + by) @ np.linalg.lstsq(by, steps[-1], rcond=1e-10)[0]), -0.3, 0.3)).reshape(c.shape)
                rules = Rules(h, a, c * other, change * other)
        elif rules is plain:
            return None
        else:
            rules, last, starts, steps = plain, math.inf, [], []
    return None


def solve(h: Household, goal: float, most: int = 3000) -> tuple[Household, Rules | None, float]:
    """A computed solution, and how far the true one can be from it in any state and at any m: at most `goal`, unless no more can
    be done, and where nothing can, no rules and no bound. The household it is of comes with it, since for the AR(1) that may have
    more states than the one given.

    It is found and bounded as buffer_stock.solve does it: one step from the rules, taken at their points, between these and far
    beyond, gives the bound, and points are added where the step moved the rules by too much. For a chain the expectation is an
    exact sum. For the AR(1) it is taken once more with twice as many states, whose rules a step gives, and the difference at
    every fifth point enters the bound."""
    scale = float(np.median(h.income))
    a = h.a_min + scale * np.concatenate([[0.0], np.geomspace(1e-6, 1e7, 120)])
    allowed, rules, best, tries = goal * (1 - h.thorn_R) / 3, None, (h, None, math.inf), 0
    while True:
        rules = settled(h, a, allowed / 30, rules)
        if rules is None:
            return best
        above = a - h.a_min
        near = np.concatenate([[above[1] / 2], np.sqrt(above[1:-1] * above[2:]), above[-1] * 1.4 ** np.arange(1, 25)])
        at = np.concatenate([a, h.a_min + near, h.a_min + above[1] / 10.0 ** np.arange(4, 9), h.a_min + above[-1] * 10.0 ** np.arange(4, 9)])
        c, change = step(h, rules, at)
        share, beyond = moved(h, rules, at, c)
        nodes = 0.0
        if h.quadrature:
            finer = h.finer()
            its_own = Rules(finer, a, *step(h, rules, a, h.moves_from(finer.z)))
            nodes = float(np.abs(step(finer, its_own, at[::5], finer.moves_from(h.z))[0] / c[:, ::5] - 1).max())
        within = math.inf
        if proper(rules.cubic, rules.width):
            within = farthest(h, max(-share.min(), beyond) + nodes, max(share.max(), beyond) + nodes)
        best, tries = ((h, rules, within), 0) if within < best[2] else (best, tries + 1)
        more_states = h.quadrature and nodes > allowed and 2 * len(h.z) < STATES
        off = np.abs(share).max(0)
        new = len(a) + np.flatnonzero(off[len(a): len(a) + len(near)] > allowed)
        if within <= goal or len(a) >= most or tries == 8 or not (more_states or len(new)):
            return best
        pick = np.concatenate([np.arange(len(a)), new])
        pick = pick[np.argsort(at[pick])]
        a = at[pick]
        if more_states:
            h, rules = finer, Rules(finer, a, *step(h, rules, a, h.moves_from(finer.z)))
        else:
            rules = Rules(h, a, c[:, pick], change[:, pick])


SOLVED: dict[tuple, tuple] = {}


def solved(h: Household, goal: float) -> tuple[Household, Rules | None, float]:
    """What `solve` gives, found once in a process for each problem: the runs of one model ask for the same solution again and again."""
    problem = (type(h), h.discount, h.mu, h.R, h.a_min, h.income.tobytes(), h.moves.tobytes(), getattr(h, "given", None), goal)
    if problem not in SOLVED:
        SOLVED[problem] = solve(h, goal)
    return SOLVED[problem]
