#!/usr/bin/env bash
# PARAM-CONSENSUS-01 (explore / development): spliced-only simpleaf index, the host-layer factor (S vs S+U+A).
# Same host genome + GTF and the same 6175 cat42d viral cDNAs as the spliced+intronic index; only --ref-type differs.
# Impactful choice: the package default is untouched; both indexes are scored.
# Usage: sbatch -p all --constraint=avx2 -c 16 --mem=64G -t 12:00:00 build_index_spliced_only.sh OUTDIR
# (copy this file before submitting: bash reads a running script lazily)
set -euo pipefail
OUT=$1
case "$OUT" in *round_2026-11-26_*) echo "refusing a finished run root: $OUT" >&2; exit 2;; esac
REPRO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
CAT=$REPRO/data/references/panel_builds/viral_ref_cat42d/build
SRC=$REPRO/data/references/simpleaf_cat42d/src
ENV=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/simpleaf/bin
export PATH=$ENV:$PATH ALEVIN_FRY_HOME=$REPRO/data/references/simpleaf_cat42d/af_home
THREADS=${SLURM_CPUS_PER_TASK:-16}
mkdir -p "$OUT/inputs"
# inputs are the ones the built index used: reuse them, never re-derive
EXIST=$REPRO/data/references/simpleaf_cat42d/build/inputs
for f in genome.fa genes.gtf viral_cdna.fa; do ln -sf "$EXIST/$f" "$OUT/inputs/$f"; done
n=$(grep -c '^>' "$OUT/inputs/viral_cdna.fa"); test "$n" -eq 6175
sha256sum "$EXIST"/* "$CAT/cdna.fa" "$CAT/panel.t2g" > "$OUT/inputs.sha256"
simpleaf --version > "$OUT/versions.txt"; alevin-fry --version >> "$OUT/versions.txt"
/usr/bin/time -v simpleaf index --output "$OUT/index" --fasta "$OUT/inputs/genome.fa" --gtf "$OUT/inputs/genes.gtf" \
  --ref-type spliced --spliced "$OUT/inputs/viral_cdna.fa" --threads "$THREADS" 2> "$OUT/time.log"
echo done
