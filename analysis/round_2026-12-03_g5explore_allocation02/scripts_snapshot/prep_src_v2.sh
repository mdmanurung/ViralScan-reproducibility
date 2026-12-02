#!/bin/bash
#SBATCH -p all -c 2 --mem=4G -t 03:00:00 -J alloc02_prep
# EXPLORE (G5-EXPLORE-ALLOC-02): copy one source run to <ROUND>/src/<lib>/run_<run> and put the retained sorted BUS at
# output.bus (the package re-derives the sorted file from output.bus on rerun). Usage: sbatch --array=1-N prep_src.sh
# Task n reads line n+1 of preptasks.tsv: lib, rel, sample, run.
set -euo pipefail
BASE=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
ROUND=$BASE/data/runs/round_2026-12-03_g5explore_allocation02
read -r LIB REL SAMPLE RUN < <(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" $ROUND/scripts_snapshot/preptasks.tsv)
SRC=$BASE/data/runs/work/dsr_round2c/runs/$REL/run_$RUN
DST=$ROUND/src/$LIB/run_$RUN
[ -e "$DST" ] && { echo "exists: $DST"; exit 1; }
mkdir -p "$ROUND/src/$LIB"
cp -a "$SRC" "$DST"  # -a keeps mtimes: with cp -r a config newer than log/kb.done made Snakemake rerun kb_count (attempt 1)
cp "$DST/$SAMPLE/kb-python/output.resolved.sorted.bus" "$DST/$SAMPLE/kb-python/output.bus"
echo done $LIB $RUN
