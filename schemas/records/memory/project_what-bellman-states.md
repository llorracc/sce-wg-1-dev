---
name: project_what-bellman-states
description: "Bellman states what a problem is and nothing of how it is solved or simulated; its layers and its rule for telling a parameter from a setting, with the two public addresses; what the owner settled on 2026-12-03 (terminal values, no defaults, a parameter file only a copy); read before deciding what is Bellman's and what is a toolkit's or a comparison's"
metadata:
  type: project
---

**Bellman states what a problem is, completely, and nothing about how it is solved or simulated.** Before reasoning
about what belongs to Bellman and what belongs to a toolkit, a comparison or this fork, read two of Bellman's public
pages, in econ-ark/bellman:
- **its layers:** [Core concepts](https://bellman.io/overview/01-concepts/) (`docs/overview/01-concepts.md`), the
  section "Layers of meaning and computational representation";
- **its rule:** [Parameters and settings](https://bellman.io/bellman-calculus/catalogues/parameters-settings/)
  (`docs/bellman-calculus/catalogues/parameters-settings.md`): "ask whether it changes the declared economic problem
  or how that fixed problem is approximated."

**The layers,** as the owner gave them on 2026-12-03 at 18:52:11, with the names in Bellman's pages in parentheses:
- the abstract mathematical description (the symbolic stage);
- the values of its mathematical parameters (calibration);
- the choice of a solution method (methodization);
- that method's settings (configuration).

The first two are the problem. Bellman's pages recommend that order, and its package accepts the last three in any
order.

**What he settled that day beyond those pages** ([the rulings](../rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md)):
- **Terminal values.** For a finite horizon they are a third part of the problem's statement. An infinite-horizon
  problem has none. Bellman's pages said, as read that day, that terminal values are supplied when the model is
  realized; a change to the pages was drafted in Bellman's session.
- **The initial distribution, since 2026-12-04 at 07:17:44** (his word in the chain's session, reported and checked):
  for a finite horizon it is part of the problem's statement too, the forward counterpart of the terminal values;
  an infinite-horizon problem states neither. Bellman's public pages already pair the two ends, as conditions on
  "the initial arrival law" and on the terminal data; quote those, not a draft.
- **A discretization is a method,** a worked case of 2026-12-04 at 13:37:33 (his word in the Aiyagari session,
  reported and checked): Aiyagari's problem is the AR(1) income process, and the seven-state chain, its points and
  its bound are a method and its settings. Bellman states an AR(1) as a law of motion with a normal draw, and puts a
  chain in a methods file.
- **No defaults.** Bellman has nothing numerical built in. A default is a toolkit's or a comparison's.
- **A number in the statement is fixed.** A problem may be defined as one whose shock has a stated standard
  deviation; no solution method may then change it.
- **Truncation is Bellman's.** A truncated distribution in a stage file is the model's. A toolkit that truncates in
  order to discretize must not alter the stated distribution.
- **How the states' distribution evolves** is stated in the abstract layer. How it is simulated is chosen much
  later.
- **A parameter file of the working group states no problem of its own.** It is only a copy of a Bellman statement
  and its parameterization.
- **The conception of a comparison:** for a model with a unique solution, every valid method converges to it as its
  resources grow; a reference solution is the most efficient method run with extreme resources; a comparator
  measures the others against it. The fork's [`apparatus.md`](https://github.com/llorracc/sce-wg-1-dev/blob/main/apparatus.md)
  already said so.

**Why:** on 2026-12-03 this session put parts of a problem's definition on the comparison's side, ranked designs by
their cost to Bellman's package, and asked whether a closed formula counted as numerical
([defects](../defects.md)). The rule was in Bellman's pages already. Nothing on the pages a reader lands on linked
to it, and this session had not read the overview.

**How to apply:**
- Decide where a thing goes by asking the page's question. File format, and what is cheap to build, decide nothing.
- A closed-form fact at stated numbers is arithmetic on the statement, not a numerical method.
- A toolkit or a comparison chooses methods and settings and never restates the problem. What the fork's schemas
  restate today is listed in [the plan](../plans/2026-12-03_distributions-as-operations.md).
- A change that touches this line is put to the owner with the page's question answered for it.
