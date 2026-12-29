#!/bin/bash
# Makes every run of an experiment again in a new folder, and fails unless each holds and its numbers come out as they are stored.
#   ./reproduce.sh experiments/<name> <a checkout of Bellman> [the folder for the new runs]
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1      # the core's own solutions take as long on one thread as on many
uv run wg1core trellis-experiment "${1:?name an experiment, as experiments/<name>}" --bellman "${2:?give a checkout of Bellman}" --again "${3:-$(mktemp -d)}"
