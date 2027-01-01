# How packages carry out the tasks: a survey of practice

This page is the evidence the database's techniques point to: for each task that the working group's buffer-stock
comparison sets at its levels, how the packages it uses, and the general numerical libraries beside them, carry it out,
and what they call it. A technique's name follows the consensus or the majority of the packages that have it, counted;
where only one package has it, the name is that package's, and the row says so.

Each row was read on 2026-12-12 in the package's own source, as installed in the comparison's environments: econ-ark/HARK
at c9f3988047, the commit the comparison pins; dolo 0.4.9.20, with interpolation 2.2.7 and QuantEcon.py 0.7.2, which
dolo's environment installs; and SciPy 1.18.1 and NumPy 2.5.4, as HARK's environment installs them. The comparison's
fourth toolkit runs QuantEcon's lecture operator for the endogenous grid method from a file of its adapter. Nothing was
read on the web for this first survey; a wider one, with Julia's packages and MATLAB, can follow.

The survey is limited to the comparison's own tasks. Its instruments of
measurement (the population's transition, the stationary population, the search for the targets, the residuals'
expectation, the read-back of an exported rule) are the experiment's and are surveyed later. Of these, this page has only
the points that hold a population, in its last section.

## The expectation over the shocks

**Against a discretization, by the weighted sum.** The comparison's three toolkits that solve on points take the
expectation as an exact sum against a discretization that approximates the stated distribution: the equally probable bins at their means
(`Equiprobable(D, n)`, the ontology of probability distributions' PD_0000093), one for each shock, the joint
distribution their product, with the unemployment's point mass kept with its weight.

| package | routine | the point of a bin | source |
|---|---|---|---|
| HARK | `discretize(N, method="equiprobable")` on its continuous distributions; `calc_expectation` sums against the result | the bin's mean | `HARK/distributions/continuous.py`, `_approx_equiprobable` |
| dolo | `discretize(N=5, method="equiprobable", mass_point="median")` | `median` by default; also `left`, `middle` (the mean of the bin's edges' quantiles) and `right`; never the bin's mean | `dolo/numeric/distribution.py`, `__discretize_ep__` |
| QuantEcon.py | none for equally probable bins | | `quantecon/quad.py` |
| SciPy, NumPy | none | | |

The working group's own construction, in the comparison's shared code, takes the bin's mean, and the comparison reports
that HARK's points agree with it to 1e-13. The comparison hands its points to dolo and to QuantEcon's operator as a
finished object, so neither uses a routine of its own. The name is the ontology of probability distributions' and is
not restated here.

**Against the stated distribution, by Gauss–Legendre quadrature in pieces.** The comparison's reference entry, HARK's
second, takes the expectation against the stated distributions themselves: in each distribution's standard-normal
coordinate, the range is cut into pieces where the integrand is not smooth (at each unit step of that coordinate and
where next period's resources reach the consumption function's kink or the end of its linear first segment), and each
piece is integrated by Gauss–Legendre quadrature with a given number of nodes, `PermShkQuadCount` and
`TranShkQuadCount`, four by default (`HARK/ConsumptionSaving/ConsIndShockModel.py`, `expected_continuous`).

| package | Gauss–Legendre nodes and weights | source |
|---|---|---|
| HARK | used inside `expected_continuous`, with nodes a piece as its argument | `HARK/ConsumptionSaving/ConsIndShockModel.py` |
| SciPy | `scipy.special.roots_legendre(n)`; `scipy.integrate.fixed_quad(func, a, b, n=5)` | `scipy/special/_orthogonal.py`, `scipy/integrate/_quadrature.py` |
| NumPy | `numpy.polynomial.legendre.leggauss(deg)` | `numpy/polynomial/legendre.py` |
| QuantEcon.py | `qnwlege(n, a, b)`, "Gauss-Legendre quadrature nodes and weights" | `quantecon/quad.py` |
| dolo | none; it imports only QuantEcon.py's `cartesian` | `dolo/numeric/grids.py` |

The four packages that have the rule name it after Gauss and Legendre. How the range is cut into pieces is the toolkit's,
and HARK's is its own.

**Gauss–Hermite quadrature,** which the comparison does not use, is HARK's default discretization of a normal
distribution (`discretize(N, method="hermite")`), dolo's `method="gauss-hermite"`, from its own `hermgauss`
(`dolo/numeric/discretization/quadrature.py`), and QuantEcon.py's `qnwnorm` and `qnwlogn`. It is recorded here because
two of the comparison's toolkits offer it.

## The points at which the rule is computed

The comparison computes its rule at end-of-period assets on a multi-exponential grid above the constraint in force.

| package | routine | what it makes | source |
|---|---|---|---|
| HARK | `make_grid_exp_mult(ming, maxg, ng, timestonest=20, offset=0.0)` | "a multi-exponentially spaced grid": equally spaced after ln(1 + x) is applied `timestonest` times, so crowded toward the bottom; with `timestonest` 0, exponentially spaced; with −1, equally spaced. `make_assets_grid(aXtraMin, aXtraMax, aXtraCount, aXtraExtra, aXtraNestFac)` builds HARK's asset grid with it, `aXtraNestFac` 3 by default | `HARK/utilities.py` |
| dolo | `UniformCartesianGrid`, `NonUniformCartesianGrid`, `SmolyakGrid` | no multi-exponential grid; a grid of given points is a non-uniform Cartesian grid | `dolo/numeric/grids.py` |
| NumPy | `linspace`, `geomspace` | equally and exponentially spaced points: HARK's nesting −1 and 0 | |
| QuantEcon.py | none for one dimension | | |
| sequence-jacobian | `asset_grid(amin, amax, n)` | its source says "double-exponentiate uniform grid": equally spaced after ln(1 + x) is applied twice, from the bound itself. So it is the multi-exponential grid of n − 1 points with nesting 2, with the bound as one more point | `src/sequence_jacobian/utilities/discretize.py` |
| sequence-jacobian | `agrid(amax, n, amin=0)` | "equidistant in logs", but in those of x + 1/4, where `amin` is not above zero, and from the bound itself: neither of the two grids of this section | the same file |

Only HARK's routine takes the number of nestings, so the name multi-exponential is HARK's. The comparison's dolo adapter
builds the same points itself, and its QuantEcon adapter takes HARK's points at each level as a finished object. Where an
artificial constraint binds, the comparison also computes the rule at the constraint itself.

With no nesting it is the exponential grid, which has a simpler name of its own. NumPy's `geomspace` gives the same
points, up to rounding. Each distance above the bound is a constant multiple of the one before it, hence geometric or
exponential; they are equally spaced in ln x, hence logarithmically spaced. The row has the name that goes with
multi-exponential. A grid that is equally spaced in the logarithm of something else, as `agrid` is, is another grid. The
rows of sequence-jacobian were read on 2027-01-01 in its public repository, at version 1.0.0.

## The rule between the points

| package | linear | cubic, matching values and given slopes | other | source |
|---|---|---|---|---|
| HARK | `LinearInterp`: below the first point undefined (NaN) unless `lower_extrap`; above the last, linear, or toward a limiting linear function when one is given | `CubicInterp`: "matches level and slope … at gridpoints", the slopes given, here the solution's own MPCs | | `HARK/interpolation.py` |
| dolo (interpolation 2.2.7) | `eval_linear`, linear beyond the ends by default (`extrap_mode="linear"`) | | cubic splines on a uniform grid (`filter_cubic`), dolo's default for a decision rule | `interpolation/splines/eval_splines.py`, `dolo/numeric/decision_rule.py` |
| SciPy | `make_interp_spline(x, y, k=1)`, linear beyond the ends; the older `interp1d(kind="linear")` refuses them by default | `CubicHermiteSpline(x, y, dydx)` | `PchipInterpolator`, a cubic Hermite rule whose slopes it estimates from the values | `scipy/interpolate/_bsplines.py`, `scipy/interpolate/_cubic.py` |
| NumPy | `interp`, constant beyond the ends | | | |

Every package read has linear interpolation by that name. Between the points the rule is the same in all of them; beyond
the ends they differ, so the database's row makes what happens there an argument. The cubic that matches given slopes is
HARK's `CubicInterp` and SciPy's `CubicHermiteSpline`, which names it after Hermite; it differs from PCHIP, whose slopes
are estimated, and from dolo's cubic spline, which matches no given slopes. The comparison's three toolkits on points use
linear interpolation, dolo's adapter reading the rule linearly between dolo's own endogenous points, and its reference
uses HARK's cubic.

## Stopping the solve's iteration

The comparison solves the infinite-horizon rule by iterating the one-period map until successive rules are close.

| package | the tolerance | the most iterations | the distance between successive iterates | source |
|---|---|---|---|---|
| HARK | `tolerance`, 1e-6 by default | 5000 cycles, fixed inside the solve (`max_cycles`), not an argument | the largest absolute difference in the solution's distance criteria (`HARK/metric.py`); with `stopping_rule="contraction"` it stops on a bound on the distance to the fixed point instead | `HARK/core.py`, `HARK/metric.py` |
| dolo, endogenous grid method | `η_tol`, 1e-6 | `maxit`, 1000 | the largest change in the controls plus the largest change in savings | `dolo/algos/egm.py` |
| dolo, time iteration | `tol`, 1e-6 | `maxit`, 1000 | the largest change in the controls | `dolo/algos/time_iteration.py` |
| QuantEcon's operator, as the comparison runs it | `tol` | `max_iter` | the largest change in consumption at the gridpoints | the comparison's adapter |

All of them stop when a distance falls below a tolerance and give up after a largest number of iterations, and each
measures the distance its own way. So a tolerance carries over between toolkits only with the distance left to each.

**Where the iteration starts.** HARK and dolo each take the starting point as an argument, and each has one of its own
where none is given. This was read on 2026-12-31, in the same versions as the rest.

| package | the argument | its form | without one | source |
|---|---|---|---|---|
| HARK | `from_solution` of `solve`, "the starting point of backward induction" | one of HARK's solutions | `solution_terminal`, the solution of the agent's last period | `HARK/core.py` |
| dolo, endogenous grid method and time iteration | `dr0` | a decision rule | the model file's calibrated controls, the same at every state | `dolo/algos/egm.py`, `dolo/algos/time_iteration.py` |

So one starting solution reaches the two in different parts: HARK takes a solution, and dolo its rule alone. For the
households of the comparison dolo's own starting point is no starting solution, since consuming the same at every state
is the best choice of no period: near the least market resources it is more than the household has.

## The maximization

The maximization is carried out by the solution method, which takes no setting: the endogenous grid method in HARK, in
dolo (`dolo/algos/egm.py`, which the comparison's dolo adapter calls) and in QuantEcon's operator. dolo also offers time
iteration on the Euler equation (`dolo/algos/time_iteration.py`). A solution method is named in a model's methods file,
in Bellman's names where Bellman names it, and is not a technique of this database; a toolkit may run one that Bellman
does not name.

## The points that hold a population

A simulation method that keeps a population as a distribution, and draws no members, holds it on finitely many points of
its state. This was read on 2027-01-01: HARK and dolo in the same versions as the rest, and sequence-jacobian in its
public repository at version 1.0.0.

| package | routine | the points | source |
|---|---|---|---|
| HARK | `define_distribution_grid` | its own, apart from the solution's: a multi-exponential grid of 200 points by default, or as many as `num_pointsM` says, or the points that `dist_mGrid` gives | `HARK/ConsumptionSaving/ConsNewKeynesianModel.py` |
| HARK | `make_transition_matrices` | as its argument `grid_specs` states them, with their number `N`, which has no default | `HARK/simulator.py` |
| dolo | `ergodic_distribution` | the decision rule's own grid, or another that it is given | `dolo/algos/ergodic.py` |
| sequence-jacobian | `forward_steady_state` | the grid on which the household's policy was computed | `src/sequence_jacobian/blocks/het_block.py` |

None of these routines asks whether more points would change its answer, so an adapter that wants to know doubles them
itself. None of the three packages has a name for that, and the row takes the one of computational fluid dynamics. The
Journal of Fluids Engineering, for example, writes: "Solutions over a range of significantly different grid resolutions
should be presented to demonstrate grid-independent or grid-convergent results"
([its policy on numerical accuracy](https://www.asme.org/wwwasmeorg/media/resourcefiles/shop/journals/jfenumaccuracy.pdf),
point 4, read on 2027-01-01). The row says how different the two grids are, one with twice the other's points, and what
counts as no change, the same reported digits.
