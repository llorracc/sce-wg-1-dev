# A stored solution held to the theory

    wg1core trellis-theory <trellis folder>/solutions/<solution> ...

The command holds a stored solution of a buffer-stock model to what the theory says of every correct solution of that
model, and says how far it is from the true one. It needs no other solution beside it, and nothing of the toolkit's. This
page gives the reason for each line it prints. The arithmetic is in `core/wg1core/buffer_stock.py`, and the command in
`core/wg1core/trellis_theory.py`.

**What it holds, and what it cannot.** It asks three questions, each sharper than the one before.

1. Has the solution the properties every correct one has? A solution inside every bound need not be the right one: a model
   solved with a slightly wrong discount factor passes them all.
2. Do the stage's equations hold among the stored functions, at their own points? This finds that discount factor. A right
   translation misses them by rounding and by what is left of the iteration.
3. How far is the solution from the true one? This holds whatever is wrong with it, and beside that the cost of the nodes
   that stand for the shocks and of the grid.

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

N has five properties, for every distribution, and so for nodes that stand for one:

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
or that a result of its was taken for another function than it is. No tolerance is set here, since the run's own is the
measure. Another method misses the equations by its own approximation.

The nodes are read from the one setting of the run that holds `nodes`, pairs (ψ, ξ), with their `weights`. A run whose settings
hold none is not asked the second equation.

## How far a rule can be from the true one

*One step brings two rules nearer by the return patience factor.* Let the RIC hold.

- *Let c have slopes of at least κ_min, and let c ≤ (1 + δ)d. Then Kc ≤ (1 + Þ̊_Rδ)Kd.* Let y = Kc(m), a = m − y and
  z = 1/(1 + Þ̊_Rδ). Try zy at m under d, which leaves a + (1 − z)y. By the argument on the least slope, with (1 − z)y in the
  place of (1 − κ)h, N(X_c) is higher there by at least κ_min R(1 − z)y. Since d ≥ c/(1 + δ),

      Φ_d(a + (1 − z)y) ≥ y (1 + (1 − z)κ_min/Þ̊_R)/(1 + δ),

  which is at least zy if (1 − z)(1 + κ_min/Þ̊_R) ≥ zδ. As 1 + κ_min/Þ̊_R = 1/Þ̊_R, that is (1 − z)/z ≥ Þ̊_Rδ, which holds with
  equality.
- *Let d have slopes of at least κ_min, and let d ≥ (1 − ε)c. Then Kd ≥ (1 − Þ̊_Rε)Kc.* The same, with z = 1 − Þ̊_Rε and with the
  slopes of d: Φ_d(a + (1 − z)y) ≥ (1 − ε)y + (1 − z)y κ_min/Þ̊_R, which is at least zy.

*An endogenous grid method's own step does the same.* Let its grid of assets begin at a_min and be the same at every step.
Its rule goes in straight lines through (a_min, 0) and the points (a_i + Φ_c(a_i), Φ_c(a_i)). Since m = a + y, that is the rule
K would make with Φ_c replaced by the function Φ̂_c that is linear in a between the same values. The argument uses two facts of
Φ_c, and Φ̂_c has both. Φ_c rises by at least κ_min t/Þ̊_R when a rises by t, and so do its chords. And where one such function is
at least a given share of another at the grid's points, it is so on the lines between them. So the method's steps have one
limit, from any rule such as the ĉ of the next paragraph, and the last step's move bounds how far the stored rule is from
that limit, by the formula there. This limit is the solution with the run's nodes and grid, and not the true one.

One thing more is needed: that the rule be read above its last point along a line whose slope is at least the limiting MPC
and which no step changes. A reading along the last segment gives the point before the last a negative weight, and two rules
can then move apart. So where such a reading is used, for assets so high that next period's resources can pass the last
point, the argument does not cover the method's step.

*So one step from any rule bounds how far that rule is from the true one.* Let ĉ be an increasing rule that consumes at most
m − a_min and at least some fixed share of it, and let one step raise ĉ by at most the share u of itself and lower it by at
most the share v, at every m. The true rule c\* has slopes of at least κ_min and is what K makes of itself, and its ratio to ĉ
is bounded. If c\* ≤ (1 + δ)ĉ with the smallest such δ, then c\* ≤ (1 + Þ̊_Rδ)Kĉ ≤ (1 + Þ̊_Rδ)(1 + u)ĉ, so
1 + δ ≤ (1 + Þ̊_Rδ)(1 + u), and in the same way from below. Hence, while Þ̊_R(1 + u) < 1,

    −v/(1 − Þ̊_R(1 − v)) ≤ c*(m)/ĉ(m) − 1 ≤ u/(1 − Þ̊_R(1 + u))      at every m.

Beyond that ĉ needs no property of the true rule, so the bound holds of a rule however it was found. The argument also gives
that no other rule at a bounded relative distance from c\* is left as it is by a step. It is written out here because the
check rests on it. The ontology does not state it, and whether the literature does has not been looked up.

**The check's own solution.** It solves the problem from the parameters and the distributions, with expectations by
Gauss–Legendre quadrature under the distributions, split where next period's rule has its corner. Then it takes one step
from its rule, at the points it was found at, between them and far beyond them, and states the bound. Two parts of that are
estimates and not proofs: the largest move is taken over some hundreds of points and not over all, and the error of the
quadrature is the difference that half again as many nodes make at every fifth of them, which is added to the moves.

**The distances.** Each stored function is set beside that solution between its first and last points, at its own points and
between them. The theory gives no tolerance for a distance, so none is judged.

**What the nodes cost, and what the grid costs.** The stored solution is approximate in two ways, by the nodes that stand for
the shocks and by the lines between its points. Where the run's nodes are known, the check also solves the problem of a
household that faces those nodes, with the same proof of its distance. The distance from that solution holds the grid's
cost and any mistake; what the distance from the true solution has beyond it is the cost of the nodes.

## Above the last point

What a stored function is there is what its reading makes it. The command says what that comes to, and judges none of it: the
limiting MPC beside the true one, from where the rule exceeds that of perfect foresight, and from where a marginal value
read along its last segment turns negative.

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

## The answer

The answer is printed, and written into `theory.yml` beside the run: the hashes of the files read, the conditions, each
statement with the number found, where, the bound and the entry, the equations, the distances, and what the check cannot
say. The file is the command's own. No record names it, and it is written again whenever the command is run. Its form is
provisional and has no schema yet.

The exit status is one where a statement about every correct solution fails, and zero otherwise. A run the check does not
read, or a stage it does not know the theory of, is refused with the reason, and nothing is written.
