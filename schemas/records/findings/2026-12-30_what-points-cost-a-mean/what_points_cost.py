"""What it costs a population's mean to be held on 2,001 points, and how much of that the core's estimate takes off.

A household of Aiyagari's kind: labor income moves on a chain, nobody may owe, and the wage and the interest factor are given. Each
household's population is found with the core's own rule, and again with that rule read off 60 points, linear between them, as a toolkit
stores it. The mean on 16,001 points, with the same estimate applied to it, stands for the true one.

Run from a checkout of the fork, with the core's requirements installed:

    PYTHONPATH=core python what_points_cost.py [processes]
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from wg1core import persistent_income as pi, population

POINTS = 501, 1001, 2001, 4001, 8001, 16001


def household(mu, rho, sigma, states, R, chain):
    make = {"Tauchen": lambda: pi.tauchen(rho, sigma, states, 3.0), "Rouwenhorst": lambda: pi.rouwenhorst(rho, sigma, states)}
    z, moves = make[chain]()
    return pi.Household(0.96, mu, R, 0.0, 1.194 * np.exp(z - sigma ** 2 / 2), moves)


def on_few_points(rule, h, states, few):
    a = np.concatenate([[1e-9], 60 * np.linspace(0, 1, few) ** 2.5 + h.income.min()])
    kept = [(a, rule(j, a)) for j in range(states)]

    def read(j, m):
        x, c = kept[j]
        return np.interp(m, x, c) + np.maximum(m - x[-1], 0) * (c[-1] - c[-2]) / (x[-1] - x[-2])
    return read


def job(args):
    mu, rho, sigma, states, R, chain, few = args
    h = household(mu, rho, sigma, states, R, chain)
    rule = pi.solved(h, 1e-6)[1].of
    if few:
        rule = on_few_points(rule, h, states, few)
    way = population.Way(0.0, h.moves, lambda a: (h.R * a + h.income[:, None])[None], lambda m, c: m - c)
    top = population.reach(way, rule, 4000.0)
    found = [population.settled(way, rule, top * np.linspace(0, 1, n) ** 2) for n in POINTS]
    # What `mean_twice` reads of a population, without the arrays that would be slow to send between processes.
    return args, [f._replace(share=f.share.sum(0)[None], comes=f.comes[:, :1], resources=None, choice=np.zeros((1, 1))) for f in found]


def main(processes):
    jobs = [(mu, rho, sigma, 7, R, "Tauchen", few) for mu in (2.0, 3.0, 5.0) for rho in (0.0, 0.3, 0.6, 0.9)
            for sigma, R in ((0.2, 1.0388), (0.4, 1.03)) for few in (0, 60)]
    jobs += [(3.0, 0.6, 0.2, n, 1.0388, "Rouwenhorst", 0) for n in (2, 3, 5)] + [(3.0, 0.6, 0.2, 2, 1.0388, "Rouwenhorst", 60)]
    print(" mu  rho  sigma  states  R       chain        rule       mean         too high    taken off   left         left, on 4,001")
    out = []
    with ProcessPoolExecutor(processes) as pool:
        for (mu, rho, sigma, states, R, chain, few), x in pool.map(job, jobs):
            true = population.mean_twice(*x[-2:])[1]
            once, again = population.mean_twice(x[1], x[2])                            # the core's own way, on 1,001 and on 2,001 points
            row = once / true - 1, (once - again) / true, again / true - 1, population.mean_twice(x[2], x[3])[1] / true - 1
            out.append(row)
            print(f" {mu:.0f}   {rho:.1f}  {sigma:.1f}    {states}       {R:<6}  {chain:<11}  {'60 points' if few else 'core':<9}  {true:<11.7f}  "
                  + "   ".join(f"{v:+.1e}" for v in row))
    off, taken, left, _ = abs(np.array(out).T)
    high = np.array(out)[:, 0]
    print(f"\n{len(out)} populations of {len({j[:6] for j in jobs})} households. As shares of the mean:")
    print(f"on 2,001 points too high in all of them: {bool((high > 0).all())}; by {high.min():.1e} to {high.max():.1e}")
    print(f"what is left is less in all of them: {bool((left < off).all())}; at most {left.max():.1e}")
    print(f"what is left, as a share of what was taken off: at most {(left / taken).max():.2f}, in the middle {np.median(left / taken):.2f}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
