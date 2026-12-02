#!/bin/bash
# Smoke test: 20k read pairs, existing EBV host index, --soloType CB_UMI_Simple + --twopassMode Basic.
#SBATCH -J cmp_star_smoke
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -t 1:00:00
#SBATCH -o /exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-12-01_backend_factorial/slurm/smoke_%j.log
set -euo pipefail
R=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data
PY=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin/python
export PATH=$(dirname $PY):$PATH
export PYTHONPATH=$R/pinned_snapshots/vs_pinned/af8cb98/src
S=$R/runs/round_2026-12-01_backend_factorial/smoke_star2p
IN=$R/inputs/benchmark_inputs/reference_strategy/SRR12682296
mkdir -p $S/in
zcat $IN/SRR12682296_1.fastq.gz | head -n 80000 | gzip > $S/in/R1.fastq.gz || true
zcat $IN/SRR12682296_2.fastq.gz | head -n 80000 | gzip > $S/in/R2.fastq.gz || true
$PY ${STAR_ARM_DIR:?}/star_arm.py --lib SRR12682296 --arm A3 --threads 8 \
  --index $R/references/starsolo/ebv_latest_ref_2026-09-27/star_host_2.7.11b \
  --r1 $S/in/R1.fastq.gz --r2 $S/in/R2.fastq.gz --out-dir $S/out
ls $S/out/Solo.out/GeneFull/raw; head -3 $S/out/Solo.out/GeneFull/raw/matrix.mtx; ls -d $S/out/_STARpass1
