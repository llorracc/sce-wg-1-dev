# A stored solution held to the theory

    wg1core trellis-theory <trellis folder>/solutions/<solution> ... [--equations-within 1e-6]

The command holds a stored solution of a buffer-stock model to what the theory says of every correct solution of that
model, and says how far it is from the true one. It needs no other solution beside it, and nothing of the toolkit's. This
page gives the reason for each line it prints. The arithmetic is in `core/wg1core/buffer_stock.py`, and the command in
`core/wg1core/trellis_theory.py`. It also takes a stored simulation, `<trellis folder>/simulations/<simulation>`, which the
section "A stored cross-section" is about (`core/wg1core/trellis_sample.py`).

**What it holds, and what it cannot.** It asks three questions, each sharper than the one before.

1. Has the solution the properties every correct one has? A solution inside every bound need not be the right one: a model
   solved with a slightly wrong discount factor passes them all.
2. Do the stage's equations hold among the stored functions, at their own points? This finds that discount factor. A right
   translation misses them by rounding and by what is left of the iteration.
3. How far is the solution from the true one? It is measured against a solution the check computes itself, from the
   parameters and the distributions, and the true one is within a bound of that. So any mistake shows, beside the cost of
   the nodes that stand for the shocks and of the grid.

None of them says that the stage file states the model its author meant. The check reads the model from that file, whose
equations it knows word for word, and it refuses a file that has others.

## The problem

One stationary period of one stage, normalized by permanent income. A household with the resources m consumes c and ends
the period with a = m − c, at least a_min. It enters the next one with m′ = ℛa/ψ + ξ, where ℛ = R/𝒢. Utility is
u(c) = c^(1−ϱ)/(1−ϱ) with ϱ > 1, and the future is discounted at β̊ = βℒ. The shocks ψ and ξ are independent of each other
and over time, and each has mean one. Two constraints are known here:

- an **artificial** one, a ≥ a_Art, at or below zero and above the natural limit;
- the **natural** one where income is zero with a positive probability p, so that a_min = 0.

The patience factors are the ontology's: the absolute one Þ̊ = (β̊R)^(1/ϱ), the return patience factor Þ̊_R = Þ̊/R, and the
growth patience factor Þ̊_𝒢 = Þ̊/𝒢. The limiting MPC as resources grow is κ_min = 1 − Þ̊_R under return impatience (the RIC,
Þ̊_R < 1), and zero without it.

## One step back of the period

Let next period's rule be c, positive and increasing. For a household that ends this period with a, write

- X_c(a) = 𝒢ψ c(ℛa/ψ + ξ) for next period's consumption, in units of this period's permanent income;
- N(X) = (E[X^(−ϱ)])^(−1/ϱ) for its certainty equivalent under u′;
- Φ_c(a) = N(X_c(a))/Þ̊.

The Euler equation, u′(y) = β̊R E[(𝒢ψ)^(−ϱ) u′(c(m′))], then reads y = Φ_c(a). So one step back turns the rule c into the
rule Kc, where y = Kc(m) is the one number with

    y = min{ m − a_min, Φ_c(m − y) }.

There is one, since the right side does not rise with y. **The true solution is the rule that K leaves as it is,** and the
limit of the rules that K makes, one after another, of the last period's rule, c = m − a_min.

N has these properties, for every distribution, and so for nodes that stand for one:

- it is increasing, and N(λX) = λN(X) for a number λ > 0;
- N(X + Y) ≥ N(X) + N(Y), Minkowski's inequality for the negative exponent −ϱ; so N is concave;
- N(X + t) ≥ N(X) + t for a constant t ≥ 0, by the line before;
- N(X) ≤ E[X], by Jensen's inequality.

**Why a property below is one of every correct solution.** The last period's rule has it, K keeps it, and a limit of rules
that have it has it. **Why an endogenous grid method has it too, at any settings.** Its points lie on Kc for a rule c that
has the property, with nodes in place of the distribution. Straight lines through points of a concave rule whose slopes lie
between two bounds make a concave rule whose slopes lie between them, nowhere above the first. Reading that rule along its
last segment, for the resources above its last point, keeps these properties too. So a stored rule of that method breaks a
property only by a mistake, but for two readings outside its points:

- *Above the last one,* the bound of perfect foresight. A straight line with a slope above the limiting MPC passes it at
  some m, and where next period's resources reach that m, the bound can fail. The answer says where that m is.
- *Below the first one,* where the rule has no point at a_min. At the natural limit the Euler equation has none to give,
  and a routine that reads its rule there along the first segment, held to what may be spent, spends everything near a_min.
  A straight line from (a_min, 0) to the first point would not.

A method that approximates otherwise can break any property by its own approximation. The answer says where, and by how
much. The check allows for the rounding of the stored points and for nothing more.

### What a household may spend

c ≤ m − a_min is the stage's feasible set.

### Where the constraint binds

Above the natural limit, resources next period are above a_min even in the worst case, so the marginal value of ending the
period at a_min is finite. As m falls to a_min, u′(m − a_min) grows without bound. So up to some m the household spends all
it may. With a zero-income event and no other constraint it never does: a period that ends with nothing leaves nothing to
consume when income is zero.

### The least slope

*If c(m + h) ≥ c(m) + κh for every h ≥ 0, with κ ≤ 1 − Þ̊_R, then Kc has the same property.* Let y = Kc(m) and a = m − y. Try
y + κh at m + h, which leaves a + (1 − κ)h. Resources next period are higher by ℛ(1 − κ)h/ψ, so X_c is higher by at least
𝒢ψ κℛ(1 − κ)h/ψ = κR(1 − κ)h, a constant, and N by at least as much. Since R/Þ̊ = 1/Þ̊_R,

    Φ_c(a + (1 − κ)h) ≥ Φ_c(a) + κh (1 − κ)/Þ̊_R ≥ y + κh.

So y + κh is no more than the right side of the step at m + h allows, and Kc(m + h) is at least that. The last period's
slope is one. Hence every slope is at least κ_min, and c(m) ≥ κ_min (m − a_min).

### The greatest slope

*Savings never fall as resources rise.* Suppose m₂ > m₁ and a₂ < a₁. Then the second household consumes more, y₂ > y₁. But
a₁ > a₂ ≥ a_min, so the first is unconstrained, and y₁ = Φ_c(a₁) ≥ Φ_c(a₂) ≥ y₂, a contradiction. So the slope is at most one.

*With a zero-income event it is at most κ_max = 1 − p^(1/ϱ)Þ̊_R.* If c(m) ≤ κm, then in that event X_c(a) ≤ κRa, so
E[X^(−ϱ)] ≥ p (κRa)^(−ϱ) and Φ_c(a) ≤ κa/w, where w = p^(1/ϱ)Þ̊_R is the weak return patience factor. From y ≤ κ(m − y)/w it
follows that y ≤ κ̂m with 1/κ̂ = 1 + w/κ. From κ = 1 in the last period, and with w < 1 (the WRIC), these κ̂ fall to 1 − w. So
c(m) ≤ κ_max m, and a concave rule that starts from nothing has no slope above c(m)/m.

### Concavity

*If c is concave, so is Kc.* For each pair of shocks X_c is concave in a, and N is increasing and concave, so Φ_c is concave.
Take a weighted average of two households, in m, y and a at once. Its y is at most its m − a_min, and at most the average of
the two Φ_c, which is at most Φ_c at the average a. So Kc at the average m is at least the average y.

### Perfect foresight is the most

*If c(m) ≤ κ(m − 1 + h), then Kc(m) ≤ κ̂(m − 1 + ĥ), with 1/κ̂ = 1 + Þ̊_R/κ and ĥ = 1 + (𝒢/R)h.* Since N(X) ≤ E[X], and
E[ψξ] = 1 for independent shocks of mean one,

    Φ_c(a) ≤ E[𝒢ψ κ(ℛa/ψ + ξ − 1 + h)]/Þ̊ = κ(Ra + 𝒢h)/Þ̊ = (κ/Þ̊_R)(a + ĥ − 1).

Put a = m − y and solve for y. The last period's rule is c = m − 1 + (1 − a_min). Under the RIC and with finite human wealth
(the FHWC, 𝒢 < R) the two recursions go to κ_min and to h = 1/(1 − 𝒢/R), human wealth with this period's income in it. So
c(m) ≤ κ_min (m − 1 + h), the rule of a household that faces no risk and no constraint.

### One target

The expected change of resources is f(m) = ℛE[ψ⁻¹](m − c(m)) + 1 − m. It is positive at a_min: every m′ that can follow is at least
a_min, and their mean is above it. By the least slope, savings rise by at most Þ̊_R h when m rises by h, so f changes by at most
(ℛE[ψ⁻¹]Þ̊_R − 1)h, and ℛE[ψ⁻¹]Þ̊_R = Þ̊_𝒢 E[ψ⁻¹] is the risk-modified growth patience factor. Under strong growth impatience (the
GIC-Mod) that factor is below one. So f falls everywhere, without bound, and is zero once.

A stored rule whose points end below its target is not judged on this line.

### Marginal values

D_{k}V[<] = E[R(𝒢ψ)^(−ϱ) u′(c(m))], and u′ is positive and falls as consumption rises, which it does with k. In the stationary
problem D_{a}V[>] is the same function.

## The stage's equations among the stored functions

Three equations tie the stored functions together, and each is asked at the stored points:

- the Euler equation, u′(c) = β̊ D_{a}V[>] at a = m − c; where the constraint binds, u′(c) is at least that;
- the marginal value on arrival, D_{k}V[<] = E[R(𝒢ψ)^(−ϱ) u′(c(m))] with m = ℛk/ψ + ξ, on the nodes the run gave the shocks;
- the connector, D_{a}V[>] = D_{k}V[<] at k = a.

The numbers are shares of consumption: a marginal value v of assets is worth the consumption (β̊v)^(−1/ϱ). An endogenous grid
method imposes the first two at its own points, so there a right translation misses them by rounding. It misses the third
by what is left of the iteration. **A miss that is neither says that the toolkit solved another problem than the stage's,**
or that a result of its was taken for another function than it is. The rule can then be right and every statement above can
hold: with the discount factor in the marginal value, where the stage has it before the marginal value, an endogenous grid
method finds the same consumption.

Another method misses the equations by its own approximation, so the check sets no tolerance of its own. The asker can set
one with `--equations-within`. Then an equation missed by more, or one that cannot be asked, makes the exit status one. For
an endogenous grid method 1e-6 is far above rounding, and every mistake in the check's tests is missed by a thousand times
that or more.

The nodes are read from the one setting of the run that holds `nodes`, pairs (ψ, ξ), with their `weights`. A run whose settings
hold none is not asked the second equation. As the equations are asked on the run's own nodes, they say nothing of nodes that
stand for another distribution than the stage's. So the mean and the standard deviation of each shock on the nodes are given
beside its distribution's.

## How far a rule can be from the true one

The distance of two rules is measured here in shares of consumption: it is how much c/d or d/c exceeds one, at the resources
where it exceeds it most. Let the RIC hold, and let next period's rule never fall as resources rise and be positive above
a_min, so that K is defined.

*One step brings two rules nearer by the return patience factor.*

- *From above.* Let c have slopes of at least κ_min, and let δ ≥ 0 be the most by which c/d exceeds one. Then
  Kc ≤ (1 + Þ̊_Rδ)Kd. Let y = Kc(m) and a = m − y, so that y ≤ Φ_c(a), and let z = 1/(1 + Þ̊_Rδ), which is at most one. Try
  zy at m under d, which leaves a + (1 − z)y. By the argument on the least slope, with (1 − z)y in the place of (1 − κ)h,
  N(X_c) is higher there by at least κ_min R(1 − z)y. Since d ≥ c/(1 + δ),

      Φ_d(a + (1 − z)y) ≥ y (1 + (1 − z)κ_min/Þ̊_R)/(1 + δ),

  which is at least zy if (1 − z)(1 + κ_min/Þ̊_R) ≥ zδ. As 1 + κ_min/Þ̊_R = 1/Þ̊_R, that is (1 − z)/z ≥ Þ̊_Rδ, which holds with
  equality. So at zy the right side of the step is at least zy, and it does not rise with y. Hence Kd(m), where the two
  are equal, is at least zy.
- *From below.* Let d have slopes of at least κ_min, and let ε ≥ 0 be the most by which d/c falls short of one. Then
  Kd ≥ (1 − Þ̊_Rε)Kc. The same, with z = 1 − Þ̊_Rε and with the slopes of d: Φ_d(a + (1 − z)y) ≥ (1 − ε)y + (1 − z)y κ_min/Þ̊_R,
  which is zy.

The factor cannot be made smaller. As resources grow, one step turns a rule's slope κ into κ/(κ + Þ̊_R), and a small excess of
κ over κ_min shrinks by Þ̊_R.

*So there is one true rule, and the steps lead to it.* Start from the last period's rule, c₀ = m − a_min. Its slope is one, so
every rule that K makes of it has slopes of at least κ_min. The first step lowers it, to no less than c₀/(1 + Þ̊_R): every m′
that can follow is at least a_min, so X(a) ≥ R(a − a_min) and Φ(a) ≥ (a − a_min)/Þ̊_R, and y ≥ (m − a_min − y)/Þ̊_R gives it. So the
n-th step lowers the rule by no more than the share Þ̊_Rⁿ, and the rules converge, to a rule c\* with slopes of at least κ_min that K
leaves as it is. No other rule at a bounded distance from c\* is left as it is, since a step would bring it nearer. This rests
on the RIC alone. The ontology's entries on existence, `BSM_0000105` and `BSM_0000202`, assume other conditions and not the RIC,
and it has none for a limit below zero.

*So one step from any rule bounds how far that rule is from the true one.* Let ĉ be a rule that never falls and consumes at
most m − a_min and at least some fixed share of it. Let one step raise it by at most the share u of itself and lower it by at
most the share v, at every m, the resources above its last point included. The ratio of c\* to ĉ is bounded. If c\* ≤ (1 + δ)ĉ
with the smallest such δ, then c\* ≤ (1 + Þ̊_Rδ)Kĉ ≤ (1 + Þ̊_Rδ)(1 + u)ĉ, so 1 + δ ≤ (1 + Þ̊_Rδ)(1 + u), and in the same way from
below. Hence, while Þ̊_R(1 + u) < 1,

    −v/(1 − Þ̊_R(1 − v)) ≤ c*(m)/ĉ(m) − 1 ≤ u/(1 − Þ̊_R(1 + u))      at every m.

Beyond that ĉ needs no property of the true rule, so the bound holds of a rule however it was found. It is some 1/(1 − Þ̊_R)
times the step's move, which is 25 times where Þ̊_R is 0.96. And it is not local. What the rule does above its last point
counts: where it goes on with a slope κ̄ other than κ_min, the step changes it by the share 1/(κ̄ + Þ̊_R) − 1 as resources grow,
however good it is at its points.

*An endogenous grid method's own step does the same, if it always goes on above its last point with one slope.* Let its grid
of assets begin at a_min and be the same at every step, and let κ̄ be that slope, with κ_min ≤ κ̄ ≤ 1. Its rule goes in straight
lines through (a_min, 0) and the points (a_i + Φ_c(a_i), Φ_c(a_i)), and from the last of them with the slope κ̄. Since m = a + y,
that is the rule K would make with Φ_c replaced by a function Φ̂_c of a: it has the same values at the grid's points, is linear
between them, and rises with the slope κ̄/(1 − κ̄) above the last. The argument uses two facts of Φ_c, and Φ̂_c has both.

- Φ_c rises by at least κ_min t/Þ̊_R when a rises by t. So do its chords, and κ̄/(1 − κ̄) ≥ κ_min/Þ̊_R.
- Where one such function is at least the share z ≤ 1 of another at the grid's points, it is so on the lines between them, and
  above the last point, where both rise with one slope.

So the method's steps have one limit, and the move of the last step bounds how far the stored rule is from it, by the formula
above. This limit is the solution with the run's nodes and grid, and not the true one.

*Where it reads its rule above the last point along the last segment, the argument does not cover it.* That reading gives the
point before the last a negative weight, and there are rules that one step moves apart. The step is covered at the assets from
which no resources above the last point can follow. Whether the method as a whole then has one limit is not shown here.

*What the literature says.* The linear case is the paper's, whose lemma on the limiting MPCs has 1/κ turn into 1 + Þ̊_R/κ
(`BSM_0000107`). Other statements are of other measures. The paper shows that the Bellman operator, with bounds on the MPC,
contracts value functions in a weighted norm (`BSM_0000106`). In the liquidity-constrained model the steps are known to
converge for rules whose marginal utilities are at a bounded distance, under the MST-βR and the FVAC (`BSM_0000202`). The
ontology does not state the factor Þ̊_R for the distance used here, and it was not looked for elsewhere. The argument is
written out because the check rests on it. It has had one critical reading, by an AI agent that had no part in it, which
also tried to break it by experiment.

**The check's own solution.** It solves the problem from the parameters and the distributions, with expectations by
Gauss–Legendre quadrature under the distributions, split where next period's rule has its corner. Then it takes one step
from its rule and states the bound. The rule is a cubic between its points. That it never falls and never spends more than
there is, is asked of each piece, and without that no bound is given. Two parts of the move are bounded without sampling:

- *between the rule's corner and the step's,* where one of the two spends all it may, by how far apart the corners are;
- *above all points,* where the rule is a line with the limiting slope. By the properties of N, what the step adds to such a
  line only rises with m, toward a limit that is known. So it is no larger there than at one of its two ends, and as a share
  it falls to zero.

Three things are estimates and not proofs. The largest move is taken over some hundreds of points, those the rule was found
at, those between them, and more far beyond them. The error of the quadrature is the difference that half again as many nodes
make at every fifth of these, which is added to the move. And each distribution is normalized by that quadrature, and a
lognormal without bounds is cut at nine standard deviations.

The bound is one of the rule. A marginal value is known to ϱ times that share. The target is known to the bound times
ℛE[ψ⁻¹]c/(1 − Þ̊_𝒢E[ψ⁻¹]), by the argument on it above, and that is printed beside it.

**The distances.** Each stored function is set beside that solution between its first and last points: consumption at its own
points, at the solution's and between them, and a marginal value at its own points. So its distance is measured, and not
bounded: at each of these points the true rule is within the bound of the solution the stored one is set beside, and the two
numbers together say how far the stored rule is from the true one there. Nothing of the run enters that solution. The theory
gives no tolerance for a distance, so none is judged.

What a marginal value is between its points is given apart from that. Near the least assets of a household whose income can
be zero it falls so steeply that a straight line between two right values is far too high.

**What the nodes cost, and what the grid costs.** The stored solution is approximate in two ways, by the nodes that stand for
the shocks and by the lines between its points. Where the run's nodes are known, the check also solves the problem of a
household that faces those nodes, with a bound found in the same way. The distance from that solution holds the grid's
cost and any mistake; what the distance from the true solution has beyond it is the cost of the nodes.

## Above the last point

What a stored function is there is what its reading makes it. The command says what that comes to, and judges none of it: the
limiting MPC beside the true one, from where the rule exceeds that of perfect foresight, and from where a marginal value
read along its last segment turns negative.

## A stored cross-section

A simulation stores what each of its agents had in the last period it ran: the assets k it entered with, its resources m, its
consumption c and the assets a it was left with. All follow the rule ĉ of a stored solution. The sample is under one of two
measures. Under the ordinary one a pair of shocks (ψ, ξ) has its own probability. Under the permanent-income-neutral one it
has that times ψ, divided by the nodes' mean of ψ, which is one to rounding.

A sample **holds** where every line below that applies was judged and holds. It **fails** where one fails. Where none fails and
one could not be judged, the check neither passes the sample nor fails it, and says so.

**Each agent's numbers.** c = ĉ(m), a = m − c, and m = ℛk/ψ + ξ at one of the pairs of nodes that the solution's run gave the
shocks. A right simulation misses each by rounding. So each is judged, within a millionth of the agent's consumption where the
asker names no other share. Where an agent's resources are on none of the pairs, the sample fails. The check cannot tell
another transition from draws on other nodes, so it can pass neither.

**Which pair an agent drew.** It is the pair whose resources are nearest to its own. That is certain only where no two pairs
make nearly the same resources at the agent's k: where they are further apart than twice what the check lets an equation be
missed by. Agents with another k are left out. They are those who entered with nothing, whose resources show no trace of ψ,
and the few at whose k two pairs coincide. The shocks of a right simulation are independent of k, so leaving agents out by
their k favors no pair.

**The shocks.** How often each pair was drawn is held to its probability under the measure by Pearson's statistic, with pairs
that are due fewer than 20 times taken together. The same is asked of ξ alone, among all agents whose ξ can be told, which
takes in those who entered with nothing. And the ψ drawn have the mean that the measure gives them: one under the ordinary
measure, and E[ψ²] = 1 + var ψ under the permanent-income-neutral one.

This last line is the one that tells the two measures apart. With n agents whose pair can be told, the two means are σ√n
standard errors from each other, where σ is the standard deviation of ψ. With σ = 0.1 that is three for a thousand agents,
which chance can bridge, and seven for 5,000. So a small sample can be named for the wrong measure and still hold.

**Resources, on average.** Given k, resources are on average ℛE[ψ⁻¹]k + E[ξ], with both expectations over the nodes under the
measure, since the shocks are independent of k. So the mean of m − ℛE[ψ⁻¹]k over the agents is E[ξ]. This is so in every
period, stationary or not. It tests the transition and the means of the shocks, and nothing else.

**Whether it stands still.** In a stationary cross-section k and a have one distribution, so a − k has the mean zero. A
population that started elsewhere and has had too few periods still moves. The reverse is not so: a population can keep its
mean while it changes.

**Whether it stands where it should.** The check computes the stationary distribution of ĉ on the run's nodes. Assets stand
on 20,000 points, most of them where the population is. What falls between two goes to both, in the shares that keep its mean,
and periods pass until one moves less than 1e-13 of the population. The sample's means of m, c and a are held to that
distribution's, and so is the share of agents left with the least assets where the constraint is artificial.

Means can be right where the distribution is not. So the assets a are also held to it cell by cell, with Pearson's statistic.
Those left with the least assets have a cell of their own, and ten cells of about equal shares take the others. On nodes some
values of the assets hold a share of the agents each, and an edge on one of them would count these agents in the wrong cell. So
each edge stands where the computed distribution has few agents within three of its points. The edges come from that
distribution and not from the sample.

These lines find a distance from the stationary distribution only where it is larger than chance, about five standard errors. A
population that settles fast can be so near to it after eight periods that a sample of 10,000 does not show the rest.

Each computed number is known to about what it moves by with half as many points. That is an estimate and not a bound. It is
printed after the number, and only what a sample is off by beyond it counts. Where the nodes are not known, the distribution
is computed under the shocks' own distributions, on 2,000 points with ten nodes of ψ and about 50 of ξ, and nothing is judged
by it: agents who draw from a few nodes are another population, and a large enough sample of them shows it. Where the
population comes to the last points, at assets in the thousands, no distribution is taken, and its lines are not judged.

Where households die, the stage does not say who takes their place. Then these lines and the one before do not apply.

**What chance allows.** The agents draw their shocks independently of each other. So in a large sample a mean over them is as
far off as z standard errors with the probability erfc(|z|/√2), and Pearson's statistic has a chi-square distribution. The
line gives this chance: how often a right sample is as far off. Below one in a million it fails. With ten lines at most ten
right samples in a million fail, where each chance is exact. So far out it is only nearly so. In experiments with millions of
right samples, of 2,000 agents or more for a mean and with each value due 20 times or more for Pearson's statistic, a chance
fell below one in a million once or twice in a million. Agents whose draws were spread evenly, and are not independent, come
nearer than chance would bring them, and do not fail by it.

**Agents with weights of their own.** Their weighted means have the standard error √(Σw²(x − x̄)²), with weights that sum to
one. Permanent incomes spread further with each period where nobody dies, until a few agents hold most of the weight. Then a
small chance comes up far more often than it says. So nothing about chance is judged for such a sample. Its numbers are
printed, with the number of agents of equal weight that it is worth, 1/Σw².

**The three means.** Beside the sample's stand those of the stationary distribution of the stored rule, and of the true rule
under the shocks' own distributions, where the RIC holds, on which the check's own solution rests. The first two differ by
chance. The last two differ by the cost of the solution, its nodes and its grid, and by any mistake. A small error in
consumption can be a large one in assets, which are the little that a household near its target leaves. No tolerance is set for
it.

**What this section rests on.** The arguments above, and experiments. An agent that had no part in it read an earlier form of
this section and of the code, and found nine faults, among them that a wrong transition passed and that a population with the
right means and another spread did. The core's tests hold the chances to what they say, over many right samples of a simulation
of their own, and hold each of these mistakes to failing: another transition, another rule, another measure, too few periods,
other probabilities, shocks that hang together, and the right means with another spread. They also hold the change of measure to
numbers: agents who live under the ordinary measure and are weighted by their permanent income have the means of the
permanent-income-neutral one, and with equal weights they fail.

## Which lines the ontology states

Each line names the entry of the ontology of buffer-stock models it rests on, where the entry covers the model at hand: the
model is in the class the entry is stated within, and the conditions the entry assumes hold. Otherwise it names this page. The
last two columns say which it is where those conditions hold, for a model with an artificial limit and for one with a
zero-income event alone, infinite lives and bounded shocks, which is the paper's.

| line | the entry, and the class it is stated within | an artificial limit | the paper's model |
|---|---|---|---|
| what a household may spend | `BSM_0000014`, every buffer-stock model | the entry | the entry |
| where the constraint binds | `BSM_0000193`, with an artificial constraint; `BSM_0000192`, the natural scenario with a point mass | the entry | the entry |
| c(m) ≥ κ_min (m − a_min) | `BSM_0000202`, the liquidity-constrained model; `BSM_0000108`, the paper's model | the entry at a_Art = 0 | the entry |
| the least and the greatest slope | `BSM_0000108`, the paper's model | this page | the entry |
| one target | `BSM_0000109`, the paper's model | this page | the entry |
| concavity, perfect foresight, marginal values | none | this page | this page |
| the three equations | `BSM_0000054`, `BSM_0000168`, `BSM_0000169`, every buffer-stock model | the entry | the entry |

The lines on a cross-section name the entries that define what is asked: the consumption function `BSM_0000052`, the budget
constraint `BSM_0000059`, the two measures `BSM_0000060` and `BSM_0000061`, and the invariant distributions `BSM_0000100` and
`BSM_0000101`. What chance allows is this page's.

## The answer

The answer is printed, and written into `theory.yml` beside the run: the hashes of the files read, the conditions, each
statement with the number found, where, the bound and the entry, the equations, the distances, and what the check cannot
say. For a simulation it holds the verdict, the sample's size and measure, the equations, each statement with its chance, and
the means. The file is the command's own. No record names it, and it is written again whenever the command is run. Its form is
provisional and has no schema yet.

For a solution the exit status is one where a statement about every correct solution fails, and where the asker sets how much
an equation may be missed by and one is not within that; it is zero otherwise. For a simulation it is zero only where the
sample holds. A run the check does not read, or a stage it does not know the theory of, is refused with the reason, and
nothing is written.
