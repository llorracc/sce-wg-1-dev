"""The shock laws of shock-laws.md: their rules, and their moments in closed form.

Every law is a positive random variable with mean one. A law object answers `moment(k)`, the expectation of the k-th
power for any real k; `mean_log`, the expectation of the log; `mean_x_log_x`, the expectation of the variable times its
log; `infimum` and `supremum` of the support; and `mass_at_infimum`. These are what the regularity conditions of a family
read. `check` returns the problems the reader cannot see in a text, as a list of sentences; an empty list means the
law is well formed. `bellman` returns the Bellman-SYM call that Bellman reads for the law today, the converter's
output, or None where Bellman-SYM has no family for it.

Since version 0.4.0 a parameter file writes a law as text, in the format of the ontology of probability distributions,
and the module `distributions` reads it: it finds the form the text is the form of, and builds the class here that
answers for it. Nothing is left out of a text and nothing has a default: both bounds of a truncation are written,
inf or -inf for none, and a class is given both, None for none.

Through version 0.3.0 a law was a mapping with one key, the class's name here. `law_from_mapping` refuses every such
mapping, and `refusal` gives the text to write in its place, a bound left out written as the three standard
deviations it stood for then. `RENAMED` holds the names of version 0.2.0 that 0.3.0 replaced. A class's name stays
the name of its mapping, since a model repository's adapters tell the laws apart by it. Each class names, in
`ontology`, the chart of the ontology whose coordinates a mapping's fields were; the forms a text is read by, and
their charts, are in `distributions`. Bellman-SYM's laws are its documentation's shock distributions,
https://bellman.io/Bellman-Sym/reference/laws/.
"""

from __future__ import annotations

import math
from fractions import Fraction

from scipy.special import log_ndtr, logsumexp, ndtr

TOLERANCE = 1e-12
INF = math.inf
BOUND_THROUGH_0_3_0 = 3.0  # what a truncation bound left out of a mapping stood for through version 0.3.0, in standard
#                            deviations: read by `written_form` alone, to say what such a mapping is written as now


def _bound(params: dict, key: str) -> float:
    """A truncation bound, in standard deviations of the normal before truncation: None is no bound. Both bounds are
    given; none is left out."""
    value = params[key]
    if value is None:
        return -INF if key == "bot" else INF
    return float(value)


def plain_number(x: float) -> str:
    """A number as a text writes it: a whole number without a point, any other as the shortest decimal that reads
    back to the same double, and inf or -inf."""
    x = float(x)
    if math.isinf(x):
        return "inf" if x > 0 else "-inf"
    return repr(int(x)) if x == int(x) and abs(x) < 1e15 else repr(x)


def _num(x: float) -> str:
    """A number as Bellman-SYM reads it: the shortest decimal that reads back to the same double, or inf."""
    x = float(x)
    if math.isinf(x):
        return "inf" if x > 0 else "-inf"
    return repr(x)


def _phi(z: float) -> float:
    """The standard normal density, zero at an infinite argument."""
    if math.isinf(z):
        return 0.0
    return math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def _Phi(z: float) -> float:
    return float(ndtr(z))


def _log_mass_between(lo: float, hi: float) -> float:
    """log(Phi(hi) - Phi(lo)), computed in whichever tail keeps the difference from cancelling."""
    if lo > 0:
        a, b = float(log_ndtr(-lo)), float(log_ndtr(-hi))
    else:
        a, b = float(log_ndtr(hi)), float(log_ndtr(lo))
    return a + math.log1p(-math.exp(b - a)) if b > -INF else a


def _log_power_integral(q0: float, q1: float, k: float) -> float:
    """log of the integral of q^k from q0 to q1, for 0 < q0 < q1."""
    if k == -1:
        return math.log(math.log(q1 / q0))
    if k + 1 > 0:
        return (k + 1) * math.log(q1) + math.log1p(-((q0 / q1) ** (k + 1))) - math.log(k + 1)
    return (k + 1) * math.log(q0) + math.log1p(-((q1 / q0) ** (k + 1))) - math.log(-(k + 1))


class _TruncatedNormalInLogs:
    """ln X = location + scale * Z, with Z standard normal conditioned on bot <= Z <= top.

    `sd_log` and `mean_log` are the standard deviation and the mean of ln X after truncation; `scale` and `location`
    are those of the normal before it. An infinite bound is no bound.
    """

    def __init__(self, sd_log: float, bot: float, top: float):
        self.bot, self.top = bot, top
        self.mass = _Phi(top) - _Phi(bot)
        ez = (_phi(bot) - _phi(top)) / self.mass
        # z * phi(z) vanishes at an infinite bound; written out so that -inf * 0 does not become NaN.
        bot_term = 0.0 if math.isinf(bot) else bot * _phi(bot)
        top_term = 0.0 if math.isinf(top) else top * _phi(top)
        var = 1.0 + (bot_term - top_term) / self.mass - ez * ez
        self.ez = ez
        self.scale = sd_log / math.sqrt(var)
        self.location = 0.0

    def log_mgf_at_location_zero(self, k: float) -> float:
        """log E[exp(k * scale * Z)] under the truncation, stable for any k."""
        s = self.scale
        return 0.5 * k * k * s * s + _log_mass_between(self.bot - k * s, self.top - k * s) - math.log(self.mass)

    def log_mgf(self, k: float) -> float:
        return k * self.location + self.log_mgf_at_location_zero(k)

    def mgf(self, k: float) -> float:
        return math.exp(self.log_mgf(k))

    def mgf_derivative(self, k: float) -> float:
        """d/dk E[exp(k (location + scale Z))]."""
        s = self.scale
        tail = math.exp(k * self.location + 0.5 * k * k * s * s) / self.mass
        return self.mgf(k) * (self.location + k * s * s) + tail * s * (_phi(self.bot - k * s) - _phi(self.top - k * s))

    def mean(self) -> float:
        return self.location + self.scale * self.ez

    def lower(self) -> float:
        return -INF if math.isinf(self.bot) else self.location + self.scale * self.bot

    def upper(self) -> float:
        return INF if math.isinf(self.top) else self.location + self.scale * self.top


class _JumplessNormalInLogs:
    """ln X = location + scale * Z, with Z on z >= bot having the standard normal density less its reflection in the
    bound, (phi(z) - phi(2 bot - z)) / (Phi(-bot) - Phi(bot)), for a finite bot < 0. The density is zero at the bound and
    rises linearly from it; the upper tail is the normal's own.

    `sd_log` and `mean_log` are the standard deviation and the mean of ln X; `scale` and `location` are those of the
    normal whose reflection is taken away.
    """

    top = INF

    def __init__(self, sd_log: float, bot: float):
        self.bot = bot
        self.mass = math.erf(-bot / math.sqrt(2.0))  # Phi(-bot) - Phi(bot), without the cancellation near zero
        self.ez = -2.0 * bot * _Phi(bot) / self.mass
        var = 1.0 - (2.0 * bot * _phi(bot) + 4.0 * bot * bot * _Phi(bot)) / self.mass - self.ez * self.ez
        self.scale = sd_log / math.sqrt(var)
        self.location = 0.0

    def _log_g(self, t: float) -> float:
        """log[Phi(t - bot) - exp(2 bot t) Phi(t + bot)], the bracket of E[exp(t Z)] times the mass."""
        a = float(log_ndtr(t - self.bot))
        b = 2.0 * self.bot * t + float(log_ndtr(t + self.bot))
        return a + math.log1p(-math.exp(b - a))

    def log_mgf_at_location_zero(self, k: float) -> float:
        """log E[exp(k * scale * Z)]."""
        t = k * self.scale
        return 0.5 * t * t + self._log_g(t) - math.log(self.mass)

    def log_mgf(self, k: float) -> float:
        return k * self.location + self.log_mgf_at_location_zero(k)

    def mgf(self, k: float) -> float:
        return math.exp(self.log_mgf(k))

    def mgf_derivative(self, k: float) -> float:
        """d/dk E[exp(k (location + scale Z))]. The bracket's derivative in t is -2 bot exp(2 bot t) Phi(t + bot), since
        exp(2 bot t) phi(t + bot) = phi(t - bot)."""
        s, t = self.scale, k * self.scale
        tail = math.exp(k * self.location + 0.5 * t * t) / self.mass
        return self.mgf(k) * (self.location + k * s * s) + tail * s * (-2.0 * self.bot) * math.exp(
            2.0 * self.bot * t) * _Phi(t + self.bot)

    def mean(self) -> float:
        return self.location + self.scale * self.ez

    def lower(self) -> float:
        return self.location + self.scale * self.bot

    def upper(self) -> float:
        return INF


# How a law behaves at the lowest value of its support, which the lower tail of the stationary distribution inherits:
# "atom", a point mass there; "density", a positive finite density there; "linear", a density that is zero there and
# rises linearly from it (the jumpless truncated lognormal); "thin", a density that vanishes faster than any power (a
# lognormal at zero).
FLOOR_ATOM, FLOOR_DENSITY, FLOOR_LINEAR, FLOOR_THIN = "atom", "density", "linear", "thin"


class Degenerate:
    name = "Degenerate"
    ontology = "PD_0000025"  # the point mass at one, chart degenerate

    def __init__(self, params: dict):
        self.params = params

    def check(self):
        return [] if self.params == {} else ["Degenerate takes no parameters"]

    def moment(self, k):
        return 1.0

    def log_moment(self, k):
        return 0.0

    mean_log = 0.0
    mean_x_log_x = 0.0
    infimum = 1.0
    supremum = 1.0
    mass_at_infimum = 1.0
    floor_kind = FLOOR_ATOM

    def bellman(self):
        return "LogNormal(0, 0)"


class LogNormalTruncatedMeanOne:
    """Also serves LogNormalMeanOne, with no bound on either side."""

    name = "LogNormalTruncatedMeanOne"
    ontology = "PD_0000032"  # the truncated lognormal with mean one, chart sd-log-standardized-bounds

    def __init__(self, params: dict, require_bound: bool = True):
        self.params = params
        self.require_bound = require_bound
        sd_log = params["sd_log"]
        self.bot = _bound(params, "bot")
        self.top = _bound(params, "top")
        if sd_log > 0 and self.bot < self.top:
            self.normal = _TruncatedNormalInLogs(sd_log, self.bot, self.top)
            self.normal.location = -self.normal.log_mgf_at_location_zero(1.0)

    def check(self):
        problems = []
        if self.params["sd_log"] <= 0:
            problems.append("sd_log must be positive")
        if self.require_bound and math.isinf(self.bot) and math.isinf(self.top):
            problems.append("a lognormal with no bound on either side is written MeanOne(LogNormal(0, s))")
        if not self.bot < self.top:
            problems.append("bot must be below top")
        return problems

    def moment(self, k):
        return self.normal.mgf(k)

    def log_moment(self, k):
        return self.normal.log_mgf(k)

    @property
    def mean_log(self):
        return self.normal.mean()

    @property
    def mean_x_log_x(self):
        return self.normal.mgf_derivative(1.0)

    @property
    def infimum(self):
        low = self.normal.lower()
        return 0.0 if math.isinf(low) else math.exp(low)

    @property
    def supremum(self):
        high = self.normal.upper()
        return INF if math.isinf(high) else math.exp(high)

    mass_at_infimum = 0.0

    @property
    def floor_kind(self):
        return FLOOR_THIN if math.isinf(self.bot) else FLOOR_DENSITY

    def bellman(self):
        """TruncatedLogNormal(μ, σ, l, u): the normal's location and scale in logs, and the bounds in the draw's units."""
        n = self.normal
        return f"TruncatedLogNormal({_num(n.location)}, {_num(n.scale)}, {_num(self.infimum)}, {_num(self.supremum)})"


class LogNormalMeanOne(LogNormalTruncatedMeanOne):
    name = "LogNormalMeanOne"
    ontology = "PD_0000019"  # the lognormal with mean one, chart sd-log

    def __init__(self, params: dict):
        super().__init__({"sd_log": params["sd_log"], "bot": None, "top": None}, require_bound=False)
        self.params = params

    def bellman(self):
        sd = self.params["sd_log"]
        return f"LogNormal({_num(-sd * sd / 2)}, {_num(sd)})"


class LogNormalTruncatedJumplessMeanOne:
    """ln X = μ + sZ, with Z on z >= bot having the standard normal density less its reflection in the bound: truncated
    below with no jump in the density, and no bound above."""

    name = "LogNormalTruncatedJumplessMeanOne"
    ontology = "PD_0000068"  # the jumpless truncated lognormal with mean one, chart sd-log-standardized-bound

    def __init__(self, params: dict):
        self.params = params
        sd_log = params["sd_log"]
        self.bot = params["bot"]
        if sd_log > 0 and self.bot is not None and -INF < self.bot < 0:
            self.bot = float(self.bot)
            self.normal = _JumplessNormalInLogs(sd_log, self.bot)
            self.normal.location = -self.normal.log_mgf_at_location_zero(1.0)

    def check(self):
        problems = []
        if self.params["sd_log"] <= 0:
            problems.append("sd_log must be positive")
        if self.bot is None:
            problems.append("the bound may not be none: a lognormal with no bound is written MeanOne(LogNormal(0, s))")
        elif not -INF < self.bot < 0:
            problems.append("bot must be finite and below zero, the center of the normal")
        if "top" in self.params:
            problems.append("the law has no upper bound: top is not one of its fields")
        return problems

    def moment(self, k):
        return self.normal.mgf(k)

    def log_moment(self, k):
        return self.normal.log_mgf(k)

    @property
    def mean_log(self):
        return self.normal.mean()

    @property
    def mean_x_log_x(self):
        return self.normal.mgf_derivative(1.0)

    @property
    def infimum(self):
        return math.exp(self.normal.lower())

    supremum = INF
    mass_at_infimum = 0.0
    floor_kind = FLOOR_LINEAR

    def bellman(self):
        return None  # Bellman-SYM has no family for it


class UniformMeanOne:
    """The uniform on [a, b] with mean one: a + b = 2, which the check requires, and 0 < a < b."""

    name = "UniformMeanOne"
    ontology = "PD_0000037"  # the uniform with mean one, chart half-width, whose field a mapping gave

    def __init__(self, params: dict):
        self.params = params
        self.a, self.b = float(params["a"]), float(params["b"])
        self.w = (self.b - self.a) / 2

    def check(self):
        problems = []
        if not 0 < self.a < self.b:
            problems.append("the endpoints must satisfy 0 < a < b")
        if abs((self.a + self.b) / 2 - 1) > TOLERANCE:
            problems.append(f"the mean is {(self.a + self.b) / 2!r}, not 1")
        return problems

    def log_moment(self, k):
        return _log_power_integral(self.a, self.b, k) - math.log(self.b - self.a)

    def moment(self, k):
        return math.exp(self.log_moment(k))

    @property
    def mean_log(self):
        a, b = self.a, self.b
        return (b * math.log(b) - a * math.log(a) - (b - a)) / (b - a)

    @property
    def mean_x_log_x(self):
        F = lambda x: x * x / 2 * math.log(x) - x * x / 4
        return (F(self.b) - F(self.a)) / (self.b - self.a)

    @property
    def infimum(self):
        return self.a

    @property
    def supremum(self):
        return self.b

    mass_at_infimum = 0.0
    floor_kind = FLOOR_DENSITY

    def bellman(self):
        return f"Uniform({_num(self.a)}, {_num(self.b)})"


class Discrete:
    name = "Discrete"
    ontology = "PD_0000045"  # the finite discrete law with mean one, chart values-probabilities

    def __init__(self, params: dict):
        self.params = params
        self.values = list(params["values"])
        self.probs = list(params["probs"])

    def check(self):
        problems = []
        if len(self.values) != len(self.probs):
            problems.append("values and probs must have the same length")
            return problems
        if len(self.values) < 2:
            problems.append("at least two values; one value is written PointMass(1)")
        if any(v <= 0 for v in self.values):
            problems.append("values must be positive")
        if any(b <= a for a, b in zip(self.values, self.values[1:])):
            problems.append("values must be strictly increasing")
        if any(p <= 0 for p in self.probs):
            problems.append("probs must be positive")
        if abs(sum(self.probs) - 1) > TOLERANCE:
            problems.append(f"probs sum to {sum(self.probs)!r}, not 1")
        mean = sum(p * v for p, v in zip(self.probs, self.values))
        if abs(mean - 1) > TOLERANCE:
            problems.append(f"the mean is {mean!r}, not 1")
        return problems

    def log_moment(self, k):
        return float(logsumexp([math.log(p) + k * math.log(v) for p, v in zip(self.probs, self.values)]))

    def moment(self, k):
        return sum(p * v ** k for p, v in zip(self.probs, self.values))

    @property
    def mean_log(self):
        return sum(p * math.log(v) for p, v in zip(self.probs, self.values))

    @property
    def mean_x_log_x(self):
        return sum(p * v * math.log(v) for p, v in zip(self.probs, self.values))

    @property
    def infimum(self):
        return self.values[0]

    @property
    def supremum(self):
        return self.values[-1]

    @property
    def mass_at_infimum(self):
        return self.probs[0]

    floor_kind = FLOOR_ATOM

    def bellman(self):
        """A Mixture of numbers, each a point mass."""
        return "Mixture(" + ", ".join(f"({_num(p)}, {_num(v)})" for p, v in zip(self.probs, self.values)) + ")"


class _MixtureInLogs:
    """ln X = c + Y, Y drawn from component j with probability weight_j: a normal in logs, truncated or not, stated by
    its mean and standard deviation after truncation, with one common shift c making the mean one."""

    truncated = False

    def __init__(self, params: dict):
        self.params = params
        self.components = params["components"]
        self.bounds = [(_bound(c, "bot"), _bound(c, "top")) if self.truncated else (-INF, INF) for c in self.components]
        self.normals = []
        for c, (bot, top) in zip(self.components, self.bounds):
            if c["sd_log"] > 0 and bot < top:
                n = _TruncatedNormalInLogs(c["sd_log"], bot, top)
                n.location = c["mean_log"] - n.scale * n.ez
                self.normals.append(n)
        self.weights = [c["weight"] for c in self.components]
        if len(self.normals) == len(self.components):
            self.shift = -math.log(sum(w * n.mgf(1.0) for w, n in zip(self.weights, self.normals)))

    def _order_key(self, c, bounds):
        return (c["mean_log"], c["sd_log"])

    def check(self):
        problems = []
        if len(self.components) < 2:
            problems.append("at least two components; one component is written without Mixture")
        for i, (c, (bot, top)) in enumerate(zip(self.components, self.bounds)):
            if c["sd_log"] <= 0:
                problems.append(f"component {i}: sd_log must be positive")
            if not bot < top:
                problems.append(f"component {i}: bot must be below top")
            if c["weight"] <= 0:
                problems.append(f"component {i}: weight must be positive")
        if abs(sum(self.weights) - 1) > TOLERANCE:
            problems.append(f"weights sum to {sum(self.weights)!r}, not 1")
        centered = sum(c["weight"] * c["mean_log"] for c in self.components)
        if abs(centered) > TOLERANCE:
            problems.append(f"the weighted mean of mean_log is {centered!r}, not 0")
        keys = [self._order_key(c, b) for c, b in zip(self.components, self.bounds)]
        if any(b <= a for a, b in zip(keys, keys[1:])):
            problems.append(self.order_rule)
        return problems

    def log_moment(self, k):
        return k * self.shift + float(logsumexp([math.log(w) + n.log_mgf(k) for w, n in zip(self.weights, self.normals)]))

    def moment(self, k):
        return math.exp(self.log_moment(k))

    @property
    def mean_log(self):
        return self.shift + sum(w * n.mean() for w, n in zip(self.weights, self.normals))

    @property
    def mean_x_log_x(self):
        inner = sum(w * n.mgf(1.0) for w, n in zip(self.weights, self.normals))
        inner_derivative = sum(w * n.mgf_derivative(1.0) for w, n in zip(self.weights, self.normals))
        return math.exp(self.shift) * (self.shift * inner + inner_derivative)

    @property
    def infimum(self):
        low = min(n.lower() for n in self.normals)
        return 0.0 if math.isinf(low) else math.exp(self.shift + low)

    @property
    def supremum(self):
        high = max(n.upper() for n in self.normals)
        return INF if math.isinf(high) else math.exp(self.shift + high)

    mass_at_infimum = 0.0

    @property
    def floor_kind(self):
        return FLOOR_THIN if any(math.isinf(n.lower()) for n in self.normals) else FLOOR_DENSITY

    def bellman(self):
        """A Mixture of each component's law: LogNormal(μ, σ), or TruncatedLogNormal(μ, σ, l, u) for a component with a
        bound, μ including the common shift."""
        parts = []
        for w, n, (bot, top) in zip(self.weights, self.normals, self.bounds):
            mu, sigma = self.shift + n.location, n.scale
            if math.isinf(bot) and math.isinf(top):
                law = f"LogNormal({_num(mu)}, {_num(sigma)})"
            else:
                low = 0.0 if math.isinf(bot) else math.exp(mu + sigma * bot)
                high = INF if math.isinf(top) else math.exp(mu + sigma * top)
                law = f"TruncatedLogNormal({_num(mu)}, {_num(sigma)}, {_num(low)}, {_num(high)})"
            parts.append(f"({_num(w)}, {law})")
        return "Mixture(" + ", ".join(parts) + ")"


class LogNormalMixtureMeanOne(_MixtureInLogs):
    name = "LogNormalMixtureMeanOne"
    ontology = "PD_0000054"  # the lognormal mixture with mean one, chart relative-means
    order_rule = "components must be in increasing order of mean_log, then sd_log, with no repeat"


class LogNormalTruncatedMixtureMeanOne(_MixtureInLogs):
    name = "LogNormalTruncatedMixtureMeanOne"
    ontology = "PD_0000058"  # the truncated lognormal mixture with mean one, chart relative-means-standardized-bounds
    truncated = True
    order_rule = "components must be in increasing order of mean_log, then sd_log, bot and top, with no repeat"

    def _order_key(self, c, bounds):
        return (c["mean_log"], c["sd_log"], *bounds)

    def check(self):
        problems = super().check()
        if all(math.isinf(bot) and math.isinf(top) for bot, top in self.bounds):
            problems.append("no component has a bound: the law is written with LogNormal(m, s) components")
        return problems


class Tabulated:
    """A quantile function Q, linear in u between the listed points."""

    name = "Tabulated"
    ontology = "PD_0000063"  # the quantile table with mean one, chart points

    def __init__(self, params: dict):
        self.params = params
        self.points = [(float(u), float(q)) for u, q in params["points"]]

    def check(self):
        pts = self.points
        problems = []
        us = [u for u, _ in pts]
        qs = [q for _, q in pts]
        if us[0] != 0.0 or us[-1] != 1.0:
            problems.append("the first u must be 0 and the last 1")
        if len(pts) > 1 and (us[1] == 0.0 or us[-2] == 1.0):
            problems.append("u = 0 and u = 1 may not be repeated")
        if any(b < a for a, b in zip(us, us[1:])):
            problems.append("u must never fall")
        for i in range(1, len(us) - 1):
            if us[i] == us[i - 1] and i >= 2 and us[i] == us[i - 2]:
                problems.append(f"u = {us[i]!r} appears more than twice")
        if any(b < a for a, b in zip(qs, qs[1:])):
            problems.append("Q must never fall")
        if qs[0] <= 0:
            problems.append("the first Q must be positive")
        rising = [i for i in range(len(pts) - 1) if us[i + 1] > us[i] and qs[i + 1] > qs[i]]
        if not rising:
            problems.append("no stretch where both u and Q rise: a table of steps is written FiniteDiscrete")
        if len(pts) == 2:
            problems.append("a single rising stretch is written Uniform(a, b)")
        for i in range(1, len(pts) - 1):
            u0, q0 = pts[i - 1]
            u1, q1 = pts[i]
            u2, q2 = pts[i + 1]
            if u0 < u1 < u2:
                left = (Fraction(u1) - Fraction(u0)) * (Fraction(q2) - Fraction(q1))
                right = (Fraction(q1) - Fraction(q0)) * (Fraction(u2) - Fraction(u1))
                if left == right:
                    problems.append(f"point {i} lies exactly on the line through its neighbors")
        mean = sum((u1 - u0) * (q0 + q1) / 2 for (u0, q0), (u1, q1) in zip(pts, pts[1:]))
        if abs(mean - 1) > TOLERANCE:
            problems.append(f"the mean is {mean!r}, not 1")
        return problems

    def _expect(self, f_point, f_integral):
        """E[f(X)] from f at a point mass and the antiderivative F of f on a rising stretch."""
        total = 0.0
        for (u0, q0), (u1, q1) in zip(self.points, self.points[1:]):
            du = u1 - u0
            if du == 0:
                continue
            if q1 == q0:
                total += du * f_point(q0)
            else:
                total += du / (q1 - q0) * (f_integral(q1) - f_integral(q0))
        return total

    def log_moment(self, k):
        terms = []
        for (u0, q0), (u1, q1) in zip(self.points, self.points[1:]):
            du = u1 - u0
            if du == 0:
                continue
            if q1 == q0:
                terms.append(math.log(du) + k * math.log(q0))
            else:
                terms.append(math.log(du) - math.log(q1 - q0) + _log_power_integral(q0, q1, k))
        return float(logsumexp(terms))

    def moment(self, k):
        return math.exp(self.log_moment(k))

    @property
    def mean_log(self):
        return self._expect(math.log, lambda q: q * math.log(q) - q)

    @property
    def mean_x_log_x(self):
        return self._expect(lambda q: q * math.log(q), lambda q: q * q / 2 * math.log(q) - q * q / 4)

    @property
    def infimum(self):
        return self.points[0][1]

    @property
    def supremum(self):
        return self.points[-1][1]

    @property
    def mass_at_infimum(self):
        (u0, q0), (u1, q1) = self.points[0], self.points[1]
        return u1 - u0 if q1 == q0 else 0.0

    @property
    def floor_kind(self):
        return FLOOR_ATOM if self.mass_at_infimum > 0 else FLOOR_DENSITY

    def bellman(self):
        return None  # Bellman-SYM has no quantile table


LAWS = {cls.name: cls for cls in (Degenerate, LogNormalMeanOne, LogNormalTruncatedMeanOne,
                                  LogNormalTruncatedJumplessMeanOne, UniformMeanOne, Discrete,
                                  LogNormalMixtureMeanOne, LogNormalTruncatedMixtureMeanOne, Tabulated)}

# The names of version 0.2.0 that version 0.3.0 replaced, each with its replacement. None is read: a file that writes
# one is refused with the name to write instead. The ontology of probability distributions keeps them as deprecated
# written forms, so that a file written before keeps its meaning.
RENAMED = {
    "LogNormal": "LogNormalMeanOne",
    "TruncatedLogNormal": "LogNormalTruncatedMeanOne",
    "JumplessTruncatedLogNormal": "LogNormalTruncatedJumplessMeanOne",
    "Uniform": "UniformMeanOne",
    "LogNormalMixture": "LogNormalMixtureMeanOne",
    "TruncatedLogNormalMixture": "LogNormalTruncatedMixtureMeanOne",
}


def _old_bound(params: dict, key: str) -> str:
    """A mapping's bound as a text writes it: three standard deviations where the mapping left it out, as through
    version 0.3.0, and inf or -inf where it wrote null."""
    if key not in params:
        return plain_number(-BOUND_THROUGH_0_3_0 if key == "bot" else BOUND_THROUGH_0_3_0)
    if params[key] is None:
        return "-inf" if key == "bot" else "inf"
    return plain_number(params[key])


def written_form(name: str, params: dict) -> str:
    """The text that states what a mapping of version 0.3.0 stated: `name` its key, `params` its fields."""
    truncated = lambda c: (f"exp(Standardized(Truncated(Normal(0, 1), {_old_bound(c, 'bot')}, {_old_bound(c, 'top')}), "
                           f"{plain_number(c.get('mean_log', 0))}, {plain_number(c['sd_log'])}))")
    if name == "Degenerate":
        return "PointMass(1)"
    if name == "LogNormalMeanOne":
        return f"MeanOne(LogNormal(0, {plain_number(params['sd_log'])}))"
    if name == "LogNormalTruncatedMeanOne":
        return f"MeanOne({truncated(params)})"
    if name == "LogNormalTruncatedJumplessMeanOne":
        return (f"MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), {_old_bound(params, 'bot')}, inf)), 0, "
                f"{plain_number(params['sd_log'])})))")
    if name == "UniformMeanOne":
        return f"Uniform({plain_number(1 - params['half_width'])}, {plain_number(1 + params['half_width'])})"
    if name == "Discrete":
        return (f"FiniteDiscrete(({', '.join(plain_number(v) for v in params['values'])}), "
                f"({', '.join(plain_number(q) for q in params['probs'])}))")
    if name == "LogNormalMixtureMeanOne":
        parts = (f"({plain_number(c['weight'])}, LogNormal({plain_number(c['mean_log'])}, {plain_number(c['sd_log'])}))"
                 for c in params["components"])
        return f"MeanOne(Mixture({', '.join(parts)}))"
    if name == "LogNormalTruncatedMixtureMeanOne":
        parts = (f"({plain_number(c['weight'])}, {truncated(c)})" for c in params["components"])
        return f"MeanOne(Mixture({', '.join(parts)}))"
    if name == "Tabulated":
        return (f"QuantileTable(({', '.join(plain_number(q) for _, q in params['points'])}), "
                f"({', '.join(plain_number(u) for u, _ in params['points'])}))")
    raise ValueError(f"unknown or reserved law {name!r}")


def refusal(name: str, params) -> str:
    """Why a mapping is not read, with the text to write in its place where its fields give one."""
    now = RENAMED.get(name, name)
    try:
        text = written_form(now, params)
    except (KeyError, TypeError, ValueError):
        return (f"a law written as the mapping {name!r} is written as text since the core's version 0.4.0 "
                f"(schemas/shock-laws.md)")
    return f"the mapping {name!r} is written {text} since the core's version 0.4.0"


def law_from_mapping(mapping: dict):
    """Refuses a law written as a mapping with one key, as a parameter file wrote one through version 0.3.0, with the
    text to write in its place. `distributions.distribution` reads the text."""
    if not isinstance(mapping, dict) or len(mapping) != 1:
        raise ValueError("a law is text, in the ontology's format, since the core's version 0.4.0")
    (name, params), = mapping.items()
    if name not in LAWS and name not in RENAMED:
        raise ValueError(f"unknown or reserved law {name!r}")
    raise ValueError(refusal(name, params))
