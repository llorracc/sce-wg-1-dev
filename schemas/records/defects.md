# Defects

Faults found in this project's own work, with their status.

- **A commit of unknown origin.** `1ca65f0`, "Add draft schemas for the buffer-stock family bst/1", at 11:37:20 EDT on
  2026-10-18, author `llorracc`, carrying this session's attribution trailer, with the seven first-version files. No command
  of this session made it; the owner was asked whether he did. **Status:** closed 2026-10-18 18:28, the owner confirming that
  he made it himself.
- **Moments cancelling to zero.** The truncated lognormal's moment of large order was computed as an exponential times a
  difference of two normal CDFs that both round to one, so it came out as zero and the tail-exponent search ran to overflow.
  **Status:** fixed 2026-10-18 17:21, every law's moments computed in log space with the complementary tails; the tail
  exponents of the members were unchanged by the fix.
- **A floor claimed to bound consumption.** `conditions.md` said that a positive unemployment income bounds consumption below
  and makes the welfare means finite; only a binding artificial constraint does. **Status:** corrected 2026-10-18 on the
  BufferStockTheory session's reading of the paper's remark.
- **Time labels by inference.** Notes after 14:21 on 2026-10-18 carried inferred times, about two and a half hours fast, until
  the bellman session could not match one. **Status:** corrected at 17:40 from file stamps and marked approximate.
- **The first convention of the HAFiscal family's worst income.** The draft stated it as the exhaustion income, which holds only
  when the employed income cannot fall below it. **Status:** corrected 2026-10-18 on the bellman session's finding.
- **The natural constraint claimed to differ by state under truncated laws.** The Markov family's conditions document
  said so of every truncated member; it differs by state only when an unemployed branch's term is the larger, and at the
  paper's calibration under `continues` it is the same in every state. **Status:** corrected 2026-10-18 21:10, on the
  owner's question.
- **Two of the owner's words quoted in the journal.** The entry for the restructuring's approval quoted them; the records
  keep his decisions in substance only. **Status:** removed 2026-10-18 22:5x, caught by the scan before the commit.
- **The community library's names, described as colliding where they agree.** `bst-1/model.md` says two names collide and
  then lists agreements: the library follows BST in bold ξ and θ, in b for the bank balance relative to next period's
  permanent income, in 𝒢, in ℘ and in bold letters for levels. Its one real departure of name is γ for relative risk
  aversion, where BST and these schemas write ρ; it also sets the return factor in sans-serif. Found 2026-10-19 on the
  owner's question. **Status:** fixed 2026-10-19 09:29, on the owner's word: the paragraph now says the library follows
  BST's notation and departs only in γ.
- **Levels written as capitals.** The schemas write levels as P, M, A and C, where BST writes them bold, 𝐩, 𝐦, 𝐚 and 𝐜, as
  the community library does; a departure from the notation ruling. Found 2026-10-19 while checking the library's names.
  **Status:** fixed 2026-10-19 09:29, on the owner's word: levels are bold in both families' documents and the HAFiscal
  design note, and bst/1's notation table lists them.
- **The Markov family's constraint in force, stated as a `max`.** `bst-markov_ui-and-agg/conditions.md` states the
  constraint in force in state z as max(a̲_Art, a̲_Nat(z)), with a̲_Nat(z) the natural limits' own fixed point. The artificial
  limit belongs inside the recursion: a state's limit must keep feasible the constraint in force, artificial or natural,
  in every state that can follow, so the constraint in force is the fixed point of a̲(z) = max(a̲_Art, max over the
  successors z′ of (Γ(z′) ψ̲(z′)/R)(a̲(z′) − ξ̲(z′))), which is what HARK's Markov solver computes. The two agree in `bst/1`,
  at the paper's zero artificial limit, whenever no state without a self-transition has a low income, and under
  untruncated laws, where the employed state, which can follow every state, has a lowest income of zero and so every
  state's limit is zero; with bounded laws and benefits far below the employed floor they differ by a tenth of permanent
  income in some states. The stage file, which can state only untruncated laws today, is therefore exact for every member
  it states; the error is the conditions document's, and it matters for the members with bounded laws and for every
  toolkit's effective member, whose laws are discrete. The same section's rule for one
  written form, the artificial limit at or above every state's natural one, is too strict: an artificial limit binds
  somewhere, and so changes the model, whenever it lies above the lowest natural limit. And its remark that `frozen`
  makes the limits differ by state through a larger multiplier is backwards: a larger multiplier loosens the unemployed
  branch's term. Found 2026-10-19 while weighing the bellman session's advice on the stage files' `max`; checked
  numerically. **Status:** fixed 2026-10-19 09:29, on the owner's word: the Markov conditions document states the
  constraint in force as the fixed point with the artificial limit inside, the rule for one written form as an artificial
  limit above the lowest natural limit, and the multiplier's effect the right way round; the model document follows.
- **"Until the language gains the family" said of every law but the lognormal.** `bst-1/model.md` says a member with a law
  other than the lognormal has no stage file until Bellman-SYM gains its family, and the evening's records spoke of the
  language "gaining bounded laws". Bellman-SYM already states finite point masses, as a mixture, which are bounded; what it
  lacks are the continuous bounded laws, the truncated lognormal, the uniform and the tabulated law. A member with
  discrete laws needs only a stage file written with the mixture. Found 2026-10-19 on the owner's question. **Status:**
  fixed 2026-10-19 09:29, on the owner's word, in both families' model documents and the shock-law document.
- **Matsya's assignment done here.** On 2026-10-19 the owner asked for Matsya to find or develop an ontology of probability
  distributions. This session gathered and digested the candidates itself and mentioned it in one line, where the
  substitution should have been put to him first, Matsya reading no web page. Found on his question at 11:43.
  **Status:** closed 2026-10-19 12:01. The material went to Matsya through the bellman session as digests carrying no
  recommendation, and the memory on routing Matsya's work holds the rule.
- **Time labels by inference, and a misattribution, in messages to other sessions and to the owner.**
  - On 2026-10-19 the owner's ontology direction was reported to the bellman session as made at about 10:35; its stamp
    is 10:54:20.
  - On 2026-10-20 his approval of the coverage check's revision was reported to the two toolkit sessions as made at
    about 22:55; its stamp is 22:57:38.
  - The question put to him at 22:52 called HARK's shortfall formula his.

  **Status:** each corrected within minutes: at 12:02 on 2026-10-19, and at 22:58 on 2026-10-20.
- **The ontology's catalog lines pushed late.** On 2026-10-20 the commit of the finite laws, `76304ab`, was pushed to the
  ontology's draft without its README and changelog lines, an edit of those having failed. **Status:** fixed a minute
  later in `96a8dac`.
- **The quantile at probability 1, required in every quantile map.** `bst-1/results.schema.json` required Q(1), the top of
  the support, which is infinite for every type of the three members, each having a finite tail exponent in the
  checker's report. A computed Q(1) is the largest point with any mass. It grew with the grid's top across the emitter's
  levels and turned on round-off in the reading. Found 2026-10-20 by the HAFiscal-Latest session, when an upgrade of
  Python and numpy moved it alone. **Status:** fixed on the draft pull request #3 (`456994d`, `141d17e`), not merged.
  Files written before keep Q(1), as files of record under `4f99d01`.
- **The first reason given for leaving Q(1) out.** The draft's first commit blamed the far tail's underflow. The
  HAFiscal-Latest session measured the cause as the reading rule: a running total of mass ending within 5·10⁻¹³ of one,
  with either sign. **Status:** corrected 2026-10-20 22:44 in `141d17e`, on the owner's word, with the description to
  match.
- **A results-file change drafted without the toolkits.** The Q(1) change was drafted and opened as a draft pull request
  on one session's recommendation and the owner's quick approval, before HARK's session or HAFiscal-Latest's had been
  asked. Found on his question at 22:26 on 2026-10-20. **Status:** closed by 22:40, both sessions consulted and agreeing.
  The memory on consulting the toolkits holds the rule.
- **The coverage check's first formula.** The draft's first commit, `033908d`, said the tail beyond the top contributes
  about α/(α − 1)·top·top_mass to the mean. That is the true tail's contribution; the computed mean already counts the
  clipped mass at the top, so what the representation misses is about top·top_mass/(α − 1). Found by HARK's review at
  22:47 on 2026-10-20. **Status:** corrected in `967b174` at 22:57, on the owner's word.
- **A question of the owner's left unanswered.** On 2026-10-20 at 09:28 he asked, mid-turn, whether this session and
  Matsya were discussing whether the ontology should live in Bellman's repository or in this one. The question was
  absorbed into the running turn and not answered then; his own choice at 07:16 had already put it here. Found by this
  session's review of its records on 2026-10-21. **Status:** answered in substance by the explanation at 21:52 of how
  the ontology's pull requests relate to the Bellman repository, and reported to him on 2026-10-21.
- **Run times published.** The memorial of 2026-10-21, `5dbfd8e`, carried the emitter's run times: in the ladder
  finding's table, and in the deferred list, the journal of 2026-10-20 and the project state. The community library of
  baseline models publishes no timings and no ranking of toolkits, and the HAFiscal-Latest session publishes none of its
  runs'. Found on that session's message of 08:02 on 2026-10-21. **Status:** removed from the records in the next commit;
  the branch's history keeps them. The memory on timings holds the rule.
- **The natural limit written with the income while unemployed.** The HARK stone of draft #6 wrote the effective member's
  natural limit with the income while unemployed where the worst income belongs: the lowest value of ξ, the lower of the
  income while unemployed and the lowest employed node. On the toy's seven equiprobable nodes the lowest employed node is
  0.558, below the income while unemployed of 0.7. The checker and `model.md`'s formulas were right. Found by the
  community-library session's module at 12:33 on 2026-10-21. **Status:** fixed in `329d78c`, pushed with #6 at 19:58 on
  2026-10-21, in the new notation, where the worst income is `ξ_min` and the income while unemployed ξ_U.
- **The income while unemployed glossed as the minimum of ξ.** `bst/1`'s notation table and the stage file's gloss on its
  unemployment income call that income the minimum of ξ. That is true only when no employed value is lower, as in BST,
  where the income is 0; the toy's lowest employed income is 0.333, below its 0.7. Found on 2026-10-21. **Status:** fixed
  in #7, opened at 19:46 on 2026-10-21: the income while unemployed is ξ_U, glossed as the minimum of ξ only in BST's case.
- **Questions written with a mark the owner's terminal does not draw.** On 2026-10-21 notation questions put to the owner
  used a combining underline, which his terminal shows as a bare letter; the questions read ambiguously, and he had to
  ask what was meant. **Status:** closed: in the terminal, symbols with marks are written in LaTeX, beside their names in
  words.
- **The two targets the other way round.** The schemas wrote the buffer stock target `\check{m}` and the pseudo-target
  `\hat{m}`, as BufferStockTheory's slides do; the paper and econ-ark's notation registry write the target `\hat{m}`
  (`\mTrgNrm`) and the pseudo-target `\check{m}` (`\mBalLvl`). Found on 2026-10-21 while comparing the schemas with the
  registry. **Status:** fixed in #7 (`96898b4`), on the owner's word of 17:06; the slides are the BufferStockTheory
  session's.
- **A push of unknown origin.** The schemas' branch was pushed to GitHub at 16:58:37 on 2026-10-21, carrying `12ff230`, the
  memorial of that afternoon; no command of this session made it, and that memorial had not been approved for pushing.
  **Status:** closed 20:33 on 2026-10-21, the owner confirming that he pushed it himself.
- **Method targets that Bellman's methods files cannot use.** `bst/1`'s and the Markov family's tables, `numerics.md`,
  both Rosetta cards and HARK's adapter attached the expectation's method to the block `dcsn_to_arvl` or its lines,
  named an `evaluate` target that the stage does not have (calling it Bellman's name), put `!egm` on a policy block that
  writes no endogenous grid, and tagged a quadrature of continuous laws `!sum`. Found on 2026-10-22 from the bellman
  session's run of Bellman's check on the stage files. **Status:** fixed in #11 (`ab187c7`), merged at 16:02:43 on
  2026-10-22, on the owner's ruling of 15:11:02 that `bst/1` stays free of any method's lines.
- **A `natural` constraint passed as an artificial one.** HARK's adapter gives HARK `BoroCnstArt` = `a_Art`, and the
  checker resolves a member's `natural` to the stated laws' natural limit. The adapter's effective member then has that
  limit as an artificial constraint, above its nodes' own natural limit, where HARK's Rosetta Stone said that no adapter
  does this. Found on 2026-10-22 while revising the stone. **Status:** the stone corrected in #11 to say what the
  adapter does. Ruled at 18:06:54 on 2026-10-22, and clarified at 18:18:56: HARK computes the natural borrowing
  constraint itself, from the laws' infima, which gives the stated `a_Nat`; a change to HARK's solvers, asked of the
  HARK session. Until it lands the adapter keeps passing the stated limit. No member states `natural` yet. HARK's draft
  #1862 makes the change, and the adapter uses it since #12, merged at 21:32:14 on 2026-10-22.
- **The Markov family's calibrations left on the old names.** #7 renamed the stage file's `h_x`, `π_eu_n`, `π_eu_r`,
  `π_ue_n` and `π_ue_r` to `p_exit`, `sep_n`, `sep_r`, `find_n` and `find_r` (2026-10-21), but the three calibration
  files for the dropout group's middle type kept the old keys, so Bellman refuses all three; with the five keys renamed,
  all three calibrate. No test compared the family's calibration keys with its stage file's parameters. Found by the
  bellman session on 2026-10-22. **Status:** fixed in #13, merged at 22:44:03 on 2026-10-22, with a standing check that
  each calibration's keys are the stage file's parameters.
- **The Pandemic paper's defaults taken for the paper's estimates.** The design note, the model schema's example file
  and the three calibrations carried the discount factors 0.9647 ± 0.025, 0.98051 ± 0.01676 and 0.99160 ± 0.00480, read
  from `EstimParameters.py`, as the paper's estimates, and rounded growth rates, spreads, splurge and job-loss rates.
  Found by the HAFiscal session on 2026-10-22. **Status:** fixed in #13, merged at 22:44:03 on 2026-10-22, with the
  published values; the calibration names' defect was fixed in the same pull request.
- **A ruling recorded more strongly than it was given.** From 19:41 on 2026-10-31, the ontology's uncommitted draft, and
  then HARK's stone, said that the owner had ruled the solver's cyclical convention stands and every simulation is to
  follow it. His ruling is that the two be consistent. It finds neither one right, and he had directed only which side
  to fix. The relayed wording was taken over without that distinction. **Status:** corrected 2026-11-01 at 10:08, before
  anything was committed, and the HARK-dev session was told at 10:08:48.
- **An artificial constraint's binding deduced for every a_Art.** The row `artificial-constraint-binds` took next
  period's lowest resources to be R a_Art/(𝒢ψ_min) + ξ_min, which holds only for a borrowing limit, a_Art ≤ 0. For
  a_Art > 0 the lowest resources come at the largest ψ. **Status:** fixed 2026-11-01, uncommitted at the time, and the
  row now states the case a_Nat < a_Art ≤ 0.
- **A limit of zero said to bind nowhere.** The Markov family's conditions document said that under lognormal laws an
  artificial limit of zero binds in no state, and that every moment of the stationary population is finite as in the
  thin-density case. Under Ma, Stachurski and Toda's assumptions, which lognormal laws meet, a ≥ 0 binds at every ϱ: the
  expected marginal value of ending at a = 0 is finite (the BST and HARK-dev sessions, 2026-11-01). **Status:** corrected
  2026-11-01 in the zero-infima version's documents and the checker's binding case.
- **A positive lowest income in place of an integrable one.** The ontology's liquidity-constrained class, as first
  written on 2026-11-01, required a positive lowest income. That excluded lognormal income, which Ma, Stachurski and
  Toda allow. **Status:** fixed the same afternoon: the class requires a ≥ 0 binding with no zero-income event, across
  the artificial and zero-infima scenarios.
- **A reflow that merged code.** While the documents were rewrapped for the families, a script joined indented and fenced
  code into paragraphs in two files. **Status:** caught before any commit by comparing the files with their committed
  versions; both were restored and edited again by hand, and the script now leaves code alone.
- **HAFiscal's model read from its paper's text, not its code.** The scenarios of 2026-11-01 put the paper's members in
  a zero-infima version of the Markov family, by the untruncated lognormals the paper states. HAFiscal's code never
  solved that scenario: its published package solves on 7 equiprobable atoms of each law, with positive floors, under
  a ≥ 0, which is the artificial one. **Status:** corrected on the owner's ruling of 13:51:57 that afternoon: the
  version retired, the members written with the code's atoms in the artificial version
  ([[feedback_classify-by-what-the-code-solves]]).
- **The Markov checker's tail exponent failing on bounded laws.** Its search for the population's tail exponent took
  the log of a function that, under bounded laws, falls towards zero for an impatient type and underflows, or whose
  moment overflows; `paper-published` with its atoms raised a domain error. **Status:** fixed 2026-11-01: the search
  stops, with no exponent, where the function leaves the floating range.
- **A zero-income state's chance counted from both laws.** The Markov checker's chance of the worst income asked for
  mass at both ξ's and ψ's floors; a state with ξ = 0 has zero income whatever ψ is, so under `continues` its chance came
  out zero. It could not arise while the schema required ξ_x > 0. **Status:** fixed 2026-11-01 with that requirement's
  removal: such a state's mass is ξ's alone.
- **Time labels inferred, in messages and the journal.** This session told four sessions that the owner's request was at
  16:41; it was at 16:37:49, as HARK-dev noticed. Three journal stamps that afternoon were also written ahead of the
  clock. **Status:** corrected on 2026-11-01 from the transcript's stamps and the clock; both HARK sessions corrected
  their records ([[feedback_stamps-from-the-clock]]).
- **A survey's reading taken for a measurement.** The draft said HARK's older Jacobian route dates R one period
  differently, from a read-only survey of the code; the HARK sessions measured R and income dated alike, and the discount
  factor one period later. **Status:** corrected the same afternoon.
- **Mean income taken as one.** The draft and the toy's prize units took mean non-capital income per unit of aggregate
  permanent income as one; with born-employed newborns it is ℒ𝒢 + (1 − ℒ𝒢)κ, 1.000115 for `iid-ui-artificial`
  (HAFiscal-Latest). **Status:** corrected the same afternoon, with ρ written R ℒ and the output Y renamed Y_hh.
- **The page's first fixes lost before it was published.** At 18:26 on 2026-11-01, three fixes were stated before the
  page "The Restrained Limit" was published:
  - the levels-1-and-2 markers of the convergence chart were no longer to be joined into lines;
  - the y-axis title was to be placed without a workaround;
  - a line that did nothing was to go.

  They were never written into the template, so version 1, published from it, lacked them, and so does the source kept
  in `findings/2026-11-01_restrained-limit-suite-hark/page/`. Found at 19:55 while extending the page to dolo.
  **Status:** fixed in version 2, republished at 19:59:55 from
  `findings/2026-11-01_restrained-limit-suite-dolo/page/`. HARK's folder keeps version 1's source as it was published.
- **dolo's jobs racing on numba's cache.** In the harness's first acceptance run, at 11:27:54 on 2026-11-02, three of
  dolo's four jobs failed with `LLVM ERROR: Symbol not found: __gufunc__...dolo.algos.invert...`. dolo's numba functions
  cache their compiled code inside the environment, which had just been built from its lock file; four jobs started
  together wrote the empty cache at once. The hand run of 2026-11-01 had not met it, its environment's cache being
  already filled. **Status:** fixed 2026-11-02 before 11:30: the runner runs each toolkit's first job alone, then the
  rest in parallel. Rerun from a cold environment, all four of dolo's jobs succeeded
  ([the findings](findings/2026-11-02_harness-acceptance/README.md)).
- **The journal of 2026-11-04 left out of the index.** The memorials of 2026-11-04 wrote the day's journal but no line
  for it in `MEMORY.md`, so the index's journals stopped at 2026-11-03. Found on 2026-11-05 while indexing the next day's.
  **Status:** fixed 2026-11-05, the line added.
- **The environment's hash can depend on the machine's git settings.** The core's `environment_hash`
  (`core/wg1core/records.py` on the fork's main) lists the environment's directory with `git ls-tree -r` and without
  `-z`. A file name that git quotes, one with a byte outside ASCII under the default `core.quotePath` or with a
  quote, a backslash or a control character, comes back quoted, so the test that strips the directory's prefix
  fails on the leading quote and the listing that is hashed holds the quoted name with its prefix; and since the
  quoting follows `core.quotePath`, two machines can hash one tree differently. Found on 2026-11-11 by comparing
  with REMARK's implementation, which lists with `-z`. No tracked file under either model repository's adapters has
  such a name (none of 41, none of 17), so no recorded hash is affected, and listing with `-z` changes none.
  **Status:** fixed on the branch `core-small-fixes` (0694471) on 2026-11-14, on the owner's word of 09:21:16: the
  listing with `-z`, the names split on the null byte and hashed as bytes; a test with a name outside ASCII gives
  one hash under both settings of `core.quotePath` and fails on main's code; every environment of both model
  repositories hashes as before. Pushed, and merged into the fork's main as pull request #23 at 12:03 that day
  (2311754), on his word of 12:00:25; it goes upstream with #20.
- **The experiments' document describes two checks the core does not have.** `schemas/experiments.md` on the fork's
  main lists, among what a check may compare, `stated`, a toolkit's files against the checker's report of the stated
  member, and, among the expectations, `within_own_convergence`; its account of the first experiment names checks
  that use them. The core's validator of experiments admits neither, and its comparator evaluates neither; the
  buffer-stock repository's experiment, as committed, uses the three comparisons and three expectations the core
  does have. Found on 2026-11-11 while adding the checks against the reference to that document's list. The
  document was carried into the core's repository from the model repository's earlier harness, which had them. It
  also says the experiments' checker verifies that the members of a check between members ask for the same points,
  which the core's checker does not do.
  **Status:** open; either the document's items go, or the core gains them, the owner's to say. On 2026-11-20 the
  core's `within_own_convergence` was recommended to him, for the agreement check at rounding
  ([the plan](plans/2026-11-20_bench-outside-the-adapter.md)); undecided as of 2026-11-27.
- **A largest distance passes over a value that is not a number.** The comparator's distance is the largest over a
  quantity's numbers, and Python's largest of a list skips a value that is not a number unless it is the first. So a
  results file holding one in a compared quantity is reported with the distance of its other numbers, in the table
  of distances from the reference and in the checks between members, toolkits and levels. In the core since the
  comparator was written; found on 2026-11-11 by the independent review of the branch `reference-as-its-own-kind`,
  where a check against the reference now refuses such a value.
  **Status:** open for the earlier paths; refusing it there changes what an earlier run reports, so it is the
  owner's to say.
- **A run interrupted after an entry's kind changed leaves the earlier manifest standing.** The runner writes a
  run's manifest after every job has returned, and a comparison reads each entry's kind from the manifest. If a
  registry file's kind for an entry is changed and the rerun is interrupted, the jobs already rerun carry the new
  kind in their records while the manifest still states the old one. Suspected by the independent review of
  2026-11-11 from reading the runner, and not run.
  **Status:** open, unconfirmed; a rerun that completes writes the manifest and removes the disagreement.
- **Statements that Bellman's publication made false.** The semantic-ontology primer's footnote said Bellman-SYM's and
  bellman-ddsl's documentation is internal and not yet public, and another called the wiki internal. The primer is on
  econ-ark/sce-wg-1's main, so the sentence is live at https://econ-ark.github.io/sce-wg-1/semantic-ontology-primer/.
  `schemas/shock-laws.md` said Bellman-SYM's truncated lognormal is in preparation, which its documentation of shock
  distributions now lists. Both were found on 2026-11-14 in the survey of links, after econ-ark/bellman and bellman.io
  went public at 13:38. **Status:** fixed. In the fork by pull request #25, merged at 15:53 on 2026-11-14. In the working
  group's repository by its pull request #21, merged at 15:57; the live page was checked at 15:59.
- **Perch-marked notation read as a link.** The buffer-stock ontology's README wrote `V[>](a)` and `D_{a}V[>](a)`
  plainly, and GitHub's Markdown read `[>](a)` as a link, showing a link labeled ">" in place of the perch mark and the
  argument. Found on 2026-11-16 at 23:15 in reviewing the working group's #17. **Status:** fixed 2026-11-16 23:19:48 by
  the fork's #29 (495817f), the two expressions in code; the only instance in the fork's documents, by a scan for short
  bracket-and-parenthesis forms outside code.
- **An instruction to pin a tag that does not exist.** `core/README.md` tells a model repository to pin
  `econ-ark/sce-wg-1@v0.1.0`; neither the working group's repository nor the fork has that tag. Prospective until the
  core reached the working group's repository on 2026-11-16, an instruction that fails since. Found on 2026-11-17 at
  08:55 in assessing the night's changes. **Status:** fixed 2026-11-20 at 23:01:20, on the owner's word of 22:59:28:
  the annotated tag `v0.1.0` on econ-ark/sce-wg-1 at d66f54b; a test install of the README's line resolved to it. The
  tag holds the core before the contract's second form, so the README's instruction now pins an older core than both
  mains; the version 0.2.0 and its tag wait on his word ([deferred](deferred.md)).
- **"Any language" for an adapter.** `apparatus.md` says an adapter is the contract's command line in any language,
  but the runner starts every adapter with `python`, on the host through `uv run ... python` and in a container
  through `docker run ... python` (`core/wg1core/runner.py`). Found in the buffer-stock repository's participation
  plan, and confirmed against the core on 2026-11-19 and 2026-11-20. **Status:** fixed on the fork on 2026-11-20 by
  [#31](https://github.com/llorracc/sce-wg-1-dev/pull/31), merged at 19:40 (1b74c66): a registry entry may state the
  command that starts its adapter, the comparator survey's recommendation on the adapter as a command
  ([the finding](findings/2026-11-20_comparator-projects/README.md)). In the working group's repository by
  [#24](https://github.com/econ-ark/sce-wg-1/pull/24), merged at 23:02:12 on 2026-11-20 (83133f2).
- **Pull request descriptions and reviews with the "Generated with Claude Code" line.** The owner's rule of 2026-11-14,
  made before 15:00 that day, leaves the line out of every pull request description. This machine's copy of his
  instructions for every session lacked the rule until the morning of 2026-11-20, so the descriptions this session
  wrote or edited after it carry the line: the fork's #24–#30 and the working group's #14–#18 and #21–#23. So do the
  reviews posted from ccarrollATjhuecon on the working group's #14–#20, #22 and #23. Found on 2026-11-20 at 09:13.
  **Status:** the rule followed from then on. On 2026-11-27 leaving the line in the pull requests already merged,
  which are public history, was recommended; no action was needed and none was taken. Taking it out waits on the
  owner's word.
- **The interpreter a step ran under is not recorded.** The core records an environment's Python from its
  `.python-version` file alone (`project_identity` in `core/wg1core/runner.py`), so a step run in an environment without
  that file records `python` as null, and nothing records the interpreter that actually ran. The perfect-foresight
  repository's run of record of 2026-11-20 was measured by its bench under Python 3.13.11, the interpreter uv found,
  where its toolkits' environments state 3.12.3 and its CI and image use 3.12; no number changed. Found on 2026-11-20 at
  23:07 by that repository's session. **Status:** fixed in the core on 2026-12-02 at 23:29:28, by #38
  [python-and-cases] (7d466f9), on the owner's words of 2026-11-29 and of 2026-12-02: each record names the Python that
  ran, with the version its environment states, and the runner prints a note, rather than refusing, when an environment
  states no version or one that did not run. That repository added the file on 2026-11-25 (ad68e54, unpushed then).
- **Schema drafts sorted as text.** `status.py` listed the registry schema's drafts in the order of their names'
  characters, so `0.1.0-draft.10` came before `0.1.0-draft.9`. Found by the Bellman session's overnight build of cases
  in the core, reported here on 2026-11-28 at 02:55. **Status:** fixed before draft 10 reached main, by
  `status.draft_order`, a natural sort by the numbers in a draft's name, with a test (3ec50ba), merged with the fork's
  #34 on 2026-11-28 at 23:24 (d8c71de).
- **A case solved again lost or hid earlier work.** In the draft of cases in the core, an edited study solved again
  wrote into the same job folders and replaced the earlier solution without a warning; a failed rerun left the new
  case file beside the earlier solution's files; and a solve of one member rewrote the run's manifest with that solve's
  jobs alone, which hid the others from `find`. Found by the review of 2026-11-28, the first confirmed here in
  `runner.py`. **Status:** fixed before the merge (d77b760): `solve` refuses to replace another case's solution unless
  `--replace` is given, a job run again starts from an emptied folder, the earlier manifest's jobs not run stay listed
  with `kept_from`, and the exit status counts only the jobs run; three tests; merged with #34 (d8c71de).
- **A test that turned on the clock.** `test_the_jobs_a_solve_does_not_run_stay_listed`, added with the fix of
  2026-11-28 (d77b760), asserted that every job kept from an earlier solve names the first solve's start. That holds
  only when the first two solves start within one clock second, since a manifest's start is kept to the second. Found
  on 2026-12-02 between 23:14 and 23:17, while the evening's merges were tried in a scratch clone: it failed in three runs of
  seven. **Status:** fixed in the test alone, the runner unchanged, by #42 [kept-start-test] (b799116), merged on
  2026-12-02 at 23:28:41 (7e03021): the three solves start in different seconds, and each kept job's start is checked
  for itself.
- **The ontologies' tests are not run in CI.** The fork's CI runs the core's tests, since #39 [core-tests-ci], and
  builds the pages. The tests of the ontology of probability distributions and of the ontology of buffer-stock models
  run only by hand, so a pull request that breaks them shows no failing check. Found on 2026-12-03 at about 11:02,
  while draft 7 was prepared. **Status:** fixed on 2026-12-03 at 12:15:29, by #44 [pd-draft-7] (e3bc859): a
  workflow runs both ontologies' tests, and the test of Bellman's spellings, on every pull request that touches an
  ontology.
- **A deprecated constructor cited as current.** The survey of package practice, at draft 5, listed TensorFlow
  Probability's `MultivariateNormalFullCovariance` among the constructors by a covariance matrix without saying that
  the package has deprecated it since 2019 in favor of its Cholesky form. Found on 2026-12-03 at 11:26, reading
  the package's source at its tag 0.25.0 for draft 8. The conclusion drawn from the survey stands: every other
  package surveyed constructs the law from its mean vector and covariance matrix. **Status:** corrected in the
  survey by #45 [pd-multivariate] (8048ab0).
- **A plan that proposed a survey already made.** The plan for the multivariate families, as put to the owner and
  recorded at the first memorial of 2026-12-03, gave a survey of how packages construct the multivariate normal as
  its first step. The survey of package practice had held that section since draft 5. Found on 2026-12-03 at 11:18,
  on opening the page. **Status:** corrected in [the plan](plans/2026-12-03_multivariate-families.md) at the
  second memorial; the build added the constructors the section lacked.
- **HARK's tag given as waiting after it was pushed.** The memorials of 11:17 and 12:28 on 2026-12-03 state, in the
  joint plan, the project state, the references, the deferred list and the rulings, that HARK's tag `0.18.0.dev0` was
  not pushed and waited on the owner. HARK's session pushed it at 11:12:29, as Bellman's session reports. Each
  memorial took HARK's state from the last report of it, of 11:01 to 11:10, while the buffer-stock repository's
  state was read on GitHub as the record was written. Nothing in the fork pins HARK, so nothing built here was
  affected. Found on 2026-12-03 at 12:29:17, by a correction from Bellman's session, and read on GitHub at 12:29:26.
  **Status:** corrected at the third memorial of 2026-12-03 in those five records. At that memorial the state of
  each of the four repositories was read on GitHub in the commands that wrote it.
- **A count claimed as "every".** On 2026-12-03 at 16:29 this session told the owner that every package writes
  `MultivariateNormal`. Of the 13 surveyed in `practice.md`, 6 do. He questioned it at 16:29:08 and gave the rule
  that a name follows the consensus or the majority. **Status:** corrected to him; the rule is
  [a memory](memory/feedback_names-follow-the-toolkits.md): give the count, and never write "every" without it.
- **Two errors in a table of Bellman's names,** sent to the owner on 2026-12-03 at 16:26. It left out his decisions
  of 2026-12-02 on those names, and it said Bellman reads no joint lognormal, while four of Bellman's public stage
  files write one. Found at 16:27:36 by Bellman's session. **Status:** a corrected table given to him.
- **"Under scaling to mean one a lognormal's location makes no difference."** Said on 2026-12-03 in the proposal of
  17:19. It is wrong where the bounds are in the draw's units: the bounds then fix the location's effect. Found at
  17:22:18 by Bellman's session. **Status:** the owner told; the compositions give bounds in standard deviations,
  and draft 9 has a test that the scale cancels only so.
- **A number put into the owner's word.** At 17:24:20 on 2026-12-03 he said a bound left out should default below
  only. This session took the default's value, three standard deviations, from his ruling of 2026-10-19, relayed it
  to two sessions as his, and built it into draft 9 (1bace97). His words had named no number. Found by Bellman's
  session; he was told at 17:50:39, gave the value at 17:56:04, and withdrew defaults altogether at 18:13:07.
  **Status:** the default is in an unpushed commit and goes with the draft's revision. A relayed word of his is
  quoted, with nothing added.
- **A claim about Bellman's grammar sent before it was checked.** On 2026-12-03 at 18:00 this session told
  Bellman's session that a change to the rule for a call would be the first to alter a construct of Bellman's
  baseline grammar. One of its earlier amendments had. **Status:** corrected by a message before the owner was
  answered.
- **A recommendation made before the sessions asked had answered.** On 2026-12-03, between 18:13 and 18:20, this
  session recommended writing a truncated lognormal as a lognormal with a third argument. Bellman's session's
  answer was that a scalar family takes real numbers alone, and that such a call is no lognormal. **Status:** the
  recommendation revised at 18:23:53 to operations written as calls, which the owner took at 18:27:35.
- **The line between Bellman and a comparison misread.** On 2026-12-03, in the design of that afternoon, this
  session read "nothing numerical built in" as "no numbers", said an example's numbers appear only in parameter
  files, ranked designs by their cost to Bellman's package, and asked whether a closed formula counts as numerical.
  It had not read Bellman's overview, and the rule was in Bellman's public pages. The owner said so at 18:38:20.
  While conferring it also said that settings are a method's resources, which is too strong, and that Bellman holds
  no solution, which is wrong: a supplied solution attaches to the stage's names, and Bellman holds and checks it.
  **Status:** conferred with Bellman's session and the owner until 19:19; the statement is
  [a memory](memory/project_what-bellman-states.md), and [a plan](plans/2026-12-03_bellmans-definitions-to-the-sessions.md)
  proposes how sessions get it.
- **A decision put to the owner under a made-up label.** On 2026-12-03 a list of decisions named one proposal by a
  term this session had coined. He answered yes at 19:10:02, asked at 19:28:01 what the term meant, and reversed the
  yes at 19:28:56. The proposal was itself misplaced: one project's facts in the instructions every project reads.
  **Status:** nothing had been written; the rule is [a memory](memory/feedback_decisions-in-plain-words.md).
- **A session said to be out of reach that was not.** The plan of 19:33 on 2026-12-03 listed the paper's repository
  as having no session on the fork's session's machine, and stopped there. Its session runs on another machine and
  takes mail. The owner pointed it out at 19:46:11. **Status:** found at 19:47; the mail of 19:53:40 failed for a
  full disk there, which the owner was told.
- **Two times written without reading the clock,** on the night of 2026-12-03, in messages to the other two
  sessions: "about 21:25" for messages sent between 21:13 and 21:16, and "21:36, by this machine's clock" for one
  sent at about 21:22. Both receivers caught the first, each from its own clock. The rule was already
  [a memory](memory/feedback_stamps-from-the-clock.md). **Status:** corrected with both sessions the same hour;
  from then a message carried a time only if the clock had just been read.
- **A sentence of the assessment without its condition.** The assessment of 2026-12-03 said that no parameter file's
  hash moves in the second merge. That holds only if the income shock keeps its three fields in the parameter
  files, which was then undecided. **Status:** found when the buffer-stock repository's session's account was read
  for the plan; put to the owner as a decision, which he took at 21:37:28; the plan and the earlier plan's status
  say so.
- **Bellman's pull request said to carry its pages.** The assessment and the first draft of the plan put Bellman's
  pages on what Bellman states in its draft pull request on names. They are a patch of their own, not committed.
  **Status:** corrected by Bellman's session's answer of 21:29 on 2026-12-03, in the plan.
- **A session's view reported to the owner wrongly.** The reply that gave him the plan said the buffer-stock
  repository's session leaned toward making the income shock one field. It had said to leave the stage file's
  spelling of that shock to the second merge, and it wanted the three fields kept in both. **Status:** corrected
  with him in the next reply, and in the plan.
- **A ruling recorded as reversed that stands.** The rulings of the sixth memorial said his ruling of 2026-10-20,
  that a truncation's bounds are in the draw's own units, was reversed at 17:31:15. His yes then was to a form he
  withdrew the same evening. **Status:** Bellman's session pointed it out at 22:19 on 2026-12-03;
  [the rulings](rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md) are corrected.
- **A schema change described to the owner before it was known.** Among the seven lines he approved at 21:37:28 was
  that the ontology gains one operator and loses the field for a default. As built it gained two, and the field
  stays for the old mappings, which record there the default that files written before relied on. The plan's table
  also gave four forms the identifiers of charts that, as built, carry no form. **Status:** he was told each when
  the draft was shown, before his word to push; the plan is corrected.
- **An estimate far from the measured pace.** The assessment gave the fork's part four to six days. It was built
  between 21:41 and 23:12 that night. The yardsticks were at hand: the core's 0.3.0 had gone from decision to merge
  in under an hour the day before. **Status:** the plan's sizes say so.
- **A check that could not pass on another machine.** The ontology's test of its file of sample points compared the
  file byte for byte with what the module writes. The file holds supports computed in floating point, whose last
  digits differ between machines. It passed here every time and failed on GitHub's runner, in the ontology job of #48
  [pd-operations], on 2026-12-04. **Status:** fixed in ef7389f: texts, trees and identities exactly, supports to a
  relative 1e-12, with a test of both; pushed at 10:56:38 on the owner's word, and green since.
- **A wrong reading of the owner's rule repeated to him.** On 2026-12-04 Bellman's session read his "only changes
  about distributions" as "other changes on a branch of their own", and this session passed that reading to him as
  his rule. He had already called it exactly wrong in Bellman's session: for anything else, a session asks him.
  **Status:** corrected with him the same minutes, once his words were checked; the rule is
  [a memory](memory/feedback_which-branch-a-change-goes-on.md).
- **A claim made without reading how Bellman writes it.** On 2026-12-04 this session told the owner that a stage file
  stating Aiyagari's AR(1) would need a spelling of an AR(1) kernel. Bellman states an AR(1) as a law of motion with
  a normal draw, and its durables application already does. **Status:** corrected with him in the next message, from
  Bellman's session's account.
- **"Law" again, in new text.** On 2026-12-04 this session wrote "law" for a probability distribution in draft 10's
  new prose, its first commit's message, #49's title and description, and a page for Bellman's maintainer, against
  the owner's instruction of 2026-12-03. Found on a review of the page. **Status:** fixed in the page and on GitHub
  that hour, and in the branch's prose as 21c560c on his word of 2026-12-05; the message of 89838e8 keeps it. The
  memory now says to search new text for the word before showing it
  ([the memory](memory/feedback_distribution-not-law.md)).
- **A count given before it was checked.** On 2026-12-04 the owner was told that `MarkovChain` is the name in 5 of 12
  packages; the survey lists 11. **Status:** corrected in draft 10 and told to him when it was built.
- **A recommendation he did not need.** On 2026-12-05 this session recommended recording Bellman's single-row chain as
  a Bellman spelling of `FiniteDiscrete(points, p)`, about an hour's work for a shorthand in one file. On his question
  why he needed it at all, the recommendation was withdrawn. **Status:** withdrawn; he agreed to record nothing.
- **A list written from memory.** The page for Bellman's maintainer first listed the points of Bellman's note from
  memory, and they were not the note's 13; it also said no package has the scaling operation, where 11 of 19 have a
  way. **Status:** corrected before he read the page, from the note and the survey.

- **A statement true only for a truncated problem, given as general.** On 2026-12-06 the owner was told that the
  two-sided jumpless with a shock's stated bounds converges to the truncated lognormal by no setting. With its range as
  a setting it converges, to the untruncated lognormal, as its lower bound in levels goes to zero and its upper bound to
  infinity; the sentence held only for a truncated distribution stated as the problem. **Status:** corrected at 18:10
  on his correction of 18:08:43; his ruling of 18:11:09 then made a truncation part of the problem
  ([the memory](memory/feedback_approximations-with-the-method.md)).
- **A rule of the model repository's attributed to Bellman.** The same evening the owner was told that a toolkit has one
  methods file per model family as if Bellman required it. Bellman lets a stage have several methods files, each one
  complete choice; the one-file rule is the model repository's own. **Status:** corrected at 18:04, two minutes after
  the answer, on a fact from Bellman's session.
- **An answer of the owner's given to the wrong question, with an end he had not set.** On 2026-12-10 at 21:19, in the
  fork's answer to the other two sessions on the first sync point, this session wrote three things that were wrong:
  - that the fork's branch for the next shared work stays off GitHub by his sixth answer of 18:13:03, which was the
    housekeeping; it is his fifth;
  - that it stays off until Bellman releases that work, when his answer keeps it here for now and sets no end; the end
    was this session's own recommendation;
  - that he had answered where the branch starts, when that was the order of the cleanup.
  Three places in these records gave the same end: a line of the rulings, a line of the project state, and the trigger
  of the deferred row on #49. **Status:** corrected to both sessions at 21:21, on Bellman's session's correction of
  21:19:52; the three corrected at the eleventh memorial.
- **GitHub's behavior misstated.** The tenth memorial's record of the shared branch said that deleting it before #49 is
  retargeted would close #49. GitHub's documentation says that deleting a merged pull request's head branch moves the
  open pull requests based on it to that pull request's base, so #49 would point at main. **Status:** corrected at the
  eleventh memorial.
- **His words quoted in these records.** At the eleventh memorial his words of 21:09:23 and 21:11:50 on 2026-12-10 were
  quoted in four records. This repository records his decisions in substance and keeps his words on the session's
  machine. Seven places also set "for now" in quotation marks. **Status:** restated in substance at the twelfth
  memorial. The eleventh memorial's commit keeps the quotations, which hold nothing private.
- **A search that missed one spelling.** In the first overnight check of 2026-12-10, the search of the fork for the
  names a step changes covered only one of the two ways those names are written. **Status:** caught at the third check
  and run again with both spellings. Neither is in the fork, so the first answer stood.
- **Checks run in an inherited environment.** On 2026-12-14 this session's shell was found to carry another
  repository's virtual environment, which `uv run --no-project --with …` keeps. The ontology of probability distributions'
  suite then imported Bellman's working copy and partly ran the test of Bellman's reads: 42 passed and 2 skipped, where
  CI's environment gives 37 and 1. Two counts quoted to the owner came from that environment; the code was the same.
  **Status:** every check of the fork run without that variable since (`env -u VIRTUAL_ENV`); Bellman's reads are checked
  separately against a pinned reference.
- **Advice against a decision in force.** On 2026-12-14 at about 21:50 this session advised pushing the local branch
  for the next shared work at once, so that Bellman's maintainer could read its current texts, when the owner had decided
  at 06:28:04 that parts of it are published only after Bellman's part is merged. **Status:** withdrawn the same evening;
  nothing was pushed.
- **Dead citations of the paper on main.** The paper's page, rebuilt on 2026-11-29, dropped 14 anchors that 32 of the
  ontology of buffer-stock models' citations use, in 30 rows. The ontology's tests checked the citations against its own
  list of the page's anchors, which was older than the rebuild, so they passed.
  **Status:** repaired on the fork's local branch for the next shared work on 2026-12-15, with the list rebuilt and a test
  of each citation's case ([the finding](findings/2026-12-15_the-papers-rebuilt-page.md)); on main since 2026-12-19,
  by #51 [model-side] (6e39978).
- **Five rows behind the paper.** The same rebuild changed Proposition 2 and the footnote on the log target; five rows
  of the ontology on main, three of them by their notes, and two lines of its README follow the old statements.
  **Status:** the two rows on the log target corrected on main since 2027-01-01, by #70 [targets]. The three on
  Proposition 2, and the two lines, wait for the owner's word, to whom the corrections were proposed on 2026-12-15.
- **The core's README on main asks for a tag no model repository pins.** It tells model repositories to pin the core at
  `v0.2.0`; they pin the fork by commit. **Status:** corrected on the second local branch, whose method side
  the new direction of 2026-12-19 set aside. No merge since has carried the correction: still on main at 03e7874
  (2027-01-01).
- **Two records disagreed on the comparator survey's recommendations.** The deferred list's row waited on the owner's
  decisions on eight of them; the plan of 2026-11-29 says he took them that day. He did, at 13:24:25 on 2026-11-29,
  taking the recommendations given at 12:41: the comparator's fixes, a command for the run of record and the cheap parts
  of change tracking next, together (that day's plan, still proposed); the core's tests in CI separately; three items
  held with their triggers; the five that overlap the plan for other models left to the buffer-stock repository's
  session. **Status:** the row mended at the
  thirteenth memorial. The project state's block of 2026-11-20, which listed them as open, was right then and is left as
  it was.
- **A merge commit's message promised what GitHub did not do.** The message of 1dc77e3, the merge of drafts 10 and 11
  into the branch that became #51 [model-side], says that once that branch is merged into main GitHub marks #49
  [pd-more-spellings] and #50 [pd-equiprobable] as merged. After #51 was merged on 2026-12-19 both heads (d13a2d2 and
  6f39a7e) were in main, and GitHub marked neither. **Status:** both closed on the owner's word at 17:41 that day, each
  with a note naming #51; the message stays in main's history as it is.
- **An unchanged image gets a new identifier at each build.** Under Docker 29 a build adds by default a provenance
  attestation that records the build's time, so each build of an unchanged image has a new identifier, and a record that
  names the image can't show that two runs used the same one. Measured on 2026-12-19 on the session's machine: two
  builds of one unchanged image gave two identifiers with the attestation, and one without it (`--provenance=false`).
  The core's runner on main builds each toolkit's image with `docker build` and records the identifier. **Status:**
  repaired. The commands for trellis folders have built without the attestation on main since 2026-12-28, and the
  experiments' runner since 2026-12-29, by #58 [nodes-and-images] (6a37447). Both now say so by a variable that every
  builder of Docker's takes, `BUILDX_NO_DEFAULT_ATTESTATIONS`, since its older builder refuses `--provenance=false`.
- **A link into the working group's old layout.** The fork's `tools/build-project-a.mjs` links to Project A's
  special-issue proposal at `project-a/special-issue-proposal.md` on the working group's main, which answers 404 since
  that repository was reorganized by project on 2026-12-16; the file is now
  `project-a/special-issue/special-issue-proposal.md`. **Status:** open, a one-line fix, still on main at 03e7874
  (2027-01-01). Two of Bellman's pages link to the old paths of the ontologies' READMEs; econ-ark/sce-wg-1#38
  [ontology-pointers], open since 2026-12-20, puts a pointer file at each.
- **A false contrast in a tagged commit.** 7fe8e0c, in its message and in the passage it gave the fork's test of
  Bellman's reads, says of a family that Bellman does not know that Bellman's commit of 2026-11-18 calibrated it, as
  though the later export did not. All three commits the fork has pinned (d0aef6b, 47d8201 and b8aef36) elaborate and
  calibrate such a family, with no refusal and no warning. The two exports also print its definition as unresolved, and
  refuse it where a forward measure needs it. The test's helper returned at the unresolved mark before it calibrated,
  and the sentence was inferred from that. **Status:** corrected on main on 2026-12-21 by #54 [bellman-pin], whose
  helper calibrates first. The commit, now under the tag `coordinated-2026-12-20`, and the description of #53
  [coordinated-reference] keep the sentence. Bellman's session told.
- **A record made on a Mac says that the machine has no memory.** The core reads the memory and the processor's name from
  files that only Linux has (`machine` in `core/wg1core/records.py`). On a Mac a record gives 0 bytes of memory and
  names the processor by its kind alone (`arm`). Main's code gave both on 2026-12-27, run as on a Mac, without those
  files. **Status:** repaired on 2026-12-23 at 12:39:31; on main since
  2026-12-28 by #55 [adapters-executors] (b013ce1).
- **`wg1core verify` stops at a solve that failed.** Under contract 2, where a job has a solve and a measure, it writes
  its verdict into the record of a solve that failed. The record's schema refuses it there, the command ends in an
  error, and the jobs after it get no verdict. Reported by the buffer-stock repository's session. **Status:** repaired
  on 2026-12-23 at 13:01:40; on main since 2026-12-28 by #55 [adapters-executors] (b013ce1).
- **`wg1core register` takes a copied run's records from the original.** It reads the folder that the run's manifest
  names, where `verify` and `compare` read the folder they are given. For a run that was copied or moved, it registers
  the original's records or finds none. Reported and repaired with the fault above. **Status:** on main since
  2026-12-28 by #55 [adapters-executors] (b013ce1).
- **A command stopped by hand leaves its container behind.** `execute` in `core/wg1core/runner.py`, which the commands for
  trellis folders use too, removes a step's container after the step has ended or passed its time. An interruption leaves
  the function before that line, so the container stays until it is removed by hand. Nothing in a record is wrong for it.
  Stated in the description of #55 [adapters-executors]. **Status:** open on main at 03e7874
  (2027-01-01).
- **A run in containers could lose its image to another run.** With `wg1core run --runtime docker` an image had one
  name, made of the toolkit's and of a hash of its environment. A second run of the same toolkit on the same machine
  moved that name to an image of its own, Docker dropped the first run's, and its remaining jobs failed. Seen on
  2026-12-28 at about 15:27 in the buffer-stock repository, during its full test. **Status:** repaired on 2026-12-29 at
  02:30:26 (6a37447), on main since 10:49:16 that day by #58 [nodes-and-images]: each image has a second name of its
  own, which no other build moves.
- **The check against the theory knew a run's nodes only as pairs.** It asks whether the marginal value on arrival is
  the expectation that the stage states, taken on the nodes the run used. A run whose settings hold a list of nodes for
  each shock was not asked. So its solution ended as "not judged", and a wrong probability in it went unseen. Found on
  2026-12-28 with solutions of the buffer-stock repository. **Status:** repaired that night at 22:33:44 (70004a1), on
  main since 2026-12-29 by #58 [nodes-and-images]. Two mistakes planted in such a run now fail.
- **Two of its new tests asked rounded numbers to be equal.** They rounded two answers to seven figures. On GitHub, with
  Python 3.13, one number lay at the edge between two roundings, and the test failed at 10:24:24 on 2026-12-29; nothing
  was wrong in what it tested ([the rule](memory/feedback_compare-within-a-tolerance.md)). **Status:** repaired before
  the merge of #58 [nodes-and-images] (7990bc9).
- **`trellis-status` doesn't notice a change in a file whose name begins with a dot.** It compares the digests that a
  run's record gives for its adapter and its executor, and these leave such files out, as Bellman's package does. Tried
  on 2026-12-29 with main's own functions: an executor's `.python-version` was changed, and its digests stayed as they
  were. The record as a whole isn't blind to it: the hash that it gives for the executor's folder, under `environment`,
  covers every file that git holds, and that one changed. **Status:** open on main at 03e7874; what the digests cover is
  to be put to the owner before it changes.
- **The first check of a computed population let wrong ones pass and failed right ones.** The core's 0.32.0 held a
  buffer-stock household's population to what half of its points would cost. Where the points were few that was wide, so
  households could be spread quite differently and still pass. On some numbers of points it was so narrow that right
  populations failed. All of 40 mistakes made on purpose had been noticed in the end. It was found on the morning of
  2026-12-30 by an AI agent with no part in the work, which tried the argument on copies of its own. **Status:**
  repaired at 13:07:18 that day (7259304), before the merge by #61 [experiments]: the check carries the method out
  again. Nobody else has read the form that does.
- **The assets that a household expects to keep, k̄, were found less exactly for a rule of few points.** A rule of
  straight lines has a corner at each of its points, and the expectation ran across them. In the core's tests k̄ was off
  by 5e-6 for a rule with 20 points, where it is 0.061, and by 3e-7 for one with 120. So the error was not the same for
  the runs that were compared. Noticed on 2026-12-30 by the buffer-stock repository's session. **Status:** repaired at
  13:20:16 that day (5c0e8b0), before the same merge.
- **A stored run that had come back right was refused.** `trellis-experiment --bring-back` held the lists of a result to
  the tolerance of the run's own test of convergence, as the owner had decided on 2026-12-29. A number that stands by
  itself, such as the slope with which a rule goes on beyond its last point, had to come back to the last digit, which
  can depend on the processor. Seen on 2026-12-30 when a model repository's checks first ran on GitHub. **Status:**
  repaired at 14:15:12 that day (f2f792c), before the same merge. The command now also says where the numbers differ
  most.
- **A single number that is zero but for rounding can't be brought back.** The same command measures how far such a
  number has moved as a share of its own size. One that is only rounding moves by all of itself, so the run is refused,
  and the command says where. **Status:** open on main at 03e7874. Every stored run that had been brought back by
  2026-12-30 had passed.
- **For some patient households the core's own solver finds nothing that it knows to be near the true solution.** They
  are buffer-stock households with infinite human wealth whose shocks have few values. Since the core's 0.34.0 the
  commands say so and leave its numbers out, where they had ended in an error. **Status:** open on main at 03e7874. For
  such a household a report has no solution of the core's own beside the toolkits'.
- **The mean assets of a population contained what its points cost.** From 0.26.0 to 0.35.1 the report of
  `trellis-experiment` gave them too high, by at most 0.024 percent in the 52 populations tried, and by nearly the same
  for every run ([the finding](findings/2026-12-30_what-points-cost-a-mean/README.md)). No verdict on a stored
  comparison rested on it. Found on 2026-12-30 by an AI agent in a model repository's comparison. **Status:** repaired
  at 14:55:09 that day (aff3d2e), on main since 16:36:17 by #62 [population-mean].
- **The slides' job failed on every branch.** At 09:50:24 on 2026-12-30 a part of Marp, `@marp-team/marpit` 3.2.4, was
  published that `@marp-team/marp-core` 4.4.0 couldn't use. The job in `.github/workflows/publish.yml` names the version
  of `marp-cli`, and not of what that takes in, so from then on it failed here on main and on every branch. **Status:**
  repaired by Marp's authors at 13:35 that day, with marp-core 4.4.1; nothing was changed here. It can happen again. A
  date that npm may not go beyond (`npm_config_before` in the job) was tried in a scratch copy and works. That is a
  change under `.github/`, on the owner's word.
- **A reference to a page that had been rewritten.** The database of numerical techniques cited Bellman's documentation
  as published on 18 November 2026, which lists a stage's tasks with `stage.places()`. The exports since then have
  another name for it, `stage.tasks()`. Found on 2026-12-31 by Bellman's session. **Status:** repaired at 15:55:32 that
  day (093dc52), on main since 16:22:08 by #63 [bellman-reference]. No row of the database changed. Nothing here notices
  when a page that is cited changes, so the links to Bellman's pages are read again when its pin moves
  ([the deferred list](deferred.md)).
- **A shock without spread stopped the check against the theory, or passed for another.** The stage of a household
  without a permanent shock can keep the lognormal for it, with σ = 0. Between bounds such a shock stopped the check
  with a division by zero. Without bounds it was taken for a shock that can be anything between zero and infinity, and
  nothing showed that. Reported on 2027-01-01 by Bellman's session. **Status:** repaired at 13:06:44 that day (92bf07b),
  on main since 13:27:39 by #66 [constant-shock]: it is read as the point e^μ.
- **A stored simulation was asked on the values of the shocks that its solution had used.** Whoever simulates can place
  the values differently from whoever solved. So a right sample of households that drew from others failed, and a right
  population with others was not judged. Nor was one on points that the check had not itself thought of. **Status:**
  repaired at 13:34:37 on 2027-01-01 (1999848), on main since 17:42:30 by #67 [whose-values].
- **One command refused what another had begun to take.** The first change for methods that read between their points
  (9efd7e3) let `trellis-theory` take marginal values that are stored as curves. `trellis-experiment`, which reads a
  solution with a function of its own, still refused them. Found on 2027-01-01 by the buffer-stock repository's session.
  **Status:** repaired at 14:44:58 that day (faf10c6), before the merge by #69 [between-points].
- **One of two sums of probabilities isn't set to one.** `means_of` in `core/wg1core/trellis_sample.py` divides the
  probabilities of the permanent shock's values by their sum, and not those of the transitory shock's. On the nodes that
  it uses, this sum is one to within 4e-14, so no number that it gives changes. **Status:** open on main at 03e7874, to
  be made alike when that function is next changed.
