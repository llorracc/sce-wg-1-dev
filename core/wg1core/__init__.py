"""The core of SCE Working Group 1's apparatus: what every canonical model's repository shares.

- `runner`: runs every toolkit on an experiment through its adapter, on the host or under the container contract,
  verifies the results and registers the records; the `wg1core` command.
- `records`: the execution and build records of the run registry, read from git, the machine and the job.
- `canonical`: the strict YAML subset of the parameter, request and experiment files, and their canonical
  serialization and hash.
- `distributions`: a distribution as a parameter file writes it, text in the format of the ontology of probability
  distributions: the reader, what a text states, the hash that identifies a parameterized model, and a request file's block.
- `laws`: the shock laws a parameter file states, with their moments in closed form.
- `experiment`: experiment files, and what their validator cannot say about them.
- `metrics`: the distance between two files' numbers: the core's three metrics by name, and those an experiment
  defines, a pointwise distance with an aggregate or a function of the model's repository.
- `comparator`: the experiment's checks evaluated on a run, and every job's distance from its member's reference.
- `status`: what a model repository holds, read without running anything: its runs of record with what their records
  say, and the runs of its experiments in folders of their own, with whether each still stands; the reader REMARK's
  status table finds for the kind `canonical-model`, and the `wg1core status` command.
- `trellis`: one run of a trellis folder, the third contract, which solves the trellis or simulates it from a stored
  solution: an adapter, the check of what it attached, and an executor, each in a container of its own, and the run's
  record; the `wg1core trellis-solve` and `wg1core trellis-simulate` commands.
- `trellis_status`: the statuses of trellis folders, as Bellman's package reads them from what the folders hold, and
  what the records of their stored runs say; the `wg1core trellis-status` command. `trellis_questions` is the script
  that asks the package, here and after a run, in its image.
- `trellis_theory`: a stored solution of a buffer-stock model held to what the theory says of every correct one, to the
  stage's equations, and to the true solution; the `wg1core trellis-theory` command. `trellis_persistent` is the same for a
  household with persistent income, whose run puts a chain in the place of an AR(1), and `trellis_perfect_foresight` for one with
  perfect foresight, whose true solution is known exactly. Of a stored simulation, `trellis_sample` asks whether its agents are a
  sample of those who follow the solution, and `trellis_histogram`, or `trellis_population` where income is persistent, whether a
  population that was computed is theirs.
- `buffer_stock`: a stationary buffer-stock problem, what the theory computes from its parameters and distributions
  alone, and a computed solution with a proved bound on its distance from the true one; and `persistent_income`, the same
  for a household whose income follows a chain, or an AR(1) itself, with the two chains commonly used for one.
- `accuracy`: a trial: the Euler-equation error of a consumption function at points that are the same for every toolkit, for
  any model that says what can follow a choice; and `trellis_accuracy`, stored solutions side by side by it, the
  `wg1core trellis-accuracy` command.
- `trellis_experiment`: a trial: an experiment's table of runs, each with the adapters by which it solves and simulates, made where
  they are missing, held to the theory and set side by side, for any model; the `wg1core trellis-experiment` command. `trellis_kept` is
  what brings its runs back, a copy of each executor as it ran and a Dockerfile, which an experiment keeps beside them. `trellis_answers`
  says whether two toolkits' runs give the same answer, by one number that the model gives a meaning: the assets that a household
  expects to keep, or what its population holds on average, which `population` finds. Where the true solution is known exactly it
  sets each run beside that. `stage_lines` solves a household's problem from the lines of its own stage, a reference that no
  toolkit made.
- `schemas/`: the validators of an experiment file, of an execution record, of a model repository's registry entry,
  and of the record of a run of a trellis folder.
"""

VERSION = "0.38.0"


def identity() -> dict:
    """The core's name, version and, when it was installed from git, the commit it was installed from, read from the
    installation's direct_url.json (PEP 610); the version alone does not identify a development commit."""
    out = {"name": "wg1core", "version": VERSION}
    try:
        import json
        from importlib import metadata
        text = metadata.distribution("wg1-core").read_text("direct_url.json")
        commit = (json.loads(text).get("vcs_info") or {}).get("commit_id") if text else None
        if commit:
            out["commit"] = commit
    except Exception:  # not installed as a distribution, or no direct_url.json: the version stands alone
        pass
    return out
