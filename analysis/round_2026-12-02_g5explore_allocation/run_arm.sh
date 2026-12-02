#!/bin/bash
# EXPLORE (G5-EXPLORE-ALLOC-01): one allocation-method rerun. Usage: run_arm.sh <run: planted|unplanted> <arm> [parsimony]
set -euo pipefail
export PATH=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin:$PATH
export PYTHONPATH=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/pinned_snapshots/vs_pinned/6b6ede32/src
RUN=$1; ARM=$2; AF=${3:-}
mkdir -p /exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-12-02_g5explore_allocation/work; cd /exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-12-02_g5explore_allocation/work
TAG=$ARM${AF:+_$AF}
EXTRA=""; [ -n "$AF" ] && EXTRA="--multimap-af-resolution $AF"
/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin/python -m viralscan rerun multimap --run-dir /exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-12-02_g5explore_allocation/src/run_$RUN -o /exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-12-02_g5explore_allocation/$RUN/$TAG --multimap-method $ARM $EXTRA --cores 8
