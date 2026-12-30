"""How accurate a consumption function is by the model's own Euler equation, at the same points for every toolkit.

A TRIAL of the measures that the plan of 29 November 2026 suggests, which its owner has not adopted.

At a given state a rule consumes c. Given what the same rule consumes in the next period, the Euler equation asks for a
consumption too, and the error is how far that one is from c, as a share of c. It is zero everywhere for a true solution alone,
and it needs no other solution beside it, so it also serves a model whose true solution nobody has.

This module knows no model and no toolkit. Whoever knows the model gives the function `after`, which says what can follow a
choice. schemas/accuracy.md has the reason for each choice made here, and says what an error does not tell: how far the rule
is from the true one can be many times as much.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.special import ndtr, ndtri

COUNT = 1000                                                      # how many points, by default
AT_ONCE = 100                                                     # how many are worked on together: a limit on memory alone


def common_points(mean: float, deviation: float, top: float, count: int = COUNT) -> np.ndarray:
    """The points at which every toolkit's rule is asked: `count` values below `top`, each standing for the same share of a
    lognormal distribution that is cut off there. The mean and the standard deviation are the logarithm's before the cut."""
    if not (deviation > 0 and top > 0 and count > 0 and math.isfinite(mean + deviation + top)):
        raise ValueError(f"no lognormal below {top:g} whose logarithm has mean {mean:g} and standard deviation {deviation:g}")
    share = (np.arange(count) + 0.5) / count * ndtr((math.log(top) - mean) / deviation)
    return np.exp(mean + deviation * ndtri(share))


def euler_errors(rule, states: tuple, after, marginal, inverse, most) -> np.ndarray:
    """The error at each point, a share of what the rule consumes there: above zero where the Euler equation asks for more.
    None can be told, and it is not a number, where the rule cannot be read at the point or at what follows it.

    rule(*states)       what the rule consumes
    states              the points: an array for each of the model's states, such as resources and income
    after(*states, c)   what can follow: the next period's states, each with a row for every point and a column for every
                        outcome, and the outcomes' weights. A weight is the outcome's probability times the discount factor
                        times the return on what is left. In a model whose units grow it has in it what that does to
                        marginal utility
    marginal, inverse   marginal utility, and the consumption that has a given one
    most(*states)       the most that may be consumed, which the household consumes where the Euler equation asks for more
    """
    errors = np.empty(len(states[0]))
    for i in range(0, len(errors), AT_ONCE):
        now = [np.asarray(s)[i:i + AT_ONCE] for s in states]
        c = rule(*now)
        then, weights = after(*now, c)
        asked = inverse(np.sum(weights * marginal(rule(*then)), axis=-1))
        errors[i:i + AT_ONCE] = np.minimum(asked, most(*now)) / c - 1       # a minimum with no number is none
    return errors


def measures(errors: np.ndarray, share: np.ndarray | None = None) -> dict:
    """The largest error and the mean one, each in size and as its base-10 logarithm, and the point that has the largest.
    `share` is what each point counts for in the mean, by default the same. Where any point has no error neither is given: over
    the other points alone a rule would be asked at fewer than its neighbor."""
    size = np.abs(errors)
    unread = int(np.isnan(size).sum())
    if unread:
        return {"largest": None, "mean": None, "unread": unread}

    def of(value):
        return {"share": float(value), "log10": math.log10(value) if value > 0 else None}

    i = int(np.argmax(size))
    return {"largest": {**of(size[i]), "point": i}, "mean": of(size.mean() if share is None else size @ share / share.sum())}
