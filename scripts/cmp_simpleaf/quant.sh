#!/usr/bin/env bash
# CMP-SIMPLEAF-01: simpleaf quant on one library against the cat42d simpleaf index.
# User choices 2026-11-26: --resolution parsimony-em, cell list --knee. Chemistry is the
# registry name matching ViralScan's `check chemistry` call; every other option is the simpleaf default.
# Usage: sbatch -p all --constraint=avx2 -c 16 --mem=64G -t 12:00:00 quant.sh ID CHEMISTRY R1 R2 INDEX OUTROOT   (INDEX = the simpleaf index --output dir)
set -euo pipefail
ID=$1; CHEM=$2; R1=$3; R2=$4; INDEX=$5; OUTROOT=$6
REPRO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
ENV=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/simpleaf/bin
export PATH=$ENV:$PATH ALEVIN_FRY_HOME=$REPRO/data/references/simpleaf_cat42d/af_home
THREADS=${SLURM_CPUS_PER_TASK:-16}
OUT=$OUTROOT/$ID
mkdir -p "$OUT"
simpleaf --version > "$OUT/versions.txt"; alevin-fry --version >> "$OUT/versions.txt"
/usr/bin/time -v simpleaf quant --index "$INDEX/index" -m "$INDEX/ref/t2g_3col.tsv" --reads1 "$R1" --reads2 "$R2" --chemistry "$CHEM" \
  --resolution parsimony-em --knee --threads "$THREADS" --output "$OUT/simpleaf" 2> "$OUT/time.log"
echo done
