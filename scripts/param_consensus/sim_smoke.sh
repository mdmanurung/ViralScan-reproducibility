#!/usr/bin/env bash
# PARAM-CONSENSUS-01 (explore / development) J0: smoke simulation of 200 WHOLE cells plus the acceptance figure.
# Steps: sibling identity and held-out genomes, 3' offsets from the EBV b1 evidence BAM, scenario S1, simulate,
# acceptance checks. Needs SEED in the environment (every seed is the user's choice). Open
# $ANALYSIS/sim_acceptance/fig_sim_acceptance.png before any full simulation run.
# Usage: SEED=<seed> sbatch -p short -c 4 --mem=16G -t 00:30:00 --export=ALL sim_smoke.sh
# (copy this file before submitting)
set -euo pipefail
# pinned interpreter: no bare `python`, PIN (the pinned viralscan src) must be set
PY=${PY:-/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin/python}
: "${PIN:?PIN (path to the pinned viralscan src) required}"
[ -x "$PY" ] || { echo "PY not executable: $PY" >&2; exit 2; }
export PY PIN PATH="$(dirname "$PY"):$PATH" PYTHONPATH="$PIN${PYTHONPATH:+:$PYTHONPATH}"
: "${SEED:?SEED required}"
REPRO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
HERE=${JOBDIR:-$(dirname "$(readlink -f "$0")")}   # Slurm runs a spool copy, so submit_all.sh passes JOBDIR (the copied job dir with the helpers)
SAMTOOLS=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/biomni_e1/bin/samtools
REF=$REPRO/data/references/panel_builds/viral_ref_cat42d/build
GRID=$REPRO/data/runs/round_2026-11-27_param_grid/sim_smoke_s$SEED
ANALYSIS=$REPRO/analysis/round_2026-11-27_param_grid/sim_smoke_s$SEED
MOCK=$REPRO/data/inputs/round_2026-11-26_new/GSE351695/GSM10139029   # airway PR8 mock (EpiAir_PR1934_48h_mock_1, GEO sample sheet checked 2026-11-27) as host background
MOCKRUN=$REPRO/data/runs/round_2026-11-26_new_datasets/GSM10139029
EBV_EVID=$REPRO/data/runs/round_2026-11-26_b1_functional_r2/SRR12682296/evidence
mkdir -p "$GRID" "$ANALYSIS"
cd "$HERE"
$PY panel_sibling_identity.py --viral-fa "$REF/viral.fa" --groups sibling_groups.tsv --nearest-to NC_001526.4 --out "$GRID/panel_identity"
$PY fetch_heldout_genomes.py --accessions heldout_accessions.tsv --panel-fasta "$REF/viral.fa" --out "$GRID/heldout"
$PY extract_3p_offsets.py --bam "$EBV_EVID/competitive_reads.umi_dedup.bam" --cdna "$REF/cdna.fa" --samtools "$SAMTOOLS" --out "$GRID/offsets_ebv"
$PY make_scenarios.py --cdna "$REF/cdna.fa" --drift "$GRID/panel_identity/drift_levels.json" --heldout-dir "$GRID/heldout" \
  --related-hpv "$GRID/panel_identity/related_hpv.json" --seeds "$SEED" --prevalences 0.10 --n-cells 200 --out "$GRID/scenarios"
# viral molecules already present in the mock leave the background
zcat "$MOCKRUN/evidence/molecule_verdicts.tsv.gz" | cut -f1,2 > "$GRID/drop_keys.tsv"
SC=$(ls "$GRID"/scenarios/S1_p0.1_dmedian_s"$SEED".json)
$PY sim_spike_10x.py --scenario "$SC" --r1 "${MOCK}_R1.fastq.gz" --r2 "${MOCK}_R2.fastq.gz" \
  --barcodes <(tail -n +2 "$MOCKRUN/run/GSM10139029/results/called_cells.tsv") --offsets-tsv "$GRID/offsets_ebv/offsets.tsv" \
  --drop-keys "$GRID/drop_keys.tsv" --out "$GRID/sim_S1"
$PY sim_acceptance.py --sim "$GRID/sim_S1" --out "$ANALYSIS/sim_acceptance"
echo done
