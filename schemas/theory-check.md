# A stored solution held to the theory

    wg1core trellis-theory <trellis folder>/solutions/<solution> ... [--equations-within 1e-6]

The command holds a stored solution of a buffer-stock model to what the theory says of every correct solution of that
model, and says how far it is from the true one. It needs no other solution beside it, and nothing of the toolkit's. This
page gives the reason for each line it prints. The arithmetic is in `core/wg1core/buffer_stock.py`, and the command in
`core/wg1core/trellis_theory.py`. It also takes a solution of two other households: one whose income is persistent ("A
household with persistent income") and one with perfect foresight ("A household with perfect foresight"). And it takes a stored
simulation, `<trellis folder>/simulations/<simulation>`: of a buffer-stock model, which the section "A stored cross-section" is
about where the toolkit drew its households (`core/wg1core/trellis_sample.py`), and "A population on points of resources" where it
computed what share of them has the resources of each point (`core/wg1core/trellis_histogram.py`); and of a household whose income
is persistent ("A population on a chain"). A trellis folder can ask that each of its runs be held to the theory when it is made
("A trellis folder that asks for it").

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
and over time, and each has mean one. A stage says that they are independent by giving each a distribution of its own, with
numbers for its arguments. The check refuses a stage that draws the two together, or one of them given the other or given
the household's state. Two limits on borrowing are known here, and the higher one is in force, as a_min:

- an **artificial** one, a ≥ a_Art, at or below zero;
- the **natural** one, from which a household can repay what it owes whatever shocks follow. The check knows it where
  income is zero with a positive probability p, so that it is a ≥ 0.

A stage may state either of them, or both, and where this page speaks of an artificial limit, that one is in force. Nobody
ends a period at the natural one, since a period without income could follow, with nothing to consume in it. So the problem
is the same whether a stage's feasible set includes that end or leaves it out. The check takes the natural limit from the
shocks' distributions. A stage that states it does so by its own numbers for the least income and for the lowest ψ, and the
check refuses the stage where these set another limit.

The patience factors are the ontology's: the absolute one Þ̊ = (β̊R)^(1/ϱ), the return patience factor Þ̊_R = Þ̊/R, and the
growth patience factor Þ̊_𝒢 = Þ̊/𝒢. The limiting MPC as resources grow is κ_min = 1 − Þ̊_R under return impatience (the RIC,
Þ̊_R < 1), and zero without it.

## One step back of the period

Let next period's rule be c, continuous, positive and increasing. For a household that ends this period with a, write

- X_c(a) = 𝒢ψ c(ℛa/ψ + ξ) for next period's consumption, in units of this period's permanent income;
- N(X) = (E[X^(−ϱ)])^(−1/ϱ) for its certainty equivalent under u′;
- Φ_c(a) = N(X_c(a))/Þ̊.

The Euler equation, u′(y) = β̊R E[(𝒢ψ)^(−ϱ) u′(c(m′))], then reads y = Φ_c(a). So one step back turns the rule c into the
rule Kc, where y = Kc(m) is the one number with

    y = min{ m − a_min, Φ_c(m − y) }.

There is one, since the right side is continuous and does not rise with y. **The true solution is the rule that K leaves as
it is,** and the limit of the rules that K makes, one after another, of the last period's rule, c = m − a_min.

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

**What another method can miss.** An endogenous grid method reads the marginal value D_{a}V[>] at its points alone. A method
that chooses the resources, and finds the consumption there as a root of the Euler equation, reads it between its points
too, along some v̂, and finds c = (β̊v̂(m − c))^(−1/ϱ). Where v̂ falls, the slope of that rule lies between zero and one. But v̂
has not the true one's shape. Along a straight line (β̊v̂(a))^(−1/ϱ) is convex in a, so the slope of the rule rises with
resources between two points, where the true one falls. Lines that rest on that shape can then be missed without a mistake,
by less and less as the points become dense:

- the least consumption and the least slope;
- the greatest slope, where a zero-income event alone keeps the household from borrowing;
- concavity;
- perfect foresight as the most.

So where the run's problem names another method than `!egm` for the choice, a miss of one of these is told, with its size,
and not counted. All other lines count for every method, and so do the equations below, which are what finds a mistake.
Where the problem names no method, every line counts.

The check allows for the rounding of the stored points and, but for savings that are none ("Where the constraint binds"),
for nothing more.

### What a household may spend

c ≤ m − a_min is the stage's feasible set.

### Where the constraint binds

Above the natural limit, resources next period are above a_min even in the worst case, so the marginal value of ending the
period at a_min is finite. As m falls to a_min, u′(m − a_min) grows without bound. So up to some m the household spends all
it may. With a zero-income event and no other constraint it never does: a period that ends with nothing leaves nothing to
consume when income is zero.

**Savings that are none.** A routine that looks for the consumption to a tolerance of its own can leave savings of a
trillionth where the constraint binds. The household would then seem to be free to choose there, and be asked for an
equation that need not hold. So savings above a_min of at most a billionth of consumption are read as none wherever a check
of this page reads a stored rule of a buffer-stock model. The answer says at how many points, and how large they were
(`savings_read_as_none`). No number of the check is known to a billionth of consumption.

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

One that is stored as a curve has to fall between its points too, so the line is asked also where the curve turns. This is
asked of every method. While the marginal value falls, the Euler equation has one solution at each m, and where it rises it
can have several.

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

Another method can miss the equations by its own approximation, so the check sets no tolerance of its own. (One that finds a
root of the Euler equation at its own resources misses that equation by its solver's tolerance alone, if the marginal value
is stored as the method read it.) The asker can set one, with `--equations-within` or for every run of a trellis folder.
Then an equation missed by more fails, and one that cannot be asked keeps the solution from holding. For an endogenous grid
method 1e-6 is far above rounding, and every mistake in the check's tests is missed by a thousand times that or more.

The nodes are read from the one setting of the run that holds them, in either of two forms:

- *as pairs:* `nodes`, pairs (ψ, ξ), with their `weights`;
- *as a list for each shock,* where no setting holds pairs: two lists under `nodes`, each with its `values` and their
  `probabilities`. The pairs are then every value of one shock with every value of the other, with the product of their
  probabilities, since the two shocks are independent.

The first of a pair is read as ψ. So is the first of two lists, or the one named ψ where they are named ψ and ξ. Where only
the other way round fits the distributions, it is read so. The answer says which list was taken for which shock.

Each node has to be a value that its shock can have in the model. And where the model gives a single value a probability of
its own, as it does zero income, the nodes have to give it the same. A rule for a shock without bounds can break the first
where the model has some, however right the solution is that was found with it. Nodes that break either are not taken, and
the answer says what is amiss: "2 of the run's 7 values of ξ, with probability 0.001097 together, lie outside the model's
range (0.7341216 to 1.34862)".

A run whose settings hold neither form, or nodes that are not taken, is not asked the second equation. As the equations are
asked on the run's own nodes, they say nothing of nodes that stand for another distribution than the stage's. So the mean and
the standard deviation of each shock on the nodes are given beside its distribution's.

**A marginal value may be stored through marginal utility,** in the form of 29 December 2026. The file then holds the consumption
whose marginal utility the value is, linear between its points, and names the function that turns one into the other: `through:
𝑑𝑢`, where the stage's methods file has the line `𝑑𝑢(c : ℝ₊₊) := c^(-ϱ)`. That is how an endogenous grid method reads it, and
between its points it is nearer the true one than a line through the marginal values themselves. Where that consumption is zero
the value is infinite, and higher than any other. The check looks the name up in the files that the run was made from, and
reads no function but a power of its argument. This holds for every household on this page.

**A marginal value may be stored as a curve,** where the model is a buffer-stock model: in the form `cubic-hermite`, with its
slopes (`dydx`) beside its values, and between each two points the cubic that has both. So can a cubic spline be stored, or any
piecewise cubic whose slopes are known. A method that finds consumption at resources of its own needs it: the assets left
there lie between the points of the marginal value, where a straight line is not what the method read. A consumption rule
stored as a curve is refused, since the lines on its slope read it as straight between its points.

## How far a rule can be from the true one

The distance of two rules is measured here in shares of consumption: it is how much c/d or d/c exceeds one, at the resources
where it exceeds it most. Let the RIC hold, and let next period's rule be continuous, never fall as resources rise and be
positive above a_min, so that K is defined.

*If at least one of two rules has slopes of at least κ_min, one step makes their distance at most Þ̊_R times what it was.*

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

Where one rule alone has such slopes, call it c. The first part then bounds how far Kc is above Kd. The second bounds how
far it is below, with the two names exchanged: if d/c exceeds one by at most δ′, then c/d falls short of one by at most
ε = δ′/(1 + δ′), and Kd/Kc exceeds one by at most Þ̊_Rε/(1 − Þ̊_Rε), which is no more than Þ̊_Rδ′. Where neither rule has them, a step
can leave more of the distance than that.

The factor cannot be made smaller. As resources grow, one step turns a rule's slope κ into κ/(κ + Þ̊_R). So where c comes to have
the slope κ_min and d the slope κ_min/(1 + δ), the step leaves Kc/Kd at exactly 1 + Þ̊_Rδ in that limit.

*So there is one true rule, and the steps lead to it.* Start from the last period's rule, c₀ = m − a_min. Its slope is one, so
every rule that K makes of it has slopes of at least κ_min. The first step lowers it, to no less than c₀/(1 + Þ̊_R): every m′
that can follow is at least a_min, so X(a) ≥ R(a − a_min) and Φ(a) ≥ (a − a_min)/Þ̊_R, and y ≥ (m − a_min − y)/Þ̊_R gives it. So the
n-th step lowers the rule by no more than the share Þ̊_Rⁿ, and the rules converge, to a rule c\* with slopes of at least κ_min that K
leaves as it is. No other rule at a bounded distance from c\* is left as it is, since a step would bring it nearer. This rests
on the RIC, and on what is said here of rules and of the resources that can follow. It gives one solution of the Euler
equation with its constraint, and it does not show that this rule is the one of greatest value. The ontology's entries on
existence, `BSM_0000105` and `BSM_0000202`, assume other conditions and not the RIC, and it has none for a limit below zero.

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

*An endogenous grid method's own step does the same, if it always goes on above its last point with one slope.* Write K̂ for
that step. Let its grid of assets be the same each time, and let κ̄ be that slope, with κ_min ≤ κ̄ ≤ 1. Its rule goes in straight
lines through (a_min, 0) and the points (a_i + Φ_c(a_i), Φ_c(a_i)), and from the last of them with the slope κ̄. Since m = a + y,
that is the rule K would make with Φ_c replaced by a function Φ̂_c of a. This has the same values at the grid's points, and is
zero at a_min if the grid begins above it. It is linear between these, and above the last it rises with the slope κ̄/(1 − κ̄),
or is infinite if κ̄ is one. The argument uses two facts of Φ_c, and Φ̂_c has both.

- Φ_c rises by at least κ_min t/Þ̊_R when a rises by t. So do its chords, and κ̄/(1 − κ̄) ≥ κ_min/Þ̊_R.
- Where one such function is at least the share z ≤ 1 of another at the grid's points, it is so on the lines between them, and
  above the last point, where both rise with one slope.

Another reading above the last point serves as well if it adds the same to both rules at the same distance from their last
points, with slopes from κ_min to one.

So the method's steps have one limit. The first leaves at least the share min{κ̄, 1/(1 + Þ̊_R)} of the last period's rule. So it
moves the rule by a finite distance, and each later one by at most Þ̊_R times the distance before. One more step from the
stored rule bounds how far it is from the limit, by the formula above. The move of the step that made the stored rule bounds it too,
by Þ̊_R times that formula. This limit is the solution with the run's nodes and grid, and not the true one.

*Where it reads its rule above the last point along the last segment, the argument covers less.* That reading gives the
point before the last a negative weight. At every m at or below the last point of K̂d it still holds that K̂c ≤ (1 + Þ̊_Rδ)K̂d:
if K̂d(m) were less than zy, the assets m − zy that the argument tries would be less than m − K̂d(m), and so within the grid.
Above that point one step can move two rules apart, even two that are close. Whether the method as a whole then has one
limit is not shown here. Nor is it for a reading that goes toward a given line, since what that adds depends on how far
from the line the rule is at its last point.

*What the literature says.* The linear case is the paper's, whose lemma on the limiting MPCs has 1/κ turn into 1 + Þ̊_R/κ
(`BSM_0000107`). Other statements are of other measures. The paper shows that the Bellman operator, with bounds on the MPC,
contracts value functions in a weighted norm (`BSM_0000106`). The step K is what the literature calls time iteration, or
Coleman's operator. It is known to bring rules nearer in the distance of their marginal utilities, sup|u′(c) − u′(d)|:

- by the factor βR in one step, for a constant return R > 1, βR < 1 and no debt (Li and Stachurski, 2014, Proposition 4.1);
- in some number of steps, where the discount factor and the return are random (Ma, Stachurski and Toda, 2020, Theorem 2.2;
  `BSM_0000202` is their result for the liquidity-constrained model, under the MST-βR and the FVAC).

Both need expected marginal utility to be finite when a household has its income alone, so neither covers a zero-income
event. And that distance and the one used here do not bound each other. Where resources are large, rules that are far apart
have marginal utilities that are both near zero. Where they are small, rules that are close can have marginal utilities far
apart. So those results neither give the claims above nor follow from them.

Nearest to the argument here is Coleman's proof that a production economy with an income tax has one equilibrium (1991; read in
the working paper of 1989). Under constant relative risk aversion, and where the return on capital falls as capital rises, a
step from t times a rule, with 0 < t < 1, gives more than t times what a step from the rule gives (its Theorem 11). So two
positive rules that a step leaves as they are cannot differ (its Theorem 8). For rules that are at most 1 + δ times one
another it says that at each level of capital a step leaves less than δ, and not how much less. The factor here comes from
the slopes, and it needs no return that falls.

The distance here is a form of a known one. Where δ is the most by which c/d or d/c exceeds one, log(1 + δ) is 1/ϱ times
Thompson's distance between the marginal utilities, sup|log u′(c) − log u′(d)|. But in Thompson's the step's factor is not
Þ̊_R: in the limit of large resources above, where the factor is reached, a step leaves log(1 + Þ̊_Rδ), and that is more than
Þ̊_R log(1 + δ).

The factor Þ̊_R for shares of consumption was found nowhere: not in the ontology, the paper or that of the endogenous grid
method, nor in the papers on time iteration that were searched for it on 23 December 2026. Some older papers on time iteration,
and the general theory of such distances, were not opened. So the argument has no source, and it is written out because the
check rests on it. Two AI agents that had no part in it read it critically, one after the other, and tried to break it by
experiment. The second also wrote out a proof of each step. It found both claims right, and one sentence wrong, on what the
argument covers of a reading along the last segment. And it found conditions that were not stated: which rule needs the
slopes, that rules are continuous, and how far the method's first step goes. All of this is corrected above. On its
thousands of pairs of rules the factor was reached and never exceeded.

| paper | where it was read |
|---|---|
| Coleman, "Equilibrium in a production economy with an income tax", Econometrica, 1991 | [the working paper of 1989](https://www.federalreserve.gov/pubs/ifdp/1989/366/ifdp366.pdf) |
| Li and Stachurski, "Solving the income fluctuation problem with unbounded rewards", Journal of Economic Dynamics and Control, 2014 | the authors' version, at an address that no longer answers; [the article](https://doi.org/10.1016/j.jedc.2014.06.003) |
| Ma, Stachurski and Toda, "The income fluctuation problem and the evolution of wealth", Journal of Economic Theory, 2020 | [arXiv:1905.13045](https://arxiv.org/abs/1905.13045) |

**The check's own solution.** It solves the problem from the parameters and the distributions, with expectations by
Gauss–Legendre quadrature under the distributions, split where next period's rule has its corner. Then it takes one step
from its rule and states the bound. The rule is a cubic between its points. That it never falls and never spends more than
there is, is asked of each piece, and without that no bound is given. Two parts of the move are bounded without sampling:

- *between the rule's corner and the step's,* where one of the two spends all it may, by how far apart the corners are;
- *above all points,* where the rule is a line with the limiting slope. By the properties of N, what the step adds to such a
  line only rises with m, toward a limit that is known. So it is no larger there than at one of its two ends, and as a share
  it falls to zero.

Three things are estimates and not proofs. The largest move is taken over some hundreds of points: those the rule was found
at, those between them, and more far beyond them, at the natural limit down to assets of 1e-18. The error of the quadrature
is the difference that half again as many nodes make at every fifth of these, which is added to the move. And each
distribution is normalized by that quadrature, and a lognormal without bounds is cut at nine standard deviations.

A lognormal without spread, σ = 0, is the point e^μ, as `PD_0000016` and `PD_0000029` of the ontology of distributions have it.
So a household whose permanent shock is written that way has none, and everything here holds for it with ψ = 1. Bounds that
leave the point out are refused.

The bound is one of the rule. Where it is the share b, a marginal value is known to the share (1 − b)^(−ϱ) − 1, about ϱb where b
is small. The target is known to the bound times ℛE[ψ⁻¹]c/(1 − Þ̊_𝒢E[ψ⁻¹]), by the argument on it above, and that is printed
beside it.

**The distances.** Each stored function is set beside that solution between its first and last points: consumption at its own
points, at the solution's and between them, and a marginal value at its own points. So its distance is measured, and not
bounded: at each of these points the true rule is within the bound of the solution the stored one is set beside, and the two
numbers together say how far the stored rule is from the true one there. Nothing of the run enters that solution. The theory
gives no tolerance for a distance, so none is judged.

It has to be read, above all where the GIC-Mod fails, so that the household's resources are expected to grow however large they
are. A grid that ends too low then gives a rule that has every property and misses no equation, since the equations are asked
at its points, with its own reading above the last. With β = 0.9738, ϱ = 10, R = 1 and 𝒢 = 0.9976, an endogenous grid that
ends at assets of 30 makes the household of the check's tests spend 2.8 times what the true rule has it spend near m = 30.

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

## A household with persistent income

The command also takes a stored solution of the household of Aiyagari (1994), at a given interest rate and wage
(`core/wg1core/trellis_persistent.py`; the arithmetic is in `core/wg1core/persistent_income.py`). It knows that stage's
equations word for word too. What makes a price an equilibrium is no part of the household's problem, and nothing here
asks it.

**The problem.** One stationary period of one stage, in which nothing grows. A household with the resources m and the log
labor endowment z consumes c and ends the period with a = m − c, at least a_min ≤ 0. It enters the next one with m′ = Ra +
wℓ(z′), where R = 1 + r, ℓ(z) = exp(z − σ²/2) and z′ = ρz + ε, an AR(1) with a normal ε. Its relative risk aversion is μ
and it discounts at β. The patience factors are Þ = (βR)^(1/μ) and Þ_R = Þ/R, and κ_min = 1 − Þ_R under the RIC.

**The limit on borrowing.** The check knows two files that state this household. One gives the least assets themselves, as
a_min. The other states the paper's own limit, its equation (2): a ≥ −ϕ, with ϕ = min{b, wℓ_min/r} at an interest rate above
zero and ϕ = b at any other. Here b is a limit set from outside, and wℓ_min/r is the debt whose interest the least endowment
can pay for ever. With a normal z the endowment comes as near to zero as one likes, so ℓ_min is zero. Then nobody can owe
anything at an interest rate above zero, whatever b is, and at any other everybody can owe b. The check works ϕ out itself by
that line, and in what follows a_min stands for −ϕ. It refuses a file whose ℓ_min is not that of its own endowment, and a
problem that holds another ϕ than the line gives. The second file also writes utility as the paper does, with a −1 that is in
what a choice is worth and in no choice. Nothing here asks how high a value is.

**The chain is a method.** A method that works with finitely many incomes puts a chain in the place of the AR(1): values
z₁ < … < z_n, the labor endowment ℓ_i at each, and the probabilities P_ij of going from one to another. That is a setting
of the run, and no line of the stage. The solution then holds each of its functions once for each state. So the check
keeps three questions apart, and gives an answer to each:

1. Has the solution, with the run's chain in the place of the AR(1), what every correct one has, and do the stage's
   equations hold among its functions? That is what a toolkit can be held to.
2. Is the chain the one its method gives?
3. What do the grid and the chain cost?

**What a run has to hold, and under which names.** The consumption rule c[~] by m, given `z`. For the equations also the
marginal values: D_{a}V[>] by a, given `z_a`, and D_{k}V[<] by k, given `z_k`. All are stored at the chain's values of z, in
rising order. These are the stage's own names, which the solution's file writes as `given`. Another name is refused, since the
marginal value on arrival is a function of last period's z, and by this period's it would be another one. Then the chain, in
one setting that holds `log_labor` (the z_i, in rising order), `labor` (the ℓ_i) and `transitions` (the P_ij, a row for each
state i). That setting can also say which method gave the chain, in `discretization`, and how many standard deviations of z
Tauchen's values reach either way, in `bound`. Where the run stores no marginal value, or no setting holds a chain, or more
than one does, the equations that need it are not asked, and the run is not judged as a whole.

**One step back.** Let c_j be next period's rule in the state j. One step turns these into Kc_i, one for each state i,
where y = Kc_i(m) is the one number with

    y = min{ m − a_min, Φ_i(m − y) },   Φ_i(a) = N_i(X(a))/Þ,   X_j(a) = c_j(Ra + wℓ_j),   N_i(X) = (Σ_j P_ij X_j^(−μ))^(−1/μ).

N_i has the four properties of N above, which hold for every distribution. With the AR(1) itself there is a rule for every
z, and an integral over z′ in the place of the sum.

**What carries over.** The arguments above use those four properties, and that resources next period rise by R with each
unit of assets. So the same lines, with 𝒢 = ψ = 1 and with "every state's rule" in the place of "the rule", give:

- *what a household may spend:* c_i ≤ m − a_min;
- *the least slope:* where every c_j has slopes of at least κ ≤ 1 − Þ_R, each X_j(a) is higher by at least κR(1 − κ)h, and
  so is N_i;
- *the greatest slope:* at most one in every state, and nothing tighter, since no income is zero;
- *concavity:* where every c_j is concave, so is every Kc_i;
- *marginal values:* D_{k}V[<] = E[(1 + r)u′(c)] is positive and falls as k rises, and D_{a}V[>] is the same function;
- *how far a rule can be from the true one:* with the distance of two sets of rules the largest over their states, a step
  makes it at most Þ_R times what it was, and one step from any set bounds how far it is from the true one.

The other lines need arguments of their own.

**Where a household can be.** One in the state i has the income wℓ_i and entered with at least a_min. So it has at least
(1 + r)a_min + wℓ_i, the least resources of its state, and what a stored rule says of less is no household's. A program
can store anything there, such as a straight line from its first point to nothing. So every line asks a rule from the
least resources up, and what the stored one says below them is measured by itself, printed and not judged. Where the rule
has no point at the least resources, its value there is read off the line between two of its points, and the Euler
equation, which is asked at stored points, is not asked there.

**What a higher income does.** Call a chain *monotone* if a higher state makes higher states likelier: Σ_{l≥j} P_il does
not fall as i rises, for any j. *If no c_j is anywhere above c_{j+1}, then no Kc_i is above Kc_{i+1}.* For X_j(a) does not
fall as j rises, since neither the income nor the rule does. So u′(X_j(a)) does not rise with j, and its expectation from
the state i does not rise with i. Hence Φ_i does not fall with i, and nor does Kc_i(m). The last period's rule is one for
all states. So at the same m, a household with a higher income now does not consume less. Both chains that the check knows
are monotone where ρ is not negative. Where a run's is not, this line does not apply, nor does the next.

**Where the constraint binds.** In each state it binds up to some m, as above. (With the AR(1) itself the marginal value
of ending the period with nothing is finite too, since a lognormal has every negative moment.) But that m can be below the
least resources, so that no household in the state is ever constrained. For one household it binds for certain: with the
lowest income and the least assets, under the AIC (Þ < 1, so βR < 1) and with a monotone chain. Suppose it did not. Let m
= Ra_min + wℓ₁, y = c₁(m) and a = m − y > a_min. Then u′(y) = βR Σ_j P_1j u′(c_j(Ra + wℓ_j)). Each Ra + wℓ_j is at least
m, and no c_j is below c₁, so each of these consumptions is at least y. That gives u′(y) ≤ βR u′(y) < u′(y), which cannot
be. A rule whose first point is above m says nothing of that household, and is not judged on this line.

**Perfect foresight is the most.** *If c_j(m) ≤ κ(m + H_j) in every state, then Kc_i(m) ≤ κ̂(m + Ĥ_i), with 1/κ̂ = 1 +
Þ_R/κ and Ĥ_i = Σ_j P_ij(wℓ_j + H_j)/R.* For N_i(X) ≤ Σ_j P_ij X_j gives

    Φ_i(a) ≤ κ(Ra + Σ_j P_ij(wℓ_j + H_j))/Þ = (κ/Þ_R)(a + Ĥ_i),

and a = m − y does the rest. The last period's rule is c = m − a_min. Under the RIC and with finite human wealth (the
FHWC, here 1/R < 1) the two recursions go to κ_min and to the H with H_i = Σ_j P_ij(wℓ_j + H_j)/R: what income from the
next period on is worth to a household in the state i, if it is what the chain expects. So c_i(m) ≤ κ_min(m + H_i).

**The chain in the place of the AR(1).** The equation D_{k}V[<] = E[(1 + r)u′(c)] is asked with the run's chain. So a
solution on a chain with a wrong probability misses no equation: it is the right solution of another household. In the
check's tests a millionth of probability on the wrong state shows in no equation. So the chain itself is held to its
method: to the one that Tauchen's or Rouwenhorst's gives for the stage's ρ and σ and as many states. No value of z and no
probability may be off by more than 1e-9. The labor endowments have to be ℓ(z_i), or these divided by their mean on the
chain, which makes the mean endowment one again.

Which of the two methods it is, the settings say, by the name `tauchen` or `rouwenhorst`. Under any other name, or none, the
numbers decide. A chain that one of the two gives is that method's, whatever it is called. Of any other nothing says what it
should be: that line is not judged, and so neither is the solution as a whole. Where the settings give no `bound`, Tauchen's
values are taken to reach as far as the chain's own, and the answer says how far that is. Whether that is as far as they
were meant to reach, the check cannot know.

How z varies on the chain is given beside how it does in the AR(1): its standard deviation, its correlation with last
period's, and the standard deviation of ℓ(z). That is reported and not judged, since it is what the method gives.

**What the grid costs, and what the chain costs.** The check solves the household's problem twice, each time with a bound
on how far its own answer is from the true one.

- *With the run's chain.* The distance from that solution has in it what the grid costs, and any mistake.
- *With the AR(1) itself.* The distance from that one, which is the true solution, has in it what the chain costs besides.
  That is no fault of a toolkit's, and with few states it can be far more than the rest.

No verdict rests on either. The second is not given where a_min is below zero. The endowment of the AR(1) can come as near
to zero as one likes, so at an interest rate above zero nobody in debt could be certain to repay, and only a chain allows
such a limit. At any other rate a debt costs nothing to carry and the AR(1) allows it too, but the check solves the AR(1)'s
problem only where nobody may owe anything.

*What in the bounds is an estimate.* For a chain the expectation is a sum, and one estimate remains of those above: the
largest move of a step is taken over some hundreds or thousands of points. For the AR(1) the expectation is a sum over
evenly spaced values of z, up to eight standard deviations either way, with the normal density for weights. For a smooth
function that dies out at both ends such a sum is far more exact than its spacing suggests. It is not smooth in two
places, and each has a correction: at the last values of z, from which the density is not small where it is cut off, and
at the income where next period's constraint starts or ceases to bind. What is left is taken to be what half the spacing
changes, and is added to the move. That is an estimate too. What the cut at eight standard deviations leaves out is in no
bound.

Where return impatience nearly fails, the steps can take too long to settle. Then the answer gives no distance and says
why.

**What this section rests on.** The arguments above, and experiments. Nobody but the author of these arguments, an AI
agent, has read them yet, and the literature was not searched for them. The core's tests draw households and rules at
random, and find that one step keeps each property and leaves at most the share Þ_R of the distance of two sets of rules.
They hold the computed solutions to an endogenous grid method, the AR(1)'s to chains with more and more states, and rough
solutions to their own bounds. They hold right solutions, with either chain, to passing, and each of these mistakes to
failing where it is: a wrong probability, another persistence, a matrix read by its columns, wrong endowments, another
discount factor, the return left out of the marginal value, two states mixed up, a household that consumes nothing though
it could, and rules that break one property. The ontology of buffer-stock models does not have this household, so no line
names an entry of it.

## A household with perfect foresight

The command also takes a stored solution of a household whose income is certain
(`core/wg1core/trellis_perfect_foresight.py`). It knows that stage's equations word for word too. The true solution of its problem
is known exactly, so the check needs no computed one to measure from, and no bound.

**The problem.** One stationary period of one stage, in which nothing is random. Income grows by the factor Γ, and every quantity
is a ratio to it, so that income itself is one. A household that enters with the assets k has the resources m = Rk/Γ + 1. It
consumes c and ends the period with a = m − c, with which it enters the next one. Its relative risk aversion is ρ, other than one,
and it discounts at β. Nothing limits what it may owe but that it must be able to repay. Its human wealth is h = 1 + h′Γ/R: this
period's income, and what next period's human wealth h′ is worth now. So it can spend less than m + h − 1, and ends the period
with more than 1 − h. A household that spent all of m + h − 1 would have nothing to consume in any period after. So the problem is
the same whether the stage's feasible set includes that end, `c <= x + h[>]`, or leaves it out, `c < x + h[>]`, and the check knows
both lines. The return patience factor is Þ_R = (βR)^(1/ρ)/R.

**One step back keeps a line a line.** Let next period's rule be c = κ′(m − 1 + h′). The Euler equation, u′(c) = βR(Γc′)^(−ρ) with
c′ = κ′(Ra/Γ + h′), gives

    c = (βR)^(−1/ρ) Γκ′(Ra/Γ + h′) = (κ′/Þ_R)(a + h − 1),

and a = m − c does the rest: c = κ(m − 1 + h), with 1/κ = 1 + Þ_R/κ′. The last period's rule is c = m, so κ = 1 and h = 1. Hence
after n steps back

    1/κ_n = 1 + Þ_R + … + Þ_R^n,   h_n = 1 + Γ/R + … + (Γ/R)^n.

Under return impatience (the RIC, Þ_R < 1) and with finite human wealth (the FHWC, Γ/R < 1), κ_n falls to 1 − Þ_R and h_n rises
to 1/(1 − Γ/R). So the true solution is

    c(m) = κ(m − 1 + h),   κ = 1 − Þ_R,   h = 1/(1 − Γ/R).

Without the first κ_n goes to zero, and without the second h_n has no end. Neither leaves a rule that a run could be held to, so
the check refuses a problem in which one fails.

**What every correct solution has,** after any number of steps:

- *what a household may spend:* since κ_n is at most one, a = m − κ_n(m − 1 + h_n) is at least 1 − h_n, and so at least 1 − h. No
  household ends a period with more debt than can be repaid;
- *the slope:* κ ≤ κ_n ≤ 1.

**The stage's equations among the stored functions** are three, as above, and nothing in them is an expectation:

    u′(c) = β D_{a}V[>] at a = m − c,   D_{k}V[<] = RΓ^(−ρ) u′(c) at m = Rk/Γ + 1,   D_{a}V[>] = D_{k}V[<] at k = a.

Both sides are read as consumption, which for a marginal value v is (βv)^(−1/ρ). By how much they differ is a share of κh, *what a
household without assets consumes,* and not of consumption where the equation is asked. Consumption goes to zero with what can
still be borrowed. There a right solution of a method that has not finished is off by all of it, which says nothing. Each equation
is asked at the stored points and at one place more, m = 1 + h, since the two ends of a line can be all the points that a rule has.
That is where a household enters with as much as it could have owed at most.

**How far it is from the closed form** is the largest difference in consumption, from the stored rule's first point to m = 1 + h. It
is no share, for the reason just given: income is one, so it is in units of a period's income. Two lines that differ in slope part
without end, so some end has to be chosen, and this one depends on the parameters alone. Both rules are straight between the stored
points, so the largest difference is at one of these or at that end, and is found exactly. No verdict rests on it, since the theory
sets no tolerance.

*What a right one is off by.* An endogenous grid method that goes by marginal utility makes no error between its points here, since
the rule is a line at every step. What is left is the steps that it did not take. After n of them it is off by κh(Γ/R)^(n+1) at its
own least resources, and by 2κh − κ_n(h + h_n) at m = 1 + h.

**What this section rests on.** The closed form is known, and the ontology names it, with its two conditions (`BSM_0000115`, the
unconstrained perfect-foresight solution). Nobody but the author of the other arguments, an AI agent, has read them yet. The core's
tests hold an endogenous grid method to passing after many steps, and after few to missing exactly what is left. They hold each of
these mistakes to failing where it is: a slightly wrong value of each parameter, a marginal value of another step, a rule that owes
more than can be repaid, and slopes outside the two bounds.

## A stored cross-section

A simulation stores what each of its agents had in the last period it ran: the assets k it entered with, its resources m, its
consumption c and the assets a it was left with. All follow the rule ĉ of a stored solution. The sample is under one of two
measures. Under the ordinary one a pair of shocks (ψ, ξ) has its own probability. Under the permanent-income-neutral one it
has that times ψ, divided by the nodes' mean of ψ, which is one to rounding.

A sample **holds** where every line below that applies was judged and holds. It **fails** where one fails. Where none fails and
one could not be judged, the check neither passes the sample nor fails it, and says so.

**Whose nodes.** The agents face the nodes that the simulation's own settings hold, in one of the two forms above, and the
solution's where they hold none. Whoever solves and whoever simulates can have placed them differently. Then the rule is the
one that the first found with its nodes, and the agents live with the second's. What a run says of itself is not taken on
trust: each node has to be a value that its distribution can have, and the agents have to be on them. Where the simulation's
own are not such values, the solution's do not stand in for them, since the agents did not face these. Then the answer says
what is amiss, as for a solution, and judges nothing that rests on the nodes. But no line shows nodes that stand for another
distribution than the stage's. So the answer says who states them, whether the solution was found with the same, and the mean
and the standard deviation of each shock on them beside its distribution's.

**Each agent's numbers.** c = ĉ(m), a = m − c, c ≤ m − a_min, and m = ℛk/ψ + ξ at one of the pairs of nodes that the run gave
the shocks. A right simulation misses each by rounding. So each is judged, within a millionth of the agent's consumption where
the asker names no other share. The constraint is asked although the agents follow ĉ, whose own check asks it too. Where ĉ has
households spend a little more than they may, every other line can hold: the agents do as ĉ says, and the population they are
held to, which has nobody below a_min, differs from theirs by that little. Where an agent's resources are on none of the
pairs, the sample fails. The check cannot tell another transition from draws on other nodes, so it can pass neither. A
simulation that draws from the shocks' own distributions therefore fails, however good it is: its agents are another
population than those who live with the nodes.

**Which pair an agent drew.** It is the pair whose resources are nearest to its own. That is certain only where no two pairs
make nearly the same resources at the agent's k: where they are further apart than twice what the check lets an equation be
missed by. Agents with another k are left out. They are those who entered with nothing, whose resources show no trace of ψ,
and the few at whose k two pairs coincide. The shocks of a right simulation are independent of k, so leaving agents out by
their k favors no pair.

**What chance allows.** All that follows is asked of a random sample. Each line gives a bound on chance: a right sample is as
far off, or farther, at most that often. Below one in a million the line fails. So with ten lines at most ten right samples
in a million fail, whatever the number of agents. One thing is assumed of the simulator, that in every period its agents draw
their shocks independently of each other. There are two bounds.

- *For the number of agents in a class.* Where each of n agents is in it with the probability q, their number is binomial. The
  bound is twice the smaller of its two tails from the number found on. Where several classes are asked together, the
  smallest of their bounds, times the number of classes, is a bound for all of them.
- *For a sum over the agents,* of independent terms with known distributions and the mean zero. For every t > 0 the sum S is
  at least s > 0 with at most the probability E[exp(tS)]/exp(ts), Chernoff's bound. The check looks for the t that makes this
  the least, and doubles it for the two sides. The price is that a sample must be a little farther off to fail. With many
  agents the bound is one in a million at 5.4 standard errors, and the chance itself is at 4.9.

An earlier form gave the chances of large samples, which so far out are not true of every sample. Where one agent in a hundred is
left with the least assets, some seven right samples of 2,000 agents in ten thousand would have failed by them, and every one
in which nobody was. What is due is computed, and only what a sample is off by beyond the error of that counts. Agents whose
draws were spread evenly are not independent. They come nearer than chance would bring them, and do not fail by it.

**The shocks.** Four lines ask whether they were drawn as they should be.

- *How often each pair was drawn,* and each node of ψ, is held to its probability under the measure.
- *How often each node of ξ was drawn* is asked of all agents whose ξ can be told, among them those who entered with nothing.
- *The mean of the ψ drawn* is one under the ordinary measure, and E[ψ²] = 1 + var ψ under the permanent-income-neutral one.
- *The shocks are correlated neither with k nor with each other.* The sums over the agents of (k − k̄)(ψ⁻¹ − E[ψ⁻¹]), of
  (k − k̄)(ξ − E[ξ]) and of (ψ⁻¹ − E[ψ⁻¹])(ξ − E[ξ]) have the mean zero, the first two at any k that these agents have.

The last line is there because each pair can be drawn as often as it should be while those who enter with more draw a high ψ
more often. Then no agent's numbers are off, and average assets are. In every period, stationary or not, resources are on
average ℛE[ψ⁻¹]k̄ + E[ξ]. That follows from the transition and these lines, and has no line of its own. Where the consumer is so
impatient that everyone enters with nothing, no resources show ψ, and the lines that need it do not apply.

*Telling the two measures apart.* The mean of ψ is the strongest of these lines for that. With n agents whose pair can be
told, the two means are σ√n standard errors from each other, where σ is the standard deviation of ψ. With σ = 0.1 that is 3.2
for a thousand agents, which chance can bridge. Of the samples named for the wrong measure half fail at 2,900 agents, and 99 in
a hundred at 6,000. So a small sample can be named for the wrong measure and still hold.

**Whether it stands still.** In a stationary cross-section k and a have one distribution, so a − k has the mean zero. A
population that started elsewhere and has had too few periods still moves. The reverse is not so: a population can keep its
mean while it changes.

**Whether it stands where it should.** The check computes the stationary distribution of ĉ on the run's nodes. Assets stand
on 20,000 points, most of them where the population is, or on fewer where the run has more than 250 pairs of nodes: no more than
five million points times pairs are held at once. What falls between two goes to both, in the shares that keep its mean,
and periods pass until one moves less than 1e-13 of the population. The sample's means of m, c and a are held to that
distribution's, and so is the number of agents left with the least assets where the constraint is artificial.

Means can be right where the distribution is not. So the assets a are also held to it in classes. Those who are left with more
than the least are parted into ten cells of about equal shares, and the classes are these cells and what is up to each edge
between two. On nodes some values of the assets hold a share of the agents each, and an edge near one of them can count
these agents on the wrong side. So an edge is put where few agents are within three of the distribution's points and the
cells are still near to equal shares, and the share of those few is added to the error of the classes beside it. The edges
come from that distribution and not from the sample.

*What these lines do not see.* They find a distance from the stationary distribution only where it is larger than chance.
Take 10,000 agents whose assets vary as much as their mean, as those of the restrained consumer in the core's tests do. Their
mean of a is known to one percent, and its line fails at 5.4 times that. So an error of five percent in it can pass. Two such
populations held in every experiment: one that had had only eight periods, and one in which one agent in a hundred lost all
its assets in every period. A larger sample shows less of an error. And no line sees what is inside a cell, how the assets
beyond the last edge are spread, or how resources are among those who spend all they may.

The error of each computed number is taken to be what it moves by with half as many points. That is an estimate and not a
bound. For the means it is printed. Where the nodes are not known, the distribution is computed under the shocks' own
distributions, on 2,000 points with twenty nodes of ψ for each six of its standard deviations and about 50 of ξ, and nothing is
judged by it: agents who draw from a few nodes are another population, and a large enough sample of them shows it. Where the
population comes to the last points, at assets in the thousands, no distribution is taken, and its lines are not judged.

Where households die, the stage does not say who takes their place. Then these lines and the one before do not apply.

**Agents with weights of their own.** Permanent incomes spread further with each period where nobody dies, until a few agents
hold most of the weight. The bounds are for agents who count the same, so nothing is judged by chance for such a sample, and
no bound is given. Its weighted means are printed, with how many standard errors √(Σw²(x − x̄)²) they are off, where the weights
w sum to one, and with the number of agents of equal weight that it is worth, 1/Σw². The shares of a population that a toolkit
computed on points are no such weights, and the next section is about them.

**The four means.** Beside the sample's stand those of three stationary distributions: of the stored rule on the run's nodes;
of the core's own solution, found on the solution's nodes and followed by households on the run's; and of the true rule under
the shocks' own distributions. The last two are given where the RIC holds, on which the check's own solution rests. The first
two of the four differ by chance, by the error of the computed one, and by what the population still lacks of being
stationary. The second and the third differ by the cost of the solution's grid and by any mistake in it, and the last two by
what it costs that the shocks have so few values. A small error in consumption can be a large one in assets, which are the
little that a household near its target leaves. No tolerance is set for it. Where the nodes are not known, the second is under
the shocks' own distributions, and there is no third. Nor is there where only the solution's are not known.

**What this section rests on.** The arguments above, and experiments. Two AI agents that had no part in it read it with the
code, one after the other, and held both to simulations of their own. The first found nine faults in the first form, among
them that a wrong transition passed and that a population with the right means and another spread did. The second found nine
in the next: among them that the chances of large samples failed right ones more often than they said, that a sample of a
thousand agents could never hold, and that shocks that lean on k passed. The bounds and the line on correlation answer
these, and nobody else has read them yet. The line on the constraint came later, from a trial on stored runs: a sample in
which a quarter of the agents spent more than they may had passed.

The core's tests add up exactly how often a right sample's bound is below each level, down to one in ten billion, for numbers
of agents and for sums, and find it no more often than the bound says. They ask the same of every line, for levels of one in
a hundred and more, over right samples of a simulation of their own. They hold each of these mistakes to failing: another
transition, another rule, a rule that spends more than there is, another measure, too few periods, other probabilities, shocks that hang together, shocks that lean
on k, and the right means with another spread. They also hold the change of measure to numbers: agents who live under the
ordinary measure and are weighted by their permanent income have the means of the permanent-income-neutral one, and with
equal weights they fail.

## A population on points of resources

The command also takes a population of a buffer-stock household that a toolkit computed, and of which it drew nobody
(`core/wg1core/trellis_histogram.py`). Such a run of `trellis-simulate` stores points of resources that rise, m_1 < m_2 < …, for each
the share q_i of the households that have these resources, and what one of them consumes and, if the run says so, keeps. That is the
histogram method ([Young, 2010](https://doi.org/10.1016/j.jedc.2008.11.010)): what falls between two points goes to both, in the shares
that keep its mean. All households follow the rule ĉ of a stored solution. The command knows such a run by these points and shares, and
by its storing no k. There is no chance in these numbers, so the bounds of the section above say nothing of them. C is what the
households consume on average, and what the lines find is measured in shares of it.

**Each point's numbers.** c = ĉ(m), a = m − c and c ≤ m − a_min, and the shares sum to one. A right computation misses each by rounding.
The three equations are asked at every point that has more than a trillionth of the households. A miss is a share of C, and not of what
that point's own household consumes, since on the lowest point there can be nothing to consume. Where a run stores no a, the second of
the three does not apply. A point does not say what assets its households brought, so the transition is asked of all of them together,
by the next line.

**Is it the population that the method gives?** With no chance in it, the method can be carried out again. The check does so for the
stored rule and the values of the shocks that the run gave its households, its own or the solution's as for a sample, period by period,
until one moves less than 1e-13 of the households. It does so in the ways of going about it that it knows. One puts the households on the
run's points of resources in every period. The others put them on points of assets in every period, and on the points of resources only
once, at the end, to store them. These points of assets are the ones that the run's settings state, where they do; and in any case as many
as the run's points of resources, evenly spaced from a_min to the last of these. Settings state points where they hold, anywhere among
them, a `min`, a `max` and an `n`, and nothing beside these three: for n points, evenly spaced from the first to the second. Those that
begin elsewhere than at a_min are another quantity's. The run is held to the nearest of these populations, within the number that the
asker names, a millionth where there is none.

How far apart two populations are is how much the households of one would have to gain or lose on average to be those of the other. That
is the area between their two distribution functions. This one number is enough. Where consumption and savings each rise by no more than
resources do, as they do under a right rule, what the households consume and keep on average can't be off by more.

**One that is none of these is not judged.** It can have been found in another way that is right too: on points of assets that stand
closer together near the constraint, say, or on other points than its settings state. It can also have been stopped before it had come to
rest, or hold a mistake. Its numbers do not say which. The points on which it was found can move a right population as far as a mistake
moves a wrong one, and the run does not store them. So no distance tells the two apart. The line says how far off the population is, and
gives no verdict. A mistake then fails only where a point's own numbers show it, and otherwise keeps the run from holding.

**How near it is to the truth is another question,** and no verdict rests on that. The points cost something. A household keeps more of
each further unit of resources, so one that is put on two points keeps more on average than it would between them, and the mean of the
assets is too high. What a household would have beyond the last point is lost, and whoever would have less than the first point is given
more. In the core's tests, for a household that can't borrow and even points of resources from 0.85 to 2.5:

| points | mean of the assets, beside the one without points | left with the least assets; without points 23.3 percent |
|---|---|---|
| 160 | 0.1 percent too high | 23.7 percent |
| 50 | 0.7 percent too high | 21.6 percent |
| 25 | 3 percent too high | 17.8 percent |
| 12 | 13 percent too high | 13.0 percent |

All four are what the method gives, so all four hold. The share left with the least assets can be far off where the mean is near, since
who falls between the two points around the place where the constraint stops binding is put on both. Whether a population is near enough
depends on what it is for, and the check does not know that.

So the mean of the assets kept and, with an artificial limit, the share left with the least are each printed five times: in the run; as
the method gives them on these points, once nothing changes; and then three times without points: for the stored rule with the run's
values of the shocks; for the core's own solution, found on the solution's values and followed by households who face the run's; and for
the true solution with the shocks' own distributions. The first two differ by what the program left undone or did in another way, the
second and the third by what the points cost, the third and the fourth by the cost of the solution's grid and any mistake in it, and the
last two by what it costs that the shocks have so few values. That can be the largest by far: for the same household, with five values of
each shock, 160 points of resources cost a thousandth of the mean and the solution's 120 points about as much, and the five values a
seventh.

*How they are found.* The two shocks are independent. So a period can be taken in two steps: what was kept grows by ℛ/ψ, and then income
comes. The households stand on points after each step. That takes as many moves as there are points times the values of one shock, and
not times all pairs of values, so the points can be close together: assets have 5,000 of them, and then 10,000. A number is known to
what it moves by between the two. Under the shocks' own distributions each shock also has twice as many nodes the second time. Those of ψ
are first ten for each six of its standard deviations, since ten over twelve miss the mean of assets by a thousandth or more. Where the
run's pairs are not those of two independent shocks, all are held at once, as for a sample. The core's own solution is left out where it
is not known to be near the true one, as for some patient households.

**What else is not judged.** Where households die, the stage does not say who takes their place. Where neither the run's settings nor the
solution's hold values of the shocks that the check recognizes, nothing says what the households face, and where the run's are none that
the model's shocks can have, the answer says what is amiss with them. The stored rule may say nothing of
the resources that some have, and these be more than the number asked. And where no population is found without points, since some save
without end or a few go too far, only the last of the points holds them, and the population is one that the points make and not the rule.
In each case the line is not judged, with the reason, and so the check does not pass the population.

**What this section rests on.** The arguments above, and experiments. Another AI agent, which had no part in it, read the first form of
this check critically and held it to programs of its own. That form let a run be off by what half of its points would cost it. The agent
found that this let the households be spread quite differently and still pass, that right populations failed on some numbers of points,
and that the population could be held to the method itself, carried out again. It also found that shares with another sum passed. The form
described here answers that. Nobody else has read it yet, and no person has read either. That the run's own values of the shocks and its
own points of assets are read came later still, from stored runs in which one toolkit had solved and another simulated: right populations
on points that their settings stated were not judged. The core's tests find populations by another program, which writes the households'
moves as one full matrix and the shares as the solution of a system of linear equations. They hold right ones to passing: under both
measures, with an artificial limit at zero and below it and with the natural one, found on points of resources or of assets, on two points
as on 1,600, on points of assets that the settings state, and with other values of the shocks than the solution was found with. And they
hold each of these mistakes to not passing: too few periods, households who lose all they have, another interest rate, another rule, other
values or other probabilities of the shocks than those stated, points of assets that the settings misstate where those used are not among
the ones that the check tries in any case, another measure, households who are put on the nearest point, savings that are not what is
left, and shares that do not sum to one.

## A population on a chain

The command also takes a stored population of the household with persistent income, where the toolkit computes it and draws
nobody (`core/wg1core/trellis_population.py`). Such a run of `trellis-simulate` stores a share of the households for each
pair of a state i of the chain and a point k of assets: q_i(k), those who earn wℓ_i in the period and brought k into it. With
each pair it stores z_i and what a household there has: its resources m, its consumption c and, if it says so, its savings a.
All follow the rule ĉ of a stored solution.

Nothing grows in this model, so each household counts by its share, and a population under another measure is refused. So is a
sample of households that were drawn: its lines would have to say what chance allows, as those of the section above do for
another household. C is what the households consume on average, and what they bring and keep is measured in shares of it.

**Each pair's numbers.** c = ĉ_i(m), a = m − c, c ≤ m − a_min and m = (1 + r)k + wℓ_i, and the shares sum to one. A right
computation misses each by rounding. The four equations are asked at every pair that has more than a trillionth of the
households, and where a run stores no a, the second of them does not apply.

**The chain.** The settings of a simulation can hold a chain too. Then it must be the one that the solution was found on, with
as many states and no number off by more than 1e-9. Where they hold none that the check recognizes, this line does not apply,
and the others still ask whether the households live on the solution's chain.

**The states.** Whatever the households choose, a population that stays as it is has in each state the chain's own stationary
share, π_j = Σ_i π_i P_ij.

**What they bring, and what was kept.** Whoever is in the state j came from the state i with the probability P_ij. So in a
population that stays as it is, those in each state bring what those who came to it kept:

    Σ_k q_j(k) k = Σ_i P_ij Σ_k q_i(k) a_i(k)

That holds on any points, as long as what falls between two of them goes to both in the shares that keep the mean, as in the
histogram method ([Young, 2010](https://doi.org/10.1016/j.jedc.2008.11.010)). What falls outside them counts as put at the
nearest. A population sorted by the state of the period before fails this line, although its households bring as much on
average as they should.

**The population that the rule leaves as it is.** How little a population changes does not say how near it is to staying as it
is, since the richest change their assets slowly. In one of the core's tests no share moves by more than three in a hundred
million from one period to the next, and what the households bring is still off by more than five hundred times that, as a
share of C. So the check finds the population that no longer changes itself, for the stored rule and on the run's own points,
with periods until all later ones would move less than 1e-13 of the households. The run's is held to it twice: by the share of
the households up to each point of each state, and by the mean of the assets.

**Where the points end.** A household that would keep more than the last point is put there, and what it would keep beyond
is lost. It is lost again in every later period, so the mean of the assets falls by far more than one period loses. At the
values of Aiyagari's baseline, with points up to 20, one household in seven hundred stands at the last of them, and a
six-thousandth of C is lost in a period. The mean of the assets is 1.8 percent too low, more than four hundred times that
loss. So no verdict rests on what one period loses, or on how few households are at the end. The check continues the points
as far as anybody goes who follows the stored rule, and down to a_min where they begin above it, and the line says how far
that moves the households: what one would have to gain or lose on average, in its own state. The mean would not do. On
points that begin too high and end too low, what some would lose can be what others are given. In one of the core's tests a
household would have to move by 16 percent of C on average, and the mean is off by 0.2 percent. Where the households save
without end no points hold them, and the line fails. The section above holds the population of a buffer-stock household to
no such line. Here the few who are richest hold much of all there is, so an end that is too low can cost more than all else.

**Within what.** The number that the asker names for the equations, a millionth where there is none, is also the most that the
other lines may be off by, all but the chain's: a share of all households where they are counted, and of C where it is assets.

**What no verdict rests on.** The mean of the assets is printed four times: in the run; on its own points once nothing changes;
and then twice without points, for the stored rule and for the core's own solution with the run's chain. The first two differ by
what the program left undone, the second and the third by what the run's points cost, and the last two by the cost of the
solution's grid and any mistake in it. What the points cost is no mistake, but it can be more than all the rest. At the values
of Aiyagari's baseline, with 401 points up to 60, the mean is 0.8 percent too high where they are evenly spaced, and 0.3
percent where they stand closer together toward a_min.

*How those without points are found.* The population is found on 2,001 points, where the mean is still a little too high. What it
is off falls with the square of the points' distance. So with half as many the mean is off by four times as much, and a third of
the change is taken off. The mean is then taken to be known within what was taken off, which is an estimate and not a bound. In
52 populations that were found to try this, at μ of 2, 3 and 5, ρ from 0 to 0.9 and σ of 0.2 and 0.4, the mean on 2,001 points
was too high by 0.0008 to 0.024 percent, and what was left was at most 0.4 of what had been taken off.

**What this section rests on.** The arguments above, and experiments. Nobody but the author of these arguments, an AI agent,
has read them yet. The core's tests find populations by another program, which writes the households' moves as one matrix and
the shares as the solution of a system of linear equations. They hold right ones, with the borrowing limit at zero and below
it, to passing. And they hold each of these mistakes to failing where it shows and nowhere else: the state of the period
before, too few periods, households who lose all they have, another interest rate, another rule, another chain, savings that
are not what is left, shares that do not sum to one, and points that end too low or begin too high.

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

A household with perfect foresight is no buffer-stock model but the benchmark beside them. Its closed form is `BSM_0000115`, under
the RIC and the FHWC, and its other lines are this page's.

The lines on a cross-section name the entries that define what is asked: the consumption function `BSM_0000052`, the budget
constraint `BSM_0000059`, the borrowing constraint `BSM_0000014`, the two measures `BSM_0000060` and `BSM_0000061`, and the invariant distributions `BSM_0000100` and
`BSM_0000101`. What chance allows is this page's. The lines on a population on points of resources name the same entries, but the one on
the sum of its shares, which is this page's.

## The answer

The answer is printed, and written into `theory.yml` beside the run: the hashes of the files read, the verdict, the
conditions, each statement with the number found, where, the bound and the entry, the equations, the distances, and what the
check cannot say. For a buffer-stock model it also names the method of the choice (`method`, empty where the problem names
none), and at a statement that this method can miss by its own approximation it gives by how much (`missed_by`) and says why
the miss is not counted (`not_counted`). The run's record, which is short, says nothing of such a miss. For a household with
persistent income it also says what was found of the run's chain (`own_chain`), and every place is a point and a state. For
one with perfect foresight it has the closed form (`closed_form`), and the distance from that alone. For a simulation it
holds the verdict, the sample's size and measure, the nodes of the shocks that its households face with who states them
(`nodes`), the equations, each statement with its bound on chance, and the means; for a population that a toolkit computed,
the number of its points and that of its pairs of shocks or its states, the equations, each statement with the number found
and what it is held to, the means and, for one on points of resources with an artificial limit, the share left with the
least assets. The file is the command's own. No digest covers it, and it is written again whenever the command is run. Its
form is provisional and has no schema yet.

**The verdict** is one of three, for a solution as for a simulation. A run `holds` where every line that applies was judged
and holds, and `fails` where one fails. Where none fails and one could not be judged, it is `not judged`. A line whose
condition fails does not apply, and neither does one that is missed and not counted. A solution's equations are judged only
where the asker says within what, so without that no solution holds. No verdict rests on a distance.

For a solution the exit status is one where a line fails, and, where the asker says within what an equation should hold, also
where a line could not be judged; it is zero otherwise. For a simulation it is zero only where the run holds. A run the
check does not read, or a stage it does not know the theory of, is refused with the reason, and nothing is written.

## A trellis folder that asks for it

A trellis folder asks that each of its runs be held to the theory by a file `theory-check.yml` beside its trellis file:

    # Far above what rounding leaves of an equation, and far below what a mistake does.
    equations_within: 1.0e-06

The file holds this one number, for solutions and simulations alike, and comments. It is the most that a run's numbers may miss
an equation of the stage by, as a share of consumption, and for a population that a toolkit computed also the most that its
shares and what it holds may be off by. (YAML reads 1e-06 as text, and 1.0e-06 as a number.)

`trellis-solve` and `trellis-simulate` then ask it of the run they have made, once Bellman's package has read it back and
counts it. They write into the run's record what came of it ([the records' document](execution-record.md), `theory`): the
number asked, the program that answered with its version, the verdict, by how much each equation is missed, the lines that
fail or could not be judged, and for a solution how far its consumption is from the true one. `trellis-status` prints this for every stored run,
and says so where none was asked. The record's distance is a share of consumption. So it gives none for a household with perfect
foresight, whose distance is an absolute one and stands in `theory.yml`.

It is a question asked of stored numbers and no setting. So it changes neither a run's identifier nor its key, and it changes
no status: a trellis can be solved by a run that fails it. That a run fails is an answer, and the command that made it exits
with zero. Where the check refuses the run the command exits nonzero, so a folder whose model the check does not know should
not ask. `trellis-theory` asks the same of any stored run at any time, and takes the folder's number where the asker names
no other.
