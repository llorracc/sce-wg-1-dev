# Changelog

Each entry says whether a change alters a class (its axioms), a term's meaning (a definition or a formula), a written
form, or only labels and text.

## 0.1.0-draft.5 (unreleased)

On the owner's request of 1 January 2027: BST's three targets are to be terms that two solutions can be compared by,
without a simulation. Five terms are added, with a category for them. One property's definition and one result's note
are corrected, and the written form of two targets moves from the property to the number. No class, axiom, formula or
condition changes.

**New terms.** The ontology had the targets as properties: that there is such a value. They are now numbers as well, in a
category of their own, `target`.
- `BSM_0000250`, `target-value`; `BSM_0000251`, `pseudo-target-value`; and `BSM_0000252`, `log-target-value`: BST's three,
  each as the root of its equation. BST's two lemmas on the order of the first two are cited.
- `BSM_0000253`, `target-assets`: what a household with a target's resources ends the period with.
- `BSM_0000254`, `target-at-arrival`: the assets that a household which begins a period with them expects to end it with.
  BST does not state it. This repository's comparison of two solutions goes by it.

**A correction: the log target.** Draft 4 recorded that the paper's footnote on it says something else since the page was
rebuilt, and left the two rows that rest on it. They follow it now.
- The property `BSM_0000099`, `log-target-exists`: E[log m′] = log m, the target of the logarithm of market resources. It
  was E[log 𝐦′] = log 𝒢 𝐦, which differs by E[log ψ].
- The result `BSM_0000111`, `log-target`: its note said that the three are ordered m̌ < m̃ < m̂. The log target is below
  the target, and can be on either side of the pseudo-target. Under the earlier definition too it could be below it.

**Written forms.** BST's macro and the registry's key for the target, and for the pseudo-target, stand at the numbers'
rows, since they denote the number; the properties' rows keep their symbols. The macro that the log target's property
named, `\mBalLog`, is gone: the footnote no longer uses it.

**Tests.** Three more, which solve models with this repository's core. For five models, each number is found as the one
root of its row's equation, and what the rows say of their order and of the assets that go with them is checked. The log
target is on one side of the pseudo-target in one model and on the other side in another. And with BST's own seven points
for each shock the target, the pseudo-target and the target's assets are those its table prints.

**Labels and text.** The README has a section on the targets.

## 0.1.0-draft.4 (unreleased)

Two rulings of the owner of 2026-12-15. The Tractable model is a buffer-stock model, a borrowing-constraint scenario
of its own, and the only class whose permanent shock is zero with positive probability. And in every other scenario a
permanent shock that is not degenerate has no mass at its lowest value. One class and its four axioms are added, with
an axiom of the whole class, a bound, two quantities, a property, three results, an identity and three divergences.
Three axioms of the whole class change their statements, and one axiom of the zero-infima scenario gains a check. A
model whose permanent shock has a point mass at a positive lowest value, and is not degenerate, leaves the class. No
other model that was a member changes its scenario.

**Classes and axioms.**
- The row `BSM_0000233`, `tractable-model`: the buffer-stock models whose one risk is the loss of all noncapital income
  for good. The permanent shock is zero with probability ℧ and 1/(1 − ℧) otherwise; there is no transitory shock; and
  the natural constraint, a > 0, is the one in force. It is a subclass of `buffer-stock-model` and the fifth scenario.
  Its axioms are `BSM_0000234` to `BSM_0000237`: the point mass at a permanent shock of zero, which is the owner's
  ruling; no transitory shock; the natural constraint in force at zero; and, as the hypothesis of its text's results,
  a riskless and constant return, infinite lives and one type.
- The row `BSM_0000220`, `in-a-constraint-scenario`: the scenarios are five. A model whose permanent shock is zero with
  positive probability, and which is not the Tractable model, is in none, and is no buffer-stock model.
- The row `BSM_0000012`, `friedman-muth-income`: the permanent shock is positive with probability one in every scenario
  but the Tractable model's. The axiom was BST's as it stood, with ψ positive; it is now a ruling of the owner's.
- The row `BSM_0000010`, `one-agent-saving`: next period's resources are a ratio to permanent income wherever ψ′ is
  positive. After ψ = 0 there is no such ratio.
- The row `BSM_0000219`, `finite-negative-moments`, gains a check on its clause for ψ, `psi_min > 0 or E_psi_mrho <
  inf`; its statement is unchanged. With it, each of the four other scenarios excludes by a checkable axiom a permanent
  shock that is zero with positive probability: bounded support, positive floors, and this one.
- The row `BSM_0000001`, `buffer-stock-model`, names the five scenarios in its definition, and the rule below.
- The row `BSM_0000249`, `no-point-mass-at-lowest-permanent-shock`, a membership axiom of the whole class: under the
  true distribution a permanent shock that is not degenerate has no mass at its lowest value, in every scenario but
  the Tractable model's. Its check is `psi_atom == 0 or psi_min == psi_max or psi_min == 0`; a mass at zero is the
  Tractable model's alone. BST's appendix on a positive minimum income sets out a permanent shock with a point mass at
  a positive lowest value, and treats the shock without one as a problem of its own. The class takes the second, and
  a model of the first kind is no buffer-stock model here. The rule is of the true distribution: a toolkit's
  discretization of it is the toolkit's approximation.
- With the rule, three rows' text says more, and no formula changes:
  - `BSM_0000015`, `point-mass-at-joint-worst-income`: the probability is positive only where the worst transitory
    income is zero, or where the permanent shock is degenerate;
  - `BSM_0000049`, `worst-income-prob`: with a positive worst transitory income it is zero in this class unless the
    permanent shock is degenerate;
  - `BSM_0000224`, the natural family's row, no longer says that a positive benefit with a discrete ψ has no stage
    file yet: such a model is outside the class.

**New terms.**
- The bound `BSM_0000248`, `permanent-atom-prob`: P(ψ = ψ_min), the mass the true distribution of the permanent shock
  puts at its infimum, with the symbol `psi_atom` and BST's `\pZeroPerm`. It is the one new symbol of this draft.
- Two quantities, with formulas in the ontology's existing symbols, in which the probability of the worst income is
  the Tractable model's ℧ and 𝒢 its wage's growth factor:
  - `BSM_0000238`, `tractable-target-value`: 1 + R/(G̊ + R κ Π − R), with G̊ = 𝒢/(1 − ℧), κ = 1 − Þ_R and
    Π = ((Þ_G̊^(−ϱ) − 1 + ℧)/℧)^(1/ϱ);
  - `BSM_0000239`, `tractable-mpc-max`: κ/(κ + Þ_R ℧^(1/ϱ)), the limit of the MPC as m falls to zero, which is not
    BST's κ_max.
- The property `BSM_0000240`, `tractable-target-exists`: the m at which the resources of an agent whose permanent shock
  is not zero are unchanged. It is neither BST's target nor its pseudo-target.
- Three results, each the text's, read in the ontology's terms, and so deduced:
  - `BSM_0000241`, `tractable-existence`: a non-degenerate solution under the RIC alone, for ϱ > 1;
  - `BSM_0000242`, `tractable-target`: given the RIC, the target exists if and only if the GIC-Harmenberg holds. The
    text states the condition as growth impatience at G̊. That the two are one, since exp(E[ψ log ψ]) = 1/(1 − ℧) for
    this permanent shock, is deduced here and is not in the text;
  - `BSM_0000243`, `tractable-constraint-never-binds`.
- The identity `BSM_0000244`, `tractable-text-and-ontology-statements`: the text states an employment state and a
  permanent labor income that grows for everyone, and names no permanent shock; the ontology states the same income
  with a permanent shock that is zero with probability ℧. The two are one model.
- Three divergences of the text, `BSM_0000245` to `BSM_0000247`: its ξ is the employment state; its target is of a
  consumer who stays employed; and its G is this ontology's 𝒢, its ℛ is R/G̊, and of its three growth impatience
  conditions one is this ontology's GIC, one its GIC-Harmenberg for the Tractable model's shock, and one no condition
  of this ontology.

**Citations of BST.** The paper's published page was rebuilt on 2026-11-29, and 14 of the 85 anchors cited here were
dropped with it, so 32 links, in 30 rows, led to the top of the page; those of draft 3 still do. The page's anchors
are read again (`bst-anchors.txt`), and each of the 32 citations names where its passage is now, after a reading of the
passage in both versions of the page. No formula changes.
- An assumption, a definition or a theorem that has another anchor is cited by it: `ass-fvac`, `ass-wric`, `ass-ric`,
  `rpfacdefn`, `eq-apfac`, `lemm-mpc` and `thm-convgtobellman`.
- Three claims have no anchor of their own now. Each is cited by its section, and by its proof or table where those
  have one: `subsec-gictheorysetup`, `subsec-pfuncon` with `pfbproofs`, `table-comparison`, and `sec-appxharmimpgic`.
- The log target is cited by the paragraph that carries its footnote, `balgrostablesolve`, and by the footnote,
  `fn-a-third-stable`.
- Two passages say something else since the rebuild: Proposition 2, on the constrained perfect-foresight model when
  return impatience fails, and the footnote on the log target. The rows that rest on them are unchanged in this entry.
- The page's two entries for one paper of Ma, Stachurski and Toda are one, `cite-maUnboundedDP`. Its citations hold
  capitals now, so `source.schema.json` admits them in a bst anchor.

No condition is added. The Tractable model's formulas and checks use only symbols the ontology already had. The rule
on the permanent shock adds one, `psi_atom`: a model's environment must give it before the class's axioms can be
checked, so a repository that holds its members to this ontology adds it to the environment it builds for each.

**Sources and written forms.**
- The source `tbs`: the published pages of the Tractable model's text, read on 2026-12-15. A row cites it by an anchor
  of the handout's page or, written `<page>#<anchor>`, of its appendix's. `tbs-anchors.txt` pins the anchors, and the
  generator refuses a citation that is not among them. The pages are cited, and not their repository.
- The new rows name no written form. The Tractable model's notation is in later versions of econ-ark's notation
  registry than version 8.0.0, which this ontology pins, and no stage file states the model.

**Tests.** Ten more, 53 in all. They evaluate the ontology's formulas and solve no model:
- the Tractable model at its text's benchmark meets the checkable axioms of its class and of `buffer-stock-model`, and
  fails a checkable membership axiom of each other scenario;
- `tractable-target-value` gives the targets the text reports, to its two decimals: 5.48 at the benchmark, and 6.89,
  7.50 and 7.19 after its three experiments;
- on sampled Tractable models, the GIC-Harmenberg is the text's growth impatience condition at G̊, the target's formula
  is positive and finite exactly when it holds under the RIC, and the GIC-Mod, the GIC-Szeidl and the FVAC fail;
- `tractable-mpc-max` lies between κ and one, has the limits the text gives, and is far from κ_max;
- a tbs citation links to its page, and the generator refuses one that is not pinned;
- the rule on the permanent shock holds of one with a density at its lowest value, of a degenerate one and of the
  Tractable model's, and fails for a mass at a positive lowest value.

**Labels and text.** The README has a section on the Tractable model, counts five scenarios, and states the rule on
the permanent shock; its open question on a stage file for a positive benefit with a discrete ψ is withdrawn.

On the owner's wordings of 2026-12-15, in which a model is the math of a problem with no parameter's value and a
parameterized model is a model with a value for every parameter, the kind `model-class` and the class `Model` of the
Turtle file say that a class's members are parameterized models, since the axioms test the parameters' values. The
README says so once, and keeps "buffer-stock model", the literature's word, for one. No class, term or written form
changes.

## 0.1.0-draft.3 (unreleased)

Bellman-SYM's documentation is public, at bellman.io, so the ontology links its concepts. With them, two corrections
made on 2026-11-12 in the buffer-stock model's repository's copy of this ontology, which this copy lacked; this
repository's copy is the ontology's home, by the owner's decision of 2026-11-14. Then, on 2026-11-16, minimum human
wealth, which the natural family's stage file now takes in from the next period as a field. No class or axiom changes;
one term is added, and one term's meaning is corrected.

**New terms.**
- The row `BSM_0000232`, `minimum-human-wealth`, h_min: the present value of the least future noncapital income on the
  path of lowest permanent shocks, as a ratio to permanent income, excluding this period's; zero in the last period
  and (𝒢ψ_min/R)(ξ_min + the next period's) before it, with the limit ξ_min 𝒢ψ_min/(R − 𝒢ψ_min) where 𝒢ψ_min < R.
  Its written forms are BST's `\hNrmPes`, the notation registry's `human-wealth-pessimist`, and the natural family's
  stage file's `h_min[>]`, the field that bounds a. Its sources are the paper's appendix on a positive minimum income.
  A test checks that its formula is the limit of its recursion, and minus the natural limit's value.

**Meanings changed.**
- The row `BSM_0000081`, `natural-limit`, in its definition and its domain note; the formula is unchanged. The note
  said that there is no natural limit where ψ_min ≥ ℛ. The value is zero where the worst transitory income is zero,
  as with BST's zero-income event, at any growth of permanent income: the present value of nothing. Where the worst
  transitory income is positive and ψ_min ≥ ℛ, the limit is finite at every finite horizon and falls without bound as
  the horizon recedes, so the limiting model has none. The owner found the error, which had reached the schemas'
  natural family as a requirement its model does not need.

**Written forms.**
- The row `BSM_0000055`, `expectation`: its Bellman-SYM form is `E_{ψ,ξ}` in place of `E_{ψ,θ,j}`. Since the owner's
  decision of 2026-11-12 the families' stage files draw transitory income ξ whole, from a mixture, and no longer draw
  θ and the event j with a line defining ξ. The same change, in three rows' text and written forms:
  - `BSM_0000033`, `transitory-shock-all`, says the files draw ξ whole;
  - `BSM_0000034`, `transitory-shock-employed`, and `BSM_0000035`, `unemployment-event`, lose their Bellman-SYM
    forms, θ and j, which the files no longer draw, and say so;
  - the event's written form is now the parameter file's block, `income.unemployment`.

  None of these meanings changes.
- Each term and category that names a Bellman-SYM concept links to the concept's page,
  `https://bellman.io/wiki/<slug>/`: in the Turtle file as `rdfs:seeAlso`, in the table as `bellman_url`. Every
  pinned slug's page answered on 2026-11-14.
- The source `bellman-sym`, Bellman-SYM's documentation, is declared, with the address of its wiki, so the ontology
  names it as a source. The generator refuses a source that names a concept without it.

**Labels and text.**
- The row `BSM_0000057`, `borrowing-limit-natural`: its definition said that no stage file carries the natural
  constraint. Since 2026-11-16 the natural family's stage file takes it in from the next period as a field, minus
  minimum human wealth, h_min[>]; it is still no parameter. The definition says so and names h_min, and the row cites
  the appendix's lemma on the natural borrowing limit. Its meaning is unchanged.
- The row `BSM_0000081`, `natural-limit`, says that its value is −h_min in the limit of an infinite horizon.
- `bst-anchors.txt` was read again from BST's published page on 2026-11-16: its appendix on a positive minimum income
  added 80 anchors, and none had gone.
- The statement that Bellman-SYM's documentation is not public, in the README, `bellman-concepts.txt` and the
  definition of `bellmanConcept`, is corrected. The rule that a concept is named and never linked, which rested on
  it, is rescinded, on the owner's ruling of 2026-11-14.
- The README's section on Bellman-SYM's terms links the documentation's pages on the stage, its perches and the values
  at them.
- The README's links to Project A and to the Rosetta Stones are absolute addresses, so that they hold in a copy of this
  folder, such as the buffer-stock model's repository's.
- The README writes the end-of-period value and its marginal value, `V[>](a)` and `D_{a}V[>](a)`, as code. Written
  plainly, Markdown read `[>](a)` as a link, and GitHub showed a link labeled ">" in place of the perch mark and the
  argument.
- On the owner's decision of 2026-11-29, the text drops a route of solution that is no longer used. The README no
  longer counts a retired family among the schemas, which are two, or dates when a family last wrote
  `with-markov-states`, and the comment on the retired row `BSM_0000228` gives its reason alone. No class, term or
  written form changes; the source's digest does.

## 0.1.0-draft.2 (unreleased)

The ontology stated in Bellman-SYM's terms, after consultation on Bellman-SYM's concepts on 2026-10-31. It names no
toolkit.

**New terms.** Rows `BSM_0000160` to `BSM_0000231`:
- the three perches, the stage and the trellis;
- the arrival and continuation values;
- the three derivative terms of the values;
- the end-of-period value and its marginal value;
- the arrival and decision laws of motion and the connector;
- the backward stage operator and the forward distribution operator;
- the feasible set;
- two divergences: 𝕄 in two senses, and the schemas' stage files still writing a retired role word;
- the natural and the artificial constraint: the constrained perfect-foresight benchmark and its axiom; four
  properties, among them that the constraint in force binds; and eleven results:
  - the constrained benchmark's taxonomy, and a vanishing MPC without the RIC;
  - the natural constraint never binding, and an artificial one binding (deduced);
  - the WRIC needing no artificial constraint (stated);
  - the problem with ℘ = 0 as a case of Ma, Stachurski and Toda, and the compact feasible set;
  - among the conditions alone, that the RIC without the GIC means finite human wealth;
- Ma, Stachurski and Toda's conditions:
  - the liquidity-constrained class, a ≥ 0 with a positive lowest income, and its axiom;
  - the moment E[ψ^(−ϱ)], the discounted-return factor and their condition, MST-βR;
  - four results: existence under the FVAC and MST-βR; a stationary distribution, adding the RIC; MST-βR implying
    the GIC-Mod, tested on sampled models; and, from their 2022 paper, existence with no condition on the return when
    there are no permanent shocks;
- the four borrowing-constraint scenarios (the buffer-stock model's `schemas/constraint-scenarios.md`):
  - the classes `natural-constraint`, with `natural-with-point-mass` and `natural-without-point-mass` under it, and
    `zero-infima`; `with-artificial-constraint` is the fourth;
  - their axioms: the natural constraint in force, the joint worst income with and without a point mass, an artificial
    constraint tighter than the natural one, positive floors, a zero infimum, no zero-income event, finite negative
    moments, and, for the whole class, membership in one of the four;
  - the bounds ψ_max, θ_min and θ_max;
  - two remarks: without a point mass, the natural limit is reached only when ϱ < k; and with zero infima, a ≥ 0 binds;
  - six family rows, one for each family the schemas now write.

**Meanings changed.**
- The value function is the decision value, `value-decision`.
- The consumption function is the policy.
- The dynamic budget constraint is a law of motion, the composite of the decision law, the connector and the next
  period's arrival law.
- The Euler equation is a relation, and its clause covers the natural constraint too.
- The expectation and the cross-sectional mean are operations.
- BST's T is related to the stage operator.
- The life-cycle class binds each primitive to the stage occurrence that reads it.
- The bounds are properties of the laws.
- The unemployment and survival events are shocks on two-point sets; the category of event is removed.
- The measures' perches are stated, and the income measure is a second forward problem.
- The constrained perfect-foresight results are stated within the new constrained benchmark. That benchmark, and the
  paper's limit as ℘ ↓ 0, are limits of the liquidity-constrained class.
- The WRIC's necessity without an artificial constraint is treated as true until the paper proves it.
- The deduction that an artificial constraint binds is stated for a borrowing limit, a_Art ≤ 0.
- The point-mass axiom names the joint worst income and belongs to the natural scenario with a point mass, not to the
  whole class; the model without one is a scenario of its own. Bounded support is a membership axiom of the natural
  scenarios, no longer a hypothesis of BST's class. BST's class lies inside the natural scenario with a point mass.
- The edge case, a ≥ 0 under laws with infima zero and no point mass, is a member: the zero-infima
  scenario. `toy-untruncated` is a member.
- The liquidity-constrained class is a ≥ 0 binding, across the artificial scenario at a_Art = 0 and the zero-infima one,
  with no zero-income event in place of a positive lowest income.
- HAFiscal's cap on β is no longer a divergence. It is an implementation detail of
  HAFiscal's code, which keeps parameters away from the boundary where the solution slows drastically, and not a
  feature of the model class. `BSM_0000152` is retired.

**Written forms.**
- The ontology names no toolkit. HARK's names for the terms, its sources and its ten divergences moved to HARK's Rosetta
  Stone in the schemas, among them the cyclical index, with the requirement that the solver and the
  simulation be consistent. Their identifiers are retired. The realization role and the approximation kind of divergence are
  removed.
- Each format has a role: notation or calibration.
- Objects carry their perch, their state, the set a state takes values in, and Bellman-SYM's concept where it has one.
- A result can name the class its limit lies in (`limit_in`), and a benchmark can be a subclass of another class.
- Every divergence has a kind: meaning, notation, convention or absence.
- The perfect-foresight FVAC is `fvac-pf`, written FVAC-PF, with its factor `value-of-autarky-factor-pf`. A modified
  condition's signifier follows its base name, as in GIC-Mod, by rule. The three results
  named for it are renamed to match, with their identifiers unchanged.
- Two papers are sources, cited by their own numbering: Ma, Stachurski and Toda (2020) and (2022), in their arXiv
  versions. A condition's short name may carry Greek letters.
- The schemas' families bst/1 and bst-markov_ui-and-agg/1 gave way to six, one for each scenario the members fall in.
  Their rows `BSM_0000136` and `BSM_0000137` are retired, as is `BSM_0000179`, the stage files' retired role word,
  which the stage files' rewrite resolved. The natural limit and the stage have no stage-file spelling, since no stage
  file carries the first as a parameter and each family names its own stage.

52 tests.

**2026-11-03.** The family rows `BSM_0000225`, `bst-natural-no-point-mass/1`, and `BSM_0000227`, `bst-zero-infima/1`,
are retired: both families were withdrawn as uninteresting cases. The scenario classes
`natural-without-point-mass` and `zero-infima` stay, written by no family; the members `toy-natural` and
`toy-untruncated` left the schemas. Labels and text only: no class or term changes.

## 0.1.0-draft.1 (unreleased)

The first draft, with rows `BSM_0000001` to `BSM_0000159`, of which `BSM_0000151`, a divergence withdrawn on checking,
is retired. The design: the eleven kinds; membership axioms and hypotheses as two tiers; buffer-stock saving as a
property of the solution; the perfect-foresight model as the class's benchmark, outside it; formulas in the ontology of
probability distributions' syntax; written forms in five formats; and citations pinned to BST's published page,
econ-ark's registry 8.0.0, HARK at `4c285e86` and HAFiscal-QE at `1afdf80`.

The rows:
- **classes:** the class, BST's own, the benchmark, and nine extensions;
- **axioms:** seven membership axioms of the class, the atom at the worst transitory shock among
  them; seven hypotheses of BST's class; and the benchmark's one;
- **terms:** forty objects, the four moments of the permanent shock, and sixteen quantities;
- **conditions and results:** eleven conditions, twelve properties, and twenty-five results, eleven of them
  implications among the conditions;
- **identities, families and divergences:** seven identities, the schemas' two families, and fourteen divergences, ten
  in HARK and four in the published HAFiscal paper and code.
