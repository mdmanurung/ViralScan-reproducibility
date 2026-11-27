#!/usr/bin/env bash
# PARAM-CONSENSUS-01 (explore / development): ViralScan rerun multimap on an existing run, into NEW dirs only.
# Two kinds of rerun (feasibility review):
#  1. count layers, one rerun per method not yet present (fast path for non-EM methods swaps an h5ad layer);
#  2. ONE full rerun with --multimap-molecule-assignments, which forces the full multimap pass (menu.py:436) and
#     writes molecule_assignments.tsv.gz for the selected method only. The candidate gene set is method
#     independent, so one export per library is enough for family F1. Budget about an hour or more per library:
#     time it on EBV first. Each rerun copies the run; check `du` of the source before starting.
# Usage: sbatch -p all -c 8 --mem=32G -t 12:00:00 vs_multimap_sweep.sh RUN_DIR OUTROOT [METHODS...]
#   RUN_DIR   .../round_2026-11-26_b1_functional_r2/<ID>/run   (read only)
#   OUTROOT   new dir under data/runs/round_2026-11-27_param_grid/<lib>/vs
# Method names are the canonical MULTIMAP_METHODS of package defaults.py. Skip methods whose posthoc_rerun_multimap* dir already exists (em-cell, em-global, em-cell-af on the b1 libraries) by passing only the missing ones.
# Copy this file before submitting.
set -uo pipefail
RUN=$1; OUTROOT=$2; shift 2
METHODS=${*:-"equal host-conservative unique-weighted sibling-weighted em-global em-cell em-cell-af"}  # canonical names, package defaults.py
case "$OUTROOT" in *round_2026-11-26_*|*round_2026-11-27_bc1_chemfix*) echo "refusing a finished run root: $OUTROOT" >&2; exit 2;; esac
mkdir -p "$OUTROOT"
printf 'method\tkind\texit\tseconds\n' > "$OUTROOT/timing.tsv"
CORES=${SLURM_CPUS_PER_TASK:-8}
for M in $METHODS; do
  [ -d "$OUTROOT/$M" ] && { echo "skip $M: exists"; continue; }
  t0=$(date +%s)
  python -m viralscan rerun multimap --run-dir "$RUN" -o "$OUTROOT/$M" --multimap-method "$M" --cores "$CORES" > "$OUTROOT/$M.log" 2>&1
  printf '%s\tlayers\t%s\t%s\n' "$M" "$?" "$(( $(date +%s) - t0 ))" >> "$OUTROOT/timing.tsv"
done
# one full rerun for the molecule export (candidate sets are method independent)
if [ ! -d "$OUTROOT/molecule_export" ]; then
  t0=$(date +%s)
  python -m viralscan rerun multimap --run-dir "$RUN" -o "$OUTROOT/molecule_export" --multimap-method em-cell \
    --multimap-molecule-assignments --cores "$CORES" > "$OUTROOT/molecule_export.log" 2>&1
  printf 'em-cell\tmolecule_export\t%s\t%s\n' "$?" "$(( $(date +%s) - t0 ))" >> "$OUTROOT/timing.tsv"
fi
echo done
