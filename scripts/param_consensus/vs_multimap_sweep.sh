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
# Needs PIN (pinned viralscan src) in the environment; PY overrides the interpreter. A failed method is recorded in
# timing.tsv and failed.txt, the loop goes on, and the job exits 1 at the end.
# Copy this file before submitting.
set -euo pipefail
RUN=$1; OUTROOT=$2; shift 2
METHODS=${*:-"equal host-conservative unique-weighted sibling-weighted em-global em-cell em-cell-af host-conservative-em-cell-af"}  # canonical names, package defaults.py
case "$OUTROOT" in *round_2026-11-26_*|*round_2026-11-27_bc1_chemfix*) echo "refusing a finished run root: $OUTROOT" >&2; exit 2;; esac
# pinned interpreter: no bare `python`, PIN (the pinned viralscan src) must be set
PY=${PY:-/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin/python}
: "${PIN:?PIN (path to the pinned viralscan src) required}"
[ -x "$PY" ] || { echo "PY not executable: $PY" >&2; exit 2; }
export PY PIN PATH="$(dirname "$PY"):$PATH" PYTHONPATH="$PIN${PYTHONPATH:+:$PYTHONPATH}"
mkdir -p "$OUTROOT"
FAILED=0
printf 'method\tkind\texit\tseconds\n' > "$OUTROOT/timing.tsv"
CORES=${SLURM_CPUS_PER_TASK:-8}
for M in $METHODS; do
  [ -d "$OUTROOT/$M" ] && { echo "skip $M: exists"; continue; }
  t0=$(date +%s)
  rc=0
  "$PY" -m viralscan rerun multimap --run-dir "$RUN" -o "$OUTROOT/$M" --multimap-method "$M" --cores "$CORES" > "$OUTROOT/$M.log" 2>&1 || rc=$?
  printf '%s\tlayers\t%s\t%s\n' "$M" "$rc" "$(( $(date +%s) - t0 ))" >> "$OUTROOT/timing.tsv"
  [ "$rc" -eq 0 ] || { echo "FAILED $M (exit $rc)" | tee -a "$OUTROOT/failed.txt" >&2; FAILED=1; }
done
# one full rerun for the molecule export (candidate sets are method independent)
if [ ! -d "$OUTROOT/molecule_export" ]; then
  t0=$(date +%s)
  rc=0
  "$PY" -m viralscan rerun multimap --run-dir "$RUN" -o "$OUTROOT/molecule_export" --multimap-method em-cell \
    --multimap-molecule-assignments --cores "$CORES" > "$OUTROOT/molecule_export.log" 2>&1 || rc=$?
  printf 'em-cell\tmolecule_export\t%s\t%s\n' "$rc" "$(( $(date +%s) - t0 ))" >> "$OUTROOT/timing.tsv"
  [ "$rc" -eq 0 ] || { echo "FAILED molecule_export (exit $rc)" | tee -a "$OUTROOT/failed.txt" >&2; FAILED=1; }
fi
[ "$FAILED" -eq 0 ] || { echo "some methods failed: see $OUTROOT/failed.txt" >&2; exit 1; }
echo done
