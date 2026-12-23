# Plan: the two merges of the three branches, the parameter files first

**Status at the sixteenth memorial, 2026-12-23: CLOSED.** The fork's part of the second merge, drafts 10 and 11 of the
ontology, reached main on 2026-12-19 by #51 [model-side], and #49 [pd-more-spellings] and #50 [pd-equiprobable] were
closed. The owner's new direction of that day took the place of the next shared branch named below. The branch this plan
used, `cdc/harmonize-probability-distributions`, was deleted in the fork on 2026-12-23.

**Status at the eleventh memorial, 2026-12-10: the first merge is DONE in the three repositories,** the buffer-stock
repository's #5 [harmonize-laws] merged at 19:25:24 on the owner's word there, by its session's report. **The rest of
the second merge moves to the next shared branch,** from the first sync point of the three repositories
([the finding](../findings/2026-12-10_the-first-sync-point/README.md)).
- Bellman's maintainer merged Bellman's two pull requests on 7 and 8 December, which the owner took as the approval
  the first merge waited on (his word of 18:13:03 on 2026-12-10 in Bellman's session, checked).
- The fork's #48 [pd-operations] merged at 18:25:50 on his word here, by a merge commit, b9f577d, at its tested head;
  CI green on main; 6cb39e5 reachable from main.
- The second merge: Bellman's part is done, by its session's account; the rest, the fork's draft 10 and the
  buffer-stock repository's move to a newer Bellman with the paper's rewritten stage files, goes on the next shared
  branch of the three repositories, not on this plan's branches (his word of 18:22:48 in Bellman's session, checked;
  [the rulings](../rulings/2026-12-06_approximations-draft-11-and-the-first-merge-in-the-fork.md)). This plan's
  second-merge sections stay as the record of what was planned.

**Status until 2026-12-10: ACTIVE. The first merge is ready and waits on Bellman's maintainer's approval,** by the
owner's word of 10:19:59 on 2026-12-04 that he will not merge before it. Every pull request of it is green on GitHub:
- the fork's #48 [pd-operations], opened at 10:17:52 on 2026-12-04, at ef7389f;
- the buffer-stock repository's #5 [harmonize-laws], with the move and its run of record;
- Bellman's pull request on its shared branch, holding its notes, the note that puts the design to its maintainer,
  and a paragraph of its page on shock distributions;
- Bellman's pull request to its main, holding the rest of its pages on what Bellman states.

A dry run of #48's merge into main passed every suite. The second merge has not begun. Draft 10, with the four
heads' spellings, is #49 [pd-more-spellings], a draft into the shared branch, merged after #48 (the ninth memorial,
2026-12-05).

**How it got there.** Approved by the owner at 21:37:28 on 2026-12-03, with its schema changes. The stage Names
ended at 21:51:00 with his word on the names. The stage The written forms ended at 22:55:14 with the push of the
fork's shared branch at 1d041e6, on his word of 22:54:38: the identifiers that enter a hash are frozen from then. The
stage The core reads the text, with the test of parity and the fork's documents, ended at 06:07:21 on 2026-12-04 with
the push of 6cb39e5, on his word of 06:07:06. The buffer-stock repository's stage followed in its session, with its
push at 10:15:13 on his word there. The fork's pull request was opened at 10:17:52, and a fix to a check of the
ontology's that failed on GitHub's machine pushed at 10:56:38.

The owner asked for this plan at 21:08:58 on 2026-12-03, with his decision that the three branches named
`cdc/harmonize-probability-distributions` merge in two steps and not one. It is the detailed plan he said at 17:31:15
he would likely ask for. It carries out
[the design, and the assessment of what remains](2026-12-03_distributions-as-operations.md), and is the next stage of
[the joint plan](2026-12-02_harmonize-probability-distributions.md).

- **What was built** is on the shared branches, pushed; nothing of it is on any main.
- **This session writes only in the fork.** The other repositories' parts are their sessions' accounts, sent on the
  evening of 2026-12-03 in answer to this session's questions, and are done there on the owner's word there.
- **Sizes are estimates,** and Bellman's session says its own could be off by a factor of two.

## What it takes as given

- **The design,** settled on 2026-12-03
  ([the rulings](../rulings/2026-12-03_distributions-as-operations-and-what-bellman-states.md)): a distribution is
  written as operations in calls, in Bellman's existing grammar; the parameter files and the stage files share that
  grammar; there is no default; a parameter file's hash is taken over the ontology's identifier and the numbers; a
  request file carries each distribution's tree and identity.
- **Two merges** (21:08:58): first the parameter files, the order he gave the work at 18:13:07; then Bellman's reading
  of the operations, with the paper's stage files.
- **The design goes to Bellman's maintainer on the owner's word in Bellman's session.** His answer of 21:08:58 is
  read here as "when I say", and both sessions were told that this is a reading.
- **The exponential is written `exp(D)`** (21:37:28). He had asked for this session's advice: six of the nine
  toolkits read write their language's own exponential applied to the distribution, and Bellman's session
  recommends the same, as a rule and not as a new name. In Bellman that rule is still its maintainer's to agree to.
- **The income shock keeps its three fields in the parameter files, in both merges** (21:37:28).
- **Names follow the toolkits** (16:29:08, 16:37:29), **and Bellman's follow the ontology's** (16:25:07, 18:27:35).
- **A comparator's parameter file is only a copy of a Bellman statement and its parameterization** (19:10:02), and
  Bellman states a problem and no method.

## The first merge: the parameter files

| repository | what merges | what stays as it is |
|---|---|---|
| the fork | the ontology's draft 9, revised; the core's version 0.4.0; a test of parity with Bellman's parser; the documents | the tag, and the working group's repository |
| the buffer-stock repository | its copies of the ontology, the schema and the documents; its seven parameter files and four request files; its checker's hash; a run of record | its pins on Bellman and on HARK; the paper's stage files; its translation of a parameter file into the stage files' names; the income shock's three fields |
| Bellman | its notes on names, rewritten to the names the fork freezes; and, in a pull request of their own, its pages on what Bellman states | its package, and its public repository |
| the paper's repository | nothing | its two stage files, which keep `TruncatedLogNormal` |

Its stages follow, in the order the work runs. The buffer-stock repository's stage begins when the fork's core is
pushed; Bellman's notes on names wait on the fork's frozen draft, and its pages on nothing here.

### Names

*In the fork, by this session; then the owner's word.*

- **What is surveyed,** each as a table of what every toolkit of the ontology's survey writes, counted, in the
  ontology's `practice.md`:
  - the operation that moves and scales a distribution to a stated mean and standard deviation, written
    `Standardized(D, m, s)` so far;
  - the point mass. Bellman reads a number written as a mixture's component as the point mass at it today. A
    parameter or a formula there is accepted and held as written, with no meaning given, and one of the paper's
    stage files writes a parameter there;
  - the scaling of a distribution by a constant. The income shock needs it wherever the unemployment income is not
    zero: the employed draw is then a mean-one draw times a constant, and scaling the whole mixture to mean one
    would move the point mass too. The owner decided at 18:27:35 that an operation is written as a call; most
    toolkits write a constant times a distribution, which Bellman's session says a rule for `exp` would also cover;
  - the finite discrete distribution, and the quantile table;
  - how a mixture takes its weights and its components: Bellman reads pairs, `(w, D)`, while the 13 packages of the
    survey's section on mixtures all take the weights apart from the components, 8 of them the weights first;
  - the Bernoulli, the stationary distribution of a kernel and the multivariate distributions. Only the second merge
    needs these; they are surveyed in the same sitting so that he decides the names once.
- **What it yields:** for each, this session's proposal by his rule, the name most of the toolkits use, and where
  they do not agree the base distribution first with each operation applied to it.
- **Not surveyed again:** `Normal`, `LogNormal`, `Uniform`, `Truncated` and `Mixture`, which draft 9 took from its
  survey; `Jumpless` and `MeanOne`, HARK's words for operations no package has.
- **It ends with** his word on the names. A few hours of work before that. Bellman's session's note for its
  maintainer needs these names, the point mass and the scaling above all, before it is final.
- **Done on 2026-12-03.** The survey is in the ontology's `practice.md`, on the shared branch at c05b08e, not pushed:
  19 packages read in their source or on their reference pages, with SciPy and SymPy run. The owner's word, at
  21:50:42 and 21:51:00:

  | what | what the packages do | the spelling taken |
  |---|---|---|
  | a distribution brought to a stated mean and standard deviation | none of the 19 has the operation | `Standardized(D, m, s)` |
  | the point mass | 7 name it; "Dirac" is in 3 of the 7 names, no majority | `PointMass(x)`, his choice over `Dirac(x)`, which this session had proposed; it is HARK's word and the ontology's label |
  | a constant times a distribution | 11 have a way; 6 write arithmetic, 3 a transform; "scale" names the multiplier in 6 | `Scaled(D, c)`, a call, as he decided at 18:27:35 that operations are |
  | the finite discrete distribution | 8 constructors, 8 names; the points first in 5 | `FiniteDiscrete((v₁, …), (p₁, …))` |
  | the quantile table | 4 constructors, 4 names | `QuantileTable((q₁, …), (u₁, …))` |
  | a mixture | `Mixture` in 7 of 13; all 13 take the weights apart from the components | `Mixture((w₁, D₁), …)`: Bellman's pairs kept, against the packages' practice, since the layout is not a name and can change later without moving a hash |
  | the Bernoulli | `Bernoulli` in 16 of 19 | `Bernoulli(p)` |
  | a chain's stationary distribution | 6 compute it; 4 call it the stationary distribution | `Stationary(K)` |
  | the multivariate normal and lognormal | the two words written out in 6 of 13 | `MultivariateNormal(μ, Σ)` and `MultivariateLogNormal(μ, Σ)` |

  With them: the uniform with mean one is written `Uniform(a, b)`, with a + b = 2 checked, and the point mass at one
  `PointMass(1)`. And his answer to Bellman's session's question: the jumpless form is not in Bellman's first cut; it
  comes with the rest, its definition tried early in test code.

### The written forms

*In the fork, on the shared branch: the ontology's draft 9, revised. It was never pushed, so it keeps its number.*

- **Taken out:** the bounds written by name, `Truncated(D, bot=…, top=…)`, and the default for a bound left out. Both
  were withdrawn by the owner at 18:13:07. The ontology's own format has no default. The field for one stays in the
  source's schema, since the parameter files' mappings record there the default that files written before relied on.
- **Put in:**
  - two new operators: the map of a distribution to a stated mean and standard deviation, x ↦ m + s·(x − E X)/sd X
    (`PD_0000086`), and scaling by a constant (`PD_0000087`). With the scaling to mean one, the draft has three
    operators more than draft 8;
  - the spelling of the exponential map, an operator the ontology already has (`PD_0000006`);
  - the names of the stage Names: nine base distributions and eight operations;
  - on each parameterization a parameter file can state, its written form in the ontology's own format.
- **The rule for a written form.** The numbers a file writes are the parameterization's coordinates, in its order, and
  nothing else varies. A number that is fixed in a form, such as the 0 and the 1 of `Normal(0, 1)`, or the location
  under `MeanOne`, which cancels, is refused when written otherwise. So each distribution has one written form, as
  today.
- **The nine distributions a parameter file can state today,** as this session proposes to write them. The names in
  doubt are those of the stage Names.

  | today, a mapping with this key | identifier | proposed written form | what it rests on |
  |---|---|---|---|
  | `LogNormalMeanOne` | `PD_0000019` | `MeanOne(LogNormal(0, s))` | the measure agreed at 3 sample points |
  | `LogNormalTruncatedMeanOne` | `PD_0000032` | `MeanOne(exp(Standardized(Truncated(Normal(0, 1), bot, top), 0, s)))` | 15 sample points; the name `Standardized` |
  | `LogNormalTruncatedJumplessMeanOne` | `PD_0000068` | `MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), bot, inf)), 0, s)))` | 9 sample points |
  | `LogNormalMixtureMeanOne` | `PD_0000054` | `MeanOne(Mixture((w₁, LogNormal(m₁, s₁)), …))`, the means relative as today | 5 sample points; how a mixture takes its arguments |
  | `LogNormalTruncatedMixtureMeanOne` | `PD_0000058` | `MeanOne(Mixture((w₁, exp(Standardized(Truncated(Normal(0, 1), b₁, t₁), m₁, s₁))), …))` | 5 sample points; the same |
  | `UniformMeanOne` | `PD_0000035` | `Uniform(a, b)`, with a + b = 2 checked | the uniform's own spelling and parameterization, as built: see below |
  | `Degenerate` | `PD_0000021` | `PointMass(1)` | the point mass's own; the name taken at 21:51:00 |
  | `Discrete` | `PD_0000043` | `FiniteDiscrete((v₁, …), (p₁, …))`, its mean checked as today | the finite discrete distribution's own; the name taken at 21:50:42; Bellman reads it today as a `Mixture` of numbers |
  | `Tabulated` | `PD_0000061` | `QuantileTable((q₁, …), (u₁, …))`, its mean checked as today | the quantile table's own; the name taken at 21:50:42; Bellman has none |

  The sample points are those of [the finding](../findings/2026-12-03_distributions-as-operations/README.md); the
  buffer-stock repository's seven parameter files write the second row only.
- **A text has one identity, found while building.** `Uniform(0.8, 1.2)` is one text whether or not a mean of one is
  required of it. So the last four rows are stated on the base distribution's own parameterization, with its
  identifier, and a reader that requires a mean of one checks it, as the core checks `Discrete` and `Tabulated`
  today. No parameterization was added for the uniform, and no form repeats a base distribution's spelling.
- **The mapping forms of the core's 0.3.0 stay in the ontology,** so that a file written before keeps its meaning.
  They are marked deprecated in the core's step, not in this one: the core's own test requires its names to be forms
  the ontology still writes, and each commit keeps its tests passing.
- **A generated file of sample points,** beside the ontology's generated table: for each written form at each
  sample point, the text, the identifier with its numbers, the tree, and the support (its lowest and highest values,
  whether each is attained, and the mass at the lowest). The core's tests, the parity test and the fork's test of
  Bellman's spellings read it as data. Whether Bellman's own tests hold a copy of it is for the owner and its
  maintainer, since those tests would then cite the ontology.
- **Tests:** each written form is its parameterization's own measure at every sample point, the finding's two checks
  made tests; a form with a named argument, a default or a fixed number written otherwise is refused; the
  generator's checks of a composition.
- **It ends with** the draft shown to the owner, and pushed on his word. From that push the identifiers that enter a
  hash are frozen: an identifier keeps its meaning, and a change of coordinates, order or units is a new identifier.
  Both sessions are told the commit, and Bellman's session runs the fork's test of Bellman's spellings against its
  own branch, as at each draft.
- **Built on 2026-12-03,** at 1d041e6 on the shared branch, shown to the owner that night, and pushed to the fork at
  22:55:14 on his word of 22:54:38. No pull request is open for the branch yet, so the fork's CI has not run on it;
  every check of its jobs was run by hand before the push.
  - 87 rows; 18 charts with a form in the ontology's own format; the file of sample points holds them at 154 points.
  - The ontology's suite: 32 tests pass. The forms the parameter files write are their charts' own measures at 3,
    15, 9, 5 and 5 sample points, as written and as read back from the text.
  - The test of Bellman's spellings: six tests pass against Bellman's public package at d0aef6b. The new one checks
    that Bellman's own parser gives each of the 154 texts the tree the file records, which is the ontology's half of
    the stage Parity, below.
  - The core's 125 tests and the buffer-stock models' ontology's 43 pass unchanged.
  - Bellman's session ran the test of Bellman's spellings at 1d041e6 against Bellman's shared branch, at 22:19:40:
    five passed, one skipped, the test of the pin, and none failed. Its parser there gives the file's trees too.
  - Eighteen deliberate errors in the new rows were each caught, sixteen by a test and two by the generator.
  - The identifiers that will enter a hash: `PD_0000019`, `PD_0000032`, `PD_0000068`, `PD_0000054`, `PD_0000058`,
    `PD_0000035`, `PD_0000021`, `PD_0000043` and `PD_0000061`.

### The core reads the text

*In the fork, on the shared branch: the core's version 0.4.0.*

- **A new module, `core/wg1core/distributions.py`.** Nothing made in this merge is named "law"; the names that
  exist keep theirs until the pull request the owner deferred at 16:11:45.
  - **The reader,** from the text to a tree: the core's own, so that the core still does not depend on Bellman. It
    reads a call with at least one argument, a number, `inf` and `-inf`, and a tuple, and nothing else: no name of a
    parameter and no arithmetic, which a parameter file has no use for.
  - **The table of forms,** generated from the ontology at the draft's commit into a file inside the core's package,
    and pinned with the core. A test fails when the copy is not the ontology's.
  - **Recognition:** a tree to its identifier and numbers, by the table. A tree that matches no form is refused with
    the nearest form.
  - **The identity:** `["PD_0000032", 0.1, -3.0, 3.0]`, a bound that is none written `null`.
  - **The object:** the classes of `laws.py`, built with the same parameters as today, so their names, `params`,
    `normal`, moments, `check` and `bellman()` answer as before, and a bound that is none stays infinite in the
    object. No adapter changes.
  - **A parameter file's hash,** one function for the core and for every model repository: the file with each
    distribution replaced by its identity, then the canonical hash.
- **`laws.py`:** the default bound and the filling-in of defaults go. A mapping is refused, with the text to write in
  its place.
- **`experiment.py`:** the parameter file's hash by the new function; a request file's hash by a function beside it,
  over the file without its block of distributions; a refusal where that block is not what the parameter file's
  text reads to.
- **`schemas/shock-laws.md` and its schema:** the written forms; a distribution is a string; no default.
- **`bellman()` is unchanged in this merge.** It still gives the spelling Bellman reads today, which the stage files
  write.
- **Tests:** each of the nine forms read, recognized and built; the object from the new text equal, moment by moment,
  to the object the same parameters gave at 0.3.0; every refusal; the hash unmoved by spacing and by the way a
  number is written, and moved by any change of a number.
- **It ends with** the push of the branch, on the owner's word. The buffer-stock repository pins that commit.
- **Built on 2026-12-03,** at 6cb39e5 on the shared branch, shown to the owner that night, and pushed at 06:07:21 on
  2026-12-04 on his word of 06:07:06, with his instruction to tell the buffer-stock repository's session, which was
  told then. He has not said whether a draft pull request is opened for the branch, so GitHub's CI has not run on
  it; every job was run by hand before the push. With it, in the same commit: the test of parity, the fork's documents, and the ontology's mark
  of deprecation on the nine mappings.
  - The core's suite: 134 tests pass on Python 3.11 and 3.13. Every text of the ontology's file of sample points
    that is a form the core reads gives the file's tree and identity, and the object's support is the ontology's.
  - The job against Bellman's public package at d0aef6b: seven tests pass. The new one checks that the core's reader
    gives each such text the tree Bellman's own parser gives it.
  - Fourteen deliberate errors in the reader were each caught by a test.
  - Bellman's session ran the seven tests at 6cb39e5 against Bellman's shared branch, at 06:08:19 on 2026-12-04, with
    the core of the same commit installed beside it: six passed, one skipped, the test of the pin, and none failed.
    So the core's reader and Bellman's parser agree on the nine forms there too.
  - **Found while building:**
    - an infinite bound on the wrong side, `inf` for a lower bound or `-inf` for an upper, is refused, where reading
      any infinite bound as "none" would have accepted it;
    - the uniform's class takes its endpoints, where it took the half-width: the one class whose parameters change;
    - the refusal of a mapping gives the whole text to write, a bound left out written as the −3 or 3 it stood for,
      so a model repository can rewrite its files from the message;
    - several sentences of the classes' checks named the old mappings and are reworded;
    - the core's lock file was rewritten by the uv on the machine that built it, in a newer revision of the format.

### Parity with Bellman's parser

*In the fork's CI, in a job that installs the core and Bellman's public package at the pinned commit, d0aef6b.*

- **Half of it is in the revised draft already:** Bellman's own parser gives every text of the file of sample points
  the tree the file records. What remains is the core's half, when the core has a reader.
- **The test:** for every written form at its sample points, the core's tree equals the tree Bellman's own parser
  gives for the same text. Bellman's tree is brought to the core's shape in three places, by its session's account
  of its development branch, to be read again at the pinned commit: a negative number is a negation applied to a
  number; `inf` is a name; a whole number and a decimal are told apart.
- **Why it can run now:** Bellman's public grammar already parses these calls
  ([the finding](../findings/2026-12-03_distributions-as-operations/README.md)). Nothing of Bellman's changes.
- **What it does not show:** that Bellman gives the text a meaning. That is the second merge.

### The fork's documents

`conventions.md`, in its rows on `bot`, `top`, a bound left out and `null`; the ontology's README, `practice.md` and
changelog; the core's README. `apparatus.md` was searched for a default on 2026-12-03 and is read line by line here.

### The buffer-stock repository moves

*In the buffer-stock repository, by its session, on the owner's word there. Its account, in its order; it gave
these sizes.*

1. **The ontology's copies retaken** at the fork's frozen draft. About half an hour, with the suites.
2. **The core repinned in five environments,** relocked, and the container images of two adapters rebuilt for the
   new lock files. Mostly machine time.
3. **The schemas, then the seven parameter files.** Its copies of the fork's schema, its common schema and each
   family's: a distribution field becomes a string, which the core's reader checks. Proposed to the owner there
   first.
4. **The checker, the hash, the tests and the documents.** About half a day.
   - Its checker loads distributions through the core's reader and takes the core's hash.
   - Its tests of the default go, and the five files that import the core's two functions for a mapping change.
   - Four documents that write the mapping form or the default change.
   - The reversal of the ruling of 2026-10-19 is recorded there.
5. **The request files.** Two programs write them, the experiment's and the bench's; both call one function of the
   core. Three places take the hash of a parameter file or a request file as the whole file today, the core's check
   of an experiment, the bench's measure and the case programs' kit; all three call the core's two functions. The
   case programs' check refuses a request whose block is not what the parameter file reads to.
6. **The rerun and a run of record.** About two and a half hours of machine time. Every toolkit at every level,
   compared leaf by leaf with the two runs of record of 2026-12-03; then the run of record from a clean worktree of
   the pushed commit.
7. **Its records and CI,** and the merge of its pull request, on his word there.

Its session proposes, and the owner decides there:
- **The families keep their versions,** `bst-natural/1` and `bst-artificial/1`, with new schemas, as at the
  renaming, where the written form changed and the distributions did not.
- **The income shock keeps its three fields, in this merge and the next.** The stage files state it as a mixture of
  a point mass and a scaled distribution, and one member has an unemployment income that is not zero, which scaling
  the whole mixture to mean one would change.
- **Optional, in either merge:** HARK's adapter's default for the jumpless bound made a refusal, and the lines for its
  standing rules from the roll-call. No number moves with either.

### Bellman's two pull requests

*In Bellman, by its session, each on the owner's word there and its maintainer's review. Corrected by its session's
answer of 21:29 on 2026-12-03: the pages are not in the pull request on names.*

**As they stand on 2026-12-04,** by Bellman's session's account, both green:
- **On Bellman's shared branch:** its notes; the note that puts the design to its maintainer, with its page on names
  rewritten to the names taken, which the fork's session checked against the frozen draft before the owner read it;
  and one paragraph of its page on shock distributions, which says that a truncation written in a declaration is the
  model's, a range a method imposes is that method's setting, and no distribution fills in an argument its
  declaration leaves out.
- **A pull request to Bellman's main:** the four layers, the rule for what belongs to the problem, and the two ends of
  a finite horizon, by the owner's word of 07:49:01 that split the pages in two.

The account below is as it stood on 2026-12-03:

- **Its notes on names, the shared branch's draft pull request.** Three commits of notes, and no change to its
  package, its pages or a stage file. Its page states the owner's choices of 2026-12-02, which his word of 16:25:07
  reverses wherever the ontology's name differs. So it is not ready to merge: the page is rewritten to the names
  the fork freezes, once the revised draft is pushed.
- **Its pages on what Bellman states, a pull request of their own, from a branch made from its main.** They are a
  patch not yet committed there, of six files. On the two sentences that five sessions found at odds with the
  owner's word of 19:10:02, the patch says that a finite horizon's terminal values are part of the problem, and
  leaves unchanged that they are supplied when the model is realized; whether they should be bound earlier is for
  the owner and the maintainer to agree. It waits on nothing in the other two repositories, and they wait on nothing
  in it.
- **No export is needed for the other two to work,** since no pin on Bellman moves. The pages reach Bellman's public
  site only with an export and a deploy, which its maintainer runs.

### The proof

What shows, before any merge, that the three work together:
- **The ontology's suite:** each written form is its own measure at every sample point.
- **The core's suite:** the object from the text equals the object of 0.3.0, moment by moment.
- **Parity:** the core's tree is Bellman's parser's tree, for every form.
- **The buffer-stock repository's suites,** each with its count.
- **The rerun, leaf by leaf, against the runs of record.** At the last such comparison 84 of 57,879 leaves differed:
  the two hashes in each of 36 results files, and one adapter's version in 12. This time the two hashes in each
  file should differ and nothing else, unless the version of an adapter or of the case programs' kit is raised for
  the change of hashing; a leaf that will differ for that reason is named before the rerun. The distributions are
  the same distributions, so a number that moves is a defect, and the merge stops on it.
- **Every suite's count** at the branches' heads, and again at the merge commits, with CI passing on each main.

### The merges

Proven together at their heads, then merged in one sitting, each on the owner's word in its own session:
- **The fork:** one pull request from the shared branch, merged by a merge commit, so the commit the buffer-stock
  repository pins stays reachable from main.
- **The buffer-stock repository:** its pull request, after the fork's.
- **Bellman:** its notes on names, once its maintainer has reviewed them. Its pages merge on their own, before or
  after the other three.

**The details checked on 2026-12-04, for the day the owner merges:**
- The fork allows merge commits, squashes and rebases, and no setting forces one; GitHub's button can default to
  whichever was used last. #48 is merged by choosing "Create a merge commit" (`gh pr merge 48 --merge`).
- The fork deletes no branch on merging, so the shared branch survives for the second merge.
- The session's link is removed from each description before its merge, by the owner's rule.
- Main has not moved since the shared branch took it in, so the merged main is the branch's tree, which CI tested.
  The buffer-stock repository's main likewise.
- #47, opened by a collaborator from `records` into `main`, is not merged: it would put the records into main and
  delete 40 files of it.

Afterward each shared branch takes its main back in and goes on to the second merge.

### The schema changes, each with what it changes downstream

The owner's standing rule is that a change to a schema is put to him with its consequences before it is made. These
are the changes of the first merge. Anything found beyond them while building is put to him before it is made.

| the change | what it changes downstream |
|---|---|
| **A distribution in a parameter file is text in the stage files' grammar,** not a mapping with one key | Every parameter file that states a distribution is rewritten once, in every model repository when it next moves its pin on the core. The core at 0.4.0 refuses the mapping and gives the text to write. Each family's schema changes with the fork's. |
| **A parameter file's hash is the core's, over the file with each distribution replaced by its identity** | Every parameter file's hash moves once. With it move every request file's hash, every experiment's entries and every case's digest; results made before answer for the old hashes only, so the run of record is made again. After that a spelling, a space or the way a number is written moves no hash. |
| **A distribution is found by its shape, in a parameter file and nowhere else:** any string there that begins as a call is read as one, and one that cannot be read is an error, never hashed as text | A parameter file may hold no other string of that shape. The rule is not for YAML files in general: by the buffer-stock repository's session's count, its 104 tracked YAML files hold 212 strings that begin as a call, in the ontologies' sources, the rosetta cards and CI, and none of them is in a parameter, request, experiment, study or ladder file. The family's schema still says which fields must hold a distribution. |
| **No default bound:** every bound is written, `inf` or `-inf` for none | A file that leaves a bound out is refused; none of the seven does. A `null` no longer stands for a bound in a parameter file; it does in the identity, since the canonical JSON has no infinity. |
| **A request file gains a block `distributions`,** keyed by the field's path in the parameter file, with each distribution's text, tree and identity | Decided by the owner at 18:13:07. The block's name is new, so it is not `laws`. No adapter reads a distribution from a request file. |
| **A request file's hash is the core's, over the file without that block** | The block is a copy of what the parameter file states, whose hash the request file already carries. Left in, a spelling changed later would move every request file's hash and every case's digest. Left out, a block edited by hand passes the hash, so the core's check of an experiment, and the case programs' own, refuse a block that is not what the parameter file's text reads to. |
| **The ontology's source:** a written form on a parameterization in the ontology's own format; two new operators besides the scaling to mean one; no default in that format, the field staying for the mappings; the mapping forms marked deprecated in the core's step | The generated files change, and one is added, the file of sample points. No identifier that exists changes its meaning. HARK's test of its classes reads eight of the identifiers and keeps passing. |
| **The core's version 0.4.0,** with the table of forms inside its package | A model repository that pins the core moves to the text when it moves its pin, and not before. |

### Where the owner's word falls in the first merge

- **Here:** the names, once surveyed; the revised draft, when shown, and its push; the core's push; the merge. Given
  at 21:37:28: `exp(D)`, the plan, and its schema changes.
- **In the buffer-stock repository's session:** its schemas and the families' versions; each step of the move; its
  memorial; its merge.
- **In Bellman's session:** its pages; its page on names, rewritten; and, when he chooses, the design put to its
  maintainer.

## The second merge: Bellman reads the operations

Bellman's parts are its session's account, of 20:01 and 21:29 on 2026-12-03.

### The design before Bellman's maintainer

*In Bellman, by its session, on the owner's word there.*

- **A note in Bellman's own form:** the owner's proposal, with the design, the records it touches, what the package
  does today, and the points below, each put for the two of them to agree on. The text is the owner's, and goes
  nowhere until he has approved it there. Drafting it takes about half a working day from his asking for it there;
  his reading and his approval come after.
- **What it needs from the fork first:** the written forms of the buffer-stock compositions, the income shock with
  its point mass and its scaling among them; each operation's definition and the conditions on its arguments; and the
  owner's word on `exp`. With one of those still open, the note can go with it marked open.
- **When: on the owner's word in Bellman's session.** Everything of Bellman's in this merge waits on its
  maintainer's rulings, and this plan puts no time on them. This session's recommendation is that the note be asked
  for as soon as the stage Names has ended. The first merge does not wait on the rulings: a spelling changed
  afterward costs a rewrite of the parameter files' text and a new version of the core, never a hash.

### The points for the maintainer

1. **The design:** a distribution written as operations on a base distribution, each a call, with each operation's
   definition as a measure and its conditions. It changes the text an author writes.
2. **Whether `TruncatedLogNormal` and `TruncatedNormal` stay** beside `Truncated(LogNormal(μ, σ), l, u)` and
   `Truncated(Normal(μ, σ), l, u)`, which state the same distributions. Bellman's session corrected this point on
   seeing the revised draft: the owner's decision of 2026-10-20, that a truncation's bounds are in the draw's own
   units, is not reversed. `Truncated(D, l, u)` keeps them so, and each of Bellman's two truncated distributions has
   an exact new spelling. What changes is how the paper's shocks are written: as another composition, in which the
   truncation is applied to the standard normal, whose units are standard deviations.
3. **The exponential:** a rule, that on the right of `~` a function of one number applied to a distribution is the
   image of that distribution under the function; or a name of its own, `Exp`.
4. **The appendix on types,** which gives the right of `~` no sorts. An operation is a map from distributions to
   distributions: either the appendix gains that, or the amendment shows that the design follows from what is there.
5. **Text accepted today with no meaning,** such as a number times a distribution: it is given the meaning of an
   image, by the rule for the exponential, or it is refused.
6. **The lowest value of a shock.** The stage file declares it and Bellman checks it against the distribution, the
   owner's answer of 17:31:15. That comparison does not exist today.
7. **Mean one, and the standard deviation after truncation,** stated in the file: whether Bellman decides their
   conditions at a calibration by a closed form, or lists them as still required. No numerical integration is
   added either way.
8. **The names:** `Normal(μ, σ)` beside `N(μ, v)`, and each other name where the ontology's differs. Old and new are
   read together; the package cannot warn of an old spelling.
9. **The point mass:** whether a bare number in a mixture stays, if the ontology names the point mass; and what a
   parameter or a formula in that place denotes, which Bellman's page does not say.
10. **The forward record's form for a nested declaration.** The buffer-stock repository reads that record, so its
    session agrees to the form too.
11. **A new version of the encoding's schema,** for the new names in its closed list.

Two more, if the owner's choices lead there:
- **How a mixture takes its weights and its components,** if the stage Names moves the ontology from pairs. Bellman's
  own files and both of the paper's write pairs today, so it would change the text an author writes.
- **Whether Bellman's own example files are rewritten.** The first cut rewrites none of them: today's spellings stay
  readable.

### What Bellman's session can build before those are settled

*Unmerged, each change on the owner's word there. One to two days.* Only what informs the note and cannot be wasted:
each operation's definition in the package's typed expressions, in test code, the thinning by a bound's reflection
first, since it has not been tried; the closed form of the support for the buffer-stock compositions; an evaluator of
a definition, in test code, against the ontology's measures at its sample points; the fork's tests at each draft.
Not before: its table, the readers of a declaration, the forward record, the pages, the appendix.

### Bellman reads the buffer-stock compositions

*In Bellman. Who builds it is the owner's and the maintainer's to say. Three to five working days once the design
is settled, and its session says that could be off by a factor of two.*

- **What it reads:** what the paper's two stage files write once rewritten; Bellman reads no parameter file.
  `Normal(μ, σ)`, used as `Normal(0, 1)`; `Truncated(D, l, u)` on it, each bound a number, a parameter, `inf` or
  `-inf`; `Standardized(D, m, s)`, `exp(D)` and `MeanOne(D)`; a mixture of a point mass and a distribution, the point
  a number in one stage file and a parameter in the other; and the scaling of the employed draw.
- **The jumpless form is not in it,** by the owner's word of 21:50:42 here, confirmed in Bellman's session at 08:31:33 on 2026-12-04, as reported there. No file of the buffer-stock models states
  it: the seven parameter files and the paper's two stage files state truncated lognormals. It is the one operation
  Bellman's session has not tried, so its definition is tried early, in test code, and Bellman reads it with the
  rest, below.
- **Its limits:** the operations are defined on any distribution on the line, but the support and the conditions are
  decided only for these shapes and otherwise listed as still required; no multivariate form; no other distribution
  renamed.
- **The largest unknown** is still the readers of a declaration, which decide by a name alone that a call is a
  distribution. Two unknowns went that evening: a mixture already reads a number as a point mass, and already
  carries a component along a map.
- Today's spellings stay readable beside the new ones, so the stage files and the pins need not move in the same
  hour.

### The fork's next draft

*In the fork, on the shared branch, after the first merge.*

- **The three things Bellman uses that the ontology lacks,** asked by the owner at 16:25:07: the distribution of some
  coordinates of a joint normal given the others, one distribution applied over an index set, and a singular
  covariance matrix. Each is a schema change, put to him first. They do not touch a parameter file, which is why
  they are not in the first merge.
- **The operations recorded as Bellman's written forms,** and the multivariate spellings by the names decided in the
  stage Names.
- **Spellings in the ontology's own format for the four of Bellman's heads that have none yet:** the Gumbel, which
  Bellman writes `TypeIExtremeValue`; the categorical distribution on labels; and the Markov kernel, which Bellman
  writes `DiscreteMarkov` and `MarkovChain`, and which `Stationary(K)` waits on. Their names are surveyed and put to
  the owner first, as the others were. **Built as draft 10 on 2026-12-04,** on the owner's words of 16:32:11 to 16:32:54:
  `Gumbel(μ, s)`, `Categorical((f₁, …, fₙ))` and `MarkovChain(Π, points)`, with the chain at a state
  `MarkovChain(Π, points, x)`; #49 [pd-more-spellings], merged into the shared branch after #48. A Bellman stage's
  single-row chain is not recorded; Bellman's migration rewrites it (2026-12-05).
- **The core:** `bellman()` gives the text itself, since Bellman then reads it.
- **The test of Bellman's spellings strengthened:** the support Bellman computes equals the ontology's at each sample
  point; an evaluator of Bellman's definition, in test code, against the ontology's measure.
- **After Bellman's export:** the pin of that test moved to the new public commit. One of its five tests is rewritten
  then: it shows why the table is checked by a name Bellman does not know, which later versions of Bellman report
  differently, and it fails today against Bellman's development branch for that reason alone.

### The paper's stage files

*In the paper's repository, by its session, on the owner's word there.*

Its two stage files state the permanent shock and the income shock as operations, with mean one and the bounds in
the statement. The permanent shock's lowest value, which those files use for the natural borrowing limit, is
declared beside its distribution, and Bellman checks at calibration that the two agree: the owner's answer of
17:31:15. The income shock of one of them needs the scaling of the stage Names. That repository's session runs on
another machine, whose disk was full on the evening of 2026-12-03; it has not yet been told any of this.

### The buffer-stock repository follows

*In the buffer-stock repository, by its session, on the owner's word there.*

- its two pins on Bellman, and the submodule that holds the stage files;
- its translation of a parameter file into the stage files' names, which becomes a reading of the identity's
  numbers, and the file of the community's library that its checker writes from it;
- the program that fulfils Bellman's forward record, and its test, which states exactly what the record needs: both
  change if the record reports a declaration's tree;
- its joint check, which compares a hash of the calibration Bellman binds from Bellman's own buffer-stock files with
  an expected one: that hash moves only if those files of Bellman's are rewritten in the new spelling, which the
  first cut does not do;
- one adapter's tests that read the stage files;
- a rerun and a run of record.

**The income shock: decided by the owner at 21:37:28, the three fields stay.** A parameter file states it in three
fields: the probability of the unemployment event, the income in it, and the distribution of the employed draw. What
was put to him:
- **If the three fields stay,** no parameter file's hash moves in this merge. The stage file's line for the income
  shock, a mixture, takes its probability, its point and its component's distribution from those three fields, as it
  does today.
- **If they become one field holding the mixture,** every parameter file's hash moves a second time, with a rerun;
  the ontology needs a parameterization of that mixture; and the adapters that read the three fields change.
- **Both sessions recommend keeping the three fields.** What the buffer-stock repository's session leaves to this
  merge is the stage files' spelling of the income shock, its point mass and the scaling of the employed draw. The
  scaling's constant is a derived parameter of the stage file, so no field is added to a parameter file for it.
  The assessment's sentence that no parameter file's hash moves in the second merge holds only if the fields stay.

### The proof of the second merge

- **Identity.** Bellman's forward record reports a declaration's tree with its numbers, and the core derives the
  identifier from that tree. Bellman's session's point, which this plan takes: Bellman would otherwise have to
  carry the ontology's table of identifiers, and the owner's word of 16:25:07 was about spellings. It is his to say
  if he wants Bellman to report the identifier itself.
  - **For the permanent shock** the derived identity equals the parameter file's.
  - **For the income shock,** with its three fields kept, it is not one comparison: the record gives the mixture's
    tree; the adapter takes the employed draw's part from under its scaling and compares that identity with the
    field's, and compares the weight, the point and the scaling's constant with the other two fields.
  - **The record's form** is for the owner and Bellman's maintainer to agree. The buffer-stock repository's session,
    which reads the record, asks three things, and Bellman's session carries them into its note: a tree of plain
    nested data, the head first and then the arguments, a shape the two agree on so that one function of the core
    reads it and the request files' tree alike, with neither defined by the other; the numbers as they stand at the
    calibration, each with its parameter's name beside it, as the record gives one family's today; and a bound that
    is none held as infinity in the record and written `null` only where the core writes JSON.
- **Supports** and **measures,** as in the fork's next draft.
- **The rerun:** every number equal to the run of record of the first merge.
- **Every suite's count,** and Bellman's own workflow.

### The merges, in the order the pins force

The fork's CI and the buffer-stock repository's environments install Bellman from its public repository, which
receives commits only by an export that its maintainer runs. So this merge is a sequence, proven beforehand:

1. Bellman's pull request merges.
2. The export, which publishes everything on Bellman's main that day.
3. The fork moves its pin to the new public commit, and merges.
4. The paper's stage files merge.
5. The buffer-stock repository moves its pins and its submodule, makes its run of record, and merges.

Before anything of Bellman's is public, Bellman's session runs the fork's tests against its own branch, and the
buffer-stock repository's session installs Bellman from a copy of that branch, in a scratch worktree only: the lock
files it commits name Bellman's public commit, after the export, and never a path. A public branch of Bellman ahead
of its main would need the owner's word and the maintainer's agreement.

### Afterward

Bellman reads every distribution the ontology spells, the rest of the six to ten working days its session gave for
the whole: every other distribution under the ontology's name; the multivariate forms; the discrete distributions
and the chains, with a spelling for the stationary distribution; the operations on other bases; supports and
conditions for every composite the ontology has sample points for; the pages.

## Beside the two merges, and after them

- **Other model repositories** that pin the core are in neither merge. Each moves to the text when it moves its pin.
- **The chain's repository,** which builds on Bellman, evaluated on 2026-12-04 at the owner's request: nothing in the
  first merge, since it reads no parameter file. In the second, a quarter of an hour if Bellman's buffer-stock
  application keeps its text, an hour if it is respelled. Its one break would come if Bellman stopped reading a
  mixture's bare number, since it copies that application byte for byte. Two fixes were passed on, on the owner's word
  of 14:22:53: Bellman keeps reading today's spellings beside the new ones, and the chain enforces its pin of Bellman.
- **Bellman's spellings migrate to the ontology's,** gently and persistently, by the owner's word of 14:22:53, with a
  nudge at every memorial here ([the memory](../memory/feedback_bellman-kept-in-step.md)).
- **HARK** is in neither merge. Its test of its classes reads eight of the ontology's identifiers, which keep their
  meaning.
- **The change to Bellman's rule for a call,** for named arguments and a call with no argument: a pull request of its
  own to Bellman, after the second merge, as the owner said at 18:13:07.
- **"Law" replaced by "distribution"** in the fork's existing names: a pull request of its own, later, as he said at
  16:11:45. The first merge rewrites `schemas/shock-laws.md` and its schema almost wholly; renaming the two files in
  the same step would save a second round of links, and is his to say.
- **The working group's repository and the tag** wait on his word that the fork has stabilized.

## What could change the plan

- **The maintainer's view of a spelling,** if it comes after the forms are frozen: the parameter files' text is
  rewritten and the core gains a version; no hash moves.
- **A number that moves in a rerun:** a defect. The merge stops until it is explained.
- **Bellman's size,** which its session cannot yet bound better than a factor of two.
- **The paper's repository's machine,** until its disk has room.

## Sizes

- **The fork's part of the first merge:** about a day of this session's work, in four sittings that each end at the
  owner's word. The yardsticks are this week's: the core's 0.3.0 went from his decision to its merge in under an
  hour on 2026-12-02, and draft 9 as first built was committed within a quarter of an hour of his word on
  2026-12-03. The core's reader is larger than either. The assessment's figure for the fork, four to six days with
  the three additions, was too cautious.
- **The buffer-stock repository's part:** its session sized the retaking at half an hour, the checker and the
  documents at half a day and the rerun at two and a half hours of machine time, and called the rest small or
  medium. This session reads the sum as one to two days.
- **Bellman's part of the first merge:** small, by its session's description: a patch of six files that exists, and
  one page to rewrite. It then waits on its maintainer's review.
- **The second merge, in Bellman,** by its session's account: half a day for the note; one to two days for what can
  be built before the maintainer has answered; three to five working days for the first cut once the design is
  settled; six to ten for the whole. Each could be off by a factor of two, and this plan puts no time on the
  maintainer's rulings.
- **The second merge, elsewhere,** by this session's guess and not those sessions': the fork's next draft, half a day
  to a day; the paper's two stage files, hours; the buffer-stock repository's followers and rerun, about a day.
