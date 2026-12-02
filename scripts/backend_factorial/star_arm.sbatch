#!/bin/bash
# Usage: sbatch [--dependency=...] -J cmp_<arm>_<lib> -o <slurm log> star_arm.sbatch <LIB> <ARM>
#SBATCH -c 16
#SBATCH --mem=64G
#SBATCH -t 24:00:00
set -euo pipefail
R=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data
PY=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin/python
export PATH=$(dirname $PY):$PATH
export PYTHONPATH=$R/pinned_snapshots/vs_pinned/af8cb98/src
HERE=${STAR_ARM_DIR:?export STAR_ARM_DIR=<dir holding star_arm.py> before sbatch}
$PY "$HERE/star_arm.py" --lib "$1" --arm "$2" --threads 16 --job-id "$SLURM_JOB_ID"
