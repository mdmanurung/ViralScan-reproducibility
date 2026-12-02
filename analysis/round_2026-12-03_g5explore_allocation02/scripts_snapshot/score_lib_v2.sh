#!/bin/bash
#SBATCH -p all -c 2 --mem=32G -t 02:00:00 -J alloc02_score
# EXPLORE (G5-EXPLORE-ALLOC-02): score one library with score_allocation_v2.py (worktree copy of the script at the PR head).
# Task n reads line n+1 of libs.tsv. SCRIPT_DIR is the worktree scripts/g5_explore folder.
set -euo pipefail
export PATH=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin:$PATH
BASE=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
ROUND=$BASE/data/runs/round_2026-12-03_g5explore_allocation02
read -r LIB REL SAMPLE < <(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" "$ROUND/scripts_snapshot/libs.tsv")
python "$SCRIPT_DIR/score_allocation_v2.py" --root "$ROUND/$LIB" --sample "$SAMPLE" \
  --truth "$BASE/data/runs/work/dsr_round2c/runs/$REL/plant/truth.tsv" \
  --extra-genomes NC_001664.4 --zero-missing-cells --score-dir "$ROUND/score/$LIB"
