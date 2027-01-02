---
name: reference_pointers
description: "Pull requests, repositories and sessions that the schema work points to"
metadata:
  type: reference
---

- The fork's branches on GitHub since 2026-12-23: `main`, `records`, `ontology-pointers` and
  `cdc/source-of-the-ontology-copies`; since 2026-12-29 `cdc/experiments` (aff3d2e), the trials, all of which main has
  since 2026-12-30. Model repositories pin commits on it, so the branch is neither rewritten nor deleted. There are also
  six others merged, on 2026-12-28 `cdc/trellis-prompts-and-adapters` (c280979), `cdc/numerical-techniques` (2f67435)
  and `cdc/unreleased-bellman` (ea1598c), and on 2026-12-29 `cdc/nodes-of-each-shock` (7990bc9), `cdc/default-stones`
  (4c4aef5) and `cdc/form-of-a-stone` (3ee988a). Any other branch of the fork named below is gone from GitHub; the 19
  deleted on 2026-12-23 are listed with their tips in
  [the rulings](../rulings/2026-12-23_the-finished-branches-deleted-and-the-next-shared-work-held.md).
- The fork's pull requests as of the twenty-sixth memorial, 2027-01-01, 23:48, none open. Each of the eight below is
  merged, and its branch is still on GitHub at the head given:
  - #70 [targets], https://github.com/llorracc/sce-wg-1-dev/pull/70, merged at 17:42:43 on 2027-01-01 (main at 03e7874),
    from `cdc/targets` at 5224e67: the targets as numbers in the ontology of buffer-stock models, draft 5, and as a task
    in the database of numerical techniques, draft 9; the core's 0.41.0;
  - #69 [between-points], https://github.com/llorracc/sce-wg-1-dev/pull/69, merged at 17:42:38 that day (b719a9a), from
    `cdc/between-points` at faf10c6: the check takes a solution whose method reads the marginal value between its
    points; 0.40.0;
  - #68 [exponential-grid], https://github.com/llorracc/sce-wg-1-dev/pull/68, merged at 17:42:34 (1f20a49), from
    `cdc/exponential-grid` at 405770b: the database's draft 8, with two techniques; 0.39.0;
  - #67 [whose-values], https://github.com/llorracc/sce-wg-1-dev/pull/67, merged at 17:42:30 (d4379c0), from
    `cdc/whose-values` at 1999848: a stored simulation is asked on its own values of the shocks and its own points;
    0.38.0;
  - #66 [constant-shock], https://github.com/llorracc/sce-wg-1-dev/pull/66, merged at 13:27:39 (67b6c8f), from
    `cdc/zero-permanent-shock` at 92bf07b: a shock without spread is the point that it is; 0.37.1;
  - #65 [experiment-status], https://github.com/llorracc/sce-wg-1-dev/pull/65, merged at 18:47:13 on 2026-12-31
    (0f96f0f), from `cdc/status-of-experiments` at 221406b: `wg1core status` reads experiments; 0.37.0;
  - #64 [starting-point], https://github.com/llorracc/sce-wg-1-dev/pull/64, merged at 18:12:42 that day (1c76999), from
    `cdc/operators-and-routines` at 6508991: what each task takes and gives, and the starting point; the database's
    draft 7; 0.36.0;
  - #63 [bellman-reference], https://github.com/llorracc/sce-wg-1-dev/pull/63, merged at 16:22:08 (0332d23), from
    `cdc/reference-to-bellman` at 093dc52: the database's reference to Bellman's tasks brought up to date; 0.35.3.
- Those before, as of the twenty-fifth memorial, 2026-12-30, 16:47:
  - #62 [population-mean], https://github.com/llorracc/sce-wg-1-dev/pull/62, merged at 16:36:17 on 2026-12-30 (main at
    bf07c90): what its points cost is taken off the mean assets of a population that the core finds; the core's 0.35.2;
  - #61 [experiments], https://github.com/llorracc/sce-wg-1-dev/pull/61, merged at 14:45:39 on 2026-12-30 (main at
    0f79390): the trials of 28 to 30 December, with checks for two more households and for the populations that a
    toolkit computed; the core's 0.35.1;
  - #60 [form-of-a-stone], https://github.com/llorracc/sce-wg-1-dev/pull/60, merged at 22:12:49 on 2026-12-29 (main at
    87dedb8): the form of a stone, and by what one is accepted; documents only;
  - #59 [default-stones], https://github.com/llorracc/sce-wg-1-dev/pull/59, merged at 21:14:31 on 2026-12-29 (main at
    6577c76): where the default stones live, and that a model's repository can augment one; documents only;
  - #58 [nodes-and-images], https://github.com/llorracc/sce-wg-1-dev/pull/58, merged at 10:49:16 on 2026-12-29 (main at
    d29f914): the check against the theory reads a run's nodes in a second form, and a run in containers keeps its
    images; the core's 0.21.2;
  - #57 [unreleased-bellman], https://github.com/llorracc/sce-wg-1-dev/pull/57, merged at 15:16:13 on 2026-12-28
    (a6f037b): a sentence in the core's README, that three of its commands need a version of Bellman that is not
    public yet;
  - #56 [numerical-techniques], https://github.com/llorracc/sce-wg-1-dev/pull/56, merged at 14:30:07 on 2026-12-28
    (b4f4a52): the database of numerical techniques, draft 6, and a GitHub job for its tests; the core's 0.21.0;
  - #55 [adapters-executors], https://github.com/llorracc/sce-wg-1-dev/pull/55, merged at 14:24:47 on 2026-12-28
    (b013ce1): runs of trellis folders, a check of them against the theory, three repairs; the core's 0.20.4;
  - #54 [bellman-pin], merged at 21:40:15 on 2026-12-21 (main at 1844486): the test of Bellman's reads pinned to
    Bellman's export of that day, b8aef36, and its passage on unknown families corrected;
  - #53 [coordinated-reference], merged at 21:32:50 on 2026-12-21 (25f96bf) at 7fe8e0c, where the annotated tag
    `coordinated-2026-12-20` stands: the fork at the commits one run of the comparison used, with the run's figures in
    its description;
  - #52 [core-on-main], merged at 01:12:23 on 2026-12-20 (00afd03): the core's 0.8.0;
  - #51 [model-side], merged at 17:33:37 on 2026-12-19 (766fb9b): drafts 10 to 13 of the ontology of probability
    distributions, the Tractable model, the paper's rebuilt page.
- In the working group's repository since 2026-12-20: https://github.com/econ-ark/sce-wg-1/pull/38, #38
  [ontology-pointers], from the fork's `ontology-pointers` (c82e200), open on 2027-01-01.
- The source of the buffer-stock repository's copies of the ontologies: the fork's main at b4f4a52, since 2026-12-28.
  Before that it was the fork's branch `cdc/source-of-the-ontology-copies`, at 93a5399 since 2026-12-20 and not in main,
  which must stay, since that repository's earlier commits name it.
- HARK's pull requests that bear on this work: #1954 [truncated-gauss], https://github.com/econ-ark/HARK/pull/1954,
  merged 2026-12-22 (75d74b5), a Gauss rule for the truncated lognormals; #1953 [parameter-grid],
  https://github.com/econ-ark/HARK/pull/1953, open on 2027-01-01 and then in conflict with HARK's main, the asset grid
  from the model's parameters.
- Bellman's public exports: a05e7bd (2026-12-25, 18:06), the newest on 2027-01-01; 722c199 (2026-12-24, 09:09);
  b8aef36 (2026-12-21, 04:46), the fork's pin; 9b88a21 (04:23); 47d8201 (2026-12-20), the coordinated reference's;
  a513b3b (2026-12-10); d0aef6b (2026-11-18).
- The fork's pull requests as of the tenth memorial, 2026-12-10, two open then, both closed on 2026-12-19 with their
  commits in main by #51 [model-side]:
  - #50 [pd-equiprobable], a draft into `pd-draft-10` at 6f39a7e, opened 2026-12-08: draft 11, the equiprobable
    discretization and what each approximation converges to;
  - #49 [pd-more-spellings], a draft into `cdc/harmonize-probability-distributions` at d13a2d2: draft 10, with the
    two-sided jumpless truncated lognormal since 2026-12-06; both to move to the next shared branch;
  - #48 [pd-operations], merged at 18:25:50 on 2026-12-10 by a merge commit (main at b9f577d): draft 9 of the ontology
    of probability distributions, a format of its own, and the core's 0.4.0;
  - #47, a collaborator's from `records` into `main`, closed unmerged on 2026-12-04.
- Branches deleted on 2026-12-10: `core-version-0.2.0` on the fork (its head 3638e97, merged in the working group's
  repository as its #27) and the local `ontology-value-variable` (11d71ad, in main).
- The fork's pull requests, https://github.com/llorracc/sce-wg-1-dev/pulls, none open as of 12:28 on 2026-12-03:
  - #46 [pin-sync-note], merged at 12:23 on 2026-12-03 (main at 82aae8b): the core's README on synchronizing an
    environment after its pin moves;
  - #45 [pd-multivariate], merged at 12:19 on 2026-12-03 (8048ab0): draft 8 of the ontology of probability
    distributions, the multivariate normal and lognormal;
  - #44 [pd-draft-7], merged at 12:15 on 2026-12-03 (e3bc859): draft 7, the chain forms, the stationary distribution,
    the test of Bellman's spellings, the ontologies' tests in CI;
  - #43 [law-names-0.3.0], merged at 23:34 on 2026-12-02 (main at 4cb7345): the parameter files' laws of mean one
    renamed, the ontology of probability distributions at draft 6, the core at 0.3.0;
  - #38 [python-and-cases], merged at 23:29 on 2026-12-02 (7d466f9): the Python each step ran under, and four fixes to
    cases from the review of #34;
  - #39 [core-tests-ci], merged at 23:29 on 2026-12-02 (118f0bf): the core's tests in CI, on Python 3.11 and 3.13;
  - #42 [kept-start-test], merged at 23:28 on 2026-12-02 (7e03021): the test of the jobs a solve keeps no longer turns
    on the clock;
  - #41 [pd-draft-5], merged at 16:21 on 2026-12-02 (b8f25bc), and #40 [pd-draft-4], merged at 15:45 (3113412): drafts
    5 and 4 of the ontology of probability distributions;
  - #37, merged at 11:31 on 2026-11-29 (main at a9f2cfe): the route that solved the unemployment event as a one-state
    Markov chain no longer named; the examples of a mode of solution and the buffer-stock ontology's text;
  - #34, merged at 23:24 on 2026-11-28 (d8c71de): cases in the core, a study file compiled to cases named by digests
    of their content, the commands `plan`, `solve` and `find`, draft 10 of the registry schema; built in the Bellman
    session overnight and handed here; its copy in the working group, econ-ark/sce-wg-1#29, closed unmerged on
    2026-11-29;
  - #36, merged at 23:16 on 2026-11-28 (ce24017): the expectation `within_own_convergence` with `least_bound`; its
    copy, econ-ark/sce-wg-1#28, closed unmerged on 2026-11-29;
  - #35, merged at 23:04 on 2026-11-27 (11d71ad): the core at version 0.2.0; taken to the working group as
    econ-ark/sce-wg-1#27, merged at 23:07 (ef69b77), where the tag `v0.2.0` stands; the jumpless law went there as
    econ-ark/sce-wg-1#26, merged at 23:03 (afa77c1), both approved from ccarrollATjhuecon;
  - #33, merged at 22:30 on 2026-11-27 (main at 2ed9300): the jumpless truncated lognormal, a law of the core, the
    validator and `shock-laws.md`, and a family of the ontology of probability distributions (0.1.0-draft.3); in the
    working group's repository by its #26;
  - #32, merged at 19:40 on 2026-11-20 (main at f56d46e): solve and measure, the adapter contract's second form, with
    the text and draft 9 of the registry schema; taken to the working group as econ-ark/sce-wg-1#25 (9030db0, the
    group's main merged in), merged there at 18:07 on 2026-11-24 (3380e43);
  - #31, merged at 19:40 on 2026-11-20 (1b74c66): the adapter's command; taken to the working group as
    econ-ark/sce-wg-1#24 from `adapter-command` with its main merged in (7ae393a), merged there at 23:02 on 2026-11-20
    (83133f2);
  - #30, merged at 23:44 on 2026-11-16 (main at 4e90bb1): Project B's blurb, each model with a canonical, exact
    definition; taken to the working group as econ-ark/sce-wg-1#23, merged at 08:45 on 2026-11-17 (d66f54b);
  - #29, merged at 23:19 on 2026-11-16 (495817f): the buffer-stock README's `V[>](a)` as code;
  - #28, merged at 22:22 on 2026-11-16 (main at 1925002): minimum human wealth in the ontology of buffer-stock models,
    and its natural constraint as that field, `h_min[>]`;
  - #27, merged at 16:53 on 2026-11-14 (bd22255): the ontologies' table, and the buffer-stock ontology's absolute
    links;
  - #26, merged at 16:04 (69bc191): the ontology's two corrections of 2026-11-12;
  - #25, merged at 15:53: the links to Bellman's public documentation and two corrections;
  - #24, merged at 15:14: the ontology of buffer-stock models at 0.1.0-draft.3.

  The working group's pull request econ-ark/sce-wg-1#21, from the fork's `primer-bellman-public`, merged there at 15:57
  (4395e8d): the primer's footnotes. Before them: #1 (the
  ontology, into `main`) and pulls 2 to 13 merged on 2026-10-22 and 2026-10-23, the project state listing what each
  held; #14 and #15 closed unmerged; #16 to #23 merged from 2026-11-12 to 2026-11-14 with merge commits, the last,
  #23, the core's four small fixes (main at 2311754).
- **HARK's main at c9f39880 (2026-11-28 21:50),** with the owner's pull requests merged from 2026-11-12: #1863 (the
  truncated lognormal), #1861 (true bounds), #1881 (the lognormal names), #1855, #1860 (`NewbornPermShk`), #1875 (the
  asset grid at a binding artificial constraint), #1858 (2026-11-25), and on 2026-11-28 between 21:31 and 21:50 #1889,
  #1909, #1882 (the jumpless truncated lognormal), #1883 (`expected_continuous`), #1879 (`ConsBufferStockModel`,
  `BufferStockConsumerType`), #1862, #1907 (the continuous expectation in IndShock's solver) and #1908 (it in the
  buffer-stock class). The last eight were merged without the reviewer's review; no release holds any of them, the
  latest being 0.17.2. #1859 closed unmerged. Its new distributions: [the finding](../findings/2026-11-29_hark-s-new-distributions.md).
  The paragraph below is the history of these pull requests as drafts.
- HARK's draft pull requests from the owner's fork that bear on the adapters: econ-ark/HARK#1858 (the Markov solver's
  expectations on the current state's points, and its value function; the HARK adapter's pin, commit `03a2c7a1` on
  llorracc/HARK's branch `markov-exact-expectations`), #1859 (the employment income process for the Markov consumer),
  #1860 (`NewbornPermShk`), #1862 (the natural limit from the shock laws' recorded infima, stacked on #1858; its first
  commit `11852805` is the adapter's pin since the fork's #12). The fork's tags `sce-adapter/2026-10-22` (`03a2c7a1`)
  and `sce-adapter/2026-10-22.2` (`11852805`) keep the pins reachable. On 2026-11-07 at 15:03 the branches of fifteen
  of these pull requests, #1858 and #1862 among them, were rewritten on the owner's word in the HARK-dev session, the
  session trailers taken out of their commit messages and every tree unchanged, so their heads are new commits
  (`markov-exact-expectations` at `9cb777f9`, `natural-limit-infimum` at `2f58e7c9`); both tags still resolve, checked
  on the fork at 15:40. On 2026-11-18 #1862 was replaced in place, on the owner's word in the HARK-dev session, by a
  version for the standard consumer only ("Compute IndShock's natural borrowing constraint from the shock laws'
  infima"): `natural-limit-infimum` moved from `2f58e7c9` to `87640722` by a leased force-push, the Markov solver's half
  left for a later pull request; the two tags still resolve, checked on 2026-11-20, and GitHub shows no `refs/archive/`
  ref on the fork. The fork also carries a third tag, `sce-adapter/2026-11-12` (`347f7393`). Others' open ones: #1848
  (cubic interpolation above the grid), #1853 (human wealth in the Markov solver). HARK's latest release is 0.17.2, of
  2026-05-01; #1822 (b419c0d9, merged 2026-09-15), the growth factor in the income-weighted transition matrices under
  mortality, and #1849 are on main only.
- Econ-ark's notation registry, `@resources/notation/notation.yml` in econ-ark/econ-ark-tools, with the generated
  `econark-notation.sty`, `notation-math.yml` and `NOTATION.md`: version 1.0.0 on its master once econ-ark-tools' pull
  requests #38 to #44 merged on 2026-10-21, then 2.1.0 (#46), with rows for the schemas' own symbols, and 3.0.0 (#47)
  that evening; 5.0.0 (#49), 6.0.0 (#50) and 8.0.0 (#52) on 2026-10-22. A branch `notation-v8.1-spic` of the clone at
  `/home/shared/github/econ-ark/econ-ark-tools` (commit `68a242d7`, 2026-11-02, unpushed) holds an 8.1.0 that the
  ruling of 2026-11-03 superseded, to delete. Beside it, `econark-shortcuts.sty` in the same repository's `@resources`, the macros most papers load,
  and econ-ark/NARK, econ-ark's naming conventions.
- HARK's main branch at `4c285e86` (2026-10-07), the commit the HARK stone was read at.
- QuantEcon's lecture on the income fluctuation problem with stochastic returns, `lectures/ifp_advanced.md` of
  QuantEcon/lecture-python.myst at `96ede2993` (2026-08-12), the code the QuantEcon stone describes.
- Bellman-SYM's `TruncatedLogNormal(μ, σ, l, u)`, once a draft pull request in Bellman's then private repository: since
  2026-11-14 among the families of Bellman-SYM's shock distributions, https://bellman.io/Bellman-Sym/reference/laws/.
- ProbOnto (Swat, Grenon, Wimalaratne, Bioinformatics 2016; CC BY 4.0): the knowledge base of distributions and
  parameterizations whose families, charts and conversions the ontology copies, with `skos` cross-references.
- HARK pull request econ-ark/HARK#1855 (draft): the survival probability in the risk-modified finite-value-of-autarky factor.
- HARK, local branches held by the HARK session, unpushed: the distribution-bounds fixes, and a `NewbornPermShk` flag so that
  a newborn's permanent income is its initial draw, bst/1's convention.
- HAFiscal's published replication package, llorracc/HAFiscal-QE (public): `Results/DiscFacEstim_CRRA_2.0_R_1.01.txt`
  for the estimated discount factors, `EstimParameters.py` for the defaults the schemas had mistaken for them,
  `Parameters.py` for how the types are built. The Markov family's members take their values from it (#13).
- The community library's buffer-stock model: QuantEcon community-library pull request 5, the `library` member of bst/1.
  Its HARK implementation now lives at `solutions/buffer-stock/001-hark-egm/` in QuantEcon/community-library, moved there
  by a later pull request of the library; it uses HARK alone.
- The lower-tail finding's record in the paper's working repository (private as of 2026-10-18): a note among its theory
  notes on power-law decay, committed on its port branch and on master with a numerical battery, unpushed that day.
- Bellman-SYM: the stage files here were elaborated and calibrated by the bellman session under Bellman at its repository
  head and under the Matsya service's installed version; the repository and its documentation site were not public on
  2026-10-18, nor on 2026-10-22, so its pages were cited by title, and since 2026-10-22 its rules are stated as the
  schemas' own. Since 2026-11-09, on the owner's word, Bellman is read in its development repository and consulted
  through the Bellman session; `bellman` is its public export. Bellman's repositories answered an
  unauthenticated request with 404 that morning and were treated as private. The documentation is public at
  https://bellman.io/ from the evening of 2026-11-08 (its changelog at https://bellman.io/changelog/; the earlier
  address under econ-ark's GitHub pages redirects there); since a change to econ-ark/bellman's Pages settings after
  2026-11-11 the site answers 404, found on 2026-11-14 ([the journal](../journal/2026-11-14_session-record.md)).
  **Since 13:38 EST on 2026-11-14 econ-ark/bellman (https://github.com/econ-ark/bellman) and https://bellman.io/ are
  public**, made so by the owner; its development repository stays private, and public records do not name it. The pages the fork links: the wiki, one page a concept,
  https://bellman.io/wiki/<slug>/; Bellman-SYM's chapters and reference (stages, methodization, method types, shock
  distributions, refusals); the calculus; the overview and its workflow; the examples, among them Bellman's own
  buffer-stock and perfect-foresight models. Cite without `www`, and prefer a page or a path on main to a pinned commit
  ([[feedback_checkable-sources]]). The
  Bellman commit both model repositories pinned on 2026-11-14, 3937a8eb2, a merge on a branch that combined
  Bellman's main with its open pull requests and never on main (corrected on 2026-11-15), is kept fetchable since 10:54
  on 2026-11-14 by the tag `pinned/main-with-the-forward-record-2026-11-14` in Bellman's development repository, a pin
  and no release. econ-ark/bellman's history was rewritten overnight on 2026-11-14 to 15 (its main then 362ff552a), so
  a link by commit hash into its earlier history points at a commit on no branch; the fork links none. Since
  2026-11-16 the paper and the buffer-stock model's repository name econ-ark/bellman at ac243808e, specification 0.8. The two stage files elaborate unchanged under the package
  of 2026-11-09, specification 0.7 included ([the journal](../journal/2026-11-09_session-record.md)), and again under
  that of 2026-11-11 ([the journal](../journal/2026-11-11_session-record.md)).
- Matsya: the design review of 2026-10-18 ran as four questions in one session and one stage-file question in another; the
  client is `bellman-matsya`. Its four questions-only sessions on the ontology of probability distributions ran from the
  bellman session on 2026-10-19; their answers are kept outside this repository, and the findings of that day hold what
  they say. Since 2026-11-09 a consultation goes through the Bellman session.
- The buffer-stock benchmark `bst_bench` lives in HAFiscal-Latest, destined for its own econ-ark repository; its emitter of
  results files in this schema's form is the HAFiscal-Latest session's.
- The ontology of buffer-stock models' sources, pinned on 2026-10-31:
  - BST's published page, https://llorracc.github.io/BufferStockTheory/, an older build than the paper's working copy;
    its anchors are in `ontologies/buffer-stock-models/bst-anchors.txt`;
  - econ-ark's notation registry 8.0.0, at econ-ark-tools commit `9d3d108a`;
  - HAFiscal-QE's public head, `1afdf80` (2026-06-12);
  - HARK main at `4c285e86`, now cited only by HARK's stone.
- HARK's commit `54083db5` (2021-07-09; issue econ-ark/HARK#1022, merged in #1039): the cyclical solve order, under which
  entry k of a time-varying list is the move into k. Its simulation of shocks, growth and the return was left reading
  entry s − 1.
- The fork's pull request #15, https://github.com/llorracc/sce-wg-1-dev/pull/15, the stage files' rewrite with
  derivative terms (2026-10-31), closed unmerged.
- An issue in the paper's private repository (2026-11-01) asks for a proof that the WRIC is necessary without an
  artificial constraint; this public repository gives no link to it.
- Ma, Stachurski and Toda, read for the ontology on 2026-11-01 in their arXiv versions:
  https://arxiv.org/abs/1905.13045v3 (the income fluctuation problem, 2020) and https://arxiv.org/abs/2012.00219v2 (the
  Q-transform, 2022).
- HARK's Rosetta Stone holds, since 2026-11-01, HARK's names for the ontology's terms and its departures from them:
  `schemas/rosetta/hark.md`, section "The ontology's terms in HARK".
- HARK's continuous path: HARK's continuous solver, on the HARK session's unposted local branches as of 2026-11-04, so
  not citable, and their names, commits and code stay out of public text (the owner's rule there is to perfect a pull
  request locally before posting it); its public parts are the drafts econ-ark/HARK#1861 (the true bounds of a
  discretized law), #1862 (the natural borrowing constraint from the laws' infima) and #1863 (the truncated lognormal)
  at their GitHub heads, the proposal issue econ-ark/HARK#1869, https://github.com/econ-ark/HARK/issues/1869, open and
  marked a draft since 2026-10-28, an issue and not a pull request, which is why the pointer that stood here as "the
  draft #1869" did not resolve as one, and the status page https://econ-ark.github.io/HARK-dev/pr-status/. The solver
  is built on HARK's main after 0.17.2, so a locked environment can hold it only once a public commit exists. HARK's
  kink-split page, https://econ-ark.github.io/HARK-dev/kink-split-quadrature/, and its companion on the interpolant,
  https://econ-ark.github.io/HARK-dev/concavity-violations/, are public; the HARK-dev repository is not.
- The community library's buffer-stock model description: `models/buffer-stock/model-description.md`, version 0.1, in
  `llorracc/community-library`, a public fork of QuantEcon/community-library whose push to QuantEcon is disabled. It has
  its own session; a change there is that session's, and a push needs the owner's word in it.
- HAFiscal's emitter of results files in this schema's form is `Code/HA-Models/bst_bench/schema_results.py` in
  HAFiscal-Latest; it writes the retired family key `bst/1` and reads `bst-1/` until the HAFiscal session updates it.
- BST's public source, https://github.com/llorracc/BufferStockTheory: the table "Microeconomic Model Calibration"
  (`Tables/Calibration.tex`), the restrained-limit suite's calibration, and the subsection "The Liquidity Constrained
  Solution as a Limit" (`sec:deatonIsLimit`), its experiment; the published page, https://llorracc.github.io/BufferStockTheory/.
- HAFiscal's published package, llorracc/HAFiscal-QE: the toy-hafiscal suite's targets and objective in
  `Code/HA-Models/Target_AggMPCX_LiquWealth/Estimation_BetaNablaSplurge.py` (`lorenz_target`, `Agg_MPCX_target`,
  `KY_target`), the Lorenz data in `Code/Empirical/make_liquid_wealth.py`, the discount factors of record in
  `Code/HA-Models/Results/attribution/DiscFacEstim_preOptionD.txt`.
- DolARK, EconForge/dolark.py at `b0eef38` (2023-04-12), and econ-ark/DARKolo at `8e428de` (2021-11-16): read for the
  Jacobian interface's design, which takes DolARK's split of the agent into a backward and a forward operator.
- HARK's sequence-space Jacobians: `AgentType.make_basic_SSJ` in `HARK/core.py` and `HARK/SSJutils.py` on main at
  `4c285e86`; the open pull requests that bear on the interface, econ-ark/HARK#1823 (an unperturbed baseline for
  patient households), #1826 (the direct column's dating), #1828 (the income mass's response), #1835 (aggregating types,
  a flow-budget check), #1842 (the economy's trend), #1860 (`NewbornPermShk`), #1863 (the truncated lognormal).
- HAFiscal's household Jacobians in its published package, llorracc/HAFiscal-QE,
  `Code/HA-Models/FromPandemicCode/HA-Fiscal-HANK-SAM.py` and `HA-Fiscal-HANK-SAM-to-python.py`.
- The page "The Restrained Limit", https://claude.ai/artifact/Lp8sHuCW2EoAvqDYfmBcdb: a private claude.ai page,
  published 2026-11-01, drawing the restrained-limit suite's HARK run; its source is
  `findings/2026-11-01_restrained-limit-suite-hark/page/`. Only the owner can open it until he shares it.
- The page "The Restrained Limit, Three Ways", https://claude.ai/artifact/P5BgKxim7DLg3Tjs1Yn4fM: a private
  claude.ai page of the Dashboard type, made 2026-11-07 under the account 20x.max.pro.claude@llorracc.org, drawing
  HARK's, dolo's and QuantEcon EGM's results on the restrained-limit experiment's four members at three levels, from
  the model repository's run of 2026-11-06. Its data files and page are attached to the artifact; the extraction
  script and the page's source were sent to the model repository's session for the run's folder, since that
  repository's run folders are its own and not this fork's. It opens only under that account until shared with
  the other two; sharing is his, from the page's Share menu.
- Since 2026-11-04: the buffer-stock model's own repository, https://github.com/llorracc/wg1-buffer-stock (private as
  it begins; its session `jd_wg1-buffer-stock`); the series to the working group's repository, pull requests #14 to
  #20 on https://github.com/econ-ark/sce-wg-1/pulls (the purpose, the apparatus, the two ontologies, the shock laws
  and stone convention, the experiment and record schemas, the core as a package), with #22, the site's deploy job,
  since 2026-11-16; all eight merged there that night, the working group's main (bc8596b) then the fork's main file
  for file, and their branches deleted from the fork; the fork's `main` as the trunk
  of the framework, https://github.com/llorracc/sce-wg-1-dev/tree/main, with `core/` the package a model repository
  pins; REMARK, https://github.com/econ-ark/REMARK, its clone at `/home/shared/github/econ-ark/REMARK` with the
  session `jd_REMARK_integrate-with-WG1`, whose first update is a local branch there.
- Since 2026-11-05: econ-ark/HARK-dev, the private workspace for HARK development (private to econ-ark's admins; its
  session `jd:HARK-dev`), holds the redesign of HARK's expectation machinery as `plans/20261105-1411h_expectation-machinery-redesign_plan.md`
  and the plan for HARK's pull requests and the point mass as `plans/20261105-1249h_hark-pull-requests-point-mass_plan.md`, both made from
  its handoff record `records/handoffs/2026-11-05_expectation-redesign-from-sce-wg-1-dev/`; this repository keeps what the
  harness needs of them in `plans/2026-11-05_expectation-machinery-redesign.md`.
  Since 2026-11-20 it also holds HARK-dev's plan for HARK and the working group's adapters,
  `plans/20261120-0955h_hark-for-the-working-groups-adapters_plan.md`, PROPOSED and put to the owner there, asked for
  from this session on his word ([the journal](../journal/2026-11-20_session-record.md)).
- Since 2026-11-08, in prospect: a second model repository, for the perfect-foresight CRRA consumption problem with two solution methods, the closed form and the endogenous grid method with linear interpolation, modeled on wg1-buffer-stock and asked of that repository's session by the owner at 17:15 EST, under the working name `sce-wg-1_perfforesightcrra`; this session and the Bellman session consulted on its design ([the journal](../journal/2026-11-08_session-record.md)). It is the first canonical model outside the buffer-stock class, which the ontology of buffer-stock models names `perfect-foresight-benchmark`.
- Since 2026-11-11, REMARK's updates for this project as stacked pull requests on econ-ark/REMARK, each on the one before: https://github.com/econ-ark/REMARK/pull/196 (execution without a terminal, container limits), https://github.com/econ-ark/REMARK/pull/197 (the tool as the package `remark`), https://github.com/econ-ark/REMARK/pull/198 (execution records; its schema, `remark/schemas/execution-record.schema.json`, is the core's fourth draft under REMARK's identifier), https://github.com/econ-ark/REMARK/pull/199 (environments in subdirectories; read-only and further mounts). Stacked on them the same afternoon: https://github.com/econ-ark/REMARK/pull/200 (catalog entries marked private) and https://github.com/econ-ark/REMARK/pull/201 (the status table, whose reader for a unit is found by its kind in the entry-point group `remark.status`; the core's reader for a model repository is the fork's to supply). The REMARK session's; all six merged into econ-ark/REMARK's main at 16:05 EST that day (main at `8a1f77a`, package version 0.2.0), no release tagged; its main at `2ac99d5` that night, by its clone's remote ref, after two further merges that do not touch the status table. The core's reader for it is on the fork's local branch `status-reader` (`cf8ddf2`, its head `74312f9`, 2026-11-11, unpushed, unmerged), offered as the entry point `canonical-model`; the reference as its own kind of object is on the branch `reference-as-its-own-kind` (`6c12de1`, the same night; pushed to the fork on 2026-11-12 and merged into its main the same morning by https://github.com/llorracc/sce-wg-1-dev/pull/16, the fork's main at `f557ef4`); the metrics an experiment defines are on the local branch `experiment-metrics` (`09a4548`, 2026-11-12, unpushed, unmerged), built to the plan `schemas/records/plans/2026-11-11_the-reference-as-its-own-kind.md` of the perfect-foresight repository, which is private; the stone convention's amendment for the method files is on the local branch `stone-method-files` (`76fa199` and its correction `2700da6`, the same night, unpushed, unmerged). Both in worktrees under `.worktrees/` of the fork's clone on jhu-dell. When a release holding #198 is tagged, the fork's registry schema is to refer to REMARK's schema, on the owner's word ([the deferred items](../deferred.md)).
- Since 2026-11-19, in wg1-buffer-stock (private): the plan for the working group's other models,
  `schemas/other-models.md`, PROPOSED, at 908cfa2 with this session's corrections folded in and marked; and the
  finding `schemas/records/findings/2026-11-18_hark-s-coming-changes-read-against-the-adapter.md`, on HARK-dev's new
  heads against the adapter's pin. The survey of 2026-11-03 is held there too, as here.
- Since 2026-11-20 evening: [the plan for the bench outside the adapter](../plans/2026-11-20_bench-outside-the-adapter.md).
  Its full design and implementation plans, which describe the model repositories' code, are kept with the session's
  on-box memory on jhu-dell, outside this repository. Each model repository's packages are on a branch of its own,
  in its session.
- Since 2026-11-20: the comparator survey ([the finding](../findings/2026-11-20_comparator-projects/README.md)). Its
  comparison by dimension, its critics' verdicts and the two sessions' answers cite the private repositories, so they
  are kept with the session's on-box memory on jhu-dell, outside this repository.
- The tag `v0.1.0` on econ-ark/sce-wg-1, https://github.com/econ-ark/sce-wg-1/releases/tag/v0.1.0: annotated, made at
  23:01:20 on 2026-11-20, at d66f54b, the group's main at the merge of #23, before the contract's second form.
- HARK at the tag `pin-buffer-stock-continuous-2026-11-25` of llorracc/HARK (aca90ba8), public, which the HARK session
  asked the working group to use on 2026-11-25; the model repositories pin HARK, the fork and the working group's
  repository do not. The jumpless law's tests carry numbers printed from HARK at that commit.
- Sessions, as of 2026-11-24: Bellman requests to the Bellman session (the session that kept Bellman's records from
  2026-11-03 retired that day, its three drafted requests passed on); the HARK and REMARK sessions on another of the
  owner's machines, reached by peer mail, the owner's approvals for them typed there.
- The working group's tag `v0.2.0` on econ-ark/sce-wg-1 at ef69b77 (2026-11-27 23:08): the core at 0.2.0, the contract's
  second form and the jumpless law. The perfect-foresight repository pins it since 2026-11-28 (its run of record
  810384b), the first model repository on the working group's tag; the buffer-stock repository pins commits of the fork.
- Bellman's maintainer's issue 64, posted on 2026-11-27 at 23:32:53 on the owner's word in the Bellman session: a
  Bellman-SYM family for the jumpless truncated lognormal, the name left open.
- Collaborators on the fork, which is public: two with write access besides the owner (checked 2026-11-29).
- The core at 0.3.0, not tagged, since 2026-12-02: a model repository pins the fork's commit,
  `wg1-core @ git+https://github.com/llorracc/sce-wg-1-dev@4cb7345b3c8a139ad0bd555cd3c1c0d65d0821c6#subdirectory=core`,
  until the working group's repository has the tag `v0.3.0`. Checked by installing it.
- Bellman's public repository, econ-ark/bellman, at d0aef6bb2abd8c2b049a55926fbf2b2b1e25d3cb (2026-11-18), still its
  main at 11:03 and 15:45 on 2026-12-03: the pin of the fork's test of Bellman's spellings, kept there until the
  ontology's design is settled ([the rule](feedback_bellman-kept-in-step.md)),
  `ontologies/probability-distributions/test_bellman_reads.py`, and of its CI job. The package installs alone, from
  the repository's `packages/bellman`, under Python 3.12 or later.
- HARK's main at 900744d3 on 2026-12-03, taking its version from git since #1890 [version-from-git]* (7ea1f2e7),
  which the tag `0.18.0.dev0` names since 11:12:29 that day (the time as reported; the tag read on GitHub at 12:29
  and 15:45). econ-ark/HARK#1913 [changelog-heading], open since 11:13:34 that day, names the changelog's
  development section for 0.18.0. The latest release is 0.17.2. Nothing in the fork pins HARK.
- The buffer-stock repository (private) on 2026-12-03: its shared branch at b7ba9d0 since 16:13, its run of record at 750c86b, with its draft #5
  [harmonize-laws]; its main at c2ecd80, with its #2 [comparator-on-cases]. Its finding on its rename at the core's
  0.3.0 is `schemas/records/findings/2026-12-03_the-laws-renamed-with-the-core-s-0.3.0/README.md` there.
- Sessions, as of 2026-12-03: Bellman's session, a HARK session and the buffer-stock repository's session run on the
  machine of the fork's session and are reached directly. The order of work among them is in
  [the joint plan](../plans/2026-12-02_harmonize-probability-distributions.md).
- Bellman's statement of what it is, in its public repository econ-ark/bellman, read on 2026-12-03 at d0aef6b: its
  layers, [Core concepts](https://bellman.io/overview/01-concepts/) (`docs/overview/01-concepts.md`), and its rule
  for telling a parameter from a setting,
  [Parameters and settings](https://bellman.io/bellman-calculus/catalogues/parameters-settings/)
  (`docs/bellman-calculus/catalogues/parameters-settings.md`). The fork's account is in
  [the memory](project_what-bellman-states.md).
- The three shared branches on the evening of 2026-12-03: the fork's at 7d8466b; the buffer-stock repository's at
  b7ba9d0, its copies of the ontology at the fork's 82aae8b, its pins the core at the fork's 4cb7345, Bellman's
  public package at ac24380 and HARK at c9f3988, the paper's stage files a submodule from
  llorracc/BufferStockTheory; Bellman's holding notes only. Bellman's public repository at d0aef6b, its export of
  2026-11-18.
- The three shared branches on the morning of 2026-12-04: the fork's at 6cb39e5, pushed, with the names survey
  (c05b08e), draft 9 revised (1d041e6) and the core's 0.4.0 (6cb39e5), and no pull request open; the buffer-stock
  repository's still at b7ba9d0, with #5 [harmonize-laws]; Bellman's still holding its notes on names.
  [The plan of the two merges](../plans/2026-12-03_the-two-merges.md) orders what comes next.
- What a parameter file writes from the core's 0.4.0, and how it is read: on the fork's shared branch,
  `schemas/shock-laws.md` for the forms, `core/wg1core/distributions.py` for the reader, the identity and the two
  hashes, and `ontologies/probability-distributions/probability-distributions.samples.json` for every form at
  sample points with its text, tree, identity and support. A model repository pins the core as
  `wg1-core @ git+https://github.com/llorracc/sce-wg-1-dev@<commit>#subdirectory=core`.
- The survey behind the names: `ontologies/probability-distributions/practice.md` on that branch.
- The first merge's pull requests, on 2026-12-04: the fork's #48 [pd-operations],
  https://github.com/llorracc/sce-wg-1-dev/pull/48 , from the shared branch at ef7389f; the buffer-stock repository's
  #5 [harmonize-laws] at cd120a2; Bellman's two, in its development repository. #47 on the fork, from `records`, is
  not to be merged. All merged by 2026-12-10: #48 at b9f577d, #5 at 166bf0df8.
- The nudge on Bellman's spellings: `findings/2026-12-04_bellmans-spellings-against-the-ontology/nudge.py`, run at
  each memorial against Bellman's newest public commit.
- Draft 10: the fork's #49 [pd-more-spellings], https://github.com/llorracc/sce-wg-1-dev/pull/49 , from `pd-draft-10`
  into the shared branch; its checks in `findings/2026-12-04_the-checks-of-draft-10/`.
- The first sync point of the next shared work, 2026-12-10:
  - the fork's row in `findings/2026-12-10_the-first-sync-point/`;
  - the buffer-stock repository's row in its records at `schemas/records/findings/2026-12-10_the-first-sync-point/`
    (private), its branch for that work at 097aa26, its code at 2d2c608;
  - Bellman's row and the table of the three, in Bellman's records, kept by its session.
- The buffer-stock models' Bellman files: their one source is the buffer-stock repository's top-level `bellman/`
  (private), since its 8721d99 on 2026-12-11, with the paper's folder a copy (the owner's decision of 2026-12-10 at
  22:35:51).

