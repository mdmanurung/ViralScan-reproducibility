#!/usr/bin/env bash
# Post-evidence steps of functional_check_b1.sh for one library whose run and evidence already exist.
# Usage: functional_check_b1_post.sh ID OUTROOT [STEP ...]  (default: every step after evidence)
# Copy this file before submitting: bash reads a running script lazily, so never edit a copy a job is executing.
# Every step runs even if an earlier one failed; steps.tsv records exit codes.
set -u
ID=$1; OUTROOT=$2; shift 2
WANT=${*:-"evidence_plot_cov rerun_multimap rerun_programs rerun_hostresponse discover"}
REPRO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
REF=$REPRO/data/references/panel_builds/viral_ref_cat42d/build
HOSTREF=/exports/archive/hg-funcgenom-research/evonk/old/intern/human_reference/refdata-gex-GRCh38-2024-A
K2=$REPRO/data/references/kraken2_db/k2_viral_20260626
STARIDX=$REPRO/data/references/starsolo/ebv_latest_ref_2026-09-27/star_host_2.7.11b  # GRCh38-2024-A rebuilt for STAR 2.7.11b; the 10x star/ is 2.7.1a
CORES=${SLURM_CPUS_PER_TASK:-8}
DISCENV=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_discovery/bin  # kraken2 lives here
VS="python -m viralscan"
D=$OUTROOT/$ID
mkdir -p "$D"
STEPS=$D/steps.tsv
[ -s "$STEPS" ] || printf 'step\texit\tseconds\n' > "$STEPS"
step() {  # step NAME CMD...
  local name=$1; shift
  local t0=$SECONDS
  echo "=== $name: $*" >> "$D/commands.log"
  "$@" > "$D/$name.log" 2>&1
  local rc=$?
  printf '%s\t%s\t%s\n' "$name" "$rc" "$((SECONDS - t0))" >> "$STEPS"
  return $rc
}

want() { [[ " $WANT " == *" $1 "* ]]; }
RUN=$D/run
EV=$D/evidence
TARGET=$(samtools idxstats "$EV/competitive_reads.umi_dedup.bam" 2>/dev/null | awk -F'\t' '$1 ~ /^VIRUS\|/' | sort -t$'\t' -k3,3nr | head -1 | cut -f1)
echo "coverage-map target: $TARGET" >> "$D/commands.log"
want evidence_plot_cov && step evidence_plot_cov $VS evidence-plot --coverage-map --evidence-dir "$EV" --target "$TARGET" -o "$D/evidence_plot"

want rerun_multimap && step rerun_multimap $VS rerun multimap --run-dir "$RUN" -o "$D/posthoc_rerun_multimap" --multimap-method em --cores "$CORES"
want rerun_programs && step rerun_programs $VS rerun programs --run-dir "$RUN" -o "$D/posthoc_rerun_programs"
ADATA=$(ls "$RUN"/*/kb-python/counts_unfiltered/adata.h5ad 2>/dev/null | head -1)
want rerun_hostresponse && step rerun_hostresponse $VS rerun hostresponse --run-dir "$RUN" --output "$D/posthoc_hostresponse" --host-h5ad "$ADATA"
want discover && step discover env PATH="$PATH:$DISCENV" $VS discover run --run-dir "$RUN" -o "$D/posthoc_discover" --kraken2-db "$K2" --host-filter starsolo --host-index "$STARIDX" --cores "$CORES"

echo "post done $ID" >> "$D/commands.log"
cat "$STEPS"
