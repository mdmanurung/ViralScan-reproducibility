#!/usr/bin/env bash
# PARAM-CONSENSUS-01 (explore / development): resolution x small-thresh sweep on a finished simpleaf map.
# Reuses map.collated.rad, permit_map.bin etc. of a finished af_quant dir READ-ONLY: they are symlinked into a new
# input dir, so `alevin-fry quant` (which writes into -o) never touches the finished run. Cell list = the finished
# run's --knee permit list (an INHERITED choice, confirm). Self-check: parsimony-em, small-thresh 100 (the
# alevin-fry default) must reproduce the finished run's per-cell counts; a diff is written to selfcheck.txt.
# Usage: sbatch -p all -c 8 --mem=32G -t 06:00:00 af_sweep.sh AF_QUANT_DIR OUTDIR T2G3COL
#   AF_QUANT_DIR  e.g. .../round_2026-11-26_cmp_simpleaf/SRR12682296/simpleaf/af_quant (read only)
#   OUTDIR        new dir under data/runs/round_2026-11-27_param_grid/<lib>/<index>/
#   T2G3COL       the index's ref/t2g_3col.tsv
# Gene-level resolutions (parsimony-gene*) may give no usable molecule dump: they are scored on counts only.
set -euo pipefail
# pinned interpreter: no bare `python`, PIN (the pinned viralscan src) must be set
PY=${PY:-/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin/python}
: "${PIN:?PIN (path to the pinned viralscan src) required}"
[ -x "$PY" ] || { echo "PY not executable: $PY" >&2; exit 2; }
export PY PIN PATH="$(dirname "$PY"):$PATH" PYTHONPATH="$PIN${PYTHONPATH:+:$PYTHONPATH}"
IN=$1; OUT=$2; T2G=$3
case "$OUT" in *round_2026-11-26_*|*round_2026-11-27_bc1_chemfix*) echo "refusing a finished run root: $OUT" >&2; exit 2;; esac
[ -e "$OUT" ] && [ -n "$(ls -A "$OUT" 2>/dev/null)" ] && { echo "run dir exists: $OUT" >&2; exit 2; }
REPRO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
ENV=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/simpleaf/bin
export PATH=$ENV:$PATH ALEVIN_FRY_HOME=$REPRO/data/references/simpleaf_cat42d/af_home
THREADS=${SLURM_CPUS_PER_TASK:-8}
mkdir -p "$OUT/ro_input" "$OUT/quant"
for f in "$IN"/*; do [ -f "$f" ] && ln -s "$(readlink -f "$f")" "$OUT/ro_input/$(basename "$f")"; done
rm -f "$OUT/ro_input/quant.json"   # the finished run's quant.json is the baseline, not an input
cp "$IN/quant.json" "$OUT/baseline_quant.json"
alevin-fry --version > "$OUT/versions.txt"
printf 'resolution\tsmall_thresh\tseconds\tmax_rss_kb\n' > "$OUT/timing.tsv"
for RES in cr-like cr-like-em parsimony parsimony-em parsimony-gene parsimony-gene-em; do
  for ST in 100 0; do
    D=$OUT/quant/${RES}_st${ST}
    /usr/bin/time -f "%e\t%M" -o "$D.time" alevin-fry quant -i "$OUT/ro_input" -o "$D" -t "$THREADS" -m "$T2G" \
      -r "$RES" --small-thresh "$ST" --dump-molecules --use-mtx > "$D.log" 2>&1 || { echo "FAILED $RES st$ST" >> "$OUT/failed.txt"; continue; }
    printf '%s\t%s\t%s\n' "$RES" "$ST" "$(cat "$D.time")" >> "$OUT/timing.tsv"
  done
done
# self-check against the finished parsimony-em run (small-thresh 100 = the alevin-fry default it used)
"$PY" - "$IN" "$OUT" <<'PY' > "$OUT/selfcheck.txt" 2>&1
import json, sys
a = json.load(open(f"{sys.argv[1]}/quant.json")); b = json.load(open(f"{sys.argv[2]}/quant/parsimony-em_st100/quant.json"))
for k in ("num_quantified_cells", "num_genes"):
    print(k, a.get(k), b.get(k), "OK" if a.get(k) == b.get(k) else "DIFF")
PY
[ ! -s "$OUT/failed.txt" ] || { echo "some alevin-fry runs failed: see $OUT/failed.txt" >&2; exit 1; }
echo done
