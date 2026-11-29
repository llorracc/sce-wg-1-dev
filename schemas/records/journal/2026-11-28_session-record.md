# Journal of 2026-11-28

Times are EST, from the clock, the transcript, git or GitHub.

- **02:55:26, from the Bellman session: the overnight build of #34, cases in the core,** done and not pushed, the
  fork being public. Its two commits, the work on 2ed9300 and a clean merge of main at 11d71ad: study files compiled to
  one case per toolkit, member and level, each named by a digest of its content; the commands `plan`, `solve` and
  `find`; a case job given `--case` in place of `--level`; the registry schema at draft 10, draft 9 kept among the
  earlier drafts; 104 tests. Checked here at 02:55: #36's five files are none of #34's, so the overlap that held #36
  is gone. A defect it names: `status.py` sorts drafts as text ([the defects](../defects.md)).
- **11:03:28, from the Bellman session: no numerical layer in Bellman,** on the owner's word there at 10:44:45 as
  reported ([the rulings](../rulings/2026-11-27_version-0.2.0-cases-and-upstream-when-stable.md)). The comparator
  hashes what it reads of a Bellman stage with the core's canonical code; the joint check still holds against the
  night's build. Nothing here changes.
- **11:21:15, from the Bellman session: #34 pushed and handed here,** on his word there at 11:15:40, checked here.
  Pushed at 11:17:45, its description rewritten at 11:18:18. Checked here: a draft that can merge, its checks passing;
  a worktree with the commit guard, 104 tests passing; #36 merges onto it cleanly. Its description's open points: the
  version unchanged, no Docker run, the draft sort, and level ladders, failure reasons and staleness in `find` not
  built.
- **12:53:19, from the Bellman session: a review of #34,** on his word there at 11:57:45, read-only, against how
  fourteen other toolkits construct numerical objects: mergeable with no change required; seven findings, each a later
  option. The first confirmed here in `runner.py`: an edited study solved again replaced the earlier solution in its
  job folders without a warning, and a solve of one member rewrote the run's manifest with that solve's jobs alone,
  which hid the others from `find`.
- **22:49:38, from the Bellman session: HARK's main** at c9f39880 since 21:50, eight pull requests merged between 21:31
  and 21:50 without the reviewer's review, among them the jumpless truncated lognormal (#1882) and
  `ConsBufferStockModel` (#1879); no release holds them. Answered at 22:50:45 after a read-only search: the core needs
  no change, nothing in it imports HARK, and the conventions file already names the classes as merged. An optional
  sentence for the jumpless test's docstring; the records' references still calling HARK's #1858 and #1862 drafts.
- **23:06:24, from the Bellman session:** the owner's wish, typed there at 23:03:46, to share the changes as pull
  requests to the corresponding repositories.
- **23:07, checked here** with HARK at c9f39880, installed by uv from git and reporting 0.17.2: σ, μ and all six
  moments of the jumpless law equal the core's stored numbers exactly at all three parameter pairs; the two infima
  differ in the last digit, relative 1.1 · 10⁻¹⁶ ([the finding](../findings/2026-11-25_the-jumpless-truncated-lognormal.md)).
- **23:15:21, his word here: yes to all three, following the recommendations.**
- **23:16:44, #36 merged** with a merge commit (ce24017), its session link taken out of the description first. Its
  branch then merged the working group's main at ef69b77 (976353c, no file changed; 90 tests), was pushed, and opened
  at 23:17:25 as the working group's [#28](https://github.com/econ-ark/sce-wg-1/pull/28).
- **23:24:24, #34 merged** (d8c71de) after three commits: d77b760, the review's first two findings (a solve refuses to
  replace another case's solution unless `--replace` is given; a job run again starts from an emptied folder; the
  earlier manifest's jobs not run stay listed, marked `kept_from`, and the exit status counts only the jobs run);
  3ec50ba, drafts sorted by their numbers; 28f4cc8, the jumpless test's docstring given HARK's main. 108 tests; a trial
  merge with main, which held #36, gave 115. Its description rewritten without the session link, its checks passed,
  marked ready. Main was not merged into the branch first, which would have carried #36 into the working group's copy;
  the trial merge tested the combination. Its branch then merged ef69b77 (0e320b9, no file changed), was pushed, and
  opened at 23:24:58 as the working group's [#29](https://github.com/econ-ark/sce-wg-1/pull/29). Neither was approved
  or merged there.
- **23:41, from the perfect-foresight repository's session:** on the owner's word there at 23:30:02, its four
  environments repinned from the fork's f56d46e to the working group's `v0.2.0` (ea70bc7), the lock files changing
  only in the core's lines and the job files identical; Bellman moved to d6bf7a6 on its public main (75564aa); a new run
  of record (810384b) whose every number equals that of 2026-11-20, its 12 records valid under v0.2.0; its CI passing
  and its main moved at 23:40:42. The first model repository pinned to the working group's tag.
