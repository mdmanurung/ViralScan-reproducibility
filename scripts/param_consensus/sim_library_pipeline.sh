#!/usr/bin/env bash
# PARAM-CONSENSUS-01 (explore / development) J2-J5 for ONE simulated library (one scenario JSON):
#   simulate -> viralscan run (same command as the b1 runs) -> evidence -> simpleaf quant on the spliced+intronic index
#   (explicit cell list = every simulated barcode, so cell calling does not enter) -> alevin-fry sweep (af_sweep.sh).
# The spliced-only index arm is a second pass with the same steps once that index exists (INDEX2 env var).
# Simulated FASTQ is regenerable from the scenario seed: its content hash is recorded and the files are deleted after
# mapping (disk budget; free space on the archive is ~0.9 TB, not 1.6 TB). Real FASTQ is never touched here.
# Usage: sbatch -p all -c 16 --mem=48G -t 24:00:00 --constraint=avx2 --export=ALL sim_library_pipeline.sh SCENARIO_JSON OUTDIR VIRUS
#   env: MOCK_PREFIX (default GSM10139029 mock path prefix), INDEX2 (optional spliced-only index dir)
# (copy this file before submitting; submit_all.sh does)
set -euo pipefail
# pinned interpreter: no bare `python`, PIN (the pinned viralscan src) must be set
PY=${PY:-/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin/python}
: "${PIN:?PIN (path to the pinned viralscan src) required}"
[ -x "$PY" ] || { echo "PY not executable: $PY" >&2; exit 2; }
export PY PIN PATH="$(dirname "$PY"):$PATH" PYTHONPATH="$PIN${PYTHONPATH:+:$PYTHONPATH}"
SC=$1; OUT=$2; VIRUS=$3
case "$OUT" in *round_2026-11-26_*|*round_2026-11-27_bc1_chemfix*) echo "refusing a finished run root: $OUT" >&2; exit 2;; esac
[ -e "$OUT" ] && [ -n "$(ls -A "$OUT" 2>/dev/null)" ] && { echo "run dir exists: $OUT" >&2; exit 2; }
REPRO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
HERE=${JOBDIR:-$(dirname "$(readlink -f "$0")")}   # Slurm runs a spool copy; submit_all.sh passes JOBDIR
REF=$REPRO/data/references/panel_builds/viral_ref_cat42d/build
HOSTREF=/exports/archive/hg-funcgenom-research/evonk/old/intern/human_reference/refdata-gex-GRCh38-2024-A
SF=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/simpleaf/bin
IDX=$REPRO/data/references/simpleaf_cat42d/build/index
MOCK=${MOCK_PREFIX:-$REPRO/data/inputs/round_2026-11-26_new/GSE351695/GSM10139029}
MOCKRUN=$REPRO/data/runs/round_2026-11-26_new_datasets/GSM10139029
GRID=$REPRO/data/runs/round_2026-11-27_param_grid
CORES=${SLURM_CPUS_PER_TASK:-16}
VS="$PY -m viralscan"
mkdir -p "$OUT"
step() { local n=$1; shift; local t0=$SECONDS; echo "=== $n: $*" >> "$OUT/commands.log"; local rc=0; "$@" > "$OUT/$n.log" 2>&1 || rc=$?; printf '%s\t%s\t%s\n' "$n" "$rc" "$((SECONDS - t0))" >> "$OUT/steps.tsv"; return $rc; }
printf 'step\texit\tseconds\n' > "$OUT/steps.tsv"
step simulate $PY "$HERE/sim_spike_10x.py" --scenario "$SC" --r1 "${MOCK}_R1.fastq.gz" --r2 "${MOCK}_R2.fastq.gz" \
  --barcodes <(tail -n +2 "$MOCKRUN/run/GSM10139029/results/called_cells.tsv") --offsets-tsv "$GRID/sim_smoke_s${SEED:?}/offsets_ebv/offsets.tsv" \
  --drop-keys "$GRID/sim_smoke_s$SEED/drop_keys.tsv" --out "$OUT/sim"
R1=$OUT/sim/sim_R1.fastq.gz; R2=$OUT/sim/sim_R2.fastq.gz
cut -f1 "$OUT/sim/cell_blocks.tsv" | tail -n +2 > "$OUT/sim/cells.txt"
step run_auto $VS run -o "$OUT/run" -i "$REF/panel.idx" -t "$REF/panel.t2g" --gtf "$REF/viral_panel.gtf" --r1 "$R1" --r2 "$R2" --kb-params auto -c "$CORES" --yes
step evidence $VS evidence --run-dir "$OUT/run" -o "$OUT/evidence" --virus "$VIRUS" --viral-fasta "$REF/viral.fa" \
  --host-fasta "$HOSTREF/fasta/genome.fa" --host-gtf "$HOSTREF/genes/genes.gtf" --splice --cell-tags --cores "$CORES"
export PATH=$SF:$PATH ALEVIN_FRY_HOME=$REPRO/data/references/simpleaf_cat42d/af_home
for NAME in spliced_intronic${INDEX2:+ spliced_only}; do
  IX=$IDX; [ "$NAME" = spliced_only ] && IX=$INDEX2/index
  step "simpleaf_$NAME" simpleaf quant --index "$IX" -m "$IX/../ref/t2g_3col.tsv" --reads1 "$R1" --reads2 "$R2" --chemistry 10xv3 \
    --resolution parsimony-em --explicit-pl "$OUT/sim/cells.txt" --threads "$CORES" --output "$OUT/simpleaf_$NAME"
  step "af_sweep_$NAME" bash "$HERE/af_sweep.sh" "$OUT/simpleaf_$NAME/af_quant" "$OUT/af_sweep_$NAME" "$IX/../ref/t2g_3col.tsv"
done
zcat "$R1" | sha256sum > "$OUT/sim/sim_R1.content.sha256"; zcat "$R2" | sha256sum > "$OUT/sim/sim_R2.content.sha256"
rm -f "$R1" "$R2"   # simulated reads only; regenerable from the scenario seed
echo done
