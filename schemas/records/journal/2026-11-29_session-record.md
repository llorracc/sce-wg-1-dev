# Journal of 2026-11-29

Times are EST, from the clock, the transcript, git or GitHub.

- **01:06, from the Bellman session:** the owner had shared links to four pull requests ahead of a discussion that
  afternoon, the fork's #34 among them, described as merged on the fork. Checked here and answered: right; the working
  group's #28 and #29 were the open copies.
- **09:35:16, peer mail from the HARK session on another machine: the buffer-stock setup and its stone to use HARK's
  `BufferStockConsumerType`,** on the owner's words there at 09:31:34, relayed and not checkable here; the buffer-stock
  repository leads ([the rulings](../rulings/2026-11-27_version-0.2.0-cases-and-upstream-when-stable.md)). Its
  questions answered at 09:37:29 after a read-only inventory of the fork's main, the working group's main and
  `v0.2.0`:
  - **no file names a HARK consumer class.** The stones, adapters, parameter files and studies are the model
    repository's;
  - **the Markov mentions sorted:** the ontology's `with-markov-states` (HAFiscal's household) and the finite Markov
    kernel stay; the one-state route retired in the ontology since 2026-11-01; four places naming the old adapter's
    modes as examples;
  - **for the migration:** the core's `TruncatedLogNormal` convention, to be confirmed against HARK's; the jumpless law
    already in `v0.2.0`; a case's digest unchanged by the class, its run digest changed; two classes side by side need
    two toolkit names; the transition-matrix route goes through an undocumented attribute; HARK to be pinned by commit.
- **09:38:34, from the HARK session: the convention matches**, checked between 09:37:37 and 09:38:34 on HARK's main at
  c9f39880. `LogNormalTruncatedMeanOne.from_sd_log(0.1)` puts its bounds at ±3 standard deviations of the normal
  before truncation, with the standard deviation of ln X 0.1 after it and mean one; `BufferStockConsumerType`'s seven
  permanent atoms at `PermShkStd` 0.1 are that law's bit for bit. Its transitory atoms were not checked bit for bit.
- **09:41, from the buffer-stock session:** its move to `BufferStockConsumerType` made there on 2026-11-27. Every member
  states the truncated lognormal at ±3 for both shocks. Its adapters check the law HARK builds against the member's
  before each solve, and the Markov adapter before them used the same truncated law's nodes, so nothing there ever
  solved on unbounded atoms. HARK's two entries are named `hark` and `hark-continuous`, and HARK is pinned at c9f39880.
- **11:17:01, his question here:** whether the four Markov examples use HARK's Markov class or are Markov models run
  across toolkits. Answered: neither; sample text naming the old adapter's two modes.
- **11:18:51, his word here: remove all reference to the eliminated route.** Done by 11:23 on the branch
  `the-markov-route-removed`, off main at d8c71de: the examples of a mode of solution in `vocabulary.md` and the
  registry schema's draft 10, the sample value in the core's README, `status.py` and `test_status.py`, and the
  buffer-stock ontology's README and its comment on a retired row, with a line in its changelog; its built files
  regenerated, changing only the source's digest. The core's 115 tests and the ontology's 43 pass. His words relayed
  to the buffer-stock session for its two copies of the example, checked there at 11:23:47 and reworded there,
  uncommitted.
- **11:24, from the buffer-stock session:** its morning's changes on his words there, uncommitted: HARK's adapters no
  longer call `IndShockConsumerType`, passing a member's survival in the discount factor so that the class solves the
  members with mortality, and refusing what the class refuses; the toy member's income in the unemployment event 0.3;
  new adapter versions. Three passages describing HARK's route in Markov words put to him there.
- **11:28:06, his word here: commit, push, open and merge** the branch. Committed (64aa7be), pushed, opened at
  11:28:46 as the fork's [#37](https://github.com/llorracc/sce-wg-1-dev/pull/37); its checks passed (wg1, primer,
  assemble; deploy skipped); the session link taken out of the description and read back; merged at 11:31:07 with a
  merge commit (a9f2cfe), its message without the link.
- **11:32:53, his correction here:** the work is done on the fork, and merges into the working group's repository wait
  until it has stabilized there, so they are not listed as waiting on him
  ([the memory](../memory/feedback_upstream-only-when-stable.md)).
- **11:34:45, his question here:** whether the reader the working group's copies were opened for could see the work
  on the fork. Yes: a collaborator with write access, on a public repository.
- **11:35:39, his word here: take down the working group's #28 and #29.** Closed without merging at 11:35:53 and
  11:35:57, each with a comment that the work continues on the fork and will come to the working group in one pull
  request once it has stabilized there. Their branches stay on the fork.
- **11:42:43, his request here: an inventory of the distributions added to HARK's main in recent weeks.** Answered
  from a read-only copy of econ-ark/HARK ([the finding](../findings/2026-11-29_hark-s-new-distributions.md)).
- **11:45:53, his word here: memorialize and push.**

After the memorial of 11:50 ([the rulings](../rulings/2026-12-02_the-probability-ontology-harmonized.md)):
- **12:39:07, his word here:** the ontology stays in this fork.
- **12:41:10, his word here:** the merged branches deleted at 12:42:04. Recommendations given on the items marked
  "ready whenever".
- **13:24:25, his word here: the recommendations taken, then the holds revisited.**
  - #38 [python-and-cases] (558b975) opened at 13:35, and #39 [core-tests-ci] at 13:36. Both pass CI.
  - The comparator plan written ([the plan](../plans/2026-11-29_comparator-run-of-record-and-staleness.md)).
- **19:17:00 and 19:19:45, his request here:** HARK's new distributions into the ontology of probability distributions,
  as a joint proposal of three sessions. Handed off at 19:21:05, the inventory being
  [the finding](../findings/2026-11-29_hark-s-new-distributions.md).
- **19:22:09, his question here:** econ-ark/HARK's closed pull request #1573, a model-comparison module, is on none of
  HARK's 69 branches or 36 tags. Its aims were compared with the core's.
- **19:41:47 and 19:53:21, his words here:** accuracy measures and Krusell–Smith written up as suggestions, with the
  rule of common locations ([the plan](../plans/2026-11-29_accuracy-measures-and-krusell-smith.md)).
- **20:00:49 and 21:23:58, his words here:** the jumpless law's parameters, and "unify on bot". Draft 4 of the
  ontology built on the branch `pd-draft-4` in a worktree, uncommitted:
  - HARK's charts PD_0000069 to PD_0000072;
  - the point mass at the infimum as an operator, PD_0000073;
  - the jumpless law's canonical chart in (μ, σ, bot).
  It agrees with HARK's classes at c9f39880 to rounding (about 3e-16).
- **22:27:31, his question here:** whether anything was waiting on him. Answered.
