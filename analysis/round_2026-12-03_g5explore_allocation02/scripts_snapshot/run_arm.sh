#!/bin/bash
#SBATCH -p all -c 8 --mem=16G -t 04:00:00 -J alloc02
# EXPLORE (G5-EXPLORE-ALLOC-02): one allocation-method rerun, package 6b6ede32, as run_arm.sh of ALLOC-01.
# Usage: sbatch --array=1-N run_arm.sh ; task n reads line n+1 of arm tasks.tsv: lib, rel, sample, run, arm, af
# (af is `parsimony` or `-`). Smoke jobs use smoke_tasks.tsv via TASKS=smoke_tasks.tsv.
set -euo pipefail
export PATH=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin:$PATH
BASE=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
export PYTHONPATH=$BASE/data/pinned_snapshots/vs_pinned/6b6ede32/src
ROUND=$BASE/data/runs/round_2026-12-03_g5explore_allocation02
read -r LIB REL SAMPLE RUN ARM AF < <(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" "$ROUND/scripts_snapshot/${TASKS:-tasks.tsv}")
TAG=$ARM; EXTRA=""
if [ "$AF" != "-" ]; then TAG=${ARM}_$AF; EXTRA="--multimap-af-resolution $AF"; fi
mkdir -p "$ROUND/work/$LIB"; cd "$ROUND/work/$LIB"
python -m viralscan rerun multimap --run-dir "$ROUND/src/$LIB/run_$RUN" -o "$ROUND/$LIB/$RUN/$TAG" \
  --multimap-method "$ARM" $EXTRA --cores 8
