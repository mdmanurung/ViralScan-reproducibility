#!/bin/bash
#SBATCH -J cmp_star_index
#SBATCH -c 16
#SBATCH --mem=100G
#SBATCH -t 6:00:00
#SBATCH -o /exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-12-01_backend_factorial/slurm/star_index_%j.log
set -euo pipefail
R=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data
PY=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin/python
export PATH=$(dirname $PY):$PATH
export PYTHONPATH=$R/pinned_snapshots/vs_pinned/af8cb98/src
H=/exports/archive/hg-funcgenom-research/evonk/old/intern/human_reference/refdata-gex-GRCh38-2024-A
V=$R/references/panel_builds/viral_ref_cat42d/build
OUT=$R/references/starsolo/cat42d_hostvirus_2.7.11b
mkdir -p $OUT
cd $OUT   # STAR writes Log.out to the cwd
$PY -m viralscan star-index --host-fasta $H/fasta/genome.fa --host-gtf $H/genes/genes.gtf \
  --viral-fasta $V/viral.fa --viral-gtf $V/viral_panel.gtf --out-dir $OUT \
  --cores 16 --ram-bytes 85000000000
