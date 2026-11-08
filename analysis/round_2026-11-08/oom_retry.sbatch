#!/usr/bin/env bash
# Replay nine failed full-depth calls with unchanged scientific arguments and fresh outputs.
set -euo pipefail
export PATH="/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin:$PATH"
export PYTHONPATH="/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan/.claude/worktrees/pin-kshv/src" MPLBACKEND=Agg
test "$(git -C '/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan/.claude/worktrees/pin-kshv' rev-parse HEAD)" = 'de5542436b3331b87270f331a707b43aae2f0630'
test -z "$(git -C '/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan/.claude/worktrees/pin-kshv' status --porcelain --untracked-files=no)"
cd '/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-11-08_oom_retry'
sha256sum --check SHA256SUMS
echo "package=de5542436b3331b87270f331a707b43aae2f0630 row=$SLURM_ARRAY_TASK_ID memory=${SLURM_MEM_PER_NODE}"
python scripts/dsr02_validate_call.py --calls calls.tsv --row "$SLURM_ARRAY_TASK_ID" \
  --out-root '/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-11-08_oom_retry/outputs' --panel-fasta '/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/references/panel_builds/viral_ref_cat42d/build/viral.fa' --host-fasta '/exports/archive/hg-funcgenom-research/evonk/old/intern/human_reference/refdata-gex-GRCh38-2024-A/fasta/genome.fa' \
  --cores "${SLURM_CPUS_PER_TASK:-8}" --keep-intermediates
