#!/usr/bin/env bash
# PARAM-CONSENSUS-01 (explore / development): print (default) or run the sbatch commands, one slice at a time.
# Nothing is submitted unless SUBMIT=1. Every job runs a COPY of its script made under $GRID/_jobs/<stamp>/ (bash reads a
# running script lazily), outputs go under data/runs/round_2026-11-27_param_grid/ and never into a finished run dir.
# Partition `all`: partition `medium` maps to QOS restrictmedium (cpu=4, mem=8G), so jobs above 4 CPUs avoid it.
# Start with slice1 and measure with sacct before anything else; the user already has queued xs07 arrays, so no array
# concurrency cap above %2 until those are accounted for.
# Usage: bash submit_all.sh slice1|slice2|slice3|smoke
#   slice1  EBV only: alevin-fry sweep on the existing map + ViralScan method sweep and molecule export   (no simulator)
#   slice2  HHV-6B and KSHV, same two jobs
#   slice3  spliced-only index build, then its map+quant on EBV (reuses cmp_simpleaf/quant.sh)
#   sim     J2-J5 for one scenario (needs SCENARIO json, VIRUS, SEED); run only after the smoke figure was opened
#   smoke   J0: 200-cell simulation + acceptance figure (needs SEED)
set -euo pipefail
STAGE=${1:?slice1|slice2|slice3|smoke}
HERE=$(dirname "$(readlink -f "$0")")
REPRO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
GRID=$REPRO/data/runs/round_2026-11-27_param_grid
STAMP=$(date +%Y%m%d_%H%M%S)
JOBS=$GRID/_jobs/$STAMP
B1=$REPRO/data/runs/round_2026-11-26_b1_functional_r2
CMP=$REPRO/data/runs/round_2026-11-26_cmp_simpleaf
IDX=$REPRO/data/references/simpleaf_cat42d/build/index
run() {  # print the command; run it only when SUBMIT=1
  echo "$*"
  if [ "${SUBMIT:-0}" = 1 ]; then eval "$*"; fi
}
if [ "${SUBMIT:-0}" = 1 ]; then mkdir -p "$JOBS"; cp "$HERE"/*.sh "$HERE"/*.py "$HERE"/*.tsv "$JOBS"/; fi
J=$JOBS   # the copies; in a dry run the path is printed only
lib() {   # lib ID : the two cheap jobs for one real library
  local ID=$1
  run "sbatch -o $J/%x_%j.out -p all -c 8 --mem=32G -t 06:00:00 --constraint=avx2 -J af_sweep_$ID $J/af_sweep.sh $CMP/$ID/simpleaf/af_quant $GRID/$ID/spliced_intronic $IDX/ref/t2g_3col.tsv"
  run "sbatch -o $J/%x_%j.out -p all -c 8 --mem=32G -t 12:00:00 -J vs_sweep_$ID $J/vs_multimap_sweep.sh $B1/$ID/run $GRID/$ID/vs equal host-conservative unique-weighted sibling-weighted"
}
case $STAGE in
  slice1) lib SRR12682296 ;;
  slice2) lib SRR20710641; lib GSM5725695 ;;
  slice3)
    run "sbatch -o $J/%x_%j.out -p all -c 16 --mem=64G -t 12:00:00 --constraint=avx2 -J idx_spliced $J/build_index_spliced_only.sh $REPRO/data/references/simpleaf_cat42d/build_spliced_only"
    echo "# once the index exists, per library (header of cmp_simpleaf/quant.sh gives the shape; copy it first, it takes INDEX = the --output dir):"
    echo "# sbatch -p all --constraint=avx2 -c 16 --mem=64G -t 12:00:00 <copy of $HERE/../cmp_simpleaf/quant.sh> ID CHEM R1 R2 $REPRO/data/references/simpleaf_cat42d/build_spliced_only $GRID/spliced_only" ;;
  sim) : "${SCENARIO:?SCENARIO json required}"; : "${VIRUS:?VIRUS name for the evidence step required}"
    run "sbatch -o $J/%x_%j.out -p all -c 16 --mem=48G -t 24:00:00 --constraint=avx2 -J sim_lib --export=ALL,JOBDIR=$J $J/sim_library_pipeline.sh $SCENARIO $GRID/sim_$(basename "$SCENARIO" .json) $VIRUS" ;;
  smoke) : "${SEED:?SEED required}"; run "SEED=$SEED JOBDIR=$J sbatch -o $J/%x_%j.out -p short -c 4 --mem=16G -t 00:30:00 --export=ALL -J sim_smoke $J/sim_smoke.sh" ;;
  *) echo "unknown stage $STAGE" >&2; exit 2 ;;
esac
