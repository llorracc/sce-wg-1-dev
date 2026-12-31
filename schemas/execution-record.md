# Execution records

What every build of an environment and every run of a script writes, so that a result can be traced to the exact
state that produced it and reproduced from it. The format is [`execution-record.schema.json`](../core/wg1core/schemas/execution-record.schema.json), in the core's package,
the core every project shares, with a project's own fields under an `extensions` object keyed by namespace;
[`runs.registry.schema.json`](../core/wg1core/schemas/runs.registry.schema.json) is the pattern of a canonical model repository's entry, the
core with that repository's fields under its namespace. The core is drafted here for REMARK, the econ-ark standard for
reproducible projects, whose tool is to write records in this format for any cataloged repository.

## Two kinds of record

A **build** record is written once per environment built or created: the repository and commit, the environment's
specification and its hash, the image's name and identifier when the environment is an image, the machine, the
conditions, the start, end and duration of the build, and how it ended.

An **execution** record is written once per script run in one environment, and refers to its build by the image's
identifier when the run was in a container: the recorder that wrote it, the run it belongs to when a tool runs many
scripts at once, the repository and commit, the script and its arguments, the environment, the image, the machine, the
conditions, the start, end and duration, the outcome, and the extensions.

## What the fields mean

- **The repository's state.** The remote, normalized to the https form the catalog names; the commit; whether the
  working tree was dirty, which means that `git status --porcelain` printed anything, tracked changes or untracked
  files that are not ignored; and when it was, the tree of the working tree as it stood, written through a temporary
  index that both git commands read, so that the real index is neither read nor touched. A finding is not made from
  a dirty run, but the record says exactly what ran. A clone whose origin is a local path has no remote a record can
  name, and the runner refuses it before anything runs.
- **The environment's hash** is taken over what git records under the environment's directory in the tree that ran,
  the commit's tree when clean and the working tree's when dirty, listed with `git ls-tree`, never from the index or
  the files on disk, since the index can hold staged blobs and the bytes on disk can differ from a blob under
  line-ending conversion, filters or large-file storage. Each blob is hashed alone; then a sorted listing of type,
  mode, hash and path is hashed, so that two specifications compare file by file. It identifies the specification, not
  the result: builds are not bit-reproducible, and a REMARK's image depends on its whole checkout. The image's
  identifier is the image's identity.
- **The machine** is the host's facts alone: the processor, its logical cores, the memory, the operating system and
  kernel, and the container runtime, or none for a run on the host; and, when a continuous-integration service ran
  it, the run itself under `ci`: the provider, the run's identifier and the address of the attempt, which is what
  ties a record registered from such a run back to it, the runner's host name being a throwaway. **The conditions**
  are what the run was set and
  limited to: the thread variables actually set, whether a just-in-time compiler's cache was cold, so that the duration
  includes compilation, and the caps on processors, memory, wall time and network.
- **The stamps** are RFC 3339 with an offset, and the **duration** comes from a monotonic clock around the build or the
  script alone. A duration is read with the machine and the conditions beside it, never alone and never as a ranking.
- **How it ended** is kept apart from the exit code: an exit of its own, the wall cap, the memory cap, which the
  container runtime reports, or another signal, since an exit code of 137 alone cannot tell the last three apart. A
  signal is recorded by its name, `SIGKILL`; records before 2026-11-14 give its number, `signal 9`, and a reader
  accepts either. The runtime does not always report a kill by the memory cap, so a `SIGKILL` under a memory cap may
  be one that went unreported.
- **The outputs** are the files the project names, each with its hash, so that a later run is compared file by file,
  relative to the output directory the record names.
- **Formats are patterns.** Timestamps and remotes are checked by regular expressions rather than format assertions,
  which a validator silently skips when it cannot check them. A record may name its own schema.

## A model repository's fields

Under the namespace `sce-wg-1`: the experiment and its hash, the toolkit, its kind as an entry, exact or numerical,
and, when it has several ways of solving the same member, the mode, the adapter's path and the hash of its code, the
member with its canonical hash and its file's
hash, the request file's hash, the level, the settings', methods' and results files' hashes, the toolkit's version, the
verification's verdict with its problems, the comparison with the reference as a status of computed or not run with
the reference file's hash, the report's path and the largest distance with the reference's error beside it, never a
verdict, and the version of the core that gated the run. A run's records are registered in the model repository's registry, one file per job and one per
build, and one validation covers the folder, since the model's schema dispatches on the record's kind.

A job of an adapter on the contract's second form has two records, one for each of its steps, and `step` says which:
- **its solve,** `<toolkit>_<member>_<level>.json`: the adapter in the toolkit's environment or container, with the
  hash of the suggestions it was given and of the solution file it wrote, and no results file, verdict or comparison;
- **its measure,** `<toolkit>_<member>_<level>_measure.json`: the model's bench on the host, in the harness's
  environment and outside any container, its inputs (the solve's files and the bench's settings at the level) with
  their hashes, its bench (the script, the hash of its code and the hash of its settings), the results file's hash,
  and the verdict and the comparison, which belong to the record that carries the results file.

A job of an adapter on the first form has one record, as before, which states no step. Draft 9 of the registry schema
adds these fields; a record of draft 8 is unchanged under it but for its `$schema`, and the core holds draft 8 among
its earlier drafts.

## The runs of record and the status table

The registry holds every run that was registered, and a later run does not make an earlier one disappear. Which run
is the measurement for an experiment, a toolkit and, where a toolkit has several, a mode of solution, the repository
says in one committed file, `runs-of-record.yaml` in the registry folder: a list under `runs_of_record` whose entries
each name an experiment, a toolkit, a mode where there is one, and the run's folder. The file designates and states
nothing else. What a run of record established is read from its records, never kept a second time by hand.

The core's reader ([`status.py`](../core/wg1core/status.py), the `wg1core status` command) reads that file and the
records it names and runs nothing. For each experiment and toolkit it reports the run of record with the
repository's commit, the toolkit's version, the members and levels covered, the verification's verdicts and the
largest distance from the reference at each level with the reference's error beside it; and it notes what a reader
should weigh: a run from a dirty tree, a job that did not end cleanly, an environment that states no Python version
or states one that did not run (from the interpreter each record names, since 2026-11-29), an experiment whose hash
is no longer the run's, a newer run in the registry, a toolkit with no run of record. Each record is checked against the draft of the
schema it names: the core keeps every earlier draft a published core wrote beside its own, so a record of a run made
under one is valid or invalid under it. A record naming a draft the core does not hold is reported as unchecked. It
reports no duration, and nothing that scores or ranks.

Since the core's 0.37.0 the reader also takes the experiments that a repository keeps in folders of their own,
`experiments/<experiment>/`, whose runs have the third contract's record, described below. The experiment's file,
`experiment.yml`, lists the runs, and each is stored once, so none is designated. For each it reports the toolkit that
solved it and the one that simulated it, the repository's commit, what the record says of the check against the theory,
and whether the run still stands: its files are those the record names, its adapters and executors are as they were, it
is what the experiment's file says, and it converged, by its record. It computes nothing.

REMARK's catalog shows the same report. Its status table has a row for every cataloged repository, read at its tag
by a reader chosen by the kind of unit the repository declares in its `REMARK.md`; a canonical model's repository
declares `kind: canonical-model`, and the core's reader is the one REMARK finds for that kind.

## The record of a run of a trellis folder

A run of a trellis folder is the core's third contract. `wg1core trellis-solve` (since the core's 0.9.0) solves the
trellis, and `wg1core trellis-simulate` (since 0.12.0) simulates it from a stored solution. Since 0.13.0 a run has the
three steps of Bellman's working proposal of 22 December 2026, each in a container of its own:

- an **adapter,** a program kept in the folder, translates the model for a routine of one toolkit. It attaches to the
  trellis everything the routine is given, the model in the toolkit's own language among it, and writes the result,
  `problem.json`;
- the **check:** Bellman's package reads the trellis folder again and holds that file to its own statement of it, byte
  for byte, so that an adapter attaches what it sees fit and changes nothing else;
- an **executor,** a program kept in the folder, computes what the file says, by the toolkit's routine or by numerical
  code of its own, and writes the results and its report.

A step that fails is the last. Each command writes one file, `record.yml`, in the run's folder, under one schema for
both, [`trellis-record.schema.json`](../core/wg1core/schemas/trellis-record.schema.json). The form is provisional, with
the working proposal it serves.

At the record's top, under `extensions.trellis`, stands what Bellman's reader holds a run by:

- what the run is: its `kind`, `solution` or `simulation`, its `name`, the `parameterization`, the `toolkit`, the names
  of the copies of the `adapter` and of the `executor`, and in a simulation the name of the stored `solution` it started
  from;
- two identities, which the package computed and the command copies from `problem.json`: `problem_sha256`, the model's
  under the parameterization, and `settingized_sha256`, the run's **identifier,** which covers the model, everything the
  adapter attached, the adapter's files and its prompt;
- `check`, the parts of `problem.json` that differ from the package's own statement: none, or the executor is not
  started;
- `convergence`, in a solution's record and only where a test of a stationary period was asked: the test and the package's
  answer. The command asks the test that the trellis folder keeps, `stationary-period.yml`, or the one `--convergence`
  names. A test is a question asked of a stored solution and no setting, so neither the identifier nor
  the run's key covers it. Where the package refuses the test its words stand in the answer's place, and the command
  exits nonzero; a stored solution that is not converged by the test is an answer, and no failure of the run;
- `theory`, since the schema's draft 5 and only where the trellis folder asks, by its file `theory-check.yml`, that its runs
  be held to the theory ([the check's document](theory-check.md)). It is asked once the package has read the run back and
  counts it. The entry holds what the file asks, the program that answered with its version, the verdict (`holds`, `fails` or
  `not judged`), by how much each equation of the stage is missed, the lines that fail or could not be judged, and in a
  solution's record how far its consumption is from the true one, on which no verdict rests. It too is a question and no setting, which neither the
  identifier nor the run's key covers. A run that fails is an answer, and no failure of the run. Where the check refuses the
  run its reason stands in the verdict's place, and the command exits nonzero. The whole answer is beside the record in
  `theory.yml`, which no digest covers, since the check can be asked again at any time;
- `digests`, the SHA-256 of each file of the run, in one block: each file of the two programs, as it stood before
  anything was built; `problem.json`; under `results`, each file the executor wrote; and in a simulation the
  `solution.json` of the stored solution it started from. The trellis file and the stage files have no entry, since the
  problem's hash covers them, so a parameterization added to the trellis file ends the count of no run. Nor has the
  prompt, which stands in the adapter's own `adapter.yml`.

No step repeats these hashes, except that its outcome lists its outputs, as every execution record does. Beside the block
stand the run's key, the build record of each image, and the execution record of each step, `adapter`, `check` and
`executor`. Each is an execution record of the core's form above, valid under the core's schema taken alone. The two
programs' steps say under their own `extensions.trellis` which program it was: its folder with its hash, its command, its
toolkit and its method in words. The adapter's adds the executor it was made for, and the executor's its routine, its
report whole and, in a simulation, the run's key in the stored solution's own record.

Each image is built from what git records of its folder in the tree its build record names, so that what was built is what
the record names, and no file git ignores is in it. Its name in the record is of its own ID, and no later build moves it.

Bellman's code is named by its content, in the build record of its package's image, and never by the remote of the
checkout the command was given: the tree of the package that was built, its version, the checkout's commit and state, and
a public repository only where the command was told one, unchecked.

The run's key is the canonical hash of the identifier, the hash of the executor's folder, the executor's image ID and,
for a simulation, the hash of the stored solution's file. So two runs with one key were given the same model, the same
settings and the same programs. A run whose executor was not started has no key: the adapter failed or changed what it
may not, or the stored solution's record gave another problem's hash than the package had just stated, or none.

A run with another value of a setting is a run of a copy of the adapter, under a name of its own, in which that value is
changed. No prompt and no AI is needed for it, and it has an identifier of its own.

After the executor the command asks Bellman's package to read the run back, as a status does, and exits nonzero where
the package does not count it.

## The statuses of a trellis folder

A status is read from what a trellis folder holds, and nobody sets one: not a run's record, an executor's report or a
person. The rule is Bellman's, in the working proposal's section on statuses. `solvable`, `settingized`, `solved`,
`simulable` and `simulated` are said of a trellis under one of its parameterizations, the furthest it has reached, and
`converged` is said of a period.

`wg1core trellis-status` (since the core's 0.10.0) prints them for the trellis folders it is given. It applies no part of
the rule. It asks Bellman's own function, `bellman.trellis.trellis_status`, in the image of its package: once for
each parameterization the trellis file holds, and once for each stored run, on a view of the folder that holds that run
alone, under the parameterization its record names. So the table gives a status for each trellis under each
parameterization, with the stored run it rests on, and says of each stored run whether the trellis is solved, or
simulated, by it. A simulation is asked about beside every stored solution, since it starts from one. Whether a period is
converged is answered by the test the trellis folder keeps, `stationary-period.yml`, or by the one `--convergence` gives for
all of them, and where there is neither, by the test each run's record holds. The table names the package that answered by
its version, its tree and the checkout's commit.

Beside these answers stands what each run's record says: the adapter, the executor, the toolkit, the identifier, the
repository's commit, when the run started and whether the record is valid under the draft of the schema it names. A record
in another form is reported as unchecked, never as invalid. It says too what came of the check against the theory, or that
none was asked. "Solved" does not mean right, and that check is where a reader can look for more; its verdict changes no
status.

A run in the form above counts only where its files are the ones its record names and the package, reading the folder
again, gets its `problem.json` byte for byte. That is Bellman's rule, and what differs is among the reasons it gives. A
run in the proposal's earlier form, of 19 December 2026, it holds against the trellis by the problem's hash and the
parameterization's name alone, so there a results file changed after the run would pass. The command therefore holds a
run's files against its record's `digests` itself, in either form and whoever wrote the record. As in the status table
above, a problem is kept apart from a note. A trellis file the package does not read, results without a record, a record
that does not validate and a file that is not the one its record names, the stored solution a simulation started from
among them, are problems, and the command exits nonzero on them. Why the trellis is not solved by a run, a step that did
not end cleanly, a run from a tree with uncommitted changes, and an adapter or an executor changed since the run are
notes. Nothing in the table is a score, a rank or a duration.
