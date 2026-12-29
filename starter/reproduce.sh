#!/bin/bash
# Makes every run of the experiment again in a new folder, and fails unless each holds and its numbers come out as they are stored.
#   ./reproduce.sh <a checkout of Bellman> [the folder for the new runs]
set -euo pipefail
bellman=$(realpath "${1:?give a checkout of Bellman}")
again=${2:-$(mktemp -d)}
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1      # the core's own solutions take as long on one thread as on many
uv run wg1core trellis-experiment experiment.yml --bellman "$bellman" --again "$again"
