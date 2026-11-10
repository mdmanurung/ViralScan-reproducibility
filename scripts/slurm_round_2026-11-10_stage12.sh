#!/usr/bin/env bash
#SBATCH -J r1110_s12
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 24:00:00
#SBATCH -o slurm_%x_%A_%a.log
# Stage 1-2 rerun (2026-11-10): fresh `viralscan run` of the 11 two-step runs of round_2026-11-02
# whose STAR host filter ran without a barcode on-list (package HOSTFILTER-ONLIST-01) and whose
# detection used infected_min_molecules 1 (now 2, DEV-042). Same arguments as the originals
# (read back from each original config.yaml); new output tree, never the old one.
# EBV SRR12682296 and HHV-6B SRR20710641 runs wait for the raw FASTQ re-fetch (decision Q10).
# Submit: sbatch --array=1-11%6 scripts/slurm_round_2026-11-10_stage12.sh
set -euo pipefail
M=/exports/archive/hg-funcgenom-research/mdmanurung
REPRO=$M/ViralScan-reproducibility
RUNS=$REPRO/data/runs
MANIFEST=$REPRO/.claude/worktrees/stage12/analysis/round_2026-11-10_stage12/manifest.tsv
CODE=${CODE_DIR:-$M/ViralScan/.claude/worktrees/pin-c441749}
B=$REPRO/data/references/panel_builds/viral_ref_cat42d/build
VO=$REPRO/data/references/panel_builds/viral_ref_cat42d/build_virus_only
STAR_IDX=$REPRO/data/references/starsolo/ebv_latest_ref_2026-09-27/star_host_2.7.11b
export PATH="$M/conda/envs/viralscan_test_full/bin:$PATH" PYTHONPATH="$CODE/src" MPLBACKEND=Agg
SHA=$(git -C "$CODE" describe --always --dirty)
case "$SHA" in *-dirty) echo "dirty pinned tree: $SHA" >&2; exit 2;; esac
case "$SHA" in *gc441749) ;; *) echo "unexpected package sha: $SHA" >&2; exit 2;; esac

IFS=$'\t' read -r OLD NEW R1 R2 TECH FORCE < <(tail -n +2 "$MANIFEST" | sed -n "${SLURM_ARRAY_TASK_ID}p")
OUT=$RUNS/$(dirname "$NEW")
META=$OUT.meta
[ ! -e "$OUT" ] && [ ! -e "$META" ] || { echo "exists, not reusing: $OUT" >&2; exit 5; }
mkdir -p "$META"
printf '%s\n' "$SHA" > "$META/code_sha.txt"
printf '%s\n' "$OLD" > "$META/supersedes.txt"

ARGS=(run -o "$OUT" --r1 "$R1" --r2 "$R2"
      -i "$VO/virus_panel.idx" -t "$VO/virus_panel.t2g" --gtf "$B/viral_panel.gtf"
      -x "$TECH" --strand forward -c "${SLURM_CPUS_PER_TASK:-8}"
      --cell-calling emptydrops --anellovirus-gene-ids
      --host-filter starsolo --host-index "$STAR_IDX" --yes --verbose)
[ "$FORCE" != force ] || ARGS+=(--force-technology)   # GSM4682311: documented 10xv2, as in the original
printf '%q ' python -m viralscan.menu "${ARGS[@]}" > "$META/command.txt"; echo >> "$META/command.txt"
echo "code $SHA  $NEW  -x $TECH  force=$FORCE"
/usr/bin/time -v -o "$META/time.txt" python -m viralscan.menu "${ARGS[@]}"
test -s "$RUNS/$NEW/results/viral_summary.tsv"
echo "DONE $NEW"
